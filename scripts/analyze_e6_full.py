import gzip, os, subprocess, math
import numpy as np
from Bio.PDB.MMCIFParser import MMCIFParser
from Bio.PDB import PDBParser, Superimposer

STRUCTS = "/home/fred/ncaa_screen/research/track_e_3d_modeling/structures"
parser = MMCIFParser(QUIET=True)

# ==============================================================================
# PART 1: EXACT STRUCTURAL ALIGNMENT OF 1.7 A 1CTF (E. coli bL12 CTD) ONTO
#         3.6 A 4V5F (T. thermophilus 70S + EF-G + bL12 chain DL)
# ==============================================================================
print("======================================================================")
print("E6-A: STRUCTURAL ALIGNMENT OF 1CTF (1.7 A) ONTO 4V5F bL12 (DL) + EF-G (CY)")
print("======================================================================")
with gzip.open(f"{STRUCTS}/1CTF.cif.gz", 'rt') as f:
    s_1ctf = parser.get_structure("1CTF", f)
with gzip.open(f"{STRUCTS}/4V5F.cif.gz", 'rt') as f:
    s_4v5f = parser.get_structure("4V5F", f)

m1c = s_1ctf[0]['A']
m4 = s_4v5f[0]
l12_4 = m4['DL']
efg_4 = m4['CY']

res_1c = [r for r in m1c.get_residues() if r.id[0] == ' ' and 'CA' in r]
res_4l = [r for r in l12_4.get_residues() if r.id[0] == ' ' and 'CA' in r]

# Sliding-window C-alpha structural alignment (gapless window over 1CTF 53..120 = 68 res)
best_aln = (999.0, None, None)
n_1c = len(res_1c)
for start in range(0, len(res_4l) - n_1c + 1):
    sub_4l = res_4l[start:start + n_1c]
    sup = Superimposer()
    sup.set_atoms([r['CA'] for r in sub_4l], [r['CA'] for r in res_1c])
    if sup.rms < best_aln[0]:
        best_aln = (sup.rms, start, sub_4l)

# Also test shorter core window (res 55..118, 64 res) in case N/C termini differ by 1-2 res or a 1-res indel
print(f"Gapless 68-res structural alignment: best RMSD = {best_aln[0]:.3f} A, starting at 4V5F DL res {best_aln[2][0].id[1]} (offset = {best_aln[2][0].id[1] - res_1c[0].id[1]:+d})")

# Also check core helix alpha4-alpha5 (1CTF 61..92 = 32 res) to verify no indel!
res_core = [r for r in res_1c if 61 <= r.id[1] <= 92]
best_core = (999.0, None, None)
for start in range(0, len(res_4l) - len(res_core) + 1):
    sub = res_4l[start:start + len(res_core)]
    sup = Superimposer()
    sup.set_atoms([r['CA'] for r in sub], [r['CA'] for r in res_core])
    if sup.rms < best_core[0]:
        best_core = (sup.rms, start, sub)
print(f"Core alpha4-alpha5 (1CTF 61-92, 32 res) structural alignment: best RMSD = {best_core[0]:.3f} A, 1CTF:61 -> 4V5F DL:{best_core[2][0].id[1]} (offset = {best_core[2][0].id[1] - 61:+d})")

# Apply exact optimal transform (fit on all 68 res if RMSD < 2.0 else core)
use_res1, use_res4 = (res_1c, best_aln[2]) if best_aln[0] < 2.2 else (res_core, best_core[2])
sup_final = Superimposer()
sup_final.set_atoms([r['CA'] for r in use_res4], [r['CA'] for r in use_res1])
sup_final.apply(list(m1c.get_atoms()))
print(f"Applied final superposition (RMSD = {sup_final.rms:.3f} A over {len(use_res1)} CA atoms)")

# Map every 1CTF residue to nearest 4V5F DL CA
print("\nKey 1CTF residues mapped to 4V5F DL and distances to EF-G G' domain (res 155-265):")
efg_gprime = [r for r in efg_4.get_residues() if r.id[0] == ' ' and 155 <= r.id[1] <= 265]
acidic_gprime = [r for r in efg_gprime if r.get_resname().strip() in ('ASP', 'GLU')]

