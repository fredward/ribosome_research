#!/usr/bin/env python3
"""
Extract verified CSV tables + real MSA sequences from our read-only SQLite DBs
for Threads 1, 2, and 3, and render clean unannotated ChimeraX E5 3D snapshots.
"""
import csv
import gzip
import json
import os
import re
import sqlite3
import subprocess
import numpy as np

OUT_TABLES = "/home/fred/ncaa_screen/github_release/tables"
OUT_SCRIPTS = "/home/fred/ncaa_screen/github_release/scripts"
os.makedirs(OUT_TABLES, exist_ok=True)
os.makedirs(OUT_SCRIPTS, exist_ok=True)

# ------------------------------------------------------------------
# Load GTDB R232 archaeal taxonomy
# ------------------------------------------------------------------
def load_ar53_tax():
    tax = {}
    meta = {}
    with gzip.open("/home/fred/ncaa_screen/data/step2/metadata/ar53_metadata.tsv.gz", "rt") as f:
        hdr = f.readline().rstrip("\n").split("\t")
        idx_acc = hdr.index("accession")
        idx_tax = hdr.index("gtdb_taxonomy")
        idx_comp = hdr.index("checkm2_completeness")
        idx_cont = hdr.index("checkm2_contamination")
        for line in f:
            p = line.rstrip("\n").split("\t")
            acc = p[idx_acc]
            tax[acc] = p[idx_tax]
            meta[acc] = (p[idx_comp], p[idx_cont])
    return tax, meta

def parse_tax(tstr):
    out = {}
    for tok in tstr.split(";"):
        if "__" in tok:
            k, v = tok.split("__", 1)
            out[k] = v
    return out

ar_tax, ar_meta = load_ar53_tax()
print(f"Loaded {len(ar_tax)} GTDB R232 archaeal taxonomies.")

msa_data = {}

# ==================================================================
# THREAD 1: Non-GGQ Canonical Sole-Copy Archaeal aRF1 (tracks_ab.sqlite)
# ==================================================================
con = sqlite3.connect("file:/home/fred/ncaa_screen/research/factor_atlas/tracks_ab.sqlite?mode=ro", uri=True)

# Map every archaeal genome's eRF1_1 gene_ids and eRF1_2 hits
d1_genes = set(
    (r[0], r[1]) for r in con.execute(
        "SELECT acc, gene_id FROM factor_hits WHERE domain='Archaea' AND pfam='eRF1_1'"
    )
)
d2_rows = con.execute(
    """SELECT acc, gene_id, bitscore, evalue, prot_len, mstr
       FROM factor_hits
       WHERE domain='Archaea' AND pfam='eRF1_2'"""
).fetchall()
con.close()

by_acc = {}
for acc, gid, bs, ev, plen, mstr in d2_rows:
    by_acc.setdefault(acc, []).append((gid, bs, ev, plen, mstr))

# Identify canonical sole-copy non-GGQ genomes:
# - Zero copies with 'GGQ' at mstr[38:41]
# - At least one non-GGQ copy with valid 3-letter triad (no gaps/dots) and eRF1_1 on the SAME gene_id
t1_rows = []
t1_msa_candidates = {}

