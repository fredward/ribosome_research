#!/home/fred/ncaa_screen/venv/bin/python3
"""
Track E — Model E3 ([F1-1] 23S U2555C <-> Dual-Paralog RF1+RF2 Tyr244/Arg245 on PDB 6OG7)
Quantitative in-silico base mutation (U2555 -> C2555) + full RF2 pos244/pos245 rotamer/clash/H-bond sweep:
  - WT: U2555 + Tyr244 / Arg245
  - Uncompensated mutant: C2555 + Tyr244 / Arg245
  - Compensatory sweeps on C2555: Y244M, Y244H, Y244N, Y244L, Y244C, Y244K, R245K, Y244M+R245K, Y244H+R245K
Saves modeled PDBs (6OG7_wt.pdb, 6OG7_mut_c2555_y244m.pdb, 6OG7_mut_c2555_y244h.pdb) for ChimeraX rendering.
"""
import os, math, copy
import numpy as np
from Bio.PDB import PDBParser, PDBIO, Atom

STRUCT_DIR = "/home/fred/ncaa_screen/research/track_e_3d_modeling/structures"
VDW = {'C': 1.70, 'N': 1.55, 'O': 1.52, 'S': 1.80, 'P': 1.80}
POLAR = {'N', 'O', 'S'}

def nerf(a, b, c, bond_len, bond_angle_deg, torsion_deg):
    bc = c - b
    bc_u = bc / np.linalg.norm(bc)
    ba = a - b
    e2 = ba - np.dot(ba, bc_u) * bc_u
    e2 = e2 / np.linalg.norm(e2)
    e3 = np.cross(bc_u, e2)
    theta = math.radians(bond_angle_deg)
    tor = math.radians(torsion_deg)
    vec = (-math.cos(theta) * bc_u
           + math.sin(theta) * math.cos(tor) * e2
           + math.sin(theta) * math.sin(tor) * e3)
    return c + bond_len * vec

def build_sc(aa, N, CA, C, CB, chis):
    atoms = {'CB': (CB, 'C')}
    if aa == 'MET':
        c1, c2, c3 = chis
        CG = nerf(N, CA, CB, 1.525, 114.1, c1)
        SD = nerf(CA, CB, CG, 1.805, 112.7, c2)
        CE = nerf(CB, CG, SD, 1.791, 100.9, c3)
        atoms.update({'CG':(CG,'C'), 'SD':(SD,'S'), 'CE':(CE,'C')})
    elif aa == 'HIS':
        c1, c2 = chis
        CG  = nerf(N, CA, CB, 1.497, 113.8, c1)
        ND1 = nerf(CA, CB, CG, 1.378, 122.7, c2)
        CD2 = nerf(CA, CB, CG, 1.354, 131.2, c2 + 180.0)
        CE1 = nerf(CB, CG, ND1, 1.320, 109.2, 180.0)
        NE2 = nerf(CB, CG, CD2, 1.374, 107.2, 180.0)
        atoms.update({'CG':(CG,'C'), 'ND1':(ND1,'N'), 'CD2':(CD2,'C'), 'CE1':(CE1,'C'), 'NE2':(NE2,'N')})
    elif aa == 'ASN':
        c1, c2 = chis
        CG  = nerf(N, CA, CB, 1.516, 112.6, c1)
        OD1 = nerf(CA, CB, CG, 1.231, 120.8, c2)
        ND2 = nerf(CA, CB, CG, 1.328, 116.4, c2 + 180.0)
        atoms.update({'CG':(CG,'C'), 'OD1':(OD1,'O'), 'ND2':(ND2,'N')})
    elif aa == 'LEU':
        c1, c2 = chis
        CG  = nerf(N, CA, CB, 1.530, 116.3, c1)
        CD1 = nerf(CA, CB, CG, 1.521, 110.7, c2)
        CD2 = nerf(CA, CB, CG, 1.521, 110.7, c2 + 120.0)
        atoms.update({'CG':(CG,'C'), 'CD1':(CD1,'C'), 'CD2':(CD2,'C')})
    elif aa == 'CYS':
        c1 = chis[0]
        SG = nerf(N, CA, CB, 1.808, 114.4, c1)
        atoms['SG'] = (SG, 'S')
    elif aa == 'LYS':
        c1, c2, c3, c4 = chis
        CG = nerf(N, CA, CB, 1.525, 114.1, c1)
        CD = nerf(CA, CB, CG, 1.521, 111.5, c2)
        CE = nerf(CB, CG, CD, 1.521, 111.5, c3)
        NZ = nerf(CG, CD, CE, 1.489, 111.5, c4)
        atoms.update({'CG':(CG,'C'), 'CD':(CD,'C'), 'CE':(CE,'C'), 'NZ':(NZ,'N')})
    return atoms

