#!/usr/bin/env python3
"""
Track F Stage F2: Full ~76,000-Genome GTDB R232 Representative 23S rRNA Atlas.

Streams gtdb_genomes_reps_r232.tar.gz (192 GB, ZERO tarball saved on disk) directly
from GTDB R232, skipping genomes without lsu_23s_length >= 1200 in GTDB metadata,
extracts ALL 23S copies per genome via nhmmer (RF02541 Bac / RF02540 Arc, merging
intron-split same-strand exons within <=3,500 bp), aligns all copies with hmmalign
onto exact E. coli 23S coordinates, records:
  - n_copies, n_full_copies, n_hetero_cols, n_hetero_dv
  - dv_cov (Domain V core completeness) & dv_ins (Group I/II intron & insertion map >=15 nt)
  - 100%-copy-verified full mstr (UPPERCASE=homogeneous across all copies, lowercase=heterogeneous)
  - 13 pre-extracted functional windows (PTC, P-loop, A-loop, SRL, GAC, H69, NPET, U1825)

Auto-resumes cleanly via SQLite WAL (skips already-processed accessions on restart).
Uses /dev/shm RAM-disk for temporary genome FASTAs (zero SSD wear) and 20 nice-19 workers.
"""
import os, sys, csv, gzip, time, queue, shutil, sqlite3, tarfile, threading, subprocess, collections
from concurrent.futures import ThreadPoolExecutor

OUT_DIR = "/home/fred/ncaa_screen/research/rRNA_deep_atlas"
DB_PATH = f"{OUT_DIR}/track_f2_gtdb_23s.sqlite"
SHM_DIR = "/dev/shm/track_f2_23s_tmp"

META_BAC = "/home/fred/ncaa_screen/data/step2/metadata/bac120_metadata.tsv.gz"
META_ARC = "/home/fred/ncaa_screen/data/step2/metadata/ar53_metadata.tsv.gz"
GTDB_TAR_URL = "https://data.gtdb.ecogenomic.org/releases/release232/232.0/genomic_files_reps/gtdb_genomes_reps_r232.tar.gz"

REFS = "/home/fred/ncaa_screen/ribosome/refs"
ECOLI_FA = f"{REFS}/7K00_V.fa"
HMM_BAC = f"{REFS}/RF02541.hmm"
HMM_ARC = f"{REFS}/RF02540.hmm"

NHMMER_BIN = "/home/fred/ncaa_screen/envs/tools/bin/nhmmer"
HMMALIGN_BIN = "/home/fred/ncaa_screen/envs/tools/bin/hmmalign"

N_WORKERS = 16
MIN_LSU_META = 1200

WINDOWS = [
    ("w_npet750", 748, 754),
    ("w_gac1067", 1063, 1073),
    ("w_gac1095", 1091, 1100),
    ("w_u1825",   1821, 1831),
    ("w_h69",     1910, 1922),
    ("w_ptc2058", 2055, 2067),
    ("w_ploop",   2246, 2259),
    ("w_ptc2451", 2445, 2456),
    ("w_ptc2506", 2498, 2510),
    ("w_aloop",   2549, 2560),
    ("w_ptc2585", 2573, 2588),
    ("w_a2602",   2598, 2613),
    ("w_srl",     2651, 2667),
]

DV_CORE_POS = (
    list(range(2055, 2068)) + list(range(2248, 2258)) +
    list(range(2446, 2456)) + list(range(2500, 2510)) +
    list(range(2550, 2560)) + list(range(2575, 2588)) +
    list(range(2600, 2612)) + list(range(2652, 2667))
)

REV_TRANS = str.maketrans("ACGTNacgtn", "TGCANtgcan")


def revcomp(s: str) -> str:
    return s.translate(REV_TRANS)[::-1]


def get_ecoli_map(hmm_path: str):
    out = subprocess.check_output([HMMALIGN_BIN, "--outformat", "afa", hmm_path, ECOLI_FA], text=True)
    aln = "".join(l.strip() for l in out.splitlines() if l and not l.startswith(">"))
    e2c, c2e, eb = {}, {}, {}
    mc = ep = 0
    for ch in aln:
        if ch.isupper() or ch == "-":
            if ch != "-":
                ep += 1
                e2c[ep] = mc
                c2e[mc] = ep
                eb[ep] = ch.upper().replace("T", "U")
            mc += 1
        elif ch.islower():
            ep += 1
    dv_cols = [e2c[p] for p in range(2040, 2676) if p in e2c]
    dv_core_cols = [e2c[p] for p in DV_CORE_POS if p in e2c]
    return {
        "hmm": hmm_path,
        "n_mcols": mc,
        "e2c": e2c,
        "c2e": c2e,
        "eb": eb,
        "dv_min_c": min(dv_cols),
        "dv_max_c": max(dv_cols),
        "dv_core_cols": dv_core_cols,
        "dv_core_set": set(dv_core_cols),
    }