for acc, hits in by_acc.items():
    has_ggq = any(len(m) >= 43 and m[38:41] == "GGQ" for _, _, _, _, m in hits)
    if has_ggq:
        # Collect Sulfolobus / basal Zestosphaeraceae GGQ controls for MSA
        tstr = ar_tax.get(acc, "")
        tp = parse_tax(tstr)
        for gid, bs, ev, plen, m in hits:
            if (acc, gid) in d1_genes and len(m) >= 50 and m[38:41] == "GGQ":
                if "Sulfolobus acidocaldarius" in tstr and "sulfolobus" not in t1_msa_candidates:
                    t1_msa_candidates["sulfolobus"] = {
                        "acc": acc, "gene_id": gid, "tax": tstr,
                        "window": m[30:50], "motif": m[38:43]
                    }
                if tp.get("f") == "NBVN01" and m[38:43] == "GGQSQ" and "basal_zesto" not in t1_msa_candidates:
                    t1_msa_candidates["basal_zesto"] = {
                        "acc": acc, "gene_id": gid, "tax": tstr,
                        "window": m[30:50], "motif": m[38:43]
                    }
        continue

    # Non-GGQ sole-copy genome: select best canonical (eRF1_1 + eRF1_2 on same gene_id) hit
    canon_hits = []
    for gid, bs, ev, plen, m in hits:
        if (acc, gid) in d1_genes and len(m) >= 43:
            triad = m[38:41]
            if re.fullmatch(r"[A-Z]{3}", triad) and triad != "GGQ":
                canon_hits.append((bs, gid, ev, plen, m))
    if not canon_hits:
        continue
    canon_hits.sort(reverse=True)
    bs, gid, ev, plen, m = canon_hits[0]
    triad = m[38:41]
    motif5 = m[38:43]
    plus2 = m[42]
    tstr = ar_tax.get(acc, "")
    tp = parse_tax(tstr)
    t1_rows.append({
        "accession": acc,
        "phylum": tp.get("p", ""),
        "family": tp.get("f", ""),
        "genus": tp.get("g", ""),
        "species": tp.get("s", ""),
        "gene_id": gid,
        "prot_len": plen,
        "bitscore": round(bs, 1),
        "triad": triad,
        "motif_5aa": motif5,
        "plus2_res": plus2,
        "loop_20aa": m[30:50],
        "is_refseq_gcf": acc.startswith("RS_GCF_"),
        "gtdb_taxonomy": tstr,
    })

    # Collect named representatives for MSA
    if "GCA_003056265.1" in acc or "Zestosphaera tikiterensis" in tstr:
        t1_msa_candidates["zestosphaera"] = {
            "acc": acc, "gene_id": gid, "tax": tstr, "window": m[30:50], "motif": motif5
        }
    if tp.get("p") == "Aenigmatarchaeota" and motif5 == "GGWSQ" and plen >= 370 and "aenig_ggw" not in t1_msa_candidates:
        t1_msa_candidates["aenig_ggw"] = {
            "acc": acc, "gene_id": gid, "tax": tstr, "window": m[30:50], "motif": motif5
        }
    if tp.get("p") == "Aenigmatarchaeota" and motif5 == "GGMSQ" and plen >= 370 and "aenig_ggm" not in t1_msa_candidates:
        t1_msa_candidates["aenig_ggm"] = {
            "acc": acc, "gene_id": gid, "tax": tstr, "window": m[30:50], "motif": motif5
        }
    if tp.get("p") == "Thermoplasmatota" and motif5 == "GGFSQ" and "thermoplas_ggf" not in t1_msa_candidates:
        t1_msa_candidates["thermoplas_ggf"] = {
            "acc": acc, "gene_id": gid, "tax": tstr, "window": m[30:50], "motif": motif5
        }
    if tp.get("p") == "Nanobdellota" and motif5 == "GGYSQ" and "nano_ggy" not in t1_msa_candidates:
        t1_msa_candidates["nano_ggy"] = {
            "acc": acc, "gene_id": gid, "tax": tstr, "window": m[30:50], "motif": motif5
        }
    if tp.get("o") == "CABMEP01" and motif5 == "GGSSA" and "micr_ggs" not in t1_msa_candidates:
        t1_msa_candidates["micr_ggs"] = {
            "acc": acc, "gene_id": gid, "tax": tstr, "window": m[30:50], "motif": motif5
        }

t1_rows.sort(key=lambda r: (r["phylum"], r["family"], r["triad"], r["accession"]))
print(f"Thread 1 canonical sole-copy non-GGQ aRF1 count: {len(t1_rows)}")
with open(f"{OUT_TABLES}/thread1_non_ggq_arf1.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[
        "accession", "phylum", "family", "genus", "species", "gene_id",
        "prot_len", "bitscore", "triad", "motif_5aa", "plus2_res",
        "loop_20aa", "is_refseq_gcf", "gtdb_taxonomy"
    ])
    w.writeheader()
    w.writerows(t1_rows)

msa_data["thread1"] = t1_msa_candidates
print("Thread 1 MSA candidates found:", list(t1_msa_candidates.keys()))
for k, v in t1_msa_candidates.items():
    print(f"  {k:16s}: {v['acc']} | {v['motif']} | {v['window']}")


# ==================================================================
# THREAD 2: Viral bL12-CTD Chimeras & Soluble Decoys (track_c_viral.sqlite)
# ==================================================================
con = sqlite3.connect("file:/home/fred/ncaa_screen/research/track_c_viral/track_c_viral.sqlite?mode=ro", uri=True)
l12_hits = con.execute(
    """SELECT prot_acc, org, desc, prot_len, pfam, dom_score, ievalue,
              hmm_from, hmm_to, ali_from, ali_to, seq
       FROM viral_hits WHERE pfam='Ribosomal_L12' ORDER BY org, prot_acc"""
).fetchall()
l12n_accs = set(
    r[0] for r in con.execute("SELECT prot_acc FROM viral_hits WHERE pfam='Ribosomal_L12_N'")
)
rf1_hits = con.execute(
    """SELECT prot_acc, org, desc, prot_len, pfam, dom_score, ievalue,
              hmm_from, hmm_to, ali_from, ali_to, seq
       FROM viral_hits WHERE pfam='RF-1' ORDER BY org, prot_acc"""
).fetchall()
con.close()