def grid_for(aa):
    if aa == 'CYS':
        return [(c1,) for c1 in range(-180, 180, 15)]
    if aa in ('HIS', 'ASN'):
        c1s = [-175, -165, -75, -65, -55, 55, 65, 75, 165, 180]
        c2s = list(range(-180, 180, 20))
        return [(c1, c2) for c1 in c1s for c2 in c2s]
    if aa == 'LEU':
        c1s = [-175, -165, -75, -65, -55, 60, 170]
        c2s = [-180, -165, -75, -65, 65, 75, 165]
        return [(c1, c2) for c1 in c1s for c2 in c2s]
    if aa == 'MET':
        c1s = [-175, -165, -75, -65, -55, 55, 65, 75, 165, 180]
        c2s = [-180, -165, -75, -65, 65, 75, 165]
        c3s = list(range(-180, 180, 30))
        return [(c1, c2, c3) for c1 in c1s for c2 in c2s for c3 in c3s]
    if aa == 'LYS':
        c1s = [-175, -165, -75, -65, -55, 60, 170]
        c2s = [-180, -165, -75, -65, 65, 75, 165]
        c3s = [-180, -165, -75, -65, 65, 75, 165]
        c4s = [-180, -165, -75, -65, 65, 75, 165]
        return [(c1, c2, c3, c4) for c1 in c1s for c2 in c2s for c3 in c3s for c4 in c4s]
    return [()]

def collect_env(model, exclude_set, adj_set):
    coords, elems, labels = [], [], []
    for ch in model:
        for r in ch:
            key = (ch.id, r.id[1])
            if key in exclude_set: continue
            for a in r:
                el = (a.element or a.name[0]).strip().upper()
                if el == 'H': continue
                if key in adj_set and a.name in ('N','CA','C','O'): continue
                coords.append(a.coord)
                elems.append(el)
                labels.append(f"{ch.id}:{r.get_resname()}{r.id[1]}.{a.name}")
    return np.array(coords), elems, labels

def eval_clashes(sc, env_coords, env_elems, env_labels):
    max_ov, n_sev, n_mild, sum_ov, worst = -99.0, 0, 0, 0.0, None
    for an, (coord, el) in sc.items():
        if an == 'CB': continue
        dists = np.linalg.norm(env_coords - coord, axis=1)
        r1 = VDW.get(el, 1.70)
        for idx in np.where(dists < 4.5)[0]:
            d = float(dists[idx])
            e2 = env_elems[idx]
            r2 = VDW.get(e2, 1.70)
            allow = 0.40 if (el in POLAR and e2 in POLAR) else 0.0
            ov = r1 + r2 - d - allow
            if ov > max_ov:
                max_ov = ov
                worst = (an, env_labels[idx], d, ov)
            if ov >= 0.60: n_sev += 1
            if ov >= 0.40: n_mild += 1
            if ov > 0.0: sum_ov += ov
    return max_ov, n_sev, n_mild, sum_ov, worst

parser = PDBParser(QUIET=True)
struct = parser.get_structure("6OG7", f"{STRUCT_DIR}/6OG7_pocket.pdb")
m = struct[0]

u2555 = m['R'][2555]
g2553 = m['R'][2553]
u2554 = m['R'][2554]
c2556 = m['R'][2556]
y244 = m['F'][244]
r245 = m['F'][245]
t246 = m['F'][246]

