import gzip, os, subprocess
import numpy as np
from Bio.PDB.MMCIFParser import MMCIFParser

REFS = "/home/fred/ncaa_screen/ribosome/refs"
OUT = "/home/fred/ncaa_screen/research/track_e_3d_modeling/structures"

def run_cx(cmd_str, label):
    print(f"\n================ CHIMERAX: {label} ================")
    res = subprocess.run(["/usr/bin/chimerax", "--nogui", "--offscreen", "--cmd", cmd_str + "; exit"],
                         capture_output=True, text=True, timeout=30)
    for line in res.stdout.splitlines():
        if any(k in line for k in ["Distance", "H-bonds", "clashes", "overlap", "Using", "Applying", "/A", "/B", "/0", "No clashes", "No H-bonds", "rotamer", "donor", "acceptor", "-->", "atom1"]):
            print(" ", line)
    if res.returncode != 0:
        print("  ERR:", res.stderr[:300])

# 1. WT C-G
run_cx(f"open {OUT}/e4_ptc_wt_CG.pdb; distance /A:2507@O2 /A:2553@N2; hbonds /A:2507,2582 restrict /A:2553,2507,2582 log true; clashes /A:2507,2582 overlapCutoff 0.4 hbondAllowance 0.4 log true", "WT C2507-G2582")

# 2. WC U-A
run_cx(f"open {OUT}/e4_ptc_wt_CG.pdb; swapna /A:2507 U preserve true; swapna /A:2582 A preserve true; distance /A:2507@O2 /A:2553@N2; distance /A:2507@N3 /A:2582@N1; distance /A:2507@O4 /A:2582@N6; hbonds /A:2507,2582 restrict /A:2553,2507,2582 log true; clashes /A:2507,2582 overlapCutoff 0.4 hbondAllowance 0.4 log true; save {OUT}/e4_cx_mut_UA.pdb models #1", "WC U2507-A2582")

# 3. WC G-C (with preserve true AND with rigid WC pairing!)
run_cx(f"open {OUT}/e4_ptc_wt_CG.pdb; swapna /A:2507 G preserve true; swapna /A:2582 C preserve true; distance /A:2507@N2 /A:2553@N2; distance /A:2507@N3 /A:2553@N2; distance /A:2507@N2 /A:2553@N3; distance /A:2507@N2 /A:2553@O2'; distance /A:2582@O2 /A:2553@N2; distance /A:2507@N2 /A:2582@O2; distance /A:2507@N1 /A:2582@N3; distance /A:2507@O6 /A:2582@N4; hbonds /A:2507,2582 restrict /A:2553,2507,2582 log true; clashes /A:2507,2582 overlapCutoff 0.4 hbondAllowance 0.4 log true; clashes /A:2507,2582 overlapCutoff 0.0 hbondAllowance 0.0 log true; save {OUT}/e4_cx_mut_GC.pdb models #1", "WC G2507-C2582")

# 4. 1VQN uL3 W242E & K226H
run_cx(f"open {OUT}/e4_1vqn_ul3_ptc.pdb; distance /B:242@CH2 /0:2539@O2; distance /B:226@NZ /0:2617@OP1; distance /B:226@NZ /0:2616@OP1; swapaa /B:242 GLU criteria c preserve false log true; clashes /B:242 overlapCutoff 0.6 log true; distance /B:242@OE1 /0:2539@O2; distance /B:242@OE2 /0:2539@O2; swapaa /B:226 HIS criteria c preserve false log true; clashes /B:226 overlapCutoff 0.6 log true; distance /B:226@NE2 /0:2617@OP1; distance /B:226@ND1 /0:2617@OP1; distance /B:226@NE2 /0:2616@OP1; save {OUT}/e4_cx_1vqn_ul3_mut.pdb models #1", "1VQN uL3 W242E + K226H")

# 5. Quantitative H-atom clash analysis of WC G2507-C2582 vs WT C2507-G2582 vs WC U2507-A2582, PLUS native sheared G.A search in 7K00
parser = MMCIFParser(QUIET=True)
with gzip.open(f"{REFS}/7K00.cif.gz", 'rt') as f:
    s7 = parser.get_structure("7K00", f)
c23_7 = s7[0]['a']

