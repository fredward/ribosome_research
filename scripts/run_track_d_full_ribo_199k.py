#!/home/fred/ncaa_screen/venv/bin/python3
"""
Track D: Complete 199,923-Proteome GTDB R232 Full-Ribosome (Remaining 46 RPs) +
All Core rRNA Modification Enzymes (RlmE/TlyA, SpoU/RlmP/H/B, Fibrillarin, RlmN,
RlmA/CD/G/J/L/M, RsmB/F/I, KsgA/RrnaAD, PseudoU, PrmA, RimM, RBFA, YbeY) + Prp Atlas.

Streams gtdb_proteins_aa_reps_r232.tar.gz directly (0 GB tarball on disk!) through pyhmmer
on 16 CPUs into a resumable SQLite WAL DB (~1.5 GB total):
  1. genome_profile: per-genome counts JSON for all 71 HMMs + fast indexed columns for
                     Prp, FtsJ (RlmE-like vs TlyA-like), SpoU, Fibrillarin, RlmN, KsgA,
                     PrmA, bL12, bL31-36, and max bL32 C-tail length.
  2. detail_hits:    exact HMM-aligned mstr, ins_str (>=2aa), n_tail, c_tail, prot_len,
                     bitscore for 19 high-priority RP/MTase/Prp active-site targets.
"""
from __future__ import annotations
import gzip, json, os, sqlite3, subprocess, tarfile, time
from collections import defaultdict
import pyhmmer

OUT_DIR = "/home/fred/ncaa_screen/research/track_d_full_ribo"
HMM_PATH = f"{OUT_DIR}/track_d.hmm"
DB_PATH = f"{OUT_DIR}/track_d_ribo_mtase.sqlite"
GTDB_AA_URL = (
    "https://data.gtdb.ecogenomic.org/releases/release232/232.0/"
    "genomic_files_reps/gtdb_proteins_aa_reps_r232.tar.gz"
)

DETAIL_HMMS = {
    "Ribosomal_L12", "Ribosomal_L12_N", "Ribosomal_L1", "Ribosomal_L14",
    "Ribosomal_L19", "Ribosomal_L27A", "Ribosomal_L29",
    "Ribosomal_L31", "Ribosomal_L32p", "Ribosomal_L33", "Ribosomal_L34",
    "Ribosomal_L35p", "Ribosomal_L36",
    "Ribosomal_S7", "Ribosomal_S11", "Ribosomal_S19",
    "Peptidase_Prp", "FtsJ", "Fibrillarin",
}

CPUS = 16
BATCH_SIZE = 250