print("=== MODEL E3: PDB 6OG7 (3.3 A, E. coli 70S + RF2 + 23S A-loop U2555) ===")
print("\n--- 1. Exact WT U2555 Watson-Crick Edge & Stacking Contacts ---")
wt_pairs = [
    ("U2555.N3",  u2555['N3'].coord,  "RF2 Arg245.O",   r245['O'].coord,   "H-bond: U2555 N3-H -> Arg245 C=O"),
    ("U2555.O2",  u2555['O2'].coord,  "RF2 Arg245.NH1", r245['NH1'].coord, "Polar H-bond to Arg245 guanidinium"),
    ("U2555.O2",  u2555['O2'].coord,  "RF2 Arg245.NH2", r245['NH2'].coord, "Polar H-bond to Arg245 guanidinium"),
    ("U2555.O2'", u2555["O2'"].coord, "RF2 Arg245.NH2", r245['NH2'].coord, "Ribose-guanidinium polar contact"),
    ("U2555.O4",  u2555['O4'].coord,  "RF2 Tyr244.CD1", y244['CD1'].coord, "Tight aromatic ring-edge packing"),
    ("U2555.O4",  u2555['O4'].coord,  "RF2 Tyr244.CE1", y244['CE1'].coord, "Tight aromatic ring-edge packing"),
    ("U2555.O4",  u2555['O4'].coord,  "RF2 Tyr244.CG",  y244['CG'].coord,  "Aromatic ring packing"),
    ("U2555.O4",  u2555['O4'].coord,  "RF2 Thr246.CG2", t246['CG2'].coord, "Hydrophobic pocket rim"),
]
for l1, p1, l2, p2, note in wt_pairs:
    print(f"  {l1:10s} <-> {l2:15s} = {np.linalg.norm(p1-p2):5.2f} A  ({note})")

# Base stacking geometry: ring centroids and normal angles
def ring_info(res):
    names = ['N1','C2','N3','C4','C5','C6']
    pts = np.array([res[n].coord for n in names])
    cen = pts.mean(axis=0)
    _, _, vh = np.linalg.svd(pts - cen)
    norm = vh[-1]
    return cen, norm

c_u55, n_u55 = ring_info(u2555)
c_c56, n_c56 = ring_info(c2556)
c_g53, n_g53 = ring_info(g2553)
ang_56 = math.degrees(math.acos(min(1.0, abs(float(np.dot(n_u55, n_c56))))))
ang_53 = math.degrees(math.acos(min(1.0, abs(float(np.dot(n_u55, n_g53))))))
print(f"  Stacking U2555 <-> C2556: centroid dist = {np.linalg.norm(c_u55-c_c56):.2f} A, inter-plane angle = {ang_56:.1f} deg")
print(f"  Stacking U2555 <-> G2553: centroid dist = {np.linalg.norm(c_u55-c_g53):.2f} A, inter-plane angle = {ang_53:.1f} deg")

# 2. In-silico U2555 -> C2555 mutation preserving exact ribose/backbone and pyrimidine ring plane
# In cytidine, C4-N4 bond length is 1.335 A (vs U C4=O4 = 1.230 A) along the exact same C4->O4 vector in the base plane!
s_c2555 = copy.deepcopy(struct)
mc = s_c2555[0]
c2555 = mc['R'][2555]
c4 = c2555['C4'].coord
o4 = c2555['O4'].coord
v_c4o4 = o4 - c4
v_unit = v_c4o4 / np.linalg.norm(v_c4o4)
n4_coord = c4 + 1.335 * v_unit
c2555.resname = 'C'
c2555.detach_child('O4')
c2555.add(Atom.Atom('N4', n4_coord, 30.0, 1.0, ' ', ' N4 ', 0, element='N'))

print("\n--- 2. In-Silico 23S U2555 -> C2555 Polarity Inversion on WT RF2 (Y244/R245) ---")
d_n3_o = float(np.linalg.norm(c2555['N3'].coord - r245['O'].coord))
ov_n3_o = VDW['N'] + VDW['O'] - d_n3_o  # NO H-bond allowance: both are now H-bond ACCEPTORS (lone-pair repulsion!)
d_n4_cd1 = float(np.linalg.norm(n4_coord - y244['CD1'].coord))
d_n4_ce1 = float(np.linalg.norm(n4_coord - y244['CE1'].coord))
ov_n4_cd1 = VDW['N'] + VDW['C'] - d_n4_cd1
print(f"  C2555.N3 (acceptor lone-pair!) <-> Arg245.O (carbonyl acceptor!) = {d_n3_o:.2f} A | VDW overlap (repulsive, no H-bond) = {ov_n3_o:+.2f} A (H-bond LOST!)")
print(f"  C2555.N4 (NH2 donor!)          <-> Tyr244.CD1 (aromatic C-H)     = {d_n4_cd1:.2f} A (was 3.69 A for O4; VDW overlap={ov_n4_cd1:+.2f} A)")
print(f"  C2555.N4 (NH2 donor!)          <-> Tyr244.CE1 (aromatic C-H)     = {d_n4_ce1:.2f} A (was 3.85 A for O4)")
print(f"  Note: Adding ideal N4-H proton (~1.01 A along C4-N4/N3-C4 plane) puts H41/H42 at ~2.6-2.8 A from Tyr244.CD1/CE1!")
# Calculate exact H41 (syn to N3) and H42 (syn to C5) positions in C2555 base plane!
h41 = nerf(c2555['C5'].coord, c2555['C4'].coord, n4_coord, 1.01, 120.0, 180.0) # syn to N3
h42 = nerf(c2555['N3'].coord, c2555['C4'].coord, n4_coord, 1.01, 120.0, 180.0) # syn to C5
print(f"  Modeled C2555.H41 (syn-N3) <-> Tyr244.CD1 = {np.linalg.norm(h41 - y244['CD1'].coord):.2f} A, CE1 = {np.linalg.norm(h41 - y244['CE1'].coord):.2f} A, Arg245.O = {np.linalg.norm(h41 - r245['O'].coord):.2f} A")
print(f"  Modeled C2555.H42 (syn-C5) <-> Tyr244.CD1 = {np.linalg.norm(h42 - y244['CD1'].coord):.2f} A, CE1 = {np.linalg.norm(h42 - y244['CE1'].coord):.2f} A")