t2_rows = []
for prot_acc, org, desc, plen, pfam, dsc, iev, hf, ht, af, at, seq in l12_hits:
    # Classify clade
    if "Streptomyces" in org:
        clade = "Samistivirus (Streptomyces)"
        arch = "DTR-duplicated N-domain + bL12-CTD (no NTD)"
    elif any(x in org for x in ["Pectobacterium", "Erwinia", "Kosakonia"]):
        clade = "Schitoviridae (Enterobacterial)"
        arch = "RIIB lysis inhibitor + bL12-CTD chimera (no NTD)"
    elif "crAss" in org or "cr" in org.lower() and "uncultured" in org.lower():
        clade = "Crassvirales (Gut phage)"
        arch = "bL12-CTD fusion (no NTD)"
    else:
        clade = "Standalone bL12-CTD phage"
        arch = "Free-floating bL12-CTD (no NTD)"
    t2_rows.append({
        "prot_acc": prot_acc,
        "virus_name": org,
        "clade": clade,
        "architecture": arch,
        "prot_len": plen,
        "has_bL12_NTD": prot_acc in l12n_accs,
        "rf1_motif": "NA",
        "bl12_dom_score": round(dsc, 1),
        "bl12_ali_coords": f"{af}-{at}",
        "protein_desc": desc,
        "bl12_region_seq": seq[max(0, af-1):at] if seq else "",
    })

# Add the 14 Pseudomonas Vandenendeviridae RF-1(GGM)+bL12-CTD chimeras
pseudo_chimeras = []
for prot_acc, org, desc, plen, pfam, dsc, iev, hf, ht, af, at, seq in rf1_hits:
    if "Pseudomonas" in org and seq and "GGM" in seq and 125 <= plen <= 170:
        # Check for conserved bL12 GLGLK / GCGLK / VxxIKxVR motif in C-term
        m_ggm = re.search(r"G[A-Z]GGM[A-Z]{2}", seq)
        m_l12 = re.search(r"[A-Z]{3}K[VLI][A-Z]{2}IK[A-Z]{2}R[A-Z]{3}G[A-Z]GLK[A-Z]{2}K[A-Z]{4,6}", seq)
        if m_l12:
            pseudo_chimeras.append((prot_acc, org, desc, plen, dsc, m_ggm.group(0) if m_ggm else "GGM", m_l12.group(0), seq))
            t2_rows.append({
                "prot_acc": prot_acc,
                "virus_name": org,
                "clade": "Vandenendeviridae (Pseudomonas)",
                "architecture": "Dead RF-1(GGM) + bL12-CTD chimera (no NTD)",
                "prot_len": plen,
                "has_bL12_NTD": False,
                "rf1_motif": m_ggm.group(0) if m_ggm else "GGM",
                "bl12_dom_score": round(dsc, 1),
                "bl12_ali_coords": f"{m_l12.start()+1}-{m_l12.end()}",
                "protein_desc": desc,
                "bl12_region_seq": m_l12.group(0),
            })

print(f"Thread 2 viral bL12-CTD rows: {len(t2_rows)} (31 PF00542 + {len(pseudo_chimeras)} Pseudomonas RF1-GGM+bL12 chimeras)")
with open(f"{OUT_TABLES}/thread2_viral_bl12_chimeras.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[
        "prot_acc", "virus_name", "clade", "architecture", "prot_len",
        "has_bL12_NTD", "rf1_motif", "bl12_dom_score", "bl12_ali_coords",
        "protein_desc", "bl12_region_seq"
    ])
    w.writeheader()
    w.writerows(t2_rows)

msa_data["thread2_pseudo_chimeras"] = [
    {"prot_acc": x[0], "org": x[1], "plen": x[3], "rf1": x[5], "l12": x[6]} for x in pseudo_chimeras[:6]
]
msa_data["thread2_l12_sample"] = [
    {"prot_acc": r["prot_acc"], "org": r["virus_name"], "clade": r["clade"], "seq": r["bl12_region_seq"]}
    for r in t2_rows if r["rf1_motif"] == "NA"
]
print("Sample Pseudomonas RF1-GGM+bL12 chimeras:")
for x in pseudo_chimeras[:5]:
    print(" ", x[0], x[1], "RF1:", x[5], "bL12:", x[6])