def get_res(chain, num):
    for r in chain.get_residues():
        if r.id[1] == num and (r.id[0] == ' ' or r.id[0].startswith('H_')):
            if r.get_resname().strip() not in ('HOH','MG','K','NA','ZN','CD','SR','SPD','PUT','MPD'):
                return r
    return None

r2507 = get_res(c23_7, 2507)
r2582 = get_res(c23_7, 2582)
r2553 = get_res(c23_7, 2553)

# Inspect exact geometry of ChimeraX swapna WC G-C (e4_cx_mut_GC.pdb) including trigonal-planar H21/H22 on G2507:N2 and G2553:N2!
from Bio.PDB import PDBParser
pp = PDBParser(QUIET=True)
sgc = pp.get_structure("GC", f"{OUT}/e4_cx_mut_GC.pdb")[0]['A']
g07 = sgc[(' ', 2507, ' ')]
c82 = sgc[(' ', 2582, ' ')]
g53 = sgc[(' ', 2553, ' ')]

def calc_nh2_hydrogens(g_res):
    """Compute ideal trigonal-planar H21 (WC-facing, cis to N1) and H22 (minor-groove-facing, cis to N3) on Guanine N2 (bond length 1.01 A)."""
    c2 = g_res['C2'].get_coord()
    n2 = g_res['N2'].get_coord()
    n1 = g_res['N1'].get_coord()
    n3 = g_res['N3'].get_coord()
    # bond vector C2->N2
    u = n2 - c2; u = u / np.linalg.norm(u)
    # base normal
    v1 = n1 - c2; v3 = n3 - c2
    nrm = np.cross(v1, v3); nrm = nrm / np.linalg.norm(nrm)
    # in-plane perpendicular pointing toward N1 vs N3
    p_n1 = v1 - np.dot(v1, u) * u; p_n1 = p_n1 / np.linalg.norm(p_n1)
    p_n3 = -p_n1
    # 120 deg from C2-N2 -> 0.5*u + (sqrt(3)/2)*p
    h21 = n2 + 1.01 * (0.5 * u + (np.sqrt(3)/2) * p_n1) # WC face
    h22 = n2 + 1.01 * (0.5 * u + (np.sqrt(3)/2) * p_n3) # minor-groove face
    return h21, h22

g07_h21, g07_h22 = calc_nh2_hydrogens(g07)
g53_h21, g53_h22 = calc_nh2_hydrogens(g53)
print("\n=== EXPLICIT HYDROGEN STERIC/ELECTROSTATIC ANALYSIS: WC G2507-C2582 vs G2553 ===")
print(f"  G2507:N2  ... G2553:N2  = {np.linalg.norm(g07['N2'].get_coord() - g53['N2'].get_coord()):.3f} A")
print(f"  G2507:H22 ... G2553:H22 = {np.linalg.norm(g07_h22 - g53_h22):.3f} A  (VdW sum 2*1.20 = 2.40 A!)")
print(f"  G2507:H22 ... G2553:H21 = {np.linalg.norm(g07_h22 - g53_h21):.3f} A")
print(f"  G2507:H21 ... G2553:H22 = {np.linalg.norm(g07_h21 - g53_h22):.3f} A")
print(f"  G2507:H22 ... G2553:N2  = {np.linalg.norm(g07_h22 - g53['N2'].get_coord()):.3f} A  (VdW sum = 2.75 A)")
print(f"  G2507:N2  ... G2553:H22 = {np.linalg.norm(g07['N2'].get_coord() - g53_h22):.3f} A")
print(f"  G2507:H22 ... G2553:N3  = {np.linalg.norm(g07_h22 - g53['N3'].get_coord()):.3f} A")
print(f"  G2507:N3  ... G2553:H22 = {np.linalg.norm(g07['N3'].get_coord() - g53_h22):.3f} A  (angle N2-H22...N3 = {np.degrees(np.arccos(np.clip(np.dot((g53['N2'].get_coord()-g53_h22)/np.linalg.norm(g53['N2'].get_coord()-g53_h22), (g07['N3'].get_coord()-g53_h22)/np.linalg.norm(g07['N3'].get_coord()-g53_h22)),-1,1))):.1f} deg)")
print(f"  G2507:N2  ... G2553:C2  = {np.linalg.norm(g07['N2'].get_coord() - g53['C2'].get_coord()):.3f} A")
g53_o2p = g53["O2'"].get_coord()
print(f"  G2507:N2  ... G2553:O2' = {np.linalg.norm(g07['N2'].get_coord() - g53_o2p):.3f} A")
print(f"  C2582:O2  ... G2553:O2' = {np.linalg.norm(c82['O2'].get_coord() - g53_o2p):.3f} A")
print(f"  C2582:O2  ... G2553:N2  = {np.linalg.norm(c82['O2'].get_coord() - g53['N2'].get_coord()):.3f} A")
print(f"  G2507:N2  ... C2582:O2  = {np.linalg.norm(g07['N2'].get_coord() - c82['O2'].get_coord()):.3f} A (WC)")
print(f"  G2507:N1  ... C2582:N3  = {np.linalg.norm(g07['N1'].get_coord() - c82['N3'].get_coord()):.3f} A (WC)")
print(f"  G2507:O6  ... C2582:N4  = {np.linalg.norm(g07['O6'].get_coord() - c82['N4'].get_coord()):.3f} A (WC)")

