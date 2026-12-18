#!/home/fred/ncaa_screen/venv/bin/python3
"""
Track H-16S: Full 93,770-Genome GTDB R232 Representative 16S SSU Atlas
(88,481 Bacteria + 5,289 Archaea from local GTDB R232 SSU FASTAs).

Aligns all sequences via hmmalign (RF00177 Bacterial / RF01959 Archaeal) onto
exact E. coli 7K00_A 16S coordinates (1..1542) across 10 workers, extracting:
  - 13 conserved functional windows (Bridge B8 U340, 530-loop, E-site G693/A790,
    P-site G926/G966-C967/G1338-A1339, A-site C1054, Decoding center 1396-1412 &
    1489-1502, Bridge B3 1481-1488, Helix 45 GGAA/A1518-A1519, Anti-SD 1530-1542)
  - Raw 3' terminal 25 nt (for anti-Shine-Dalgarno CCUCCU auditing)
  - Full 16S intron / IVS insertion map (>=15 nt) mapped to E. coli coordinates
  - Complete E. coli-indexed mstr (1542 chars) in SQLite WAL DB for 5-way joins.
"""
from __future__ import annotations
import gzip, os, re, sqlite3, subprocess, tempfile, time
from concurrent.futures import ProcessPoolExecutor

OUT_DIR = "/home/fred/ncaa_screen/research/track_gh_trna_rqc"
DB_PATH = f"{OUT_DIR}/track_h_16s_94k.sqlite"
REFS = "/home/fred/ncaa_screen/ribosome/refs"
ECOLI_FA = f"{REFS}/7K00_A.fa"
HMM_BAC = f"{REFS}/RF00177.hmm"
HMM_ARC = f"{REFS}/RF01959.hmm"
SSU_BAC = f"{REFS}/bac120_ssu_reps_r232.fna.gz"
SSU_ARC = f"{REFS}/ar53_ssu_reps_r232.fna.gz"
HMMALIGN_BIN = "/home/fred/ncaa_screen/envs/tools/bin/hmmalign"

N_WORKERS = 10
CHUNK_SIZE = 500

WINDOWS = [
    ("w_b8_340",  336, 347),
    ("w_530",     515, 536),
    ("w_e693",    690, 697),
    ("w_e790",    786, 795),
    ("w_p926",    922, 930),
    ("w_p966",    962, 971),
    ("w_1054",   1050, 1059),
    ("w_p1338",  1334, 1343),
    ("w_dc1400", 1396, 1412),
    ("w_b3_1483",1481, 1488),
    ("w_dc1492", 1489, 1502),
    ("w_h45",    1512, 1523),
    ("w_asd",    1530, 1542),
]

CORE_POS = (
    list(range(515, 536)) + list(range(922, 930)) + list(range(962, 971)) +
    list(range(1050, 1059)) + list(range(1334, 1343)) +
    list(range(1396, 1412)) + list(range(1489, 1502)) + list(range(1512, 1523))
)
DC_POS = [518, 530, 966, 967, 1054, 1338, 1339, 1400, 1401, 1402, 1403, 1408, 1492, 1493, 1498]


def get_ecoli_map(hmm_path: str):
    out = subprocess.check_output([HMMALIGN_BIN, "--outformat", "afa", hmm_path, ECOLI_FA], text=True)
    aln = "".join(l.strip() for l in out.splitlines() if l and not l.startswith(">"))
    e2c, c2e = {}, {}
    mc = ep = 0
    for ch in aln:
        if ch.isupper() or ch == "-":
            if ch != "-":
                ep += 1
                e2c[ep] = mc
                c2e[mc] = ep
            mc += 1
        elif ch.islower():
            ep += 1
    return {"e2c": e2c, "c2e": c2e, "n_mcols": mc, "ecoli_len": ep}