# ==================================================================
# THREAD 3: Hyperacidophile Fibrillarin (track_d_ribo_mtase.sqlite)
# ==================================================================
con = sqlite3.connect("file:/home/fred/ncaa_screen/research/track_d_full_ribo/track_d_ribo_mtase.sqlite?mode=ro", uri=True)
fib_rows = con.execute(
    """SELECT acc, gene_id, bitscore, prot_len, mstr
       FROM detail_hits
       WHERE domain='d__Archaea' AND pfam='Fibrillarin' AND bitscore >= 100"""
).fetchall()
con.close()

# Keep best hit per genome
best_fib = {}
for acc, gid, bs, plen, mstr in fib_rows:
    if acc not in best_fib or bs > best_fib[acc][1]:
        best_fib[acc] = (gid, bs, plen, mstr)

t3_rows = []
t3_msa = {}
for acc, (gid, bs, plen, m) in best_fib.items():
    tstr = ar_tax.get(acc, "")
    tp = parse_tax(tstr)
    if len(m) < 225:
        continue
    tetrad = f"{m[54]}-{m[147]}-{m[176]}-{m[217]}"
    # Collect non-Thermoplasmataceae reference archaeon (Sulfolobus acidocaldarius)
    if "Sulfolobus acidocaldarius" in tstr and "sulfolobus" not in t3_msa:
        t3_msa["sulfolobus"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }
    if tp.get("f") != "Thermoplasmataceae":
        continue
    t3_rows.append({
        "accession": acc,
        "family": tp.get("f", ""),
        "genus": tp.get("g", ""),
        "species": tp.get("s", ""),
        "gene_id": gid,
        "prot_len": plen,
        "bitscore": round(bs, 1),
        "tetrad": tetrad,
        "h223_res": m[217],
        "k60_win": m[51:58],
        "d153_win": m[144:151],
        "k182_win": m[173:180],
        "h223_win": m[212:224],
        "is_refseq_gcf": acc.startswith("RS_GCF_"),
        "gtdb_taxonomy": tstr,
    })

    g = tp.get("g", "")
    if g == "Thermoplasma" and acc.startswith("RS_GCF_") and "thermoplasma" not in t3_msa:
        t3_msa["thermoplasma"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }
    if g == "Cuniculiplasma" and acc.startswith("RS_GCF_") and "cuniculiplasma" not in t3_msa:
        t3_msa["cuniculiplasma"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }
    if g == "Picrophilus" and acc.startswith("RS_GCF_") and "picrophilus" not in t3_msa:
        t3_msa["picrophilus"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }
    if g == "Ferroplasma" and acc.startswith("RS_GCF_") and "ferroplasma" not in t3_msa:
        t3_msa["ferroplasma"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }
    if g == "Acidiplasma" and acc.startswith("RS_GCF_") and "acidiplasma" not in t3_msa:
        t3_msa["acidiplasma"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }
    if g == "Oxyplasma" and acc.startswith("RS_GCF_") and "oxyplasma" not in t3_msa:
        t3_msa["oxyplasma"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }
    if g == "JACWAH01" and tetrad == "K-D-K-T" and "jacwah_kdkt" not in t3_msa:
        t3_msa["jacwah_kdkt"] = {
            "acc": acc, "tax": tstr, "tetrad": tetrad,
            "k60": m[51:58], "d153": m[144:151], "k182": m[173:180], "h223": m[212:224]
        }

t3_rows.sort(key=lambda r: (r["h223_res"] == "H", r["h223_res"], r["genus"], r["accession"]))
print(f"Thread 3 Thermoplasmataceae Fibrillarin rows: {len(t3_rows)}")
from collections import Counter
print("  Tetrad breakdown in Thermoplasmataceae:", Counter(r["tetrad"] for r in t3_rows))
with open(f"{OUT_TABLES}/thread3_acidophile_fibrillarin.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[
        "accession", "family", "genus", "species", "gene_id", "prot_len",
        "bitscore", "tetrad", "h223_res", "k60_win", "d153_win", "k182_win",
        "h223_win", "is_refseq_gcf", "gtdb_taxonomy"
    ])
    w.writeheader()
    w.writerows(t3_rows)