# Check WT C2507:O2 ... G2553:H22 angle & distance for comparison!
swt = pp.get_structure("WT", f"{OUT}/e4_ptc_wt_CG.pdb")[0]['A']
wt_c07 = swt[(' ', 2507, ' ')]
wt_g53 = swt[(' ', 2553, ' ')]
w53_h21, w53_h22 = calc_nh2_hydrogens(wt_g53)
ang_wt = np.degrees(np.arccos(np.clip(np.dot((wt_g53['N2'].get_coord()-w53_h22)/np.linalg.norm(wt_g53['N2'].get_coord()-w53_h22), (wt_c07['O2'].get_coord()-w53_h22)/np.linalg.norm(wt_c07['O2'].get_coord()-w53_h22)),-1,1)))
print(f"\n=== WT C2507-G2582 H-BOND GEOMETRY ===")
print(f"  C2507:O2  ... G2553:N2  = {np.linalg.norm(wt_c07['O2'].get_coord() - wt_g53['N2'].get_coord()):.3f} A")
print(f"  C2507:O2  ... G2553:H22 = {np.linalg.norm(wt_c07['O2'].get_coord() - w53_h22):.3f} A, angle N2-H22...O2 = {ang_wt:.1f} deg")

sua = pp.get_structure("UA", f"{OUT}/e4_cx_mut_UA.pdb")[0]['A']
ua_u07 = sua[(' ', 2507, ' ')]
ua_g53 = sua[(' ', 2553, ' ')]
u53_h21, u53_h22 = calc_nh2_hydrogens(ua_g53)
ang_ua = np.degrees(np.arccos(np.clip(np.dot((ua_g53['N2'].get_coord()-u53_h22)/np.linalg.norm(ua_g53['N2'].get_coord()-u53_h22), (ua_u07['O2'].get_coord()-u53_h22)/np.linalg.norm(ua_u07['O2'].get_coord()-u53_h22)),-1,1)))
print(f"\n=== WC U2507-A2582 H-BOND GEOMETRY ===")
print(f"  U2507:O2  ... G2553:N2  = {np.linalg.norm(ua_u07['O2'].get_coord() - ua_g53['N2'].get_coord()):.3f} A")
print(f"  U2507:O2  ... G2553:H22 = {np.linalg.norm(ua_u07['O2'].get_coord() - u53_h22):.3f} A, angle N2-H22...O2 = {ang_ua:.1f} deg")

# 6. Native sheared G.A search in 7K00 23S
sugar_phos = {"P", "OP1", "OP2", "OP3", "O5'", "C5'", "C4'", "O4'", "C3'", "O3'", "C2'", "O2'", "C1'", "CM2"}
def base_atoms(res):
    return [a for a in res.get_atoms() if a.element != 'H' and a.get_name() not in sugar_phos]
def vdw_radius(e):
    return {'C': 1.70, 'N': 1.55, 'O': 1.52, 'P': 1.80, 'S': 1.80}.get(e, 1.70)