def init_db(conn: sqlite3.Connection):
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=-131072")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS ssu_16s (
            acc TEXT PRIMARY KEY,
            domain TEXT,
            taxonomy TEXT,
            seq_len INTEGER,
            cov_core REAL,
            cov_dc REAL,
            tail3_25 TEXT,
            ins_str TEXT,
            max_ins INTEGER,
            w_b8_340 TEXT,
            w_530 TEXT,
            w_e693 TEXT,
            w_e790 TEXT,
            w_p926 TEXT,
            w_p966 TEXT,
            w_1054 TEXT,
            w_p1338 TEXT,
            w_dc1400 TEXT,
            w_b3_1483 TEXT,
            w_dc1492 TEXT,
            w_h45 TEXT,
            w_asd TEXT,
            mstr TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_ssu_dom ON ssu_16s(domain);
        CREATE INDEX IF NOT EXISTS idx_ssu_dc ON ssu_16s(domain, w_dc1492, w_dc1400);
        CREATE INDEX IF NOT EXISTS idx_ssu_h45 ON ssu_16s(domain, w_h45);
        CREATE INDEX IF NOT EXISTS idx_ssu_p966 ON ssu_16s(domain, w_p966, w_p1338);
        CREATE INDEX IF NOT EXISTS idx_ssu_ins ON ssu_16s(domain, max_ins);
    """)


def parse_ssu_gz(path: str, dom_label: str):
    records = []
    acc = tax = None
    chunks = []
    with gzip.open(path, "rt", errors="ignore") as f:
        for line in f:
            if line.startswith(">"):
                if acc is not None:
                    seq = "".join(chunks).upper().replace("T", "U")
                    records.append((acc, dom_label, tax, seq))
                hdr = line[1:].strip()
                parts = hdr.split(None, 1)
                raw_id = parts[0]
                # Strip RS_ / GB_ prefix so acc matches GTDB R232 proteomes 1:1
                acc = re.sub(r"^(RS_|GB_)", "", raw_id)
                rest = parts[1] if len(parts) > 1 else ""
                tax = rest.split(" [")[0].strip()
                chunks = []
            else:
                chunks.append(line.strip())
        if acc is not None:
            seq = "".join(chunks).upper().replace("T", "U")
            records.append((acc, dom_label, tax, seq))
    return records


def align_chunk(args):
    chunk, hmm_path, emap = args
    e2c = emap["e2c"]
    c2e = emap["c2e"]
    ecoli_len = emap["ecoli_len"]

    # Map idx -> metadata
    meta = {}
    with tempfile.NamedTemporaryFile("w", suffix=".fa", dir="/dev/shm", delete=False) as tf:
        fa_path = tf.name
        for i, (acc, dom, tax, seq) in enumerate(chunk):
            sid = f"s{i}"
            meta[sid] = (acc, dom, tax, seq)
            tf.write(f">{sid}\n{seq}\n")

    try:
        out = subprocess.check_output(
            [HMMALIGN_BIN, "--outformat", "afa", hmm_path, fa_path],
            text=True,
        )
    finally:
        try:
            os.unlink(fa_path)
        except OSError:
            pass

    rows = []
    cur_sid = None
    aln_chunks = []

    def flush():
        if cur_sid is None:
            return
        acc, dom, tax, raw_seq = meta[cur_sid]
        aln = "".join(aln_chunks)
        # Walk match columns & insertions
        m_bases = {}
        ins_parts = []
        max_ins = 0
        mc = 0
        cur_ins = 0
        for ch in aln:
            if ch.isupper() or ch == "-":
                if cur_ins >= 15:
                    ep_prev = c2e.get(mc - 1, 0)
                    ins_parts.append(f"{ep_prev}:{cur_ins}")
                    if cur_ins > max_ins:
                        max_ins = cur_ins
                cur_ins = 0
                if ch != "-":
                    m_bases[mc] = ch.replace("T", "U")
                else:
                    m_bases[mc] = "-"
                mc += 1
            elif ch.islower():
                cur_ins += 1
        if cur_ins >= 15:
            ep_prev = c2e.get(mc - 1, 0)
            ins_parts.append(f"{ep_prev}:{cur_ins}")
            if cur_ins > max_ins:
                max_ins = cur_ins

        # Build exact E. coli 1..ecoli_len mstr
        echars = ["."] * ecoli_len
        for ep, col in e2c.items():
            echars[ep - 1] = m_bases.get(col, ".")
        mstr = "".join(echars)

        def win(lo, hi):
            return mstr[lo - 1 : hi]

        cov_core = sum(1 for p in CORE_POS if mstr[p - 1] in "ACGU") / len(CORE_POS)
        cov_dc = sum(1 for p in DC_POS if mstr[p - 1] in "ACGU") / len(DC_POS)
        tail3 = raw_seq[-25:] if len(raw_seq) >= 25 else raw_seq
        wins = [win(lo, hi) for _, lo, hi in WINDOWS]

        rows.append((
            acc, dom, tax, len(raw_seq), round(cov_core, 4), round(cov_dc, 4),
            tail3, ";".join(ins_parts), max_ins,
            *wins, mstr,
        ))

    for line in out.splitlines():
        if line.startswith(">"):
            flush()
            cur_sid = line[1:].split()[0]
            aln_chunks = []
        else:
            aln_chunks.append(line.strip())
    flush()
    return rows


def run_domain(conn, path, dom_label, hmm_path, done_set):
    t0 = time.time()
    emap = get_ecoli_map(hmm_path)
    recs = parse_ssu_gz(path, dom_label)
    todo = [r for r in recs if r[0] not in done_set]
    print(f"[Track H-16S] {dom_label}: {len(recs):,} total, {len(todo):,} to align (ecoli_len={emap['ecoli_len']})", flush=True)
    if not todo:
        return
    chunks = [todo[i : i + CHUNK_SIZE] for i in range(0, len(todo), CHUNK_SIZE)]
    n_done = 0
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        for rows in ex.map(align_chunk, [(ch, hmm_path, emap) for ch in chunks]):
            with conn:
                conn.executemany(
                    "INSERT OR REPLACE INTO ssu_16s VALUES (" + ",".join(["?"] * 23) + ")",
                    rows,
                )
            n_done += len(rows)
            if n_done % 5000 == 0 or n_done == len(todo):
                dt = time.time() - t0
                print(f"[Track H-16S] {dom_label}: {n_done:,}/{len(todo):,} ({n_done/max(dt,1):.0f} seq/s)", flush=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    done_set = {r[0] for r in conn.execute("SELECT acc FROM ssu_16s")}
    print(f"[Track H-16S] Resuming with {len(done_set):,} sequences in DB", flush=True)
    t0 = time.time()
    run_domain(conn, SSU_ARC, "d__Archaea", HMM_ARC, done_set)
    run_domain(conn, SSU_BAC, "d__Bacteria", HMM_BAC, done_set)
    tot = conn.execute("SELECT COUNT(*) FROM ssu_16s").fetchone()[0]
    print(f"[Track H-16S] COMPLETE: {tot:,} 16S rRNAs in {(time.time()-t0)/60.0:.2f} min", flush=True)
    conn.close()


if __name__ == "__main__":
    main()
