#!/usr/bin/env python3
"""
Track F Stage F1: SILVA 138.2 LSURef_NR99 3-Domain + Organelle 23S/28S Deep Atlas.

Aligns all full-length (>=1200 nt) Bacteria, Archaea, Eukaryota, Mitochondria, and Plastid
LSU rRNA sequences from SILVA 138.2 LSURef_NR99 onto exact E. coli 23S coordinates using
domain-matched Rfam HMMs (RF02541 Bacteria/Organelles, RF02540 Archaea, RF02543 Eukaryota).

Includes built-in:
  - Exact Domain V & VI functional window extraction (PTC, P-loop, A-loop, SRL, GAC, H69, NPET, U1825)
  - Domain V insertion / Group I & II intron detector (>=15 nt insertions mapped to E. coli coords)
  - Clean-flank quality scoring (distinguishing real substitutions from alignment shifts / introns / Ns)
  - Automatic clade-fixed hit flagging across all 5 compartments!
"""
import os, sys, gzip, time, json, sqlite3, tempfile, subprocess, collections
from concurrent.futures import ProcessPoolExecutor, as_completed

OUT_DIR = "/home/fred/ncaa_screen/research/rRNA_deep_atlas"
FASTA_GZ = f"{OUT_DIR}/tmp/SILVA_138.2_LSURef_NR99.fasta.gz"
DB_PATH = f"{OUT_DIR}/track_f1_silva_lsu.sqlite"
REPORT_PATH = f"{OUT_DIR}/TRACK_F1_SILVA_LSU_REPORT.txt"

REFS_RIBO = "/home/fred/ncaa_screen/ribosome/refs"
REFS_F = f"{OUT_DIR}/refs"
ECOLI_FA = f"{REFS_RIBO}/7K00_V.fa"

HMM_MAP = {
    "Bac": f"{REFS_RIBO}/RF02541.hmm",
    "Arc": f"{REFS_RIBO}/RF02540.hmm",
    "Euk": f"{REFS_F}/RF02543.hmm",
}

# Exact E. coli 23S coordinate windows (inclusive 1-based)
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

# Critical single positions for fast indexing & summary
KEY_SITES = {
    750: "NPET-A750", 1067: "GAC-A1067", 1095: "GAC-A1095",
    1825: "uL2-U1825", 1913: "H69-A1913", 1915: "H69-U1915",
    2057: "PTC-G2057", 2058: "NPET-A2058", 2059: "NPET-A2059", 2060: "PTC-A2060",
    2061: "PTC-G2061", 2062: "NPET-A2062", 2063: "PTC-C2063", 2064: "PTC-C2064",
    2247: "Ploop-A2247", 2251: "Ploop-G2251", 2252: "Ploop-G2252", 2253: "Ploop-G2253", 2258: "Ploop-U2258",
    2446: "PTC-G2446", 2447: "PTC-G2447", 2450: "PTC-A2450", 2451: "PTC-CAT-A2451",
    2452: "PTC-C2452", 2453: "PTC-A2453", 2499: "PTC-C2499", 2503: "PTC-A2503",
    2504: "PTC-U2504", 2505: "PTC-G2505", 2506: "PTC-CAT-U2506", 2507: "PTC-C2507",
    2552: "Aloop-U2552", 2553: "Aloop-G2553", 2554: "Aloop-U2554", 2555: "Aloop-U2555", 2557: "Aloop-G2557",
    2573: "PTC-C2573", 2576: "PTC-G2576", 2582: "PTC-G2582", 2583: "PTC-G2583",
    2584: "PTC-U2584", 2585: "PTC-CAT-U2585", 2586: "NPET-U2586",
    2602: "PTC-RF-A2602", 2608: "NPET-G2608", 2609: "NPET-U2609", 2610: "NPET-U2610", 2611: "NPET-C2611",
    2655: "SRL-G2655", 2659: "SRL-G2659", 2660: "SRL-A2660", 2661: "SRL-G2661", 2662: "SRL-A2662", 2663: "SRL-G2663",
}

HMMALIGN_BIN = "/home/fred/ncaa_screen/envs/tools/bin/hmmalign"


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
    return mc, e2c, c2e, eb