msa_data["thread3"] = t3_msa
print("Thread 3 MSA candidates:", list(t3_msa.keys()))
for k, v in t3_msa.items():
    print(f"  {k:16s}: {v['acc']} | {v['tetrad']} | {v['k60']} | {v['d153']} | {v['k182']} | {v['h223']}")

with open(f"{OUT_SCRIPTS}/msa_data.json", "w") as f:
    json.dump(msa_data, f, indent=2)

# ==================================================================
# Render clean unannotated ChimeraX E5 3D snapshots (WT H223 & H223N)
# ==================================================================
STRUCTS = "/home/fred/ncaa_screen/research/track_e_3d_modeling/structures"
TMP = "/tmp/e5_render"
os.makedirs(TMP, exist_ok=True)

def get_atom_coord(pdb_path, chain, resnum, atom_name, resname=None):
    with open(pdb_path) as f:
        for line in f:
            if line.startswith(("ATOM  ", "HETATM")):
                an = line[12:16].strip()
                rn = line[17:20].strip()
                ch = line[21]
                rno = int(line[22:26].strip())
                if ch == chain and an == atom_name:
                    if resname is not None and rn == resname:
                        return np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
                    elif resname is None and rno == resnum:
                        return np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
    raise ValueError(f"Atom not found: {chain}:{resnum}:{atom_name}")

wt_pdb = f"{STRUCTS}/e5_3pla_fib_wt.pdb"
p_k60  = get_atom_coord(wt_pdb, "E", 60,  "NZ")
p_d153 = get_atom_coord(wt_pdb, "E", 153, "CG")
p_k182 = get_atom_coord(wt_pdb, "E", 182, "NZ")
p_h223 = get_atom_coord(wt_pdb, "E", 223, "NE2")
p_u4   = get_atom_coord(wt_pdb, "I", 4,   "O2'")
p_a3   = get_atom_coord(wt_pdb, "I", 3,   "O2'")
p_sah  = get_atom_coord(wt_pdb, "E", -1,  "SD", resname="SAH")

pts = np.array([p_k60, p_d153, p_k182, p_h223, p_u4, p_a3, p_sah])
ctr = pts.mean(axis=0)
_, _, vh = np.linalg.svd(pts - ctr)
zv = vh[-1] / np.linalg.norm(vh[-1])
xv = p_h223 - p_sah
xv = xv - np.dot(xv, zv) * zv
xv = xv / np.linalg.norm(xv)
yv = (0.5 * (p_a3 + p_u4)) - p_d153
yv = yv - np.dot(yv, zv) * zv
yv = yv / np.linalg.norm(yv)
if np.dot(np.cross(xv, yv), zv) < 0:
    zv = -zv
yv = np.cross(zv, xv)