for rnum in [61, 65, 67, 70, 73, 77, 80, 81, 84, 85]:
    r1 = m1c[(' ', rnum, ' ')]
    # nearest 4V5F DL CA
    nearest_dl = min(res_4l, key=lambda r: np.linalg.norm(r['CA'].get_coord() - r1['CA'].get_coord()))
    d_dl = float(np.linalg.norm(nearest_dl['CA'].get_coord() - r1['CA'].get_coord()))
    # nearest EF-G G' heavy atom
    best_all = (999.0, "", "")
    best_acid = (999.0, "", "")
    for r2 in efg_gprime:
        is_ac = r2.get_resname().strip() in ('ASP', 'GLU')
        for a1 in r1.get_atoms():
            if a1.element == 'H': continue
            for a2 in r2.get_atoms():
                if a2.element == 'H': continue
                d = float(np.linalg.norm(a1.get_coord() - a2.get_coord()))
                if d < best_all[0]:
                    best_all = (d, a1.get_name(), f"{r2.get_resname()}{r2.id[1]}:{a2.get_name()}")
                if is_ac and a2.get_name() in ('OD1','OD2','OE1','OE2') and d < best_acid[0]:
                    best_acid = (d, a1.get_name(), f"{r2.get_resname()}{r2.id[1]}:{a2.get_name()}")
    print(f"  1CTF {r1.get_resname()}{rnum:3d} -> 4V5F DL:{nearest_dl.id[1]:3d} (dCA={d_dl:.2f}A) | min EF-G G'={best_all[0]:.2f}A ({best_all[1]}->{best_all[2]}) | min acidic O={best_acid[0]:.2f}A ({best_acid[1]}->{best_acid[2]})")

# Print all EF-G G' acidic residues within 12 A of bL12 CTD alpha4/alpha5
print("\nEF-G G' acidic patch residues within 10 A of superposed 1CTF bL12 CTD:")
for r2 in acidic_gprime:
    best = (999.0, "", "")
    for r1 in res_1c:
        for a1 in r1.get_atoms():
            if a1.element == 'H': continue
            for a2 in r2.get_atoms():
                if a2.get_name() not in ('OD1','OD2','OE1','OE2'): continue
                d = float(np.linalg.norm(a1.get_coord() - a2.get_coord()))
                if d < best[0]:
                    best = (d, f"{r1.get_resname()}{r1.id[1]}:{a1.get_name()}", a2.get_name())
    if best[0] < 10.0:
        print(f"  EF-G {r2.get_resname()}{r2.id[1]:3d}:{best[2]} <-> bL12 {best[1]} = {best[0]:.2f} A")

# Overwrite compact bL12+EF-G PDB with the CORRECTLY superposed 1.7 A 1CTF!
bl12_efg_pdb = f"{STRUCTS}/e6_bl12_1ctf_efg_4v5f.pdb"
lines = []
idx = 1
for ch_out, res_iter in [('L', res_1c), ('G', efg_gprime)]:
    for r in res_iter:
        rn = r.get_resname().strip()
        for a in r.get_atoms():
            if a.element == 'H': continue
            x, y, z = a.get_coord()
            an = a.get_name()
            afmt = f" {an:<3s}" if len(an) < 4 else f"{an:<4s}"
            lines.append(f"ATOM  {idx:5d} {afmt} {rn:>3s} {ch_out}{r.id[1]:4d}    {x:8.3f}{y:8.3f}{z:8.3f}  1.00 20.00          {a.element:>2s}\n")
            idx += 1
    lines.append("TER\n")
lines.append("END\n")
with open(bl12_efg_pdb, 'w') as f:
    f.writelines(lines)
print(f"Saved accurately aligned {bl12_efg_pdb} (RMSD={sup_final.rms:.3f} A)!")