def classify_seq(tax: str):
    tl = tax.lower()
    parts = [p.strip() for p in tax.split(";") if p.strip()]
    dom = parts[0] if parts else "Unknown"
    if "mitochondria" in tl or "mitochondrion" in tl:
        comp = "Mitochondria"
        model = "Bac"
    elif "chloroplast" in tl or "plastid" in tl or "apicoplast" in tl or "cyanelle" in tl:
        comp = "Plastid"
        model = "Bac"
    elif dom == "Archaea":
        comp = "Archaea"
        model = "Arc"
    elif dom == "Eukaryota":
        comp = "Eukaryota"
        model = "Euk"
    else:
        comp = "Bacteria"
        model = "Bac"
    # Extract phylum/clade and family/deep clade nicely for SILVA taxonomy
    phylum = parts[1] if len(parts) > 1 else ""
    clade3 = ";".join(parts[:4]) if len(parts) >= 4 else tax
    clade5 = ";".join(parts[:6]) if len(parts) >= 6 else tax
    return comp, model, phylum, clade3, clade5


def process_chunk(args):
    model_key, hmm_path, e2c, c2e, records = args
    # records: list of (acc, comp, phylum, clade3, clade5, tax, seq)
    with tempfile.NamedTemporaryFile("w", suffix=".fa", delete=False) as tf:
        fa_path = tf.name
        for idx, rec in enumerate(records):
            tf.write(f">{idx}\n{rec[6]}\n")
    try:
        out = subprocess.check_output(
            ["nice", "-n", "19", HMMALIGN_BIN, "--outformat", "afa", hmm_path, fa_path],
            text=True, stderr=subprocess.DEVNULL
        )
    finally:
        try:
            os.unlink(fa_path)
        except OSError:
            pass

    # Parse aligned sequences in order
    alns = []
    cur_id = None
    buf = []
    for line in out.splitlines():
        if line.startswith(">"):
            if cur_id is not None:
                alns.append((cur_id, "".join(buf)))
            cur_id = int(line[1:].split()[0])
            buf = []
        else:
            buf.append(line.strip())
    if cur_id is not None:
        alns.append((cur_id, "".join(buf)))

    # Domain V mcol range (approx E. coli 2040..2675)
    dv_cols = [e2c[p] for p in range(2040, 2676) if p in e2c]
    dv_min_c, dv_max_c = min(dv_cols), max(dv_cols)
    # Core anchor cols inside Domain V (strictly conserved pillars for coverage check)
    dv_core_pos = [p for p in range(2055, 2068)] + [p for p in range(2248, 2258)] + \
                  [p for p in range(2446, 2456)] + [p for p in range(2500, 2510)] + \
                  [p for p in range(2550, 2560)] + [p for p in range(2575, 2588)] + \
                  [p for p in range(2600, 2612)] + [p for p in range(2652, 2667)]
    dv_core_cols = [e2c[p] for p in dv_core_pos if p in e2c]

    rows = []
    for idx, aln in alns:
        acc, comp, phylum, clade3, clade5, tax, raw_seq = records[idx]
        mc = []
        dv_ins = []
        mcol = 0
        cur_ins = 0
        for ch in aln:
            if ch.isupper() or ch == "-":
                if cur_ins >= 15 and dv_min_c <= (mcol - 1) <= dv_max_c:
                    ep = c2e.get(mcol - 1, -1)
                    dv_ins.append(f"{ep}:{cur_ins}")
                cur_ins = 0
                mc.append(ch.replace("T", "U"))
                mcol += 1
            elif ch.islower():
                cur_ins += 1
        mstr = "".join(mc)

        # Domain V core coverage (non-gap, non-N)
        dv_valid = sum(1 for c in dv_core_cols if c < len(mstr) and mstr[c] in "ACGU")
        dv_cov = dv_valid / len(dv_core_cols) if dv_core_cols else 0.0

        wins = []
        for _, a, b in WINDOWS:
            w = "".join(mstr[e2c[p]] if (p in e2c and e2c[p] < len(mstr)) else "?" for p in range(a, b + 1))
            wins.append(w)

        rows.append((
            acc, comp, model_key, phylum, clade3, clade5, tax,
            len(raw_seq), round(dv_cov, 4), ",".join(dv_ins),
            *wins
        ))
    return rows