def load_targets():
    targets = {}
    for dom, path in [("d__Bacteria", META_BAC), ("d__Archaea", META_ARC)]:
        with gzip.open(path, "rt") as f:
            r = csv.DictReader(f, delimiter="\t")
            for row in r:
                if row["gtdb_representative"] != "t":
                    continue
                try:
                    ll = int(row["lsu_23s_length"])
                except Exception:
                    ll = 0
                if ll < MIN_LSU_META:
                    continue
                gtdb_acc = row["accession"]
                bare = gtdb_acc[3:] if gtdb_acc.startswith(("RS_", "GB_")) else gtdb_acc
                tax = row["gtdb_taxonomy"]
                parts = tax.split(";")
                phy = next((p for p in parts if p.startswith("p__")), "")
                ord_ = next((p for p in parts if p.startswith("o__")), "")
                fam = next((p for p in parts if p.startswith("f__")), "")
                gen = next((p for p in parts if p.startswith("g__")), "")
                try:
                    contigs = int(row.get("contig_count", 0))
                except Exception:
                    contigs = 0
                try:
                    comp = float(row.get("checkm2_completeness") or row.get("checkm_completeness") or 0)
                    cont = float(row.get("checkm2_contamination") or row.get("checkm_contamination") or 0)
                except Exception:
                    comp, cont = 0.0, 0.0
                targets[bare] = (gtdb_acc, bare, dom, tax, phy, ord_, fam, gen, contigs, round(comp, 2), round(cont, 2), ll)
    return targets


def init_db(conn):
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    win_cols = ", ".join(f"{name} TEXT" for name, _, _ in WINDOWS)
    conn.executescript(f"""
        CREATE TABLE IF NOT EXISTS gtdb_23s (
            gtdb_acc TEXT PRIMARY KEY,
            bare_acc TEXT,
            domain TEXT,
            taxonomy TEXT,
            phylum TEXT,
            order_name TEXT,
            family TEXT,
            genus TEXT,
            contigs INTEGER,
            completeness REAL,
            contamination REAL,
            meta_lsu_len INTEGER,
            status TEXT,
            n_copies INTEGER,
            n_full_copies INTEGER,
            n_hetero_cols INTEGER,
            n_hetero_dv INTEGER,
            dv_cov REAL,
            dv_ins TEXT,
            {win_cols},
            mstr TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_f2_bare ON gtdb_23s(bare_acc);
        CREATE INDEX IF NOT EXISTS idx_f2_dom_cov ON gtdb_23s(domain, dv_cov);
        CREATE INDEX IF NOT EXISTS idx_f2_phy ON gtdb_23s(phylum);
        CREATE INDEX IF NOT EXISTS idx_f2_fam ON gtdb_23s(family);
    """)