# ==============================================================================
# PART 2: CHIMERAX ROTAMER MUTAGENESIS FOR ALL THREE E6 SYSTEMS:
#   E6-A: bL12 A61K/K65A + L80M/K81M + K84A/D85K
#   E6-B: Bridge B8 bL19 R62Y + uL14 D80Y (exhaustive pi-pi rotamer sweep!)
#   E6-C: Bridge B1c uS19 P42E (+/- bL31 F60)
# ==============================================================================
cx_script = f"""
import numpy as np
from chimerax.core.commands import run

STRUCTS = "{STRUCTS}"
lib = session.rotamers.library('Dunbrack')

print("\\n======================================================================")
print("E6-A: bL12 HELICAL-TURN EPISTASIS MUTAGENESIS (1CTF on 4V5F EF-G G')")
print("======================================================================")
# WT bL12 basic residues to EF-G acidic patch
run(session, "close all")
m = run(session, f"open {{STRUCTS}}/e6_bl12_1ctf_efg_4v5f.pdb")[0]
g_acid = [a for r in m.residues if r.chain_id == 'G' and r.name in ('ASP','GLU') for a in r.atoms if a.name in ('OD1','OD2','OE1','OE2')]
print("WT bL12 basic sidechains -> nearest EF-G G' acidic carboxylate O:")
for rn, an in [(65,'NZ'), (70,'NZ'), (73,'NH1'), (81,'NZ'), (84,'NZ')]:
    res = [r for r in m.residues if r.chain_id == 'L' and r.number == rn][0]
    at = res.find_atom(an)
    da, aa = min((float(np.linalg.norm(at.coord - a.coord)), f"{{a.residue.name}}{{a.residue.number}}:{{a.name}}") for a in g_acid)
    print(f"  WT bL12 {{res.name}}{{rn}}:{{an}} -> {{aa}} = {{da:.2f}} A")

# Single mutant A61K with WT K65 present vs compensated A61K + K65A!
r61 = [r for r in m.residues if r.chain_id == 'L' and r.number == 61][0]
rparams_k61 = lib.rotamer_params('LYS', r61.phi, r61.psi)
n_wt_free6 = 0; n_wt_free4 = 0; best_wt = (999, 999, 0, 0.0, 0.0, "")
for idx, rp in enumerate(rparams_k61, 1):
    run(session, f"swapaa /L:61 LYS criteria {{idx}} rotLib Dunbrack log false")
    cl6 = run(session, "clashes /L:61 overlapCutoff 0.6 hbondAllowance 0.4 log false")
    cl4 = run(session, "clashes /L:61 overlapCutoff 0.4 hbondAllowance 0.4 log false")
    n6 = len(cl6) if cl6 else 0
    n4 = len(cl4) if cl4 else 0
    if n6 == 0: n_wt_free6 += 1
    if n4 == 0: n_wt_free4 += 1
    r61m = [r for r in m.residues if r.chain_id == 'L' and r.number == 61][0]
    r65m = [r for r in m.residues if r.chain_id == 'L' and r.number == 65][0]
    d_nz = float(np.linalg.norm(r61m.find_atom('NZ').coord - r65m.find_atom('NZ').coord))
    if (n6, n4, -rp.p) < (best_wt[0], best_wt[1], -best_wt[3]):
        best_wt = (n6, n4, idx, rp.p, d_nz, "WT_K65")
print(f"Single mutant A61K WITH WT K65 ({{len(rparams_k61)}} rotamers): {{n_wt_free6}}/{{len(rparams_k61)}} clash-free (>0.6A), {{n_wt_free4}}/{{len(rparams_k61)}} (>0.4A) | best Rot #{{best_wt[2]}} (p={{best_wt[3]:.3f}}): cl>0.6={{best_wt[0]}}, cl>0.4={{best_wt[1]}}, K61:NZ...K65:NZ={{best_wt[4]:.2f}} A")

run(session, "swapaa /L:65 ALA criteria c rotLib Dunbrack log false")
n_comp_free6 = 0; n_comp_free4 = 0; best_comp = (999, 999, 999.0, 0, 0.0, "")
for idx, rp in enumerate(rparams_k61, 1):
    run(session, f"swapaa /L:61 LYS criteria {{idx}} rotLib Dunbrack log false")
    cl6 = run(session, "clashes /L:61 overlapCutoff 0.6 hbondAllowance 0.4 log false")
    cl4 = run(session, "clashes /L:61 overlapCutoff 0.4 hbondAllowance 0.4 log false")
    n6 = len(cl6) if cl6 else 0
    n4 = len(cl4) if cl4 else 0
    if n6 == 0: n_comp_free6 += 1
    if n4 == 0: n_comp_free4 += 1
    r61m = [r for r in m.residues if r.chain_id == 'L' and r.number == 61][0]
    d_acid, a_acid = min((float(np.linalg.norm(r61m.find_atom('NZ').coord - a.coord)), f"{{a.residue.name}}{{a.residue.number}}:{{a.name}}") for a in g_acid)
    if (n6, n4, d_acid) < (best_comp[0], best_comp[1], best_comp[2]):
        best_comp = (n6, n4, d_acid, idx, rp.p, a_acid)
print(f"Compensated A61K + K65A ({{len(rparams_k61)}} rotamers): {{n_comp_free6}}/{{len(rparams_k61)}} clash-free (>0.6A), {{n_comp_free4}}/{{len(rparams_k61)}} (>0.4A) | best Rot #{{best_comp[3]}} (p={{best_comp[4]:.3f}}): cl>0.6={{best_comp[0]}}, cl>0.4={{best_comp[1]}}, K61:NZ -> EF-G {{best_comp[5]}} = {{best_comp[2]:.2f}} A")

# Compensated mutant A61K+K65A+L80M+K81M
run(session, "close all")
m = run(session, f"open {{STRUCTS}}/e6_bl12_1ctf_efg_4v5f.pdb")[0]
run(session, "swapaa /L:65 ALA criteria c rotLib Dunbrack log false")
run(session, f"swapaa /L:61 LYS criteria {{best_comp[3]}} rotLib Dunbrack log false")
run(session, "swapaa /L:80 MET criteria c rotLib Dunbrack log false")
run(session, "swapaa /L:81 MET criteria c rotLib Dunbrack log false")
cl_all6 = run(session, "clashes /L:61,65,80,81 restrict /L overlapCutoff 0.6 hbondAllowance 0.4 log false")
cl_all4 = run(session, "clashes /L:61,65,80,81 restrict /L overlapCutoff 0.4 hbondAllowance 0.4 log false")
print(f"Compensated mutant A61K+K65A+L80M+K81M (intra-bL12): cl>0.6={{len(cl_all6) if cl_all6 else 0}}, cl>0.4={{len(cl_all4) if cl_all4 else 0}}")
r80m = [r for r in m.residues if r.chain_id == 'L' and r.number == 80][0]
r81m = [r for r in m.residues if r.chain_id == 'L' and r.number == 81][0]
g_atoms = [a for r in m.residues if r.chain_id == 'G' for a in r.atoms]
for rm in (r80m, r81m):
    sd = rm.find_atom('SD')
    ce = rm.find_atom('CE')
    d_sd, a_sd = min((float(np.linalg.norm(sd.coord - a.coord)), f"{{a.residue.name}}{{a.residue.number}}:{{a.name}}") for a in g_atoms)
    d_ce, a_ce = min((float(np.linalg.norm(ce.coord - a.coord)), f"{{a.residue.name}}{{a.residue.number}}:{{a.name}}") for a in g_atoms)
    print(f"  Mutant bL12 MET{{rm.number}}: SD -> EF-G {{a_sd}} ({{d_sd:.2f}} A), CE -> EF-G {{a_ce}} ({{d_ce:.2f}} A)")
print(f"  Mutant M80:SD ... M81:SD = {{float(np.linalg.norm(r80m.find_atom('SD').coord - r81m.find_atom('SD').coord)):.2f}} A")
run(session, f"save {{STRUCTS}}/e6_bl12_mut_A61K_K65A_L80M_K81M.pdb models #1")

print("\\n======================================================================")
print("E6-B: CHLAMYDIOTA BRIDGE B8 (bL19 R62Y + uL14 D80Y) PI-PI ROTAMER SWEEP")
print("======================================================================")
run(session, "close all")
m = run(session, f"open {{STRUCTS}}/e6_bridge_b8_wt.pdb")[0]
r62_wt = [r for r in m.residues if r.chain_id == 'O' and r.number == 62][0]
r80_wt = [r for r in m.residues if r.chain_id == 'J' and r.number == 80][0]
rp_62 = lib.rotamer_params('TYR', r62_wt.phi, r62_wt.psi)
rp_80 = lib.rotamer_params('TYR', r80_wt.phi, r80_wt.psi)
print(f"Dunbrack TYR rotamers: bL19 R62Y = {{len(rp_62)}} (phi={{r62_wt.phi:.1f}},psi={{r62_wt.psi:.1f}}), uL14 D80Y = {{len(rp_80)}} (phi={{r80_wt.phi:.1f}},psi={{r80_wt.psi:.1f}}) -> {{len(rp_62)*len(rp_80)}} pairs")

ring_names = ['CG', 'CD1', 'CD2', 'CE1', 'CE2', 'CZ']
def ring_geom(res):
    pts = np.array([res.find_atom(a).coord for a in ring_names])
    ctr = pts.mean(axis=0)
    _, _, vh = np.linalg.svd(pts - ctr)
    nrm = vh[-1] / np.linalg.norm(vh[-1])
    return ctr, nrm, pts

# Single-mutant intermediates
for label, ch, rnum in [("Single bL19 R62Y (with WT uL14 D80)", 'O', 62), ("Single uL14 D80Y (with WT bL19 R62)", 'J', 80)]:
    run(session, "close all")
    m = run(session, f"open {{STRUCTS}}/e6_bridge_b8_wt.pdb")[0]
    run(session, f"swapaa /{{ch}}:{{rnum}} TYR criteria c rotLib Dunbrack log false")
    cl6 = run(session, f"clashes /{{ch}}:{{rnum}} overlapCutoff 0.6 hbondAllowance 0.4 log false")
    cl4 = run(session, f"clashes /{{ch}}:{{rnum}} overlapCutoff 0.4 hbondAllowance 0.4 log false")
    print(f"  {{label}}: cl>0.6={{len(cl6) if cl6 else 0}}, cl>0.4={{len(cl4) if cl4 else 0}}")

# Exhaustive pair sweep for R62Y + D80Y (in-place, super fast!)
run(session, "close all")
m = run(session, f"open {{STRUCTS}}/e6_bridge_b8_wt.pdb")[0]
pair_results = []
for i, p62 in enumerate(rp_62, 1):
    run(session, f"swapaa /O:62 TYR criteria {{i}} rotLib Dunbrack log false")
    for j, p80 in enumerate(rp_80, 1):
        run(session, f"swapaa /J:80 TYR criteria {{j}} rotLib Dunbrack log false")
        cl6 = run(session, "clashes /O:62 /J:80 overlapCutoff 0.6 hbondAllowance 0.4 log false")
        cl4 = run(session, "clashes /O:62 /J:80 overlapCutoff 0.4 hbondAllowance 0.4 log false")
        n6 = len(cl6) if cl6 else 0
        n4 = len(cl4) if cl4 else 0
        r62 = [r for r in m.residues if r.chain_id == 'O' and r.number == 62][0]
        r80 = [r for r in m.residues if r.chain_id == 'J' and r.number == 80][0]
        c1, n1, pt1 = ring_geom(r62)
        c2, n2, pt2 = ring_geom(r80)
        dv = c2 - c1
        d_ctr = float(np.linalg.norm(dv))
        ang = float(np.degrees(np.arccos(np.clip(abs(np.dot(n1, n2)), 0.0, 1.0))))
        d_perp = abs(float(np.dot(dv, n1)))
        d_lat = float(np.sqrt(max(0.0, d_ctr**2 - d_perp**2)))
        min_ring = float(np.min(np.linalg.norm(pt1[:,None,:] - pt2[None,:,:], axis=-1)))
        oh_d = float(np.linalg.norm(r62.find_atom('OH').coord - r80.find_atom('OH').coord))
        pair_results.append((n6, n4, d_ctr, ang, d_perp, d_lat, min_ring, oh_d, 0, p62.p, p80.p, i, j))

pair_results.sort(key=lambda x: (x[0], x[1], x[2]))
print("Top 12 R62Y + D80Y rotamer pairs (sorted by clashes, then centroid distance):")
for x in pair_results[:12]:
    print(f"  Y62#{{x[11]:2d}}(p={{x[9]:.2f}}) + Y80#{{x[12]:2d}}(p={{x[10]:.2f}}): cl>0.6={{x[0]:2d}}, cl>0.4={{x[1]:2d}} | d_ctr={{x[2]:.2f}}A, angle={{x[3]:4.1f}}deg, d_perp={{x[4]:.2f}}A, d_lat={{x[5]:.2f}}A, min_atom={{x[6]:.2f}}A, OH-OH={{x[7]:.2f}}A, hb={{x[8]}}")

best_b8 = pair_results[0]
run(session, "close all")
m = run(session, f"open {{STRUCTS}}/e6_bridge_b8_wt.pdb")[0]
run(session, f"swapaa /O:62 TYR criteria {{best_b8[11]}} rotLib Dunbrack log true")
run(session, f"swapaa /J:80 TYR criteria {{best_b8[12]}} rotLib Dunbrack log true")
run(session, "hbonds /O:62 /J:80 log true")
run(session, "clashes /O:62 /J:80 overlapCutoff 0.4 hbondAllowance 0.4 log true")
run(session, f"save {{STRUCTS}}/e6_bridge_b8_Y62_Y80.pdb models #1")
print(f"--> Saved best Bridge B8 Y62-Y80 pair (Y62#{{best_b8[11]}} + Y80#{{best_b8[12]}}) to {{STRUCTS}}/e6_bridge_b8_Y62_Y80.pdb")

print("\\n======================================================================")
print("E6-C: CALDISERICOTA BRIDGE B1c (uS19 P42E +/- bL31 F60) ROTAMER SWEEP")
print("======================================================================")
for tag, pdb_in, pdb_out in [
    ("WITH bL31 (WT intact bridge)", "e6_bridge_b1c_wt.pdb", "e6_bridge_b1c_P42E_with_bL31.pdb"),
    ("WITHOUT bL31 (Caldisericota bL31-loss)", "e6_bridge_b1c_nobL31.pdb", "e6_bridge_b1c_P42E_nobL31.pdb")
]:
    run(session, "close all")
    m = run(session, f"open {{STRUCTS}}/{{pdb_in}}")[0]
    r42_wt = [r for r in m.residues if r.chain_id == 'S' and r.number == 42][0]
    rp_e42 = lib.rotamer_params('GLU', r42_wt.phi, r42_wt.psi)
    print(f"\\n--- {{tag}} ({{len(rp_e42)}} Dunbrack GLU rotamers; phi={{r42_wt.phi:.1f}},psi={{r42_wt.psi:.1f}}) ---")
    res_list = []
    for idx, rp in enumerate(rp_e42, 1):
        run(session, f"swapaa /S:42 GLU criteria {{idx}} rotLib Dunbrack log false")
        cl6 = run(session, "clashes /S:42 overlapCutoff 0.6 hbondAllowance 0.4 log false")
        cl4 = run(session, "clashes /S:42 overlapCutoff 0.4 hbondAllowance 0.4 log false")
        n6 = len(cl6) if cl6 else 0
        n4 = len(cl4) if cl4 else 0
        r42 = [r for r in m.residues if r.chain_id == 'S' and r.number == 42][0]
        n4_bl31 = 0
        n6_bl31 = 0
        d_f60 = 999.0
        if '4' in [c.chain_id for c in m.chains]:
            cl_b4 = run(session, "clashes /S:42 restrict /4 overlapCutoff 0.4 hbondAllowance 0.4 log false")
            cl_b6 = run(session, "clashes /S:42 restrict /4 overlapCutoff 0.6 hbondAllowance 0.4 log false")
            n4_bl31 = len(cl_b4) if cl_b4 else 0
            n6_bl31 = len(cl_b6) if cl_b6 else 0
            f60 = [r for r in m.residues if r.chain_id == '4' and r.number == 60][0]
            e_sc = [a for a in r42.atoms if a.name in ('CG','CD','OE1','OE2')]
            f_sc = [a for a in f60.atoms if a.name in ('CG','CD1','CD2','CE1','CE2','CZ')]
            d_f60 = min(float(np.linalg.norm(a1.coord - a2.coord)) for a1 in e_sc for a2 in f_sc)
        hb = run(session, "hbonds /S:42 log false")
        nhb = len(hb) if hb else 0
        res_list.append((n6, n4, -rp.p, n6_bl31, n4_bl31, d_f60, nhb, rp.p, idx))
    n_cl6_b = sum(1 for x in res_list if x[3] > 0)
    n_cl4_b = sum(1 for x in res_list if x[4] > 0)
    n_cl6_all = sum(1 for x in res_list if x[0] > 0)
    n_cl4_all = sum(1 for x in res_list if x[1] > 0)
    p_cl4_b = sum(x[7] for x in res_list if x[4] > 0)
    print(f"  Summary: {{n_cl6_all}}/{{len(res_list)}} rotamers severe clash (>0.6A); {{n_cl4_all}}/{{len(res_list)}} >0.4A | bL31 clashes: {{n_cl6_b}} severe, {{n_cl4_b}} >0.4A (prob mass = {{p_cl4_b:.3f}})")
    res_list.sort()
    for x in res_list[:5]:
        print(f"    Rot #{{x[8]:2d}} (p={{x[7]:.3f}}): cl>0.6={{x[0]:2d}}, cl>0.4={{x[1]:2d}}, bL31_cl6/4={{x[3]}}/{{x[4]}}, min_to_F60={{x[5]:.2f}}A, hb={{x[6]}}")
    rot1 = [x for x in res_list if x[8] == 1][0]
    print(f"    Top-probability Dunbrack Rot #1 (p={{rot1[7]:.3f}}): cl>0.6={{rot1[0]:2d}}, cl>0.4={{rot1[1]:2d}}, bL31_cl6/4={{rot1[3]}}/{{rot1[4]}}, min_to_F60={{rot1[5]:.2f}}A, hb={{rot1[6]}}")
    # Also find worst bL31-clashing high-prob rotamer for visualization
    save_idx = rot1[8] if 'WITH bL31' in tag else res_list[0][8]
    if 'WITH bL31' in tag and rot1[4] == 0:
        # pick highest-probability rotamer that clashes with bL31 to show steric exclusion!
        cl_bl31_rots = sorted([x for x in res_list if x[4] > 0], key=lambda x: -x[7])
        if cl_bl31_rots:
            save_idx = cl_bl31_rots[0][8]
            print(f"    Highest-probability bL31-clashing Rot #{{save_idx}} (p={{cl_bl31_rots[0][7]:.3f}}): bL31_cl6/4={{cl_bl31_rots[0][3]}}/{{cl_bl31_rots[0][4]}}, min_to_F60={{cl_bl31_rots[0][5]:.2f}}A")
    run(session, "close all")
    m = run(session, f"open {{STRUCTS}}/{{pdb_in}}")[0]
    run(session, f"swapaa /S:42 GLU criteria {{save_idx}} rotLib Dunbrack log true")
    if 'WITHOUT' in tag:
        run(session, "hbonds /S:42 log true")
    else:
        run(session, "clashes /S:42 restrict /4 overlapCutoff 0.4 hbondAllowance 0.4 log true")
    run(session, f"save {{STRUCTS}}/{{pdb_out}} models #1")
    print(f"  --> Saved Rot #{{save_idx}} to {{STRUCTS}}/{{pdb_out}}")
"""

with open("/tmp/e6_mut_sweep.py", "w") as f:
    f.write(cx_script)

print("\nRunning ChimeraX rotamer sweeps for E6-A, E6-B, E6-C...")
res = subprocess.run(["/usr/bin/chimerax", "--nogui", "--offscreen", "--exit", "--cmd", "runscript /tmp/e6_mut_sweep.py"], capture_output=True, text=True)
print(res.stdout)
if res.stderr:
    print("E6 CX STDERR:", res.stderr[:1000])