cx_render = f"""
import json, numpy as np
from chimerax.core.commands import run
from chimerax.geometry import Place

STRUCTS = "{STRUCTS}"
TMP = "{TMP}"

ctr = np.array({ctr.tolist()})
xv = np.array({xv.tolist()})
yv = np.array({yv.tolist()})
zv = np.array({zv.tolist()})

def set_fib_camera(dist=41.5, shift_x=0.2, shift_y=0.9):
    zv_open = -zv
    xv_open = -xv
    eye = ctr + shift_x * xv_open + shift_y * yv + dist * zv_open
    mat = np.zeros((3, 4))
    mat[:, 0] = xv_open
    mat[:, 1] = yv
    mat[:, 2] = zv_open
    mat[:, 3] = eye
    cam = session.main_view.camera
    cam.position = Place(mat)
    cam.field_of_view = 30.0

def style_base():
    run(session, "set bgColor white")
    run(session, "lighting soft")
    run(session, "lighting shadows true")
    run(session, "lighting multishadow 64")
    run(session, "lighting depthCue false")
    run(session, "graphics silhouettes true")
    run(session, "graphics silhouettes width 1.6")
    run(session, "graphics silhouettes color #222222")
    run(session, "windowsize 900 620")

def proj_point(v, pt):
    w, h = v.window_size
    p = v.camera.position.inverse() * pt
    fov = np.radians(v.camera.field_of_view)
    f_x = (w / 2.0) / np.tan(fov / 2.0)
    sx = w / 2.0 + (p[0] / (-p[2])) * f_x
    sy = h / 2.0 - (p[1] / (-p[2])) * f_x
    return float(sx), float(sy)

coords_out = {{}}

def render_fib(pdb_path, out_png, c223, dist_cmds, tag_key):
    run(session, "close all")
    m = run(session, f"open {{pdb_path}}")[0]
    style_base()
    run(session, "hide all")
    run(session, "hide pseudobonds")
    run(session, "show /E cartoon")
    run(session, "color /E #e2e8f0")
    run(session, "transparency /E 75 cartoon")
    run(session, "show /I:2-6 cartoon")
    run(session, "cartoon style /I width 0.75 thickness 0.30")
    run(session, "nucleotides /I atoms")
    run(session, "hide /I atoms")
    run(session, "color /I #93c5fd")
    run(session, "transparency /I 50 cartoon")
    run(session, "show /E:60,153,182,223 atoms")
    run(session, "show /E:SAH atoms")
    run(session, "show /I:3,4 atoms")
    run(session, "style /E:60,153,182,223 /E:SAH /I:3,4 stick")
    run(session, "size /E:60,153,182,223 stickRadius 0.23")
    run(session, "size /E:SAH stickRadius 0.20")
    run(session, "size /I:3,4 stickRadius 0.18")
    run(session, "color /E:60 #0891b2")
    run(session, "color /E:153 #e11d48")
    run(session, "color /E:182 #2563eb")
    run(session, f"color /E:223 {{c223}}")
    run(session, "color /E:SAH #d97706")
    run(session, "color /I:3,4 #475569")
    run(session, "color /E:60,153,182,223 /E:SAH /I:3,4 byhetero")
    run(session, "style /I:4@O2' /I:3@O2' /E:SAH@SD ball")
    run(session, "size /I:4@O2' /I:3@O2' /E:SAH@SD atomRadius 0.36")
    for cmd in dist_cmds:
        run(session, cmd)
    run(session, "label delete")
    set_fib_camera(dist=42.5, shift_x=0.2, shift_y=0.7)
    run(session, f"save {{out_png}} width 900 height 620 supersample 4")
    v = session.main_view
    d = {{}}
    for ch, rnum, aname, tag in [
        ('E',60,'NZ','K60'), ('E',153,'CG','D153'), ('E',182,'NZ','K182'),
        ('E',223,'CG','Res223'), ('I',3,"O2'",'A3_O2'), ('I',4,"O2'",'U4_O2')
    ]:
        r = [x for x in m.residues if x.chain_id==ch and x.number==rnum][0]
        a = r.find_atom(aname)
        if a:
            d[tag] = proj_point(v, a.coord)
    sah_r = [x for x in m.residues if x.name=='SAH'][0]
    d['SAH_SD'] = proj_point(v, sah_r.find_atom('SD').coord)
    coords_out[tag_key] = d

render_fib(
    f"{{STRUCTS}}/e5_3pla_fib_wt.pdb",
    f"{{TMP}}/e5_wt.png",
    "#c026d3",
    [
        "distance /E:223@NE2 /I:3@O2' color #059669 dashes 6 radius 0.11",
        "distance /E:223@ND1 /E:60@NZ color #dc2626 dashes 4 radius 0.12",
        "distance /E:182@NZ /I:4@O2' color #2563eb dashes 6 radius 0.08",
        "distance /E:SAH@SD /I:4@O2' color #d97706 dashes 5 radius 0.08",
    ],
    "wt"
)

render_fib(
    f"{{STRUCTS}}/e5_3pla_H223N.pdb",
    f"{{TMP}}/e5_h223n.png",
    "#059669",
    [
        "distance /E:223@OD1 /I:3@O2' color #059669 dashes 6 radius 0.11",
        "distance /E:223@OD1 /E:60@NZ color #0891b2 dashes 5 radius 0.11",
        "distance /E:182@NZ /I:4@O2' color #2563eb dashes 6 radius 0.08",
        "distance /E:SAH@SD /I:4@O2' color #d97706 dashes 5 radius 0.08",
    ],
    "mut"
)

with open(f"{{TMP}}/e5_coords.json", "w") as f:
    json.dump(coords_out, f, indent=2)
"""
with open(f"{TMP}/render_e5_clean.py", "w") as f:
    f.write(cx_render)

res = subprocess.run(
    ["/usr/bin/chimerax", "--nogui", "--offscreen", "--exit", "--cmd", f"runscript {TMP}/render_e5_clean.py"],
    capture_output=True, text=True
)
print("ChimeraX return code:", res.returncode)
if res.returncode != 0:
    print("STDERR:", res.stderr[:500])
print("Rendered files:", os.listdir(TMP))
