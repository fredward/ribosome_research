#!/home/fred/ncaa_screen/venv/bin/python3
"""
Track G + Track H-Proteins: Complete 199,923-Proteome GTDB R232
  - Track G: tRNA-Modification, Wobble-Decoding & Non-Canonical Aminoacylation Atlas
  - Track H-Proteins: RQC, Trans-Translation, Ribosome Rescue, Collision Sensor,
                      Stress GTPase & Hibernation Factor Atlas

Streams gtdb_proteins_aa_reps_r232.tar.gz directly (0 GB tarball on disk!)
through pyhmmer on 12 CPUs into a resumable SQLite WAL DB (~1.2 GB).
"""
from __future__ import annotations
import gzip, json, os, sqlite3, subprocess, tarfile, time
from collections import defaultdict
import pyhmmer

OUT_DIR = "/home/fred/ncaa_screen/research/track_gh_trna_rqc"
HMM_PATH = f"{OUT_DIR}/track_gh.hmm"
DB_PATH = f"{OUT_DIR}/track_gh_199k.sqlite"
GTDB_AA_URL = (
    "https://data.gtdb.ecogenomic.org/releases/release232/232.0/"
    "genomic_files_reps/gtdb_proteins_aa_reps_r232.tar.gz"
)

DETAIL_HMMS = {
    "tRNA_m1G_MT", "TRM5-TYW2_MTfase", "TilS", "TiaS_TCKD",
    "TsaD", "Sua5_yciO_yrdC", "tRNA_Me_trans", "TGT",
    "TmcA_N", "Thg1", "SelA", "SepSecS",
    "NFACT_N", "SmpB", "ArfA", "Pept_tRNA_hydro",
    "PTH2", "RRF", "HflX_N", "Fer4_RLI",
    "Pelota_N", "Ribosomal_S30AE", "Balon_mid", "RsfS",
}