env_atoms = []
for r in c23_7.get_residues():
    if r.id[1] in (2507, 2582): continue
    if r.get_resname().strip() in ('HOH','MG','K','NA','ZN','SPD','PUT','MPD'): continue
    if "C1'" in r and min(np.linalg.norm(r["C1'"].get_coord()-r2507["C1'"].get_coord()),
                           np.linalg.norm(r["C1'"].get_coord()-r2582["C1'"].get_coord())) < 14.0:
        for a in r.get_atoms():
            if a.element != 'H':
                env_atoms.append((a.get_coord(), vdw_radius(a.element), f"{r.get_resname().strip()}{r.id[1]}:{a.get_name()}"))
env_xyz = np.array([x[0] for x in env_atoms])
env_r = np.array([x[1] for x in env_atoms])

all_g = [r for r in c23_7.get_residues() if r.id[0]==' ' and r.get_resname().strip()=='G' and 'N2' in r and 'N3' in r and "C1'" in r and "C2'" in r and "O4'" in r and "C4'" in r]
all_a = [r for r in c23_7.get_residues() if r.id[0]==' ' and r.get_resname().strip()=='A' and 'N7' in r and 'N6' in r and "C1'" in r and "C2'" in r and "O4'" in r and "C4'" in r]
g_n2 = np.array([r['N2'].get_coord() for r in all_g])
a_n7 = np.array([r['N7'].get_coord() for r in all_a])

anchors = ["C1'", "C2'", "O4'", "C4'"]
Q = np.array([r2507[a].get_coord() for a in anchors] + [r2582[a].get_coord() for a in anchors])
Qc = Q.mean(axis=0)

results_ga = []
for i, rg in enumerate(all_g):
    dists = np.linalg.norm(a_n7 - g_n2[i], axis=1)
    for j in np.where(dists < 3.4)[0]:
        ra = all_a[j]
        d_n3_n6 = float(np.linalg.norm(rg['N3'].get_coord() - ra['N6'].get_coord()))
        if d_n3_n6 > 3.5: continue
        P = np.array([rg[a].get_coord() for a in anchors] + [ra[a].get_coord() for a in anchors])
        Pc = P.mean(axis=0)
        H = (P - Pc).T @ (Q - Qc)
        U, S, Vt = np.linalg.svd(H)
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0:
            Vt[-1, :] *= -1
            R = Vt.T @ U.T
        rmsd = float(np.sqrt(np.mean(np.sum((Qc + (P - Pc) @ R.T - Q)**2, axis=1))))
        n_cl4 = 0; n_cl6 = 0; max_ov = -9.0
        g_n2_new = Qc + R @ (rg['N2'].get_coord() - Pc)
        g_n3_new = Qc + R @ (rg['N3'].get_coord() - Pc)
        d_gn2_53n2 = float(np.linalg.norm(g_n2_new - r2553['N2'].get_coord()))
        d_gn3_53n2 = float(np.linalg.norm(g_n3_new - r2553['N2'].get_coord()))
        for rr in (rg, ra):
            for a in base_atoms(rr):
                p = Qc + R @ (a.get_coord() - Pc)
                dd = np.linalg.norm(env_xyz - p, axis=1)
                ovs = (vdw_radius(a.element) + env_r) - dd
                m = float(ovs.max())
                if m > max_ov: max_ov = m
                n_cl4 += int(np.sum(ovs > 0.40))
                n_cl6 += int(np.sum(ovs > 0.60))
        results_ga.append((n_cl6, n_cl4, max_ov, rmsd, rg.id[1], ra.id[1], d_gn2_53n2, d_gn3_53n2, float(dists[j]), d_n3_n6))

results_ga.sort()
print(f"\n=== Best-fitting native sheared G.A pairs in 7K00 PTC (out of {len(results_ga)}) ===")
for x in results_ga[:8]:
    print(f"  G{x[4]}..A{x[5]}: cl>0.6={x[0]:2d}, cl>0.4={x[1]:2d}, max_ov={x[2]:+.2f}A, ribose_RMSD={x[3]:.2f}A, G2507:N2-G2553:N2={x[6]:.2f}A, G2507:N3-G2553:N2={x[7]:.2f}A, N2-N7={x[8]:.2f}, N3-N6={x[9]:.2f}")