def process_genome(meta, gz_bytes, model_info):
    gtdb_acc, bare, dom, tax, phy, ord_, fam, gen, contigs, comp, cont, meta_ll = meta
    fna_path = os.path.join(SHM_DIR, f"{bare}.fna")
    tbl_path = os.path.join(SHM_DIR, f"{bare}.tbl")
    cop_path = os.path.join(SHM_DIR, f"{bare}.cop.fa")

    hmm_path = model_info["hmm"]
    n_mcols = model_info["n_mcols"]
    e2c = model_info["e2c"]
    c2e = model_info["c2e"]
    dv_min_c = model_info["dv_min_c"]
    dv_max_c = model_info["dv_max_c"]
    dv_core_cols = model_info["dv_core_cols"]
    dv_core_set = model_info["dv_core_set"]

    empty_wins = [""] * len(WINDOWS)

    try:
        raw_fna = gzip.decompress(gz_bytes)
        with open(fna_path, "wb") as out:
            out.write(raw_fna)

        subprocess.run(
            ["nice", "-n", "19", NHMMER_BIN, "--noali", "--cpu", "1", "-E", "1e-30", "--tblout", tbl_path, hmm_path, fna_path],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
        )

        raw_hits = []
        with open(tbl_path) as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                p = line.split()
                ctg = p[0]
                hfrom, hto = int(p[4]), int(p[5])
                afrom, ato = int(p[6]), int(p[7])
                strand = p[11]
                score = float(p[13])
                s0, s1 = (afrom, ato) if afrom <= ato else (ato, afrom)
                raw_hits.append((ctg, strand, s0, s1, hfrom, hto, score))

        if not raw_hits:
            return (gtdb_acc, bare, dom, tax, phy, ord_, fam, gen, contigs, comp, cont, meta_ll,
                    "no_hit", 0, 0, 0, 0, 0.0, "", *empty_wins, "")

        # Merge nearby same-strand hits (handles Group I/II introns up to 3,500 bp cleanly)
        raw_hits.sort(key=lambda x: (x[0], x[1], x[2]))
        merged = []
        for h in raw_hits:
            if merged and merged[-1][0] == h[0] and merged[-1][1] == h[1] and (h[2] - merged[-1][3]) <= 3500:
                prev = merged[-1]
                # Guard against merging tandem distinct 23S operons: only merge if combined hmm span isn't double-covering
                # Check if HMM regions are mostly non-overlapping or complementary
                ov = min(prev[5], h[5]) - max(prev[4], h[4])
                if ov < 400:
                    merged[-1] = (prev[0], prev[1], prev[2], max(prev[3], h[3]),
                                  min(prev[4], h[4]), max(prev[5], h[5]), prev[6] + h[6])
                    continue
            merged.append(h)

        # Keep copies with hmm span >= 1200 (captures partial MAG contigs that still carry intact Domain V!)
        kept = [m for m in merged if (m[5] - m[4] + 1) >= 1200 and (m[3] - m[2] + 1) >= 1200]
        if not kept:
            return (gtdb_acc, bare, dom, tax, phy, ord_, fam, gen, contigs, comp, cont, meta_ll,
                    "short_hit", 0, 0, 0, 0, 0.0, "", *empty_wins, "")

        # Prefer full-length copies (>=2000 HMM span) if any exist, so truncated contig-edge copies don't dilute consensus
        full_copies = [m for m in kept if (m[5] - m[4] + 1) >= 2000]
        use_copies = full_copies if full_copies else kept
        # Cap extreme copy counts (e.g. >25) to top 25 by score just in case
        if len(use_copies) > 25:
            use_copies.sort(key=lambda x: -x[6])
            use_copies = use_copies[:25]

        need_ctgs = {m[0] for m in use_copies}
        seqs = {}
        cur, buf = None, None
        with open(fna_path) as f:
            for line in f:
                if line.startswith(">"):
                    if cur is not None and buf is not None:
                        seqs[cur] = "".join(buf)
                    cur = line[1:].split()[0]
                    buf = [] if cur in need_ctgs else None
                elif buf is not None:
                    buf.append(line.strip())
            if cur is not None and buf is not None:
                seqs[cur] = "".join(buf)

        with open(cop_path, "w") as out:
            for idx, (ctg, strand, s0, s1, hf, ht, sc) in enumerate(use_copies):
                s = seqs.get(ctg, "")
                a = max(0, s0 - 51)
                b = min(len(s), s1 + 50)
                sub = s[a:b]
                if strand == "-":
                    sub = revcomp(sub)
                out.write(f">c{idx}\n{sub}\n")

        aln_out = subprocess.check_output(
            ["nice", "-n", "19", HMMALIGN_BIN, "--outformat", "afa", hmm_path, cop_path],
            text=True, stderr=subprocess.DEVNULL
        )

        alns = []
        buf = []
        for line in aln_out.splitlines():
            if line.startswith(">"):
                if buf:
                    alns.append("".join(buf))
                buf = []
            else:
                buf.append(line.strip())
        if buf:
            alns.append("".join(buf))

        copy_mstrs = []
        dv_ins_counter = collections.Counter()
        for aln in alns:
            mc = []
            mcol = 0
            cur_ins = 0
            for ch in aln:
                if ch.isupper() or ch == "-":
                    if cur_ins >= 15 and dv_min_c <= (mcol - 1) <= dv_max_c:
                        ep = c2e.get(mcol - 1, -1)
                        dv_ins_counter[f"{ep}:{cur_ins}"] += 1
                    cur_ins = 0
                    mc.append(ch.replace("T", "U"))
                    mcol += 1
                elif ch.islower():
                    cur_ins += 1
            if len(mc) == n_mcols:
                copy_mstrs.append("".join(mc))

        if not copy_mstrs:
            return (gtdb_acc, bare, dom, tax, phy, ord_, fam, gen, contigs, comp, cont, meta_ll,
                    "aln_fail", 0, 0, 0, 0, 0.0, "", *empty_wins, "")

        n_copies = len(copy_mstrs)
        n_full = len(full_copies)
        n_hetero = 0
        n_hetero_dv = 0
        cons = []
        if n_copies == 1:
            mstr = copy_mstrs[0]
        else:
            for col in range(n_mcols):
                bases = [m[col] for m in copy_mstrs]
                s = set(bases)
                if len(s) == 1:
                    cons.append(bases[0])
                else:
                    # Ignore gaps if only partial copies are mixed (already separated, but safe)
                    non_gap = [b for b in bases if b != "-"]
                    if not non_gap:
                        cons.append("-")
                    elif len(set(non_gap)) == 1:
                        cons.append(non_gap[0])
                    else:
                        n_hetero += 1
                        if col in dv_core_set:
                            n_hetero_dv += 1
                        maj = collections.Counter(non_gap).most_common(1)[0][0]
                        cons.append(maj.lower())
            mstr = "".join(cons)

        dv_valid = sum(1 for c in dv_core_cols if mstr[c].upper() in "ACGU")
        dv_cov = round(dv_valid / len(dv_core_cols), 4) if dv_core_cols else 0.0
        dv_ins_str = ",".join(f"{k}x{v}" for k, v in dv_ins_counter.most_common(10))

        wins = []
        for _, a, b in WINDOWS:
            w = "".join(mstr[e2c[p]] if (p in e2c and e2c[p] < len(mstr)) else "?" for p in range(a, b + 1))
            wins.append(w)

        status = "ok" if dv_cov >= 0.90 else "partial_dv"
        return (gtdb_acc, bare, dom, tax, phy, ord_, fam, gen, contigs, comp, cont, meta_ll,
                status, n_copies, n_full, n_hetero, n_hetero_dv, dv_cov, dv_ins_str, *wins, mstr)

    except Exception as e:
        return (gtdb_acc, bare, dom, tax, phy, ord_, fam, gen, contigs, comp, cont, meta_ll,
                f"err:{str(e)[:40]}", 0, 0, 0, 0, 0.0, "", *empty_wins, "")
    finally:
        for p in (fna_path, tbl_path, cop_path):
            try:
                if os.path.exists(p):
                    os.unlink(p)
            except OSError:
                pass