CPUS = 18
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
            trmd_n INTEGER,
            trm5_n INTEGER,
            tada_n INTEGER,
            tils_n INTEGER,
            tias_n INTEGER,
            tsad_n INTEGER,
            sua5_n INTEGER,
            miaa_n INTEGER,
            miab_n INTEGER,
            mnma_n INTEGER,
            mnme_n INTEGER,
            mnmg_n INTEGER,
            tgt_n INTEGER,
            quea_n INTEGER,
            tmca_n INTEGER,
            thg1_n INTEGER,
            rqch_n INTEGER,
            muts2_n INTEGER,
            smpb_n INTEGER,
            arfa_n INTEGER,
            pth_n INTEGER,
            pth2_n INTEGER,
            rrf_n INTEGER,
            hflx_n INTEGER,
            rli_n INTEGER,
            pelota_n INTEGER,
            hpf_n INTEGER,
            rmf_n INTEGER,
            balon_n INTEGER,
            rsfs_n INTEGER,
            lepa_n INTEGER,
            bipa_n INTEGER,
            ychf_n INTEGER,
            abcf_n INTEGER,
            rela_n INTEGER,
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
        CREATE INDEX IF NOT EXISTS idx_gh_dom ON genome_profile(domain);
        CREATE INDEX IF NOT EXISTS idx_gh_tils ON genome_profile(domain, tils_n, tias_n);
        CREATE INDEX IF NOT EXISTS idx_gh_tsad ON genome_profile(domain, tsad_n, sua5_n);
        CREATE INDEX IF NOT EXISTS idx_gh_rqc ON genome_profile(domain, rqch_n, smpb_n, rrf_n);
        CREATE INDEX IF NOT EXISTS idx_gh_dh_pfam ON detail_hits(pfam, domain);
        CREATE INDEX IF NOT EXISTS idx_gh_dh_acc ON detail_hits(acc, pfam);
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
    if len(n_tail) > 80:
        n_tail = n_tail[:40] + f"..({len(n_tail)}).." + n_tail[-40:]
    if len(c_tail) > 80:
        c_tail = c_tail[:40] + f"..({len(c_tail)}).." + c_tail[-40:]
    return "".join(mchars), ";".join(ins_parts), n_tail, c_tail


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
    seq_map = {}
    for acc, dom, raw in batch:
        seqs, sm, ng = parse_faa_bytes(raw, acc)
        acc_dom[acc] = dom
        acc_ngenes[acc] = ng
        seq_map.update(sm)
        for ts in seqs:
            dseqs.append(ts.digitize(alphabet))

    counts = {acc: defaultdict(int) for acc in acc_dom}
    detail_rows = []
    if dseqs:
        for top_hits in pyhmmer.hmmsearch(hmms, dseqs, cpus=CPUS, E=1e-5, domE=1e-5):
            pfam = _s(top_hits.query.name)
            is_det = pfam in DETAIL_HMMS
            for hit in top_hits:
                if not hit.included:
                    continue
                key = _s(hit.name)
                acc, gene_id = key.split("|", 1)
                counts[acc][pfam] += 1
                if is_det and hit.domains:
                    best = max(hit.domains, key=lambda d: d.score)
                    raw_s = seq_map.get(key, "")
                    mstr, ins_str, n_tail, c_tail = extract_alignment(best, raw_s)
                    detail_rows.append((
                        acc, acc_dom[acc], pfam, gene_id,
                        round(float(best.score), 1), float(best.i_evalue),
                        len(raw_s), int(best.alignment.target_from), int(best.alignment.target_to),
                        int(best.alignment.hmm_from), int(best.alignment.hmm_to),
                        mstr, ins_str, n_tail, c_tail,
                    ))

    gp_rows = []
    for acc in acc_dom:
        c = counts[acc]
        tils_n = max(c["TilS"], c["TilS_M"], c["TilS_M_2"], c["TILS_M_mycopl"], c["TilS_C"], c["TilS_C_2"])
        tias_n = max(c["TiaS_TCKD"], c["TiaS_FLD"])
        trm5_n = max(c["TRM5-TYW2_MTfase"], c["Trm5_N"])
        tada_n = max(c["dCMP_cyt_deam_1"], c["A_deamin"])
        miab_n = max(c["MiaB_C"], c["UPF0004"])
        rqch_n = max(c["NFACT_N"], c["NFACT-C"], c["NFACT-R_1"], c["NFACT-R_2"])
        muts2_n = max(c["MutS2_N"], c["Smr"])
        rrf_n = c["RRF"] + c["RRF_GI"]
        hflx_n = max(c["HflX_N"], c["HflX_C"], c["HflX_C_Acidobact"], c["HflX_C_Bacilli"])
        pelota_n = max(c["Pelota_N"], c["PELOTA_1"])
        balon_n = max(c["Balon_mid"], c["Rv2629-like_mid"])
        gp_rows.append((
            acc, acc_dom[acc], acc_ngenes[acc],
            c["tRNA_m1G_MT"], trm5_n, tada_n, tils_n, tias_n,
            c["TsaD"], max(c["Sua5_yciO_yrdC"], c["Sua5_C"]),
            c["IPT"], miab_n, c["tRNA_Me_trans"], c["MnmE_helical"], c["GIDA"],
            c["TGT"], c["Queuosine_synth"], max(c["TmcA_N"], c["TmcA_C"]), c["Thg1"],
            rqch_n, muts2_n, c["SmpB"], c["ArfA"],
            c["Pept_tRNA_hydro"], c["PTH2"], rrf_n, hflx_n,
            c["Fer4_RLI"], pelota_n, c["Ribosomal_S30AE"], c["RMF"],
            balon_n, c["RsfS"], c["LepA_C"], c["BipA_C"],
            c["YchF-GTPase_C"], c["ABC_tran_2"], c["RelA_SpoT"],
            json.dumps(dict(c), separators=(",", ":")),
        ))
    return gp_rows, detail_rows


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    alphabet = pyhmmer.easel.Alphabet.amino()
    with pyhmmer.plan7.HMMFile(HMM_PATH) as hf:
        hmms = list(hf)
    print(f"[Track GH] Loaded {len(hmms)} HMMs from {HMM_PATH}", flush=True)

    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    done = {r[0] for r in conn.execute("SELECT acc FROM genome_profile")}
    print(f"[Track GH] Resuming with {len(done):,} already-processed genomes", flush=True)

    t0 = time.time()
    n_new = 0
    n_skip = 0
    batch = []

    def commit_batch():
        nonlocal n_new
        if not batch:
            return
        gp_rows, det_rows = process_batch(batch, hmms, alphabet)
        with conn:
            conn.executemany(
                "INSERT OR REPLACE INTO genome_profile VALUES (" + ",".join(["?"] * 39) + ")",
                gp_rows,
            )
            if det_rows:
                conn.executemany(
                    "INSERT INTO detail_hits VALUES (" + ",".join(["?"] * 15) + ")",
                    det_rows,
                )
        for r in gp_rows:
            done.add(r[0])
        n_new += len(gp_rows)
        batch.clear()
        if n_new % 2000 == 0 or n_new <= BATCH_SIZE:
            dt = time.time() - t0
            rate = n_new / max(dt, 1.0)
            tot = len(done)
            eta_m = max(0, (199923 - tot)) / max(rate, 0.1) / 60.0
            print(
                f"[Track GH] total={tot:,}/199,923 (+{n_new:,} new, {n_skip:,} skip) | "
                f"{rate:.1f} gen/s | ETA ~{eta_m:.1f} min",
                flush=True,
            )

    for attempt in range(1, 6):
        stream_ok = False
        curl_proc = subprocess.Popen(
            ["curl", "-sL", "--retry", "5", "--retry-delay", "10", "-A", "ncaa-screen/6.0", GTDB_AA_URL],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1024 * 1024,
        )
        gz_proc = subprocess.Popen(
            ["gzip", "-dc"],
            stdin=curl_proc.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=1024 * 1024,
        )
        assert curl_proc.stdout is not None and gz_proc.stdout is not None
        curl_proc.stdout.close()
        try:
            with tarfile.open(fileobj=gz_proc.stdout, mode="r|", bufsize=1024 * 1024) as tf:
                for member in tf:
                    if not member.isfile():
                        continue
                    name = member.name
                    if not name.endswith("_protein.faa.gz"):
                        continue
                    dom = "d__Archaea" if "/archaea/" in name.lower() else "d__Bacteria"
                    fname = os.path.basename(name)
                    acc = fname[:-len("_protein.faa.gz")]
                    if acc in done:
                        n_skip += 1
                        continue
                    fobj = tf.extractfile(member)
                    if fobj is None:
                        continue
                    raw = gzip.decompress(fobj.read())
                    batch.append((acc, dom, raw))
                    if len(batch) >= BATCH_SIZE:
                        commit_batch()
            commit_batch()
            gz_proc.wait()
            curl_proc.wait()
            if curl_proc.returncode == 0 and gz_proc.returncode == 0:
                stream_ok = True
        except Exception as e:
            print(f"[Track GH] Stream interrupted on attempt {attempt}: {e}", flush=True)
            for p in (gz_proc, curl_proc):
                try:
                    p.kill()
                except Exception:
                    pass
        print(f"[Track GH] Attempt {attempt} done: stream_ok={stream_ok}, total={len(done):,}", flush=True)
        if stream_ok or len(done) >= 199800:
            break
        time.sleep(20)

    tot = conn.execute("SELECT COUNT(*) FROM genome_profile").fetchone()[0]
    det_tot = conn.execute("SELECT COUNT(*) FROM detail_hits").fetchone()[0]
    dt = (time.time() - t0) / 60.0
    print(f"[Track GH] COMPLETE: {tot:,} genomes, {det_tot:,} detail hits in {dt:.1f} min", flush=True)
    conn.close()


if __name__ == "__main__":
    main()