# 3. Compensatory RF2 pos244 rotamer sweep on C2555 structure
print("\n--- 3. Compensatory RF2 Position 244 (Y244X) Rotamer Sweep on C2555 ---")
env244 = collect_env(mc, {('F', 244)}, {('F', 243), ('F', 245)})
N244, CA244, C244, CB244 = y244['N'].coord, y244['CA'].coord, y244['C'].coord, y244['CB'].coord

best_244 = {}
for aa, key_atoms in [
    ('MET', ['SD', 'CE']),
    ('HIS', ['NE2', 'ND1']),
    ('ASN', ['OD1', 'ND2']),
    ('CYS', ['SG']),
    ('LYS', ['NZ']),
    ('LEU', ['CD1', 'CD2']),
]:
    grid = grid_for(aa)
    res = []
    for chis in grid:
        sc = build_sc(aa, N244, CA244, C244, CB244, chis)
        max_ov, n_sev, n_mild, sum_ov, worst = eval_clashes(sc, *env244)
        # Distance from key polar/sulfur/terminal atom to C2555.N4, C2555.N3, C2555.O2, and H41/H42
        d_n4 = min((float(np.linalg.norm(sc[k][0] - n4_coord)), k) for k in key_atoms)
        d_n3 = min((float(np.linalg.norm(sc[k][0] - c2555['N3'].coord)), k) for k in key_atoms)
        d_o2 = min((float(np.linalg.norm(sc[k][0] - c2555['O2'].coord)), k) for k in key_atoms)
        d_h4 = min(float(np.linalg.norm(sc[d_n4[1]][0] - h41)), float(np.linalg.norm(sc[d_n4[1]][0] - h42)))
        # Also check distance to U2554/C2556/G2553 phosphate or base if relevant
        res.append((n_sev, n_mild, max_ov, d_n4[0], d_n4[1], d_n3[0], d_o2[0], d_h4, chis, sc, worst))
    cf = [x for x in res if x[0] == 0 and x[1] == 0]
    nosev = [x for x in res if x[0] == 0]
    # Pick best clash-free pose maximizing direct interaction with C2555.N4 (or N3/O2)
    pool = cf if cf else nosev if nosev else res
    best_by_n4 = min(pool, key=lambda x: (x[3], x[2]))
    best_by_clash = min(pool, key=lambda x: (x[2], x[3]))
    # Pick optimal clean pose (clash-free AND optimal H-bond distance 2.7-3.6 A to C2555.N4)
    ideal = [x for x in pool if x[2] <= 0.25]
    chosen = min(ideal, key=lambda x: x[3]) if ideal else best_by_n4
    best_244[aa] = chosen
    print(f"  Y244{aa:3s} | rotamers={len(grid):4d} | clash-free(<0.4A)={len(cf):4d} | min_ov={best_by_clash[2]:+.2f}A | "
          f"chosen(ov={chosen[2]:+.2f}A, chi={chosen[8]}): "
          f"{chosen[4]}<->C2555.N4 = {chosen[3]:.2f}A (H4={chosen[7]:.2f}A) | N3={chosen[5]:.2f}A | O2={chosen[6]:.2f}A")