def main():
    t0 = time.time()
    os.makedirs(SHM_DIR, exist_ok=True)
    print("Building E. coli coordinate maps for RF02541 (Bac) and RF02540 (Arc)...", flush=True)
    models = {
        "d__Bacteria": get_ecoli_map(HMM_BAC),
        "d__Archaea": get_ecoli_map(HMM_ARC),
    }
    print(f"  Bac mcols={models['d__Bacteria']['n_mcols']}, Arc mcols={models['d__Archaea']['n_mcols']}", flush=True)

    print("Loading GTDB R232 representative metadata (lsu_23s_length >= 1200)...", flush=True)
    targets = load_targets()
    print(f"  Target GTDB R232 reps with 23S >= {MIN_LSU_META} bp: {len(targets):,}", flush=True)

    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    init_db(conn)
    done_bare = {r[0] for r in conn.execute("SELECT bare_acc FROM gtdb_23s")}
    remaining = len(targets) - len(done_bare & set(targets.keys()))
    print(f"  Already in DB: {len(done_bare):,} | Remaining: {remaining:,}", flush=True)
    if remaining == 0:
        print("All target genomes already processed!", flush=True)
        conn.close()
        return

    placeholders = ",".join(["?"] * (20 + len(WINDOWS)))
    sql_ins = f"INSERT OR REPLACE INTO gtdb_23s VALUES ({placeholders})"

    for attempt in range(1, 7):
        done_bare = {r[0] for r in conn.execute("SELECT bare_acc FROM gtdb_23s")}
        remaining = len(targets) - len(done_bare & set(targets.keys()))
        if remaining == 0:
            break
        print(f"\n[Attempt {attempt}/6] Streaming {GTDB_TAR_URL} (remaining={remaining:,})...", flush=True)

        work_q = queue.Queue(maxsize=48)
        result_q = queue.Queue(maxsize=256)
        stop_flag = threading.Event()
        stats = {"seen_tar": 0, "skipped_meta": 0, "skipped_done": 0, "submitted": 0, "written": 0, "ok": 0}

        def worker_loop():
            while True:
                item = work_q.get()
                if item is None:
                    work_q.task_done()
                    break
                meta, gz_bytes = item
                res = process_genome(meta, gz_bytes, models[meta[2]])
                result_q.put(res)
                work_q.task_done()

        def writer_loop():
            buf = []
            t_last = time.time()
            next_log = 500
            while True:
                try:
                    res = result_q.get(timeout=2.0)
                except queue.Empty:
                    if stop_flag.is_set() and result_q.empty():
                        break
                    continue
                if res is None:
                    break
                buf.append(res)
                if res[12] == "ok":
                    stats["ok"] += 1
                if len(buf) >= 50 or (time.time() - t_last) >= 15.0:
                    conn.executemany(sql_ins, buf)
                    conn.commit()
                    stats["written"] += len(buf)
                    buf.clear()
                    t_last = time.time()
                    if stats["written"] >= next_log:
                        next_log = ((stats["written"] // 500) + 1) * 500
                        el = time.time() - t0
                        rate = stats["written"] / max(el, 0.1)
                        eta_h = (remaining - stats["written"]) / max(rate, 0.01) / 3600.0
                        print(f"  [tar={stats['seen_tar']:,} | done={stats['written']:,}/{remaining:,} | ok={stats['ok']:,} | {rate:.2f} g/s | ETA {eta_h:.2f}h]", flush=True)
            if buf:
                conn.executemany(sql_ins, buf)
                conn.commit()
                stats["written"] += len(buf)
                buf.clear()

        workers = [threading.Thread(target=worker_loop, daemon=True) for _ in range(N_WORKERS)]
        for w in workers:
            w.start()
        writer = threading.Thread(target=writer_loop, daemon=True)
        writer.start()

        stream_ok = False
        curl_proc = subprocess.Popen(
            ["curl", "-sL", "--fail", "--speed-limit", "10240", "--speed-time", "120",
             "-A", "ncaa-screen/6.0", GTDB_TAR_URL],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1024 * 1024
        )
        gz_proc = subprocess.Popen(
            ["gzip", "-dc"],
            stdin=curl_proc.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1024 * 1024
        )
        curl_proc.stdout.close()
        try:
            with tarfile.open(fileobj=gz_proc.stdout, mode="r|", bufsize=1024 * 1024) as tf:
                for member in tf:
                    if not member.isfile():
                        continue
                    bn = os.path.basename(member.name)
                    if not bn.endswith("_genomic.fna.gz"):
                        continue
                    stats["seen_tar"] += 1
                    bare = bn[:-len("_genomic.fna.gz")]
                    if bare in done_bare:
                        stats["skipped_done"] += 1
                        continue
                    meta = targets.get(bare)
                    if meta is None:
                        stats["skipped_meta"] += 1
                        continue
                    fobj = tf.extractfile(member)
                    if fobj is None:
                        continue
                    gz_bytes = fobj.read()
                    work_q.put((meta, gz_bytes))
                    stats["submitted"] += 1
            gz_proc.wait()
            curl_proc.wait()
            if curl_proc.returncode == 0 and gz_proc.returncode == 0:
                stream_ok = True
        except Exception as e:
            print(f"  Stream interrupted on attempt {attempt}: {e}", flush=True)
            for p in (gz_proc, curl_proc):
                try:
                    p.kill()
                except Exception:
                    pass
        finally:
            for _ in workers:
                work_q.put(None)
            for w in workers:
                w.join()
            stop_flag.set()
            result_q.put(None)
            writer.join()

        print(f"  Attempt {attempt} finished: stream_ok={stream_ok}, seen_tar={stats['seen_tar']:,}, written={stats['written']:,}, ok={stats['ok']:,}", flush=True)
        if stream_ok:
            break
        time.sleep(30)

    conn.close()
    try:
        shutil.rmtree(SHM_DIR, ignore_errors=True)
    except Exception:
        pass
    print(f"STAGE F2 COMPLETE in {(time.time()-t0)/3600:.2f} hours!", flush=True)


if __name__ == "__main__":
    main()
