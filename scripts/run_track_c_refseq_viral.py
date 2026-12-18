#!/usr/bin/env python3
"""
Track C: Full NCBI RefSeq Viral Translation-Machinery & Hijack Atlas (~15,000+ complete viruses/phages/NCLDVs).

Downloads NCBI RefSeq viral.1.protein.faa.gz (107 MB -> /dev/shm RAM-disk, deleted immediately after scan),
scans ALL ~650,000 viral proteins against 291 translation-machinery Pfam HMMs (all prokaryotic/eukaryotic RPs,
initiation/elongation/termination/hibernation/rescue factors, all 20 aaRSs + editing domains, tRNA/rRNA repair &
modification enzymes, Fmt/Def/Prp/RlmE/RlmN/TilS/Trm/Mnm, and Hint/Hint_2 inteins) via hmmsearch --cpu 16.

Stores all hits + protein sequences in track_c_viral.sqlite and generates TRACK_C_VIRAL_REPORT.txt flagging:
  1. Complete domain census across all RefSeq viruses (phages, NCLDVs/giant viruses, archaeal viruses, RNA/dsDNA viruses)
  2. Multi-gene viral translation guilds & pairwise co-occurrence enrichment (Fisher exact)
  3. Unusual viral ribosomal proteins, translation factors, & rRNA/tRNA modification enzymes
  4. Minimal / truncated viral aaRSs & factors (domain-architecture anomalies)
  5. Viral translation proteins carrying Hint/Hint_2 inteins or chimeric domain fusions!
"""
import os, re, sys, gzip, math, time, sqlite3, subprocess, collections

OUT_DIR = "/home/fred/ncaa_screen/research/track_c_viral"
HMM_PATH = f"{OUT_DIR}/track_c.hmm"
DB_PATH = f"{OUT_DIR}/track_c_viral.sqlite"
REPORT_PATH = f"{OUT_DIR}/TRACK_C_VIRAL_REPORT.txt"

VIRAL_URL = "https://ftp.ncbi.nlm.nih.gov/refseq/release/viral/viral.1.protein.faa.gz"
SHM_FAA = "/dev/shm/track_c_viral.faa"
SHM_TBL = "/dev/shm/track_c_domtbl.txt"
HMMSEARCH_BIN = "/home/fred/ncaa_screen/envs/tools/bin/hmmsearch"


def fisher_exact(a, b, c, d):
    n = a + b + c + d
    if n == 0:
        return 1.0
    def lchoose(x, k):
        return math.lgamma(x + 1) - math.lgamma(k + 1) - math.lgamma(x - k + 1)
    r1, c1 = a + b, a + c
    denom = lchoose(n, r1)
    lo = max(0, r1 + c1 - n)
    hi = min(r1, c1)
    p_obs = math.exp(lchoose(c1, a) + lchoose(n - c1, r1 - a) - denom)
    p = 0.0
    for k in range(lo, hi + 1):
        pk = math.exp(lchoose(c1, k) + lchoose(n - c1, r1 - k) - denom)
        if pk <= p_obs * (1.0 + 1e-12):
            p += pk
    return min(1.0, p)


def extract_org(header: str):
    # Extract last [...] organism name cleanly
    m = re.findall(r"\[([^\[\]]+)\]", header)
    org = m[-1].strip() if m else "Unknown"
    parts = header.split(None, 1)
    acc = parts[0]
    desc = parts[1] if len(parts) > 1 else ""
    if org != "Unknown":
        desc = desc.replace(f"[{org}]", "").strip()
    return acc, desc, org


