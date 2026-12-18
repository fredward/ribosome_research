#!/usr/bin/env python3
"""
Combined Track A + Track B: 199,923-Proteome GTDB R232 Translation Factor Active-Site,
Intein, and Fmt/Def-Less Initiation Atlas.

Streams gtdb_proteins_aa_reps_r232.tar.gz directly (0 GB tarball on disk!) through pyhmmer
against 23 translation-factor/co-factor HMMs + 3 Hint/Intein HMMs (run only on factor hits).

Tables in tracks_ab.sqlite (WAL, resumable):
  1. genome_summary: per-genome counts for Track B (Fmt true/any/C, Def, IF1, IF2_C2, IF3_C)
                     and global factor presence/absence (RF1, PCRF, aRF1, EFP, aIF5A, DS,
                     EarP, Dph, PrmC, ArfA, RRF, Pth1, Pth2, EFG_IV, GTP_EFTU).
  2. factor_hits:    exact HMM-aligned mstr, >=2aa insertions (ins_str), N/C tails, n_doms,
                     and max_dom_gap for active-site factors (RF-1, PCRF, eRF1_1, eRF1_2,
                     IF-2, IF3_C, eIF-1a, EFP_N, eIF-5a, EFG_IV, RRF).
  3. gtpase_hits:    compact Switch-I / P-loop / Switch-II (DxxGH) + split-domain metrics
                     for high-scoring translational GTPases (GTP_EFTU bit >= 115).
  4. intein_hits:    full protein sequence for ANY translation factor exhibiting a Hint/Intein
                     HMM match OR a split-domain gap >= 40 aa OR an internal insertion >= 40 aa.
"""
from __future__ import annotations
import argparse, gzip, os, re, sqlite3, subprocess, tarfile, time
from collections import defaultdict
import pyhmmer

OUT_DIR = "/home/fred/ncaa_screen/research/factor_atlas"
HMM_PATH = f"{OUT_DIR}/tracks_ab.hmm"
DB_PATH = f"{OUT_DIR}/tracks_ab.sqlite"
GTDB_AA_URL = (
    "https://data.gtdb.ecogenomic.org/releases/release232/232.0/"
    "genomic_files_reps/gtdb_proteins_aa_reps_r232.tar.gz"
)

ACTIVE_SITE_HMMS = {
    "RF-1", "PCRF", "eRF1_1", "eRF1_2",
    "IF-2", "IF3_C", "eIF-1a",
    "EFP_N", "aIF5A_full", "EFG_IV", "RRF",
}
INTEIN_WATCH_HMMS = ACTIVE_SITE_HMMS | {"GTP_EFTU", "Pept_tRNA_hydro", "PTH2"}
HINT_HMMS = {"Hint", "Hint_2", "Intein_splicing"}
SKIP_HMMS = {"eIF-5a"}

RE_PLOOP = re.compile(r"G[A-Z]{2}D[A-Z]GK[TS]|GH[A-Z]{2}HGK[TS]|G[A-Z]{4}GK[TS]")
RE_SW2 = re.compile(r".{0,4}D[A-Z]{2}GH.{0,8}")

def _s(x) -> str:
    return x.decode() if isinstance(x, (bytes, bytearray)) else str(x)