def _s(x) -> str:
    return x.decode() if isinstance(x, (bytes, bytearray)) else str(x)


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=-131072")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS genome_profile (
            acc TEXT PRIMARY KEY,
            domain TEXT,
            n_genes INTEGER,
            prp_n INTEGER,
            ftsj_n INTEGER,
            rlme_like_n INTEGER,
            tlya_like_n INTEGER,
            spou_n INTEGER,
            fib_n INTEGER,
            rlmn_n INTEGER,
            ksga_n INTEGER,
            prma_n INTEGER,
            bl12_n INTEGER,
            bl31_n INTEGER,
            bl32_n INTEGER,
            bl33_n INTEGER,
            bl34_n INTEGER,
            bl35_n INTEGER,
            bl36_n INTEGER,
            bl32_max_ctail INTEGER,
            counts_json TEXT
        );
        CREATE TABLE IF NOT EXISTS detail_hits (
            acc TEXT,
            domain TEXT,
            pfam TEXT,
            gene_id TEXT,
            bitscore REAL,
            evalue REAL,
            prot_len INTEGER,
            ali_from INTEGER,
            ali_to INTEGER,
            hmm_from INTEGER,
            hmm_to INTEGER,
            mstr TEXT,
            ins_str TEXT,
            n_tail TEXT,
            c_tail TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_gp_dom ON genome_profile(domain);
        CREATE INDEX IF NOT EXISTS idx_gp_prp ON genome_profile(domain, prp_n);
        CREATE INDEX IF NOT EXISTS idx_gp_rlme ON genome_profile(domain, rlme_like_n);
        CREATE INDEX IF NOT EXISTS idx_dh_pfam ON detail_hits(pfam, domain);
        CREATE INDEX IF NOT EXISTS idx_dh_acc ON detail_hits(acc, pfam);
    """)


def extract_alignment(dom, raw_seq: str):
    a = dom.alignment
    M = a.hmm_length
    mchars = ["."] * M
    ins_parts = []
    mpos = a.hmm_from - 1
    cur_ins = []
    for hc, tc in zip(a.hmm_sequence, a.target_sequence):
        if hc == ".":
            cur_ins.append(tc.upper())
        else:
            if len(cur_ins) >= 2:
                ins_parts.append(f"{mpos}:{''.join(cur_ins)}")
            cur_ins.clear()
            if 0 <= mpos < M:
                mchars[mpos] = "-" if tc == "-" else tc.upper()
            mpos += 1
    if len(cur_ins) >= 2:
        ins_parts.append(f"{mpos}:{''.join(cur_ins)}")
    n_tail = raw_seq[: max(0, a.target_from - 1)]
    c_tail = raw_seq[a.target_to :]
    c_len = len(c_tail)
    if len(n_tail) > 80:
        n_tail = n_tail[:40] + f"..({len(n_tail)}).." + n_tail[-40:]
    if len(c_tail) > 80:
        c_tail = c_tail[:40] + f"..({len(c_tail)}).." + c_tail[-40:]
    return "".join(mchars), ";".join(ins_parts), n_tail, c_tail, c_len


def parse_faa_bytes(raw: bytes, acc: str):
    seqs = []
    seq_map = {}
    cur_id = None
    chunks = []
    n_genes = 0

    def flush():
        nonlocal n_genes
        if cur_id is None:
            return
        s = "".join(chunks).rstrip("*")
        if not s:
            return
        n_genes += 1
        key = f"{acc}|{cur_id}"
        seq_map[key] = s
        seqs.append(pyhmmer.easel.TextSequence(name=key.encode("ascii", "ignore"), sequence=s))

    for line in raw.decode("ascii", errors="ignore").splitlines():
        if line.startswith(">"):
            flush()
            cur_id = line[1:].split()[0]
            chunks = []
        else:
            chunks.append(line.strip())
    flush()
    return seqs, seq_map, n_genes


def process_batch(batch, hmms, alphabet):
    dseqs = []
    acc_dom = {}
    acc_ngenes = {}
    all_seq_map = {}
    for acc, dom, tseqs, seq_map, n_genes in batch:
        acc_dom[acc] = dom
        acc_ngenes[acc] = n_genes
        all_seq_map.update(seq_map)
        for ts in tseqs:
            dseqs.append(ts.digitize(alphabet))
    if not dseqs:
        return [], []

    gcnt = {acc: defaultdict(int) for acc in acc_dom}
    g_rlme = defaultdict(int)
    g_tlya = defaultdict(int)
    g_bl32_ct = defaultdict(int)
    detail_rows = []

    for th in pyhmmer.hmmer.hmmsearch(hmms, dseqs, cpus=CPUS, E=1e-3):
        pfam = _s(th.query.name)
        min_bit = 20.0 if pfam in ("Ribosomal_L34", "Ribosomal_L36", "Ribosomal_L32p", "Ribosomal_L33", "Ribosomal_L35p") else 24.0
        for hit in th:
            if hit.evalue > 1e-4 or hit.score < min_bit:
                continue
            full_name = _s(hit.name)
            acc, gene_id = full_name.split("|", 1)
            raw_seq = all_seq_map.get(full_name, "")
            plen = len(raw_seq)

            gcnt[acc][pfam] += 1
            if pfam == "FtsJ":
                if 155 <= plen <= 242:
                    g_rlme[acc] += 1
                elif plen >= 243:
                    g_tlya[acc] += 1

            if pfam in DETAIL_HMMS:
                good = [d for d in hit.domains if d.i_evalue <= 1e-4 and d.score >= 15.0]
                if not good:
                    continue
                best = max(good, key=lambda d: d.score)
                mstr, ins_str, n_tail, c_tail, c_len = extract_alignment(best, raw_seq)
                if pfam == "Ribosomal_L32p" and c_len > g_bl32_ct[acc]:
                    g_bl32_ct[acc] = c_len
                a = best.alignment
                detail_rows.append((
                    acc, acc_dom[acc], pfam, gene_id,
                    round(best.score, 1), float(f"{hit.evalue:.2e}"),
                    plen, a.target_from, a.target_to, a.hmm_from, a.hmm_to,
                    mstr, ins_str, n_tail, c_tail
                ))

    prof_rows = []
    for acc, dom in acc_dom.items():
        c = gcnt[acc]
        prof_rows.append((
            acc, dom, acc_ngenes[acc],
            c["Peptidase_Prp"], c["FtsJ"], g_rlme[acc], g_tlya[acc],
            c["SpoU_methylase"], c["Fibrillarin"], c["RlmN_N"],
            c["RrnaAD"], c["PrmA"], c["Ribosomal_L12"],
            c["Ribosomal_L31"], c["Ribosomal_L32p"], c["Ribosomal_L33"],
            c["Ribosomal_L34"], c["Ribosomal_L35p"], c["Ribosomal_L36"],
            g_bl32_ct[acc], json.dumps(dict(c), separators=(",", ":"))
        ))
    return prof_rows, detail_rows


def main():
    t0 = time.time()
    alphabet = pyhmmer.easel.Alphabet.amino()
    with pyhmmer.plan7.HMMFile(HMM_PATH) as hf:
        hmms = list(hf)
    print(f"Loaded {len(hmms)} Track D HMMs from {HMM_PATH}", flush=True)

    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    done = {r[0] for r in conn.execute("SELECT acc FROM genome_profile")}
    print(f"Already scanned: {len(done):,} / 199,923", flush=True)

    for attempt in range(1, 7):
        done = {r[0] for r in conn.execute("SELECT acc FROM genome_profile")}
        if len(done) >= 199923:
            break
        print(f"\n[Attempt {attempt}/6] Streaming {GTDB_AA_URL} (done={len(done):,})...", flush=True)
        curl_proc = subprocess.Popen(
            ["curl", "-sL", "--fail", "--retry", "10", "--retry-delay", "5",
             "--speed-limit", "10000", "--speed-time", "120", "-A", "ncaa-screen/6.0", GTDB_AA_URL],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1024 * 1024
        )
        gz_proc = subprocess.Popen(
            ["gzip", "-dc"],
            stdin=curl_proc.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1024 * 1024
        )
        curl_proc.stdout.close()

        batch = []
        n_new = 0
        next_log = 2000
        stream_ok = False
        try:
            with tarfile.open(fileobj=gz_proc.stdout, mode="r|", bufsize=1024 * 1024) as tf:
                for m in tf:
                    if not m.isfile():
                        continue
                    name = m.name
                    if not name.endswith("_protein.faa.gz"):
                        continue
                    dom = "d__Archaea" if "/archaea/" in name else "d__Bacteria"
                    bn = os.path.basename(name)
                    acc = bn[:-len("_protein.faa.gz")]
                    if acc in done:
                        continue
                    fobj = tf.extractfile(m)
                    if fobj is None:
                        continue
                    raw = gzip.decompress(fobj.read())
                    tseqs, seq_map, ng = parse_faa_bytes(raw, acc)
                    batch.append((acc, dom, tseqs, seq_map, ng))
                    if len(batch) >= BATCH_SIZE:
                        prows, drows = process_batch(batch, hmms, alphabet)
                        conn.executemany(
                            "INSERT OR REPLACE INTO genome_profile VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            prows
                        )
                        conn.executemany(
                            "INSERT INTO detail_hits VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            drows
                        )
                        conn.commit()
                        n_new += len(prows)
                        for r in prows:
                            done.add(r[0])
                        batch.clear()
                        if n_new >= next_log:
                            next_log += 2000
                            el = time.time() - t0
                            rate = n_new / max(el, 0.1)
                            eta_h = (199923 - len(done)) / max(rate, 0.1) / 3600.0
                            print(f"  [total={len(done):,}/199,923 | +{n_new:,} | {rate:.1f} g/s | ETA {eta_h:.2f}h]", flush=True)

            if batch:
                prows, drows = process_batch(batch, hmms, alphabet)
                conn.executemany(
                    "INSERT OR REPLACE INTO genome_profile VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    prows
                )
                conn.executemany(
                    "INSERT INTO detail_hits VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    drows
                )
                conn.commit()
                n_new += len(prows)
                for r in prows:
                    done.add(r[0])
                batch.clear()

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
        print(f"  Attempt {attempt} done: stream_ok={stream_ok}, total={len(done):,}", flush=True)
        if stream_ok:
            break
        time.sleep(30)

    conn.close()
    print(f"TRACK D COMPLETE: {len(done):,} genomes in {(time.time()-t0)/3600:.2f} hours!", flush=True)


if __name__ == "__main__":
    main()