def main():
    t0 = time.time()
    print(f"Downloading & decompressing {VIRAL_URL} -> {SHM_FAA}...", flush=True)
    cmd = f'curl -sL --fail -A "ncaa-screen/6.0" "{VIRAL_URL}" | gzip -dc > "{SHM_FAA}"'
    subprocess.run(cmd, shell=True, check=True)
    sz_mb = os.path.getsize(SHM_FAA) / 1e6
    print(f"Decompressed {SHM_FAA} ({sz_mb:.1f} MB) in {time.time()-t0:.1f}s", flush=True)

    # Index organism gene counts and protein metadata
    print("Indexing RefSeq viral proteins & organisms...", flush=True)
    prot_meta = {}
    org_gene_count = collections.Counter()
    with open(SHM_FAA) as f:
        for line in f:
            if line.startswith(">"):
                acc, desc, org = extract_org(line[1:].strip())
                prot_meta[acc] = (desc, org)
                org_gene_count[org] += 1
    print(f"Total viral proteins: {len(prot_meta):,} across {len(org_gene_count):,} RefSeq viruses", flush=True)

    # Run hmmsearch on 16 CPUs
    t1 = time.time()
    print(f"Running hmmsearch (291 HMMs x {len(prot_meta):,} proteins, 16 CPUs)...", flush=True)
    subprocess.run(
        ["nice", "-n", "19", HMMSEARCH_BIN, "--cpu", "16", "--noali", "-E", "1e-5", "--domE", "1e-5",
         "--domtblout", SHM_TBL, HMM_PATH, SHM_FAA],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
    )
    print(f"hmmsearch finished in {time.time()-t1:.1f}s!", flush=True)

    # Parse domtblout: keep best non-overlapping domain hits per (protein, pfam)
    # Also keep full list of (pfam, score, ievalue, hmm_from, hmm_to, hmm_len, ali_from, ali_to, prot_len)
    hits_by_prot = collections.defaultdict(list)
    with open(SHM_TBL) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            p = line.split()
            prot_acc = p[0]
            prot_len = int(p[2])
            pfam = p[3]
            pfam_acc = p[4]
            hmm_len = int(p[5])
            full_e = float(p[6])
            full_score = float(p[7])
            ie = float(p[12])
            dom_score = float(p[13])
            hf, ht = int(p[15]), int(p[16])
            af, at = int(p[17]), int(p[18])
            if dom_score < 22.0 or ie > 1e-5:
                continue
            hits_by_prot[prot_acc].append((pfam, pfam_acc, dom_score, ie, hf, ht, hmm_len, af, at, prot_len))

    # Extract sequences ONLY for hit proteins
    hit_seqs = {}
    cur, buf = None, None
    with open(SHM_FAA) as f:
        for line in f:
            if line.startswith(">"):
                if cur is not None and buf is not None:
                    hit_seqs[cur] = "".join(buf)
                acc = line[1:].split()[0]
                if acc in hits_by_prot:
                    cur = acc
                    buf = []
                else:
                    cur = None
                    buf = None
            elif buf is not None:
                buf.append(line.strip())
    if cur is not None and buf is not None:
        hit_seqs[cur] = "".join(buf)

    # Clean up /dev/shm immediately!
    for p in (SHM_FAA, SHM_TBL):
        try:
            os.unlink(p)
        except OSError:
            pass
    print(f"Cleaned up /dev/shm temp files. Hit proteins: {len(hits_by_prot):,}", flush=True)

    # Write SQLite DB
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript("""
        DROP TABLE IF EXISTS viral_orgs;
        DROP TABLE IF EXISTS viral_hits;
        CREATE TABLE viral_orgs (
            org TEXT PRIMARY KEY,
            n_proteins INTEGER
        );
        CREATE TABLE viral_hits (
            prot_acc TEXT,
            org TEXT,
            n_org_proteins INTEGER,
            desc TEXT,
            prot_len INTEGER,
            pfam TEXT,
            pfam_acc TEXT,
            dom_score REAL,
            ievalue REAL,
            hmm_from INTEGER,
            hmm_to INTEGER,
            hmm_len INTEGER,
            ali_from INTEGER,
            ali_to INTEGER,
            seq TEXT
        );
        CREATE INDEX idx_vh_org ON viral_hits(org);
        CREATE INDEX idx_vh_pfam ON viral_hits(pfam);
        CREATE INDEX idx_vh_prot ON viral_hits(prot_acc);
    """)
    conn.executemany("INSERT INTO viral_orgs VALUES (?,?)", org_gene_count.items())

    # Deduplicate same (prot, pfam) keeping best domain hit + count domains
    db_rows = []
    org_pfams = collections.defaultdict(set)
    prot_pfams = collections.defaultdict(dict)  # prot -> {pfam: best_tuple}
    for prot_acc, hlist in hits_by_prot.items():
        desc, org = prot_meta[prot_acc]
        n_org = org_gene_count[org]
        seq = hit_seqs.get(prot_acc, "")
        for h in hlist:
            pfam, pacc, dsc, ie, hf, ht, hlen, af, at, plen = h
            db_rows.append((prot_acc, org, n_org, desc, plen, pfam, pacc, dsc, ie, hf, ht, hlen, af, at, seq))
            org_pfams[org].add(pfam)
            if pfam not in prot_pfams[prot_acc] or dsc > prot_pfams[prot_acc][pfam][2]:
                prot_pfams[prot_acc][pfam] = h
    conn.executemany("INSERT INTO viral_hits VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", db_rows)
    conn.commit()

    # =========================================================================
    # GENERATE COMPREHENSIVE REPORT
    # =========================================================================
    lines = []
    lines.append("=" * 96)
    lines.append("TRACK C: FULL NCBI REFSEQ VIRAL TRANSLATION-MACHINERY & HIJACK ATLAS")
    lines.append("=" * 96)
    lines.append(f"Total RefSeq viral proteins scanned : {len(prot_meta):,}")
    lines.append(f"Total RefSeq viral organisms        : {len(org_gene_count):,}")
    lines.append(f"Viruses with >=1 translation hit    : {len(org_pfams):,} ({len(hits_by_prot):,} proteins)")
    large_orgs = {o for o, n in org_gene_count.items() if n >= 100}
    lines.append(f"Large viruses (>=100 CDSs)          : {len(large_orgs):,} (with hits: {len(large_orgs & set(org_pfams)):,})")

    # 1. Pfam census across viruses
    pfam_orgs = collections.defaultdict(set)
    for org, pset in org_pfams.items():
        for pf in pset:
            pfam_orgs[pf].add(org)

    lines.append("\n1. COMPLETE TRANSLATION-MACHINERY PFAM CENSUS ACROSS ALL REFSEQ VIRUSES")
    lines.append(f"  {'Pfam':26s} | {'#Viruses':>8s} | {'Top Examples (virus [n_CDS])'}")
    lines.append("  " + "-" * 90)
    for pf, oset in sorted(pfam_orgs.items(), key=lambda kv: -len(kv[1])):
        exs = sorted(oset, key=lambda o: -org_gene_count[o])[:3]
        ex_str = "; ".join(f"{o[:36]}[{org_gene_count[o]}]" for o in exs)
        lines.append(f"  {pf:26s} | {len(oset):8d} | {ex_str}")

    # 2. Top translation-richest viruses (most distinct translation Pfams!)
    lines.append("\n2. TOP 40 TRANSLATION-RICHEST VIRUSES IN REFSEQ (BY DISTINCT TRANSLATION PFAM FAMILIES)")
    rich = sorted(org_pfams.items(), key=lambda kv: (-len(kv[1]), -org_gene_count[kv[0]]))
    for org, pset in rich[:40]:
        p_str = ", ".join(sorted(pset))
        lines.append(f"  [{len(pset):2d} Pfams | {org_gene_count[org]:4d} CDS] {org}: {p_str[:160]}")

    # 3. Viral Ribosomal Proteins (beyond bS21!)
    lines.append("\n3. VIRAL RIBOSOMAL PROTEINS (ALL Ribosomal_* PFAMS)")
    rp_pfs = sorted([pf for pf in pfam_orgs if pf.startswith("Ribosomal_")], key=lambda pf: -len(pfam_orgs[pf]))
    for pf in rp_pfs:
        oset = pfam_orgs[pf]
        exs = sorted(oset, key=lambda o: -org_gene_count[o])[:5]
        ex_str = "; ".join(f"{o}[{org_gene_count[o]}]" for o in exs)
        lines.append(f"  {pf:22s} ({len(oset):4d} viruses): {ex_str}")

    # 4. Viral Translation Factors (IF, EF, RF, RRF, RaiA, PTH, ArfA, SmpB, Fmt, Def, Prp, Rlm, FtsJ)
    lines.append("\n4. VIRAL TRANSLATION FACTORS, HIBERNATION, RESCUE & rRNA/tRNA MODIFICATION ENZYMES")
    interesting_pfs = [
        pf for pf in sorted(pfam_orgs.keys())
        if not pf.startswith("Ribosomal_") and not pf.startswith("tRNA-synt") and pf not in ("Hint", "Hint_2", "S4")
    ]
    for pf in sorted(interesting_pfs, key=lambda x: -len(pfam_orgs[x]))[:65]:
        oset = pfam_orgs[pf]
        exs = sorted(oset, key=lambda o: -org_gene_count[o])[:4]
        ex_str = "; ".join(f"{o}[{org_gene_count[o]}]" for o in exs)
        lines.append(f"  {pf:24s} ({len(oset):4d} viruses): {ex_str}")

    # 5. Pairwise Co-Occurrence Guilds among Large Viruses (>=80 CDSs, excluding trivial intra-protein domain pairs!)
    lines.append("\n5. VIRAL TRANSLATION-HIJACK GUILDS (CO-OCCURRING ACROSS DISTINCT PROTEINS IN VIRUSES >=80 CDS)")
    big_orgs = [o for o, n in org_gene_count.items() if n >= 80]
    # Track per-org pfam -> set of prot_accs so we exclude same-protein multi-domain co-hits!
    org_pf_prots = collections.defaultdict(lambda: collections.defaultdict(set))
    for prot_acc, pdict in prot_pfams.items():
        org = prot_meta[prot_acc][1]
        if org_gene_count[org] < 80:
            continue
        for pf in pdict:
            org_pf_prots[org][pf].add(prot_acc)

    cand_pfs = [pf for pf, oset in pfam_orgs.items() if len([o for o in oset if org_gene_count[o] >= 80]) >= 5]
    guild_pairs = []
    N_big = len(big_orgs)
    for i in range(len(cand_pfs)):
        for j in range(i + 1, len(cand_pfs)):
            p1, p2 = cand_pfs[i], cand_pfs[j]
            s1 = {o for o in big_orgs if p1 in org_pf_prots[o]}
            s2 = {o for o in big_orgs if p2 in org_pf_prots[o]}
            both_distinct = {
                o for o in (s1 & s2)
                if not (org_pf_prots[o][p1] == org_pf_prots[o][p2] and len(org_pf_prots[o][p1]) == 1)
            }
            a = len(both_distinct)
            if a < 5:
                continue
            b = len(s1) - a
            c = len(s2) - a
            d = N_big - a - b - c
            if d < 0:
                continue
            pv = fisher_exact(a, b, c, d)
            if pv < 1e-6:
                odds = (a * d) / max(b * c, 0.5)
                guild_pairs.append((pv, -odds, a, len(s1), len(s2), p1, p2, sorted(both_distinct)[:3]))
    guild_pairs.sort()
    for pv, neg_or, a, n1, n2, p1, p2, exs in guild_pairs[:50]:
        lines.append(f"  {p1:22s} + {p2:22s} | both={a:4d} ({p1}={n1:4d}, {p2}={n2:4d}) | OR={-neg_or:7.1f} | p={pv:.2e} | ex={exs[0][:40]}")

    # 6. Chimeric Fusions & Intein-Bearing Viral Translation Proteins!
    lines.append("\n6. VIRAL TRANSLATION PROTEINS WITH HINT/INTEINS OR UNUSUAL MULTI-FAMILY FUSIONS")
    intein_trans = []
    chimeras = []
    for prot_acc, pdict in prot_pfams.items():
        pfs = set(pdict.keys())
        desc, org = prot_meta[prot_acc]
        plen = next(iter(pdict.values()))[9]
        if ("Hint" in pfs or "Hint_2" in pfs) and len(pfs - {"Hint", "Hint_2"}) >= 1:
            intein_trans.append((org, prot_acc, plen, sorted(pfs), desc))
        # Check cross-category fusions (e.g. RP + factor, aaRS + repair, etc.)
        non_hint = pfs - {"Hint", "Hint_2"}
        if len(non_hint) >= 2:
            has_rp = any(x.startswith("Ribosomal_") for x in non_hint)
            has_non_rp = any(not x.startswith("Ribosomal_") for x in non_hint)
            if has_rp and has_non_rp and not (non_hint <= {"Ribosomal_S4", "S4", "Ribosomal_L11", "Ribosomal_L11_N", "Ribosomal_L5", "Ribosomal_L5_C", "Ribosomal_L2_N", "Ribosomal_L2_C"}):
                chimeras.append((org, prot_acc, plen, sorted(non_hint), desc))
    lines.append(f"  Intein-bearing viral translation proteins: {len(intein_trans)}")
    for org, acc, plen, pfs, desc in intein_trans[:30]:
        lines.append(f"    {acc:16s} ({plen:4d} aa) | {pfs} | {org} | {desc[:55]}")
    lines.append(f"  RP + non-RP viral chimeric proteins: {len(chimeras)}")
    for org, acc, plen, pfs, desc in chimeras[:30]:
        lines.append(f"    {acc:16s} ({plen:4d} aa) | {pfs} | {org} | {desc[:55]}")

    # 7. Minimal / Truncated Viral aaRSs & Factors!
    lines.append("\n7. MINIMAL / COMPACT VIRAL aaRSs (tRNA-synt_* WITH prot_len <= 520 aa)")
    min_aars = []
    for prot_acc, pdict in prot_pfams.items():
        for pf, h in pdict.items():
            if pf.startswith("tRNA-synt_"):
                plen = h[9]
                if plen <= 520:
                    desc, org = prot_meta[prot_acc]
                    min_aars.append((plen, pf, h[2], prot_acc, org, desc))
    min_aars.sort()
    lines.append(f"  Total compact viral aaRSs (<=520 aa): {len(min_aars)}")
    for plen, pf, sc, acc, org, desc in min_aars[:40]:
        lines.append(f"    {acc:16s} {plen:3d} aa | {pf:14s} score={sc:5.1f} | {org[:38]:38s} | {desc[:45]}")

    with open(REPORT_PATH, "w") as out:
        out.write("\n".join(lines) + "\n")
    conn.close()
    print(f"Wrote {REPORT_PATH} ({len(lines)} lines) in {time.time()-t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