# 4. Compensatory RF2 Position 245 (R245K) on C2555 (+ double mutants Y244M+R245K, Y244H+R245K)
print("\n--- 4. Compensatory RF2 Position 245 (R245K) & Double Mutants on C2555 ---")
env245 = collect_env(mc, {('F', 245)}, {('F', 244), ('F', 246)})
N245, CA245, C245, CB245 = r245['N'].coord, r245['CA'].coord, r245['C'].coord, r245['CB'].coord
k245_res = []
for chis in grid_for('LYS'):
    sc = build_sc('LYS', N245, CA245, C245, CB245, chis)
    max_ov, n_sev, n_mild, sum_ov, worst = eval_clashes(sc, *env245)
    nz = sc['NZ'][0]
    d_o2 = float(np.linalg.norm(nz - c2555['O2'].coord))
    d_n3 = float(np.linalg.norm(nz - c2555['N3'].coord))
    d_o2p = float(np.linalg.norm(nz - c2555["O2'"].coord))
    d_n4 = float(np.linalg.norm(nz - n4_coord))
    k245_res.append((n_sev, n_mild, max_ov, d_o2, d_n3, d_o2p, d_n4, chis, sc, worst))
cf_k245 = [x for x in k245_res if x[0] == 0 and x[1] == 0]
best_k_o2 = min(cf_k245, key=lambda x: (x[3], x[2]))
best_k_n3 = min(cf_k245, key=lambda x: (x[4], x[2]))
print(f"  R245K | rotamers={len(k245_res)} | clash-free(<0.4A)={len(cf_k245)}")
print(f"    Best C2555.O2 contact:  chi={best_k_o2[7]} ov={best_k_o2[2]:+.2f}A | NZ<->O2={best_k_o2[3]:.2f}A | N3={best_k_o2[4]:.2f}A | O2'={best_k_o2[5]:.2f}A")
print(f"    Best C2555.N3 contact:  chi={best_k_n3[7]} ov={best_k_n3[2]:+.2f}A | NZ<->N3={best_k_n3[4]:.2f}A | O2={best_k_n3[3]:.2f}A | O2'={best_k_n3[5]:.2f}A")

# Double mutants Y244M+R245K and Y244H+R245K compatibility check
for aa244 in ['MET', 'HIS', 'ASN']:
    sc244 = best_244[aa244][9]
    sc245 = best_k_o2[8]
    p_ov = max(VDW[e1]+VDW[e2]-float(np.linalg.norm(c1-c2))-(0.40 if (e1 in POLAR and e2 in POLAR) else 0.0)
               for k1, (c1, e1) in sc244.items() if k1 != 'CB'
               for k2, (c2, e2) in sc245.items() if k2 != 'CB')
    print(f"  Double mutant Y244{aa244}+R245K: pairwise sc overlap = {p_ov:+.2f}A ({'CLASH-FREE' if p_ov < 0.40 else 'CLASH'})")

# 5. Save modeled PDBs for ChimeraX rendering!
def save_e3_pdb(out_name, aa244=None, sc244=None, aa245=None, sc245=None, use_c2555=True):
    s_out = copy.deepcopy(s_c2555 if use_c2555 else struct)
    m_out = s_out[0]
    if aa244 and sc244:
        r = m_out['F'][244]
        for an in list(r.child_dict.keys()):
            if an not in ('N','CA','C','O'): r.detach_child(an)
        r.resname = aa244
        for an, (coord, el) in sc244.items():
            r.add(Atom.Atom(an, coord, 30.0, 1.0, ' ', f' {an:<3s}', 0, element=el))
    if aa245 and sc245:
        r = m_out['F'][245]
        for an in list(r.child_dict.keys()):
            if an not in ('N','CA','C','O'): r.detach_child(an)
        r.resname = aa245
        for an, (coord, el) in sc245.items():
            r.add(Atom.Atom(an, coord, 30.0, 1.0, ' ', f' {an:<3s}', 0, element=el))
    io_p = PDBIO()
    io_p.set_structure(s_out)
    outp = os.path.join(STRUCT_DIR, out_name)
    io_p.save(outp)
    print(f"  Wrote {outp}")

save_e3_pdb("6OG7_mut_c2555_y244m.pdb", aa244="MET", sc244=best_244['MET'][9], use_c2555=True)
save_e3_pdb("6OG7_mut_c2555_y244h.pdb", aa244="HIS", sc244=best_244['HIS'][9], use_c2555=True)
save_e3_pdb("6OG7_mut_c2555_y244m_r245k.pdb", aa244="MET", sc244=best_244['MET'][9], aa245="LYS", sc245=best_k_o2[8], use_c2555=True)