def init_db(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=-131072")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS genome_summary (
            acc TEXT PRIMARY KEY,
            domain TEXT,
            n_genes INTEGER,
            fmt_n INTEGER,
            fmt_any_n INTEGER,
            fmt_c_n INTEGER,
            def_n INTEGER,
            if1_n INTEGER,
            if2_c2_n INTEGER,
            if3_c_n INTEGER,
            rf1_n INTEGER,
            pcrf_n INTEGER,
            arf1_n INTEGER,
            efp_n INTEGER,
            aif5a_n INTEGER,
            ds_n INTEGER,
            earp_n INTEGER,
            dph_n INTEGER,
            prmc_n INTEGER,
            arfa_n INTEGER,
            rrf_n INTEGER,
            pth1_n INTEGER,
            pth2_n INTEGER,
            efg4_n INTEGER,
            gtp_n INTEGER
        );
        CREATE TABLE IF NOT EXISTS factor_hits (
            acc TEXT,
            domain TEXT,
            pfam TEXT,
            gene_id TEXT,
            bitscore REAL,
            evalue REAL,
            prot_len INTEGER,
            n_doms INTEGER,
            max_dom_gap INTEGER,
            ali_from INTEGER,
            ali_to INTEGER,
            hmm_from INTEGER,
            hmm_to INTEGER,
            mstr TEXT,
            ins_str TEXT,
            n_tail TEXT,
            c_tail TEXT
        );
        CREATE TABLE IF NOT EXISTS gtpase_hits (
            acc TEXT,
            domain TEXT,
            gene_id TEXT,
            bitscore REAL,
            prot_len INTEGER,
            n_doms INTEGER,
            max_dom_gap INTEGER,
            p_loop TEXT,
            sw2 TEXT,
            ins_str TEXT
        );
        CREATE TABLE IF NOT EXISTS intein_hits (
            acc TEXT,
            domain TEXT,
            pfam TEXT,
            gene_id TEXT,
            bitscore REAL,
            prot_len INTEGER,
            n_doms INTEGER,
            max_dom_gap INTEGER,
            max_ins_len INTEGER,
            hint_pfam TEXT,
            hint_score REAL,
            seq TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_fh_pfam ON factor_hits(pfam, domain);
        CREATE INDEX IF NOT EXISTS idx_fh_acc ON factor_hits(acc, pfam);
        CREATE INDEX IF NOT EXISTS idx_gs_dom_fmt ON genome_summary(domain, fmt_n, def_n);
        CREATE INDEX IF NOT EXISTS idx_gtp_dom ON gtpase_hits(domain);
        CREATE INDEX IF NOT EXISTS idx_int_pfam ON intein_hits(pfam, domain);
    """)

def extract_alignment(dom, raw_seq: str):
    a = dom.alignment
    M = a.hmm_length
    mchars = ["."] * M
    ins_parts = []
    max_ins = 0
    mpos = a.hmm_from - 1
    cur_ins = []
    for hc, tc in zip(a.hmm_sequence, a.target_sequence):
        if hc == ".":
            cur_ins.append(tc.upper())
        else:
            if len(cur_ins) >= 2:
                if len(cur_ins) > max_ins:
                    max_ins = len(cur_ins)
                ins_parts.append(f"{mpos}:{''.join(cur_ins)}")
            cur_ins.clear()
            if 0 <= mpos < M:
                mchars[mpos] = "-" if tc == "-" else tc.upper()
            mpos += 1
    if len(cur_ins) >= 2:
        if len(cur_ins) > max_ins:
            max_ins = len(cur_ins)
        ins_parts.append(f"{mpos}:{''.join(cur_ins)}")
    n_tail = raw_seq[: max(0, a.target_from - 1)]
    c_tail = raw_seq[a.target_to :]
    if len(n_tail) > 80:
        n_tail = n_tail[:40] + f"..({len(n_tail)}).." + n_tail[-40:]
    if len(c_tail) > 80:
        c_tail = c_tail[:40] + f"..({len(c_tail)}).." + c_tail[-40:]
    return "".join(mchars), ";".join(ins_parts), n_tail, c_tail, max_ins

def dom_split_stats(domains):
    """Return (best_dom, n_good_doms, max_nonoverlap_gap_aa)."""
    good = [d for d in domains if d.i_evalue <= 1e-4 and d.score >= 15.0]
    if not good:
        return None, 0, 0
    best = max(good, key=lambda d: d.score)
    if len(good) == 1:
        return best, 1, 0
    good.sort(key=lambda d: d.alignment.target_from)
    max_gap = 0
    for i in range(len(good) - 1):
        d1, d2 = good[i].alignment, good[i + 1].alignment
        gap = d2.target_from - d1.target_to - 1
        # Only count as split-domain intein if hmm_from advances (not tandem repeat!)
        if gap > max_gap and d2.hmm_from >= d1.hmm_to - 25:
            max_gap = gap
    return best, len(good), max_gap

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

def process_batch(batch, main_hmms, hint_hmms, alphabet, cpus: int):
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
        return [], [], [], []

    # Per-genome counters and protein-level Formyl_trans tracking
    gcnt = {acc: defaultdict(int) for acc in acc_dom}
    fmt_n_prots = defaultdict(set)
    fmt_c_prots = defaultdict(set)

    factor_rows = []
    gtp_rows = []
    # Track candidate proteins to check against Hint/Intein HMMs
    watch_prots = {}  # full_name -> (pfam, score, n_doms, max_gap, max_ins)

    for th in pyhmmer.hmmer.hmmsearch(main_hmms, dseqs, cpus=cpus, E=1e-3):
        pfam = _s(th.query.name)
        min_e = 1e-5
        min_bit = 35.0 if pfam == "aIF5A_full" else 24.0
        for hit in th:
            if hit.evalue > min_e or hit.score < min_bit:
                continue
            full_name = _s(hit.name)
            acc, gene_id = full_name.split("|", 1)
            raw_seq = all_seq_map.get(full_name, "")
            plen = len(raw_seq)

            if pfam == "Formyl_trans_N":
                gcnt[acc]["fmt_any_n"] += 1
                fmt_n_prots[acc].add(full_name)
                continue
            if pfam in ("Formyl_trans_C", "Formyl_trans_C_2"):
                gcnt[acc]["fmt_c_n"] += 1
                fmt_c_prots[acc].add(full_name)
                continue
            if pfam == "Pep_deformylase":
                gcnt[acc]["def_n"] += 1; continue
            if pfam == "DS":
                gcnt[acc]["ds_n"] += 1; continue
            if pfam == "EarP":
                gcnt[acc]["earp_n"] += 1; continue
            if pfam == "Diphthamide_syn":
                gcnt[acc]["dph_n"] += 1; continue
            if pfam == "PrmC_N":
                gcnt[acc]["prmc_n"] += 1; continue
            if pfam == "ArfA":
                gcnt[acc]["arfa_n"] += 1; continue
            if pfam in ("Pept_tRNA_hydro", "PTH2"):
                gcnt[acc]["pth1_n" if pfam == "Pept_tRNA_hydro" else "pth2_n"] += 1
                best, nd, mgap = dom_split_stats(hit.domains)
                if best and (mgap >= 40 or plen >= 300):
                    watch_prots[full_name] = (pfam, round(best.score, 1), nd, mgap, 0)
                continue

            best, nd, mgap = dom_split_stats(hit.domains)
            if best is None:
                continue

            if pfam == "GTP_EFTU":
                if best.score >= 115.0:
                    gcnt[acc]["gtp_n"] += 1
                    _, ins_str, _, _, max_ins = extract_alignment(best, raw_seq)
                    a = best.alignment
                    dom_seq = raw_seq[max(0, a.target_from - 1): a.target_to]
                    mp = RE_PLOOP.search(dom_seq[:90])
                    ms = RE_SW2.search(dom_seq[40:])
                    gtp_rows.append((
                        acc, acc_dom[acc], gene_id, round(best.score, 1), plen, nd, mgap,
                        mp.group(0) if mp else "", ms.group(0) if ms else "", ins_str,
                    ))
                    if mgap >= 40 or max_ins >= 40 or plen >= 1050:
                        watch_prots[full_name] = (pfam, round(best.score, 1), nd, mgap, max_ins)
                elif best.score >= 70.0 and mgap >= 40:
                    watch_prots[full_name] = (pfam, round(best.score, 1), nd, mgap, 0)
                continue

            # Active-site HMMs
            cnt_key = {
                "eIF-1a": "if1_n", "IF-2": "if2_c2_n", "IF3_C": "if3_c_n",
                "RF-1": "rf1_n", "PCRF": "pcrf_n", "eRF1_2": "arf1_n",
                "EFP_N": "efp_n", "aIF5A_full": "aif5a_n", "RRF": "rrf_n", "EFG_IV": "efg4_n",
            }.get(pfam)
            if cnt_key:
                gcnt[acc][cnt_key] += 1

            mstr, ins_str, n_tail, c_tail, max_ins = extract_alignment(best, raw_seq)
            a = best.alignment
            factor_rows.append((
                acc, acc_dom[acc], pfam, gene_id,
                round(best.score, 1), best.i_evalue, plen, nd, mgap,
                a.target_from, a.target_to, a.hmm_from, a.hmm_to,
                mstr, ins_str, n_tail, c_tail,
            ))
            # Watch for inteins on ANY active-site factor with split domains, big insertion, or unusual length
            if mgap >= 40 or max_ins >= 40 or (pfam in ("eRF1_2", "RF-1", "PCRF") and plen >= 460) or (pfam in ("IF3_C", "EFP_N", "aIF5A_full", "eIF-1a", "RRF") and plen >= 280):
                prev = watch_prots.get(full_name)
                if prev is None or mgap > prev[3] or max_ins > prev[4]:
                    watch_prots[full_name] = (pfam, round(best.score, 1), nd, mgap, max_ins)

    # Secondary micro-pass: run Hint/Intein HMMs ONLY on watch_prots!
    intein_rows = []
    if watch_prots:
        w_digs = []
        for fn in watch_prots:
            s = all_seq_map.get(fn, "")
            if s:
                w_digs.append(pyhmmer.easel.TextSequence(name=fn.encode("ascii", "ignore"), sequence=s).digitize(alphabet))
        hint_found = {}  # full_name -> (hint_pfam, score)
        if w_digs:
            for th in pyhmmer.hmmer.hmmsearch(hint_hmms, w_digs, cpus=min(cpus, 4), E=1e-3):
                hp = _s(th.query.name)
                for h in th:
                    if h.evalue <= 1e-3 and h.score >= 20.0:
                        fn = _s(h.name)
                        if fn not in hint_found or h.score > hint_found[fn][1]:
                            hint_found[fn] = (hp, round(h.score, 1))
        for fn, (pfam, sc, nd, mgap, mins) in watch_prots.items():
            hp, hsc = hint_found.get(fn, ("", 0.0))
            # Save if Hint hit OR genuine split-domain >= 40 aa OR internal insertion >= 40 aa
            if hp or mgap >= 40 or mins >= 40:
                acc, gene_id = fn.split("|", 1)
                raw_seq = all_seq_map.get(fn, "")
                intein_rows.append((
                    acc, acc_dom[acc], pfam, gene_id, sc, len(raw_seq),
                    nd, mgap, mins, hp, hsc, raw_seq,
                ))

    # Build genome_summary rows
    summary_rows = []
    for acc, dom in acc_dom.items():
        # True Fmt: protein hits BOTH Formyl_trans_N and Formyl_trans_C(_2) with len <= 460
        true_fmt = sum(
            1 for fn in (fmt_n_prots[acc] & fmt_c_prots[acc])
            if len(all_seq_map.get(fn, "")) <= 460
        )
        c = gcnt[acc]
        summary_rows.append((
            acc, dom, acc_ngenes[acc],
            true_fmt, c["fmt_any_n"], c["fmt_c_n"], c["def_n"],
            c["if1_n"], c["if2_c2_n"], c["if3_c_n"],
            c["rf1_n"], c["pcrf_n"], c["arf1_n"],
            c["efp_n"], c["aif5a_n"], c["ds_n"], c["earp_n"], c["dph_n"],
            c["prmc_n"], c["arfa_n"], c["rrf_n"], c["pth1_n"], c["pth2_n"],
            c["efg4_n"], c["gtp_n"],
        ))

    return summary_rows, factor_rows, gtp_rows, intein_rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpus", type=int, default=20)
    ap.add_argument("--batch-size", type=int, default=200)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    done = {r[0] for r in conn.execute("SELECT acc FROM genome_summary")}

    with pyhmmer.plan7.HMMFile(HMM_PATH) as hf:
        all_hmms = list(hf)
    main_hmms = [h for h in all_hmms if _s(h.name) not in HINT_HMMS and _s(h.name) not in SKIP_HMMS]
    hint_hmms = [h for h in all_hmms if _s(h.name) in HINT_HMMS]
    alphabet = main_hmms[0].alphabet
    print(f"Loaded {len(main_hmms)} main + {len(hint_hmms)} hint HMMs; {len(done):,} already scanned. Streaming GTDB R232 (cpus={args.cpus}, batch={args.batch_size})...", flush=True)

    proc = subprocess.Popen(
        ["curl", "-sL", "--retry", "10", "--retry-delay", "5", "--speed-limit", "10000", "--speed-time", "90",
         "-A", "ncaa-screen/6.0", GTDB_AA_URL],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=8 * 1024 * 1024,
    )
    t0 = time.time()
    scanned = skipped = tot_f = tot_g = tot_i = 0
    batch = []

    try:
        with tarfile.open(fileobj=proc.stdout, mode="r|gz") as tf:
            for member in tf:
                if not member.isfile() or not member.name.endswith("_protein.faa.gz"):
                    continue
                parts = member.name.split("/")
                dom = "Archaea" if "archaea" in parts else "Bacteria"
                acc = parts[-1].replace("_protein.faa.gz", "")
                if acc in done:
                    skipped += 1
                    continue
                fobj = tf.extractfile(member)
                if fobj is None:
                    continue
                raw = gzip.decompress(fobj.read())
                tseqs, seq_map, n_genes = parse_faa_bytes(raw, acc)
                batch.append((acc, dom, tseqs, seq_map, n_genes))

                if len(batch) >= args.batch_size or (args.limit and scanned + len(batch) >= args.limit):
                    srows, frows, grows, irows = process_batch(batch, main_hmms, hint_hmms, alphabet, args.cpus)
                    with conn:
                        conn.executemany("INSERT OR REPLACE INTO genome_summary VALUES (" + ",".join(["?"]*25) + ")", srows)
                        conn.executemany("INSERT INTO factor_hits VALUES (" + ",".join(["?"]*17) + ")", frows)
                        conn.executemany("INSERT INTO gtpase_hits VALUES (" + ",".join(["?"]*10) + ")", grows)
                        if irows:
                            conn.executemany("INSERT INTO intein_hits VALUES (" + ",".join(["?"]*12) + ")", irows)
                    scanned += len(srows); tot_f += len(frows); tot_g += len(grows); tot_i += len(irows)
                    batch.clear()
                    if scanned % 2000 == 0 or scanned <= 400 or (args.limit and scanned >= args.limit):
                        dt = time.time() - t0
                        rate = scanned / max(dt, 0.01)
                        print(f"  scanned={scanned:,} (skip={skipped:,}, f={tot_f:,}, gtp={tot_g:,}, int={tot_i:,}) | {rate:.1f}/s ({rate*3600:,.0f}/h) | elapsed={dt/60:.1f}m | last={srows[-1][0]} ({srows[-1][1]})", flush=True)
                    if args.limit and scanned >= args.limit:
                        break
        if batch:
            srows, frows, grows, irows = process_batch(batch, main_hmms, hint_hmms, alphabet, args.cpus)
            with conn:
                conn.executemany("INSERT OR REPLACE INTO genome_summary VALUES (" + ",".join(["?"]*25) + ")", srows)
                conn.executemany("INSERT INTO factor_hits VALUES (" + ",".join(["?"]*17) + ")", frows)
                conn.executemany("INSERT INTO gtpase_hits VALUES (" + ",".join(["?"]*10) + ")", grows)
                if irows:
                    conn.executemany("INSERT INTO intein_hits VALUES (" + ",".join(["?"]*12) + ")", irows)
            scanned += len(srows); tot_f += len(frows); tot_g += len(grows); tot_i += len(irows)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        conn.close()

    dt = time.time() - t0
    print(f"FINISHED Tracks A+B stream: scanned={scanned:,} proteomes, factors={tot_f:,}, gtpases={tot_g:,}, inteins={tot_i:,} in {dt/60:.1f}m", flush=True)

if __name__ == "__main__":
    main()
