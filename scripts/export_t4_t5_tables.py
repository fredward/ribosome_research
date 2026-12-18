#!/usr/bin/env python3
"""Export verified compact CSV tables for Threads 4 & 5 directly from our SQLite atlases,
and print exact real MSAs & organism names for visual-first figures."""
import sqlite3, csv, os
from collections import Counter

AB_DB   = "/home/fred/ncaa_screen/research/factor_atlas/tracks_ab.sqlite"
F2_DB   = "/home/fred/ncaa_screen/research/rRNA_deep_atlas/track_f2_gtdb_23s.sqlite"
F1_DB   = "/home/fred/ncaa_screen/research/rRNA_deep_atlas/track_f1_silva_lsu.sqlite"
H16_DB  = "/home/fred/ncaa_screen/research/track_gh_trna_rqc/track_h_16s_94k.sqlite"
IDX_DB  = "/home/fred/ncaa_screen/research/index.sqlite"
OUT_TAB = "/home/fred/ncaa_screen/github_release/tables"
os.makedirs(OUT_TAB, exist_ok=True)

def load_gtdb_meta():
    meta = {}
    con = sqlite3.connect(IDX_DB)
    for gid, acc, dom, phy, cls, ord_, fam, gen, spp, tax in con.execute(
        "SELECT gid, accession, domain, phylum, class_, order_, family, genus, species, taxonomy FROM genomes"
    ):
        d = {
            "acc": acc, "domain": dom, "phylum": phy, "class": cls,
            "order": ord_, "family": fam, "genus": gen, "species": spp, "taxonomy": tax
        }
        meta[gid] = d
        if acc:
            meta[acc] = d
    con.close()
    return meta

meta = load_gtdb_meta()
con_ab = sqlite3.connect(AB_DB)
con_f2 = sqlite3.connect(F2_DB)
con_h16 = sqlite3.connect(H16_DB)

# ==============================================================================
# TABLE 1 (Thread 4): thread4_dsless_aif5a.csv
# ==============================================================================
aif5a_hits = con_ab.execute("""
SELECT fh.acc, fh.gene_id, fh.bitscore, fh.prot_len, fh.mstr,
       gs.aif5a_n, gs.ds_n, gs.earp_n
FROM factor_hits fh
JOIN genome_summary gs ON fh.acc = gs.acc
WHERE fh.pfam = 'aIF5A_full' AND fh.domain = 'Archaea' AND fh.bitscore >= 35
""").fetchall()

k51r_rows, g50s_rows, meth_rows, ctrl_rows = [], [], [], []
for acc, gid, bs, plen, mstr, n5a, nds, nearp in aif5a_hits:
    if len(mstr) < 45:
        continue
    loop8 = mstr[33:41]
    win18 = mstr[27:45]
    m = meta.get(acc, meta.get(acc.replace("RS_", "").replace("GB_", ""), {}))
    rec = {
        "gtdb_acc": acc, "phylum": m.get("phylum", ""), "class": m.get("class", ""),
        "order": m.get("order", ""), "family": m.get("family", ""),
        "genus": m.get("genus", ""), "species": m.get("species", ""),
        "gene_id": gid, "bitscore": round(bs, 1), "prot_len": plen,
        "aif5a_copies": n5a, "ds_copies": nds, "earp_copies": nearp,
        "loop_8aa": loop8, "loop_18aa": win18,
        "pos50_gly": mstr[34], "pos51_hyp_site": mstr[35],
    }
    if loop8[1:5] == "GRHG":
        rec["category"] = "K51R_xGRHG_DS_null"
        k51r_rows.append(rec)
    elif loop8[1:5] == "SKHG" and nds == 0:
        rec["category"] = "G50S_TSKHG_DS_null"
        g50s_rows.append(rec)
    elif "Methanonatronarchae" in rec["family"] or "Methanonatronarchae" in rec["class"]:
        rec["category"] = "Methanonatronarchaeia_DS_null_WT_loop"
        meth_rows.append(rec)
    elif ("Sulfolobus" in rec["genus"] or "Saccharolobus" in rec["genus"] or rec["family"] in ("f__DTGL01", "f__QMZS01", "f__QMZP01")) and nds >= 1 and loop8[1:5] == "GKHG":
        rec["category"] = "Canonical_DS_plus_reference"
        ctrl_rows.append(rec)