def init_db(conn):
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    win_cols = ", ".join(f"{name} TEXT" for name, _, _ in WINDOWS)
    conn.executescript(f"""
        DROP TABLE IF EXISTS silva_lsu;
        CREATE TABLE silva_lsu (
            acc TEXT PRIMARY KEY,
            compartment TEXT,
            model TEXT,
            phylum TEXT,
            clade3 TEXT,
            clade5 TEXT,
            taxonomy TEXT,
            seq_len INTEGER,
            dv_cov REAL,
            dv_ins TEXT,
            {win_cols}
        );
        CREATE INDEX idx_silva_comp ON silva_lsu(compartment);
        CREATE INDEX idx_silva_cov ON silva_lsu(dv_cov);
    """)


def extract_pos_from_win(win_name, a, b, pos, val):
    idx = pos - a
    if 0 <= idx < len(val):
        return val[idx]
    return "?"


def generate_report(conn, ecoli_ref):
    # Map each KEY_SITE to its (win_idx, offset)
    site_lookup = {}
    for w_idx, (wname, a, b) in enumerate(WINDOWS):
        for p in range(a, b + 1):
            if p in KEY_SITES and p not in site_lookup:
                site_lookup[p] = (w_idx, p - a)

    win_sql = ", ".join(name for name, _, _ in WINDOWS)
    rows = conn.execute(
        f"SELECT acc, compartment, phylum, clade3, clade5, taxonomy, seq_len, dv_cov, dv_ins, {win_sql} "
        f"FROM silva_lsu"
    ).fetchall()

    comp_total = collections.Counter()
    comp_hq = collections.Counter()
    # Clean-flank base counts: site_counts[comp][pos][base]
    site_counts = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    # Track variants with clean flanks for clade aggregation: var_clades[(comp, pos, base)][clade5] -> list of accs
    var_clades = collections.defaultdict(lambda: collections.defaultdict(list))
    # Track 5-bp PTC shell & SRL tetraloop & A-loop patterns
    shell_2507_2582 = collections.defaultdict(collections.Counter)
    shell_2507_clades = collections.defaultdict(lambda: collections.defaultdict(list))
    srl_tetraloops = collections.defaultdict(collections.Counter)
    srl_clades = collections.defaultdict(lambda: collections.defaultdict(list))
    intron_sites = collections.Counter()
    intron_examples = collections.defaultdict(list)

    for r in rows:
        acc, comp, phy, c3, c5, tax, slen, dv_cov, dv_ins = r[:9]
        wins = r[9:]
        comp_total[comp] += 1

        if dv_ins:
            for item in dv_ins.split(","):
                if ":" in item:
                    ep_s, ilen_s = item.split(":")
                    ep, ilen = int(ep_s), int(ilen_s)
                    if ilen >= 40:  # Group I/II intron-sized insertion
                        # bin to 5-nt window for hotspot clustering
                        bep = (ep // 5) * 5
                        intron_sites[(comp, bep)] += 1
                        if len(intron_examples[(comp, bep)]) < 5:
                            intron_examples[(comp, bep)].append(f"{acc}(+{ilen}nt@{ep}|{c3})")

        if dv_cov < 0.90:
            continue
        comp_hq[comp] += 1

        # Parse intron positions for this seq to mask nearby catalytic sites within +-8 nt
        ins_pos = set()
        if dv_ins:
            for item in dv_ins.split(","):
                if ":" in item:
                    ep_s, ilen_s = item.split(":")
                    if int(ilen_s) >= 15:
                        ins_pos.add(int(ep_s))

        def is_clean_window(w_idx, pos):
            w = wins[w_idx]
            if "-" in w or "?" in w or any(ch not in "ACGU" for ch in w):
                return False
            for ip in ins_pos:
                if abs(ip - pos) <= 10:
                    return False
            return True

        for pos, (w_idx, off) in site_lookup.items():
            if not is_clean_window(w_idx, pos):
                continue
            b = wins[w_idx][off]
            site_counts[comp][pos][b] += 1
            ref_b = ecoli_ref[pos]
            if b != ref_b:
                var_clades[(comp, pos, b)][c5].append((acc, wins[w_idx], tax))

        # G2507-C2582 pair check (w_ptc2506 = idx 8, w_ptc2585 = idx 10)
        if is_clean_window(8, 2507) and is_clean_window(10, 2582):
            b2507 = wins[8][2507 - 2498]
            b2582 = wins[10][2582 - 2573]
            pair = f"{b2507}-{b2582}"
            shell_2507_2582[comp][pair] += 1
            if pair != "C-G":
                shell_2507_clades[(comp, pair)][c5].append((acc, wins[8], wins[10], tax))

        # SRL tetraloop 2659-2662 (GAGA) + G2655 (w_srl = idx 12, start=2651)
        if is_clean_window(12, 2661):
            ws = wins[12]
            g2655 = ws[2655 - 2651]
            tetra = ws[2659 - 2651 : 2663 - 2651]
            sig = f"{g2655}:{tetra}"
            srl_tetraloops[comp][sig] += 1
            if sig != "G:GAGA":
                srl_clades[(comp, sig)][c5].append((acc, ws, tax))

    lines = []
    lines.append("=" * 95)
    lines.append("TRACK F STAGE F1: SILVA 138.2 LSURef_NR99 3-DOMAIN + ORGANELLE 23S/28S DEEP ATLAS")
    lines.append("=" * 95)
    lines.append("\n1. DATASET COVERAGE (len >= 1200 nt, N_frac <= 0.05; HQ = Domain V core cov >= 90%)")
    for comp in ["Bacteria", "Archaea", "Eukaryota", "Mitochondria", "Plastid"]:
        lines.append(f"  {comp:14s}: total={comp_total[comp]:7,d} | HQ_DomV>=90%={comp_hq[comp]:7,d}")
    lines.append(f"  {'TOTAL':14s}: total={sum(comp_total.values()):7,d} | HQ_DomV>=90%={sum(comp_hq.values()):7,d}")

    lines.append("\n2. UNIVERSAL CONSERVATION TABLE ACROSS ALL 5 COMPARTMENTS (Clean-Flank, Intron-Free)")
    lines.append(f"  {'Pos':>4s} {'Ref':>3s} {'Landmark':18s} | {'Bacteria':>16s} | {'Archaea':>16s} | {'Eukaryota':>16s} | {'Mitochondria':>16s} | {'Plastid':>16s}")
    lines.append("  " + "-" * 114)
    for pos in sorted(KEY_SITES.keys()):
        ref_b = ecoli_ref[pos]
        cells = []
        for comp in ["Bacteria", "Archaea", "Eukaryota", "Mitochondria", "Plastid"]:
            c = site_counts[comp][pos]
            tot = sum(c.values())
            if tot == 0:
                cells.append("n=0")
            else:
                top_b, top_n = c.most_common(1)[0]
                pct = 100.0 * top_n / tot
                non_ref = tot - c[ref_b]
                if top_b == ref_b:
                    cells.append(f"{pct:5.2f}% ({non_ref:4d})")
                else:
                    cells.append(f"{top_b}:{pct:4.1f}% ({non_ref:4d})")
        lines.append(f"  {pos:4d}  {ref_b}  {KEY_SITES[pos]:18s} | " + " | ".join(f"{x:>16s}" for x in cells))

    lines.append("\n3. [R02] PTC BASE-PAIR 2507-2582 (E. coli C2507-G2582) ACROSS ALL 3 DOMAINS & ORGANELLES")
    for comp in ["Bacteria", "Archaea", "Eukaryota", "Mitochondria", "Plastid"]:
        c = shell_2507_2582[comp]
        tot = sum(c.values())
        top_str = ", ".join(f"{k}:{v}({100*v/tot:.2f}%)" for k, v in c.most_common(6)) if tot else "none"
        lines.append(f"  {comp:14s} (n={tot:6,d}): {top_str}")
    lines.append("  Top non-(C-G) clades (n >= 2 sequences in clade):")
    for (comp, pair), cdict in sorted(shell_2507_clades.items(), key=lambda kv: -sum(len(v) for v in kv[1].values())):
        tot_p = sum(len(v) for v in cdict.values())
        if tot_p < 2:
            continue
        lines.append(f"    [{comp} {pair}] total={tot_p}:")
        for c5, items in sorted(cdict.items(), key=lambda kv: -len(kv[1]))[:8]:
            if len(items) >= 2:
                lines.append(f"      n={len(items):4d} | {c5} | ex: {items[0][0]} 2506w={items[0][1]} 2585w={items[0][2]}")

    lines.append("\n4. [R03] SARCIN-RICIN LOOP (G2655 : 2660-2663, canonical G:GAGA) ACROSS ALL 3 DOMAINS & ORGANELLES")
    for comp in ["Bacteria", "Archaea", "Eukaryota", "Mitochondria", "Plastid"]:
        c = srl_tetraloops[comp]
        tot = sum(c.values())
        top_str = ", ".join(f"{k}:{v}({100*v/tot:.2f}%)" for k, v in c.most_common(8)) if tot else "none"
        lines.append(f"  {comp:14s} (n={tot:6,d}): {top_str}")
    lines.append("  Top non-(G:GAGA) clades (n >= 3 sequences in clade):")
    for (comp, sig), cdict in sorted(srl_clades.items(), key=lambda kv: -sum(len(v) for v in kv[1].values())):
        tot_s = sum(len(v) for v in cdict.values())
        if tot_s < 3:
            continue
        lines.append(f"    [{comp} {sig}] total={tot_s}:")
        for c5, items in sorted(cdict.items(), key=lambda kv: -len(kv[1]))[:8]:
            if len(items) >= 3:
                lines.append(f"      n={len(items):4d} | {c5} | ex: {items[0][0]} srl={items[0][1]}")

    lines.append("\n5. ULTRA-CONSERVED CATALYTIC / FUNCTIONAL SITE BREAKERS (CLADE-CLUSTERED, n >= 3 IN CLADE)")
    # Sites that are >=99.0% conserved in Bacteria OR Archaea OR Eukaryota
    ultra_sites = [
        2060, 2061, 2062, 2063, 2064,
        2251, 2252, 2253,
        2447, 2450, 2451, 2452, 2453,
        2503, 2504, 2505, 2506, 2507,
        2552, 2553, 2554, 2555,
        2573, 2576, 2582, 2583, 2584, 2585, 2586,
        2602, 2608, 2609, 2610,
        2655, 2659, 2660, 2661, 2662, 2663,
        1825, 1913, 1915, 750
    ]
    for pos in ultra_sites:
        ref_b = ecoli_ref[pos]
        hits_for_pos = []
        for comp in ["Bacteria", "Archaea", "Eukaryota", "Mitochondria", "Plastid"]:
            c = site_counts[comp][pos]
            tot = sum(c.values())
            if tot == 0:
                continue
            ref_pct = 100.0 * c[ref_b] / tot
            # Only flag if this site is genuinely highly conserved (>=95%) in that compartment (or catalytic core!)
            if ref_pct < 92.0 and pos not in (2061, 2063, 2450, 2451, 2452, 2506, 2552, 2553, 2585, 2602, 2660, 2661, 2662, 2663, 1825):
                continue
            for b in "ACGU":
                if b == ref_b:
                    continue
                cdict = var_clades.get((comp, pos, b), {})
                big_clades = [(c5, items) for c5, items in cdict.items() if len(items) >= 3]
                big_clades.sort(key=lambda kv: -len(kv[1]))
                if big_clades:
                    hits_for_pos.append((comp, b, c[b], tot, big_clades[:5]))
        if hits_for_pos:
            lines.append(f"\n  >>> {pos} ({KEY_SITES[pos]}, E.coli={ref_b}):")
            for comp, b, nb, tot, bclades in hits_for_pos:
                lines.append(f"    [{comp:12s}] {ref_b}{pos}{b}: {nb:4d}/{tot:6d} ({100*nb/tot:.3f}%)")
                for c5, items in bclades:
                    lines.append(f"      n={len(items):4d} | {c5} | ex={items[0][0]} win={items[0][1]}")

    lines.append("\n6. GROUP I / II INTRON INSERTION HOTSPOTS IN DOMAIN V (ins >= 40 nt)")
    for (comp, bep), cnt in sorted(intron_sites.items(), key=lambda kv: -kv[1])[:30]:
        if cnt < 3:
            continue
        exs = "; ".join(intron_examples[(comp, bep)][:3])
        lines.append(f"  {comp:12s} ~pos {bep:4d}: n={cnt:4d} | {exs}")

    with open(REPORT_PATH, "w") as out:
        out.write("\n".join(lines) + "\n")
    print(f"Wrote {REPORT_PATH} ({len(lines)} lines)")


def main():
    t0 = time.time()
    print("Building E. coli coordinate maps for Bac (RF02541), Arc (RF02540), Euk (RF02543)...")
    maps = {}
    ecoli_ref = None
    for k, hmm in HMM_MAP.items():
        mc, e2c, c2e, eb = get_ecoli_map(hmm)
        maps[k] = (hmm, e2c, c2e)
        if k == "Bac":
            ecoli_ref = eb
        print(f"  {k}: mcols={mc}, mapped={len(e2c)}/2904")

    print(f"Streaming & batching {FASTA_GZ} (len >= 1200, N_frac <= 0.05)...")
    batches = collections.defaultdict(list)
    work_items = []
    BATCH_SIZE = 400
    n_seen = n_kept = n_short = n_ambig = 0

    def push_rec(hdr, seq):
        nonlocal n_seen, n_kept, n_short, n_ambig
        n_seen += 1
        if len(seq) < 1200:
            n_short += 1
            return
        s_up = seq.upper().replace("U", "T")
        n_bad = sum(1 for ch in s_up if ch not in "ACGT")
        if n_bad / len(s_up) > 0.05:
            n_ambig += 1
            return
        n_kept += 1
        parts = hdr.split(None, 1)
        acc = parts[0]
        tax = parts[1] if len(parts) > 1 else ""
        comp, model, phy, c3, c5 = classify_seq(tax)
        batches[model].append((acc, comp, phy, c3, c5, tax, s_up))
        if len(batches[model]) >= BATCH_SIZE:
            hmm, e2c, c2e = maps[model]
            work_items.append((model, hmm, e2c, c2e, batches[model]))
            batches[model] = []

    with gzip.open(FASTA_GZ, "rt") as f:
        cur_hdr = None
        buf = []
        for line in f:
            if line.startswith(">"):
                if cur_hdr is not None:
                    push_rec(cur_hdr, "".join(buf))
                cur_hdr = line[1:].strip()
                buf = []
            else:
                buf.append(line.strip())
        if cur_hdr is not None:
            push_rec(cur_hdr, "".join(buf))

    for model, recs in batches.items():
        if recs:
            hmm, e2c, c2e = maps[model]
            work_items.append((model, hmm, e2c, c2e, recs))

    print(f"Loaded {n_seen:,} seqs -> kept {n_kept:,} (short={n_short:,}, ambig={n_ambig:,}) in {len(work_items)} batches ({time.time()-t0:.1f}s)")

    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    placeholders = ",".join(["?"] * (10 + len(WINDOWS)))
    sql_ins = f"INSERT OR REPLACE INTO silva_lsu VALUES ({placeholders})"

    done_seqs = 0
    done_batches = 0
    t1 = time.time()
    with ProcessPoolExecutor(max_workers=20) as ex:
        futs = [ex.submit(process_chunk, wi) for wi in work_items]
        for fut in as_completed(futs):
            rows = fut.result()
            conn.executemany(sql_ins, rows)
            conn.commit()
            done_seqs += len(rows)
            done_batches += 1
            if done_batches % 25 == 0 or done_batches == len(work_items):
                el = time.time() - t1
                rate = done_seqs / max(el, 0.1)
                print(f"  [{done_batches}/{len(work_items)}] {done_seqs:,}/{n_kept:,} seqs aligned ({rate:.1f} seq/s, {el:.1f}s)", flush=True)

    print("Generating comprehensive 3-domain + organelle report...")
    generate_report(conn, ecoli_ref)
    conn.close()

    # Delete temporary SILVA tarball to keep disk clean
    try:
        os.unlink(FASTA_GZ)
        print(f"Cleaned up {FASTA_GZ}")
    except OSError:
        pass
    print(f"STAGE F1 COMPLETE in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