ctrl_keep, seen_fam = [], {}
for r in sorted(ctrl_rows, key=lambda x: (-x["bitscore"], x["gtdb_acc"])):
    k = r["family"] or r["genus"]
    if seen_fam.get(k, 0) < 3:
        ctrl_keep.append(r)
        seen_fam[k] = seen_fam.get(k, 0) + 1

t4_all = sorted(k51r_rows, key=lambda x: (x["phylum"], x["family"], x["gtdb_acc"])) + \
         sorted(g50s_rows, key=lambda x: (x["family"], x["gtdb_acc"])) + \
         sorted(meth_rows, key=lambda x: x["gtdb_acc"]) + \
         ctrl_keep

t4_cols = ["category", "gtdb_acc", "phylum", "order", "family", "genus", "species",
           "aif5a_copies", "ds_copies", "earp_copies", "bitscore", "pos50_gly",
           "pos51_hyp_site", "loop_8aa", "loop_18aa", "gene_id"]
with open(f"{OUT_TAB}/thread4_dsless_aif5a.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=t4_cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(t4_all)
print(f"[T4] thread4_dsless_aif5a.csv: {len(t4_all)} rows (K51R={len(k51r_rows)}, G50S={len(g50s_rows)}, Meth={len(meth_rows)}, Ctrl={len(ctrl_keep)})")

# ==============================================================================
# TABLE 2 (Thread 5A): thread5_u2555c_rf_coev.csv
# ==============================================================================
u2555c_bac = con_f2.execute("""
SELECT gtdb_acc, phylum, order_name, family, genus, taxonomy, completeness, contamination, n_copies, w_aloop
FROM gtdb_23s
WHERE domain='d__Bacteria' AND status='ok' AND dv_cov>=0.85
  AND substr(w_aloop, 7, 1) = 'C'
""").fetchall()

# Add E. coli & B. subtilis canonical U2555 reference rows
refs_23s = con_f2.execute("""
SELECT gtdb_acc, phylum, order_name, family, genus, taxonomy, completeness, contamination, n_copies, w_aloop
FROM gtdb_23s
WHERE status='ok' AND gtdb_acc IN ('RS_GCF_003697165.2', 'RS_GCF_000009045.1')
""").fetchall()
if not refs_23s:
    refs_23s = con_f2.execute("""
    SELECT gtdb_acc, phylum, order_name, family, genus, taxonomy, completeness, contamination, n_copies, w_aloop
    FROM gtdb_23s
    WHERE status='ok' AND taxonomy LIKE '%s__Escherichia coli%' AND substr(w_aloop,7,1)='U'
    ORDER BY completeness DESC LIMIT 1
    """).fetchall()
all_u2555 = list(refs_23s) + list(u2555c_bac)
accs_u = [r[0] for r in all_u2555]

pcrf_type = {}
rf_data = {}
prmc_map = {}
for i in range(0, len(accs_u), 500):
    chunk = accs_u[i:i+500]
    q = ",".join("?" * len(chunk))
    for acc, gid, mstr in con_ab.execute(
        f"SELECT acc, gene_id, mstr FROM factor_hits WHERE pfam='PCRF' AND acc IN ({q})", chunk
    ):
        if len(mstr) >= 181:
            mot = mstr[178:181]
            if mot[0] == "P" and mot[2] in ("T", "S"):
                pcrf_type[(acc, gid)] = "RF1"
            elif mot.startswith("SP") or mot in ("SPF", "SPY", "SPW", "APF", "NPF"):
                pcrf_type[(acc, gid)] = "RF2"
    for acc, gid, bs, mstr in con_ab.execute(
        f"SELECT acc, gene_id, bitscore, mstr FROM factor_hits WHERE pfam='RF-1' AND acc IN ({q})", chunk
    ):
        if len(mstr) >= 28 and mstr[22:25] == "GGQ":
            rt = pcrf_type.get((acc, gid))
            if rt in ("RF1", "RF2"):
                prev = rf_data.get((acc, rt))
                if prev is None or bs > prev[0]:
                    rf_data[(acc, rt)] = (bs, mstr[13:27], mstr[16], mstr[17])
    for acc, pn in con_ab.execute(f"SELECT acc, prmc_n FROM genome_summary WHERE acc IN ({q})", chunk):
        prmc_map[acc] = pn

t5_u2555_rows = []
for acc, phy, ord_, fam, gen, tax, comp, cont, ncop, wal in all_u2555:
    spp = [x for x in tax.split(";") if x.startswith("s__")]
    spp = spp[0] if spp else ""
    r1 = rf_data.get((acc, "RF1"))
    r2 = rf_data.get((acc, "RF2"))
    t5_u2555_rows.append({
        "gtdb_acc": acc, "phylum": phy, "order": ord_, "family": fam, "genus": gen, "species": spp,
        "completeness": round(comp, 1) if comp else "", "contamination": round(cont, 1) if cont else "",
        "rrna_23s_copies": ncop, "aloop_2549_2560": wal, "base_2555": wal[6] if len(wal) > 6 else "",
        "rf1_win_241_254": r1[1] if r1 else "", "rf1_pos244": r1[2] if r1 else "", "rf1_pos245": r1[3] if r1 else "",
        "rf2_win_241_254": r2[1] if r2 else "", "rf2_pos244": r2[2] if r2 else "", "rf2_pos245": r2[3] if r2 else "",
        "prmc_copies": prmc_map.get(acc, ""),
    })

t5u_cols = ["gtdb_acc", "phylum", "order", "family", "genus", "species",
            "completeness", "contamination", "rrna_23s_copies", "aloop_2549_2560", "base_2555",
            "rf1_win_241_254", "rf1_pos244", "rf1_pos245",
            "rf2_win_241_254", "rf2_pos244", "rf2_pos245", "prmc_copies"]
with open(f"{OUT_TAB}/thread5_u2555c_rf_coev.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=t5u_cols)
    w.writeheader()
    w.writerows(t5_u2555_rows)
print(f"[T5A] thread5_u2555c_rf_coev.csv: {len(t5_u2555_rows)} rows")

print("\n--- PRIME T5A PAIRED 23S U2555C + RF1/RF2 EXAMPLES ---")
for r in t5_u2555_rows:
    if r["base_2555"] == "U":
        print(f"  REF  {r['phylum']:18s} {r['species']:28s} | 23S={r['aloop_2549_2560']} | RF1={r['rf1_win_241_254']} | RF2={r['rf2_win_241_254']}")

target_fams = [
    "f__Erysipelotrichaceae", "f__CAG-272", "f__Pseudothermotogaceae", "f__Thermotogaceae",
    "f__Gaiellaceae", "f__Caldilineaceae", "f__SM23-32", "f__JAADGH01", "f__SZUA-567",
    "f__UBA10185", "f__QALW01", "f__Fimbriimonadaceae"
]
shown_pf = set()
for r in sorted(t5_u2555_rows, key=lambda x: (
    0 if (x["rf1_pos244"] == "M" and x["rf2_pos244"] not in ("", "Y", "F")) else
    1 if (x["rf1_pos244"] == "M" or x["rf2_pos244"] == "M") else
    2 if (x["rf1_pos244"] in ("H", "N", "C", "K", "Q") or x["rf2_pos244"] in ("H", "N", "C", "K", "Q")) else 3,
    0 if x["gtdb_acc"].startswith("RS_") else 1,
    x["phylum"], x["family"]
)):
    if r["base_2555"] != "C":
        continue
    if r["rf1_pos244"] in ("", "Y", "F") and r["rf2_pos244"] in ("", "Y", "F"):
        continue
    key = (r["phylum"], r["family"])
    if key not in shown_pf:
        shown_pf.add(key)
        print(f"  MUT  {r['phylum']:20s} {r['family']:24s} {r['species']:32s} | 23S={r['aloop_2549_2560']} | RF1={r['rf1_win_241_254']:14s} | RF2={r['rf2_win_241_254']:14s} | {r['gtdb_acc']}")

# ==============================================================================
# TABLE 3 (Thread 5B): thread5_iainarchaeota_c1054u_arf1.csv (FIXED 0-based indices!)
# ==============================================================================
iain_16s = con_h16.execute("""
SELECT acc, taxonomy, seq_len, cov_core, cov_dc, w_1054
FROM ssu_16s
WHERE taxonomy LIKE '%p__Iainarchaeota%' AND w_1054 IS NOT NULL AND substr(w_1054, 5, 1) IN ('C', 'U')
""").fetchall()
iain_bare = [r[0] for r in iain_16s]
iain_pref = ["GB_" + a for a in iain_bare] + ["RS_" + a for a in iain_bare] + iain_bare
erf1_map = {}
for i in range(0, len(iain_pref), 500):
    chunk = iain_pref[i:i+500]
    q = ",".join("?" * len(chunk))
    for acc, gid, bs, mstr in con_ab.execute(
        f"SELECT acc, gene_id, bitscore, mstr FROM factor_hits WHERE pfam='eRF1_1' AND acc IN ({q})", chunk
    ):
        bare = acc.replace("GB_", "").replace("RS_", "")
        if bare not in erf1_map or bs > erf1_map[bare][0]:
            erf1_map[bare] = (bs, mstr, gid)

t5_iain_rows = []
for acc, tax, slen, ccore, cdc, w1054 in iain_16s:
    parts = {x.split("__")[0]: x for x in tax.split(";") if "__" in x}
    base1054 = w1054[4]
    ef = erf1_map.get(acc)
    # 0-based: NIKS is at 49..52, NIKS+1 is at 53 (1-based HMM col 54)!
    # YxCxxxF is at 114..120, pos2 (R->W) is at 115 (1-based HMM col 116)!
    niks_win = ef[1][47:59] if ef and len(ef[1]) >= 60 else ""
    niks_p1  = ef[1][53] if ef and len(ef[1]) > 53 else ""
    yxc_win  = ef[1][114:123] if ef and len(ef[1]) >= 123 else ""
    yxc_p2   = ef[1][115] if ef and len(ef[1]) > 115 else ""
    t5_iain_rows.append({
        "acc": acc, "clade_stage": "Basal_C1054C" if base1054 == "C" else "Crown_C1054U",
        "order": parts.get("o", ""), "family": parts.get("f", ""),
        "genus": parts.get("g", ""), "species": parts.get("s", ""),
        "ssu_len": slen, "w_1054": w1054, "base_1054": base1054,
        "arf1_niks_win": niks_win, "arf1_niks_plus1": niks_p1,
        "arf1_yxc_win": yxc_win, "arf1_yxc_pos2": yxc_p2,
    })

t5i_cols = ["acc", "clade_stage", "order", "family", "genus", "species",
            "ssu_len", "w_1054", "base_1054",
            "arf1_niks_win", "arf1_niks_plus1", "arf1_yxc_win", "arf1_yxc_pos2"]
with open(f"{OUT_TAB}/thread5_iainarchaeota_c1054u_arf1.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=t5i_cols)
    w.writeheader()
    w.writerows(sorted(t5_iain_rows, key=lambda x: (x["clade_stage"], x["order"], x["family"], x["acc"])))
print(f"\n[T5B] thread5_iainarchaeota_c1054u_arf1.csv: {len(t5_iain_rows)} rows")
print("  Basal C1054C NIKS+1:", Counter(r["arf1_niks_plus1"] for r in t5_iain_rows if r["clade_stage"] == "Basal_C1054C" and r["arf1_niks_plus1"]))
print("  Crown C1054U NIKS+1:", Counter(r["arf1_niks_plus1"] for r in t5_iain_rows if r["clade_stage"] == "Crown_C1054U" and r["arf1_niks_plus1"]))
print("  Basal C1054C YxC pos2:", Counter(r["arf1_yxc_pos2"] for r in t5_iain_rows if r["clade_stage"] == "Basal_C1054C" and r["arf1_yxc_pos2"]))
print("  Crown C1054U YxC pos2:", Counter(r["arf1_yxc_pos2"] for r in t5_iain_rows if r["clade_stage"] == "Crown_C1054U" and r["arf1_yxc_pos2"]))

# ==============================================================================
# TABLE 4 (Thread 5C): thread5_ptc_2507_2582.csv (FIXED domain='d__Archaea')
# ==============================================================================
t5_ptc_rows = []
for acc, phy, ord_, fam, gen, tax, comp, cont, w2506, w2585, wal, w2451 in con_f2.execute("""
SELECT gtdb_acc, phylum, order_name, family, genus, taxonomy, completeness, contamination,
       w_ptc2506, w_ptc2585, w_aloop, w_ptc2451
FROM gtdb_23s
WHERE domain='d__Archaea' AND status='ok' AND dv_cov>=0.85
"""):
    if not w2506 or not w2585 or len(w2506) < 11 or len(w2585) < 11:
        continue
    b2507 = w2506[9]
    b2582 = w2585[9]
    pair = f"{b2507}-{b2582}"
    if pair in ("U-A", "G-A", "G-C"):
        if acc == "GB_GCA_964641875.1":
            continue
        spp = [x for x in tax.split(";") if x.startswith("s__")]
        t5_ptc_rows.append({
            "source_db": "GTDB_R232_Archaea", "acc": acc, "compartment": "Archaea_23S",
            "phylum": phy, "family": fam, "species": spp[0] if spp else gen,
            "pair_2507_2582": pair, "b2507": b2507, "b2582": b2582,
            "b2555": wal[6] if wal and len(wal) > 6 else "",
            "b2452": w2451[6] if w2451 and len(w2451) > 6 else "",
            "w_ptc2506": w2506, "w_ptc2585": w2585,
        })

con_f1 = sqlite3.connect(F1_DB)
for acc, comp_t, phy, c3, c5, tax, w2506, w2585, wal, w2451 in con_f1.execute("""
SELECT acc, compartment, phylum, clade3, clade5, taxonomy, w_ptc2506, w_ptc2585, w_aloop, w_ptc2451
FROM silva_lsu
WHERE compartment IN ('Mitochondria', 'Plastid', 'Chloroplast') AND dv_cov >= 0.85
"""):
    if not w2506 or not w2585 or len(w2506) < 11 or len(w2585) < 11:
        continue
    b2507 = w2506[9]
    b2582 = w2585[9]
    if f"{b2507}-{b2582}" == "U-A":
        t5_ptc_rows.append({
            "source_db": "SILVA_138.2_LSU", "acc": acc, "compartment": comp_t,
            "phylum": phy or c3, "family": c5 or "", "species": tax.split(";")[-1] if tax else "",
            "pair_2507_2582": "U-A", "b2507": b2507, "b2582": b2582,
            "b2555": wal[6] if wal and len(wal) > 6 else "",
            "b2452": w2451[6] if w2451 and len(w2451) > 6 else "",
            "w_ptc2506": w2506, "w_ptc2585": w2585,
        })
con_f1.close()

t5p_cols = ["source_db", "acc", "compartment", "phylum", "family", "species",
            "pair_2507_2582", "b2507", "b2582", "b2555", "b2452", "w_ptc2506", "w_ptc2585"]
with open(f"{OUT_TAB}/thread5_ptc_2507_2582.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=t5p_cols)
    w.writeheader()
    w.writerows(t5_ptc_rows)
print(f"\n[T5C] thread5_ptc_2507_2582.csv: {len(t5_ptc_rows)} rows")
print("  Breakdown:", Counter((r["source_db"], r["compartment"], r["pair_2507_2582"]) for r in t5_ptc_rows))
print("  Archaeal U-A phyla:", Counter(r["phylum"] for r in t5_ptc_rows if r["source_db"] == "GTDB_R232_Archaea" and r["pair_2507_2582"] == "U-A"))

con_ab.close()
con_f2.close()
con_h16.close()
