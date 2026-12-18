#!/home/fred/ncaa_screen/venv/bin/python3
"""
Track E — Model E2 ([A01] DS-Less Archaeal aIF5A K51R & G50S on PDB 5GAK)
Quantitative all-atom rotamer, VDW clash, and H-bond mutagenesis analysis:
  - WT Hypusine (5CT 51, 9.53 A extended chain)
  - Unmodified Arg51 (K51R, natural xGRHG clade)
  - Unmodified Lys51 (control: why Arg guanidinium succeeds where unmodified Lys fails!)
  - G50S (natural TSKHG clade) and combined G50S + K51R (TSRHG)
Saves modeled PDBs (WT hypusine, K51R, G50S+K51R, unmodified Lys51) for ChimeraX rendering.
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

def place_cb(N, CA, C):
    # L-amino acid CB: dihedral(C, N, CA, CB) = -122.5 deg (verified <0.05 A on real L-residues)
    return nerf(C, N, CA, 1.530, 110.5, -122.5)

def build_arg(N, CA, C, CB, chis):
    c1, c2, c3, c4 = chis
    CG  = nerf(N, CA, CB, 1.525, 114.1, c1)
    CD  = nerf(CA, CB, CG, 1.521, 111.5, c2)
    NE  = nerf(CB, CG, CD, 1.460, 111.5, c3)
    CZ  = nerf(CG, CD, NE, 1.329, 124.2, c4)
    NH1 = nerf(CD, NE, CZ, 1.326, 120.3, 0.0)
    NH2 = nerf(CD, NE, CZ, 1.326, 120.3, 180.0)
    return {'CB':(CB,'C'), 'CG':(CG,'C'), 'CD':(CD,'C'), 'NE':(NE,'N'), 'CZ':(CZ,'C'), 'NH1':(NH1,'N'), 'NH2':(NH2,'N')}

def build_lys(N, CA, C, CB, chis):
    c1, c2, c3, c4 = chis
    CG = nerf(N, CA, CB, 1.525, 114.1, c1)
    CD = nerf(CA, CB, CG, 1.521, 111.5, c2)
    CE = nerf(CB, CG, CD, 1.521, 111.5, c3)
    NZ = nerf(CG, CD, CE, 1.489, 111.5, c4)
    return {'CB':(CB,'C'), 'CG':(CG,'C'), 'CD':(CD,'C'), 'CE':(CE,'C'), 'NZ':(NZ,'N')}

def build_ser(N, CA, C, c1):
    CB = place_cb(N, CA, C)
    OG = nerf(N, CA, CB, 1.417, 110.8, c1)
    return {'CB':(CB,'C'), 'OG':(OG,'O')}

def collect_env(model, exclude_set, adj_set):
    coords, elems, labels = [], [], []
    for ch in model:
        for r in ch:
            key = (ch.id, r.id[1])
            if key in exclude_set:
                continue
            for a in r:
                el = (a.element or a.name[0]).strip().upper()
                if el == 'H': continue
                if key in adj_set and a.name in ('N','CA','C','O'):
                    continue
                coords.append(a.coord)
                elems.append(el)
                labels.append(f"{ch.id}:{r.get_resname()}{r.id[1]}.{a.name}")
    return np.array(coords), elems, labels

def eval_clashes(sc, env_coords, env_elems, env_labels, include_cb=False):
    max_ov, n_sev, n_mild, sum_ov, worst = -99.0, 0, 0, 0.0, None
    for an, (coord, el) in sc.items():
        if an == 'CB' and not include_cb:
            continue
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
struct = parser.get_structure("5GAK", f"{STRUCT_DIR}/5GAK_pocket.pdb")
m = struct[0]

# Verify chirality on T49 (THR 49)
r49 = m['E'][49]
cb_err = np.linalg.norm(place_cb(r49['N'].coord, r49['CA'].coord, r49['C'].coord) - r49['CB'].coord)
print(f"=== MODEL E2: PDB 5GAK (3.88 A) | L-CB chirality check err = {cb_err:.3f} A ===")

# Check 25S numbering around 2969-2973
r25 = m['R']
print("25S 2965-2975:", "".join(r25[i].get_resname() for i in range(2965, 2976) if i in r25))
print("25S 2804-2812:", "".join(r25[i].get_resname() for i in range(2804, 2813) if i in r25))

hpu = [r for r in m['E'] if r.id[1] == 51][0]
g50 = m['E'][50]
c75 = m['T'][75]
a76 = m['T'][76]
u2807 = m['R'][2807] # E. coli U2438
a2808 = m['R'][2808] # E. coli A2439
a2969 = m['R'][2969] # E. coli A2600
c2970 = m['R'][2970] # E. coli C2601
c2406 = m['R'][2406] # E. coli C2064

o3, o2 = "O3'", "O2'"
print("\n--- 1. WT Hypusine (5CT 51) Exact Geometry & Contacts ---")
print(f"  Chain length: CA->NZ = {np.linalg.norm(hpu['CA'].coord - hpu['NZ'].coord):.2f} A, "
      f"CA->O1 = {np.linalg.norm(hpu['CA'].coord - hpu['O1'].coord):.2f} A, "
      f"CA->N1 = {np.linalg.norm(hpu['CA'].coord - hpu['N1'].coord):.2f} A")
targets = [
    ("P-tRNA C75.O3'", c75[o3].coord),
    ("P-tRNA C75.O2'", c75[o2].coord),
    ("P-tRNA A76.OP1", a76['OP1'].coord),
    ("P-tRNA A76.OP2", a76['OP2'].coord),
    ("P-tRNA A76.O2'", a76[o2].coord),
    ("25S A2808(A2439).OP1", a2808['OP1'].coord),
    ("25S A2808(A2439).N7",  a2808['N7'].coord),
    ("25S A2808(A2439).N6",  a2808['N6'].coord),
    ("25S U2807(U2438).OP1", u2807['OP1'].coord),
    ("25S C2970(C2601).OP1", c2970['OP1'].coord),
    ("25S C2406(C2064).OP1", c2406['OP1'].coord),
]
for h_atom in ['NZ', 'O1', 'N1']:
    line = [f"{lbl}={np.linalg.norm(hpu[h_atom].coord - pt):.2f}A" for lbl, pt in targets if np.linalg.norm(hpu[h_atom].coord - pt) <= 5.0]
    print(f"  HPU51.{h_atom:2s}: " + " | ".join(line))

# Compute native chi1, chi2 of 5CT 51 for reference
def calc_dihedral(p0, p1, p2, p3):
    b0 = -1.0*(p1 - p0)
    b1 = p2 - p1
    b2 = p3 - p2
    b1 /= np.linalg.norm(b1)
    v = b0 - np.dot(b0, b1)*b1
    w = b2 - np.dot(b2, b1)*b1
    return math.degrees(math.atan2(np.dot(np.cross(b1, v), w), np.dot(v, w)))

nat_c1 = calc_dihedral(hpu['N'].coord, hpu['CA'].coord, hpu['CB'].coord, hpu['CG'].coord)
nat_c2 = calc_dihedral(hpu['CA'].coord, hpu['CB'].coord, hpu['CG'].coord, hpu['CD'].coord)
nat_c3 = calc_dihedral(hpu['CB'].coord, hpu['CG'].coord, hpu['CD'].coord, hpu['CE'].coord)
nat_c4 = calc_dihedral(hpu['CG'].coord, hpu['CD'].coord, hpu['CE'].coord, hpu['NZ'].coord)
print(f"  Native HPU51 chi1..chi4 = ({nat_c1:.1f}, {nat_c2:.1f}, {nat_c3:.1f}, {nat_c4:.1f}) deg")

# 2. Full Arg51 rotamer sweep (including native chi1/chi2 neighborhood + full Dunbrack staggered space)
env51 = collect_env(m, {('E', 51)}, {('E', 50), ('E', 52)})
N51, CA51, C51, CB51 = hpu['N'].coord, hpu['CA'].coord, hpu['C'].coord, hpu['CB'].coord

c1_vals = sorted(set([round(nat_c1), -175, -165, -75, -65, -55, 60, 68, 170]))
c2_vals = sorted(set([round(nat_c2), -180, -165, -75, -65, 65, 75, 165]))
c3_vals = list(range(-180, 180, 20))
c4_vals = list(range(-180, 180, 20))

print("\n--- 2. Unmodified Arg51 (K51R) Full Rotamer Sweep ---")
arg_poses = []
for c1 in c1_vals:
    for c2 in c2_vals:
        for c3 in c3_vals:
            for c4 in c4_vals:
                sc = build_arg(N51, CA51, C51, CB51, (c1, c2, c3, c4))
                max_ov, n_sev, n_mild, sum_ov, worst = eval_clashes(sc, *env51)
                if n_sev == 0 and n_mild == 0:
                    guan = [('NE', sc['NE'][0]), ('NH1', sc['NH1'][0]), ('NH2', sc['NH2'][0])]
                    d_c75_o3 = min((float(np.linalg.norm(p - c75[o3].coord)), an) for an, p in guan)
                    d_c75_o2 = min((float(np.linalg.norm(p - c75[o2].coord)), an) for an, p in guan)
                    d_a76_op2 = min((float(np.linalg.norm(p - a76['OP2'].coord)), an) for an, p in guan)
                    d_a76_op1 = min((float(np.linalg.norm(p - a76['OP1'].coord)), an) for an, p in guan)
                    d_a2808 = min((float(np.linalg.norm(p - a2808[tn].coord)), an, tn) for an, p in guan for tn in ('OP1','N7','N6','O5\''))
                    d_c2970 = min((float(np.linalg.norm(p - c2970['OP1'].coord)), an) for an, p in guan)
                    d_u2807 = min((float(np.linalg.norm(p - u2807['OP1'].coord)), an) for an, p in guan)
                    reach = max(float(np.linalg.norm(sc['NH1'][0] - CA51)), float(np.linalg.norm(sc['NH2'][0] - CA51)))
                    # Count distinct bridged residues within 3.6 A (H-bond / salt bridge)
                    bridged = set()
                    if min(d_c75_o3[0], d_c75_o2[0]) <= 3.6: bridged.add('C75')
                    if min(d_a76_op2[0], d_a76_op1[0]) <= 3.6: bridged.add('A76')
                    if d_a2808[0] <= 3.6: bridged.add('A2808(A2439)')
                    if d_c2970[0] <= 3.6: bridged.add('C2970')
                    if d_u2807[0] <= 3.6: bridged.add('U2807(U2438)')
                    arg_poses.append({
                        'chis': (c1,c2,c3,c4), 'sc': sc, 'max_ov': max_ov, 'reach': reach, 'n_br': len(bridged),
                        'bridged': sorted(bridged), 'c75_o3': d_c75_o3, 'c75_o2': d_c75_o2,
                        'a76_op2': d_a76_op2, 'a76_op1': d_a76_op1, 'a2808': d_a2808, 'c2970': d_c2970, 'u2807': d_u2807
                    })

print(f"  Clash-free (<0.4 A) Arg51 poses found: {len(arg_poses)}")
# Filter for poses bridging P-tRNA (C75 + A76) AND 25S A2808 (A2439)!
ptc_bridge = [p for p in arg_poses if 'C75' in p['bridged'] and 'A76' in p['bridged'] and 'A2808(A2439)' in p['bridged']]
print(f"  Poses simultaneously bridging C75 + A76 + 25S A2808(A2439) (<=3.6 A): {len(ptc_bridge)}")
ptc_bridge.sort(key=lambda p: (p['c75_o3'][0] + p['a76_op2'][0] + p['a2808'][0], p['max_ov']))
for i, p in enumerate(ptc_bridge[:5]):
    print(f"  [Arg51 Bridge #{i+1}] chis={p['chis']} max_ov={p['max_ov']:+.2f}A reach={p['reach']:.2f}A | "
          f"C75.O3'={p['c75_o3'][0]:.2f}A({p['c75_o3'][1]}) A76.OP2={p['a76_op2'][0]:.2f}A({p['a76_op2'][1]}) "
          f"A2808={p['a2808'][0]:.2f}A({p['a2808'][1]}-{p['a2808'][2]}) C2970.OP1={p['c2970'][0]:.2f}A({p['c2970'][1]}) | bridged={p['bridged']}")

# Also show best overall closest to C75.O3' + A76.OP2 even with cleanest clash score (max_ov < 0.25)
clean_bridge = [p for p in ptc_bridge if p['max_ov'] <= 0.25]
best_arg = clean_bridge[0] if clean_bridge else ptc_bridge[0]
print(f"  SELECTED BEST Arg51 (max_ov={best_arg['max_ov']:+.2f}A): chis={best_arg['chis']} reach={best_arg['reach']:.2f}A")
for an in ('NE', 'NH1', 'NH2'):
    pt = best_arg['sc'][an][0]
    hits = [f"{lbl}={np.linalg.norm(pt - tpt):.2f}A" for lbl, tpt in targets if np.linalg.norm(pt - tpt) <= 4.2]
    print(f"    Arg51.{an:3s}: " + " | ".join(hits))

# 3. Unmodified Lys51 control sweep (EXACT same backbone and chi grid!)
print("\n--- 3. Unmodified Lys51 (Control) Full Rotamer Sweep ---")
lys_poses = []
for c1 in c1_vals:
    for c2 in c2_vals:
        for c3 in c3_vals:
            for c4 in c4_vals:
                sc = build_lys(N51, CA51, C51, CB51, (c1, c2, c3, c4))
                max_ov, n_sev, n_mild, sum_ov, worst = eval_clashes(sc, *env51)
                if n_sev == 0 and n_mild == 0:
                    nz = sc['NZ'][0]
                    d_c75_o3 = float(np.linalg.norm(nz - c75[o3].coord))
                    d_c75_o2 = float(np.linalg.norm(nz - c75[o2].coord))
                    d_a76_op2 = float(np.linalg.norm(nz - a76['OP2'].coord))
                    d_a76_op1 = float(np.linalg.norm(nz - a76['OP1'].coord))
                    d_a2808 = min((float(np.linalg.norm(nz - a2808[tn].coord)), tn) for tn in ('OP1','N7','N6'))
                    d_c2970 = float(np.linalg.norm(nz - c2970['OP1'].coord))
                    reach = float(np.linalg.norm(nz - CA51))
                    bridged = set()
                    if min(d_c75_o3, d_c75_o2) <= 3.6: bridged.add('C75')
                    if min(d_a76_op2, d_a76_op1) <= 3.6: bridged.add('A76')
                    if d_a2808[0] <= 3.6: bridged.add('A2808(A2439)')
                    if d_c2970 <= 3.6: bridged.add('C2970')
                    lys_poses.append({
                        'chis': (c1,c2,c3,c4), 'sc': sc, 'max_ov': max_ov, 'reach': reach, 'bridged': sorted(bridged),
                        'c75_o3': d_c75_o3, 'a76_op2': d_a76_op2, 'a76_op1': d_a76_op1, 'a2808': d_a2808, 'c2970': d_c2970
                    })

lys_ptc = [p for p in lys_poses if 'C75' in p['bridged'] and 'A76' in p['bridged']]
lys_tri = [p for p in lys_poses if 'C75' in p['bridged'] and 'A76' in p['bridged'] and 'A2808(A2439)' in p['bridged']]
best_lys_c75 = min(lys_poses, key=lambda p: p['c75_o3'])
best_lys_a76 = min(lys_poses, key=lambda p: min(p['a76_op2'], p['a76_op1']))
print(f"  Clash-free Lys51 poses: {len(lys_poses)} | max CA->NZ reach = {max(p['reach'] for p in lys_poses):.2f} A")
print(f"  Lys51 poses bridging C75 + A76 (<=3.6 A): {len(lys_ptc)} | bridging C75 + A76 + A2808: {len(lys_tri)}")
print(f"  Closest Lys51.NZ to C75.O3': {best_lys_c75['c75_o3']:.2f} A | A76.OP2={best_lys_c75['a76_op2']:.2f}A | A76.OP1={best_lys_c75['a76_op1']:.2f}A | A2808={best_lys_c75['a2808'][0]:.2f}A({best_lys_c75['a2808'][1]}) | C2970={best_lys_c75['c2970']:.2f}A")
print(f"  Closest Lys51.NZ to A76.OP1/2: OP2={best_lys_a76['a76_op2']:.2f}A OP1={best_lys_a76['a76_op1']:.2f}A | C75.O3'={best_lys_a76['c75_o3']:.2f}A | A2808={best_lys_a76['a2808'][0]:.2f}A")

# 4. G50S (TSKHG / TSRHG) rotamer sweep
print("\n--- 4. G50S (TSKHG / TSRHG) Rotamer Sweep ---")
env50 = collect_env(m, {('E', 50)}, {('E', 49), ('E', 51)})
N50, CA50, C50 = g50['N'].coord, g50['CA'].coord, g50['C'].coord
ser50_poses = []
for c1 in range(-180, 180, 10):
    sc = build_ser(N50, CA50, C50, c1)
    max_ov, n_sev, n_mild, sum_ov, worst = eval_clashes(sc, *env50, include_cb=True)
    og = sc['OG'][0]
    d_u2807 = min((float(np.linalg.norm(og - a.coord)), a.name) for a in u2807 if a.name[0] in ('N','O'))
    d_a2808 = min((float(np.linalg.norm(og - a.coord)), a.name) for a in a2808 if a.name[0] in ('N','O'))
    d_c2406 = min((float(np.linalg.norm(og - a.coord)), a.name) for a in c2406 if a.name[0] in ('N','O'))
    d_r51_nh = min(float(np.linalg.norm(og - best_arg['sc'][an][0])) for an in ('NE','NH1','NH2'))
    ser50_poses.append((n_sev, n_mild, max_ov, c1, sc, worst, d_u2807, d_a2808, d_c2406, d_r51_nh))
ser50_poses.sort(key=lambda x: (x[0], x[1], x[2]))
cf_s50 = [x for x in ser50_poses if x[0] == 0 and x[1] == 0]
print(f"  G50S total rotamers={len(ser50_poses)} | clash-free(<0.4A)={len(cf_s50)}")
for x in ser50_poses[:5]:
    print(f"  G50S chi1={x[3]:+4d} max_ov={x[2]:+.2f}A (sev={x[0]}, mild={x[1]}) | U2807={x[6][0]:.2f}A({x[6][1]}) | "
          f"A2808={x[7][0]:.2f}A({x[7][1]}) | C2406={x[8][0]:.2f}A({x[8][1]}) | Arg51={x[9]:.2f}A | worst={x[5]}")

# Save modeled PDBs for ChimeraX rendering:
# 1) 5GAK_wt_hpu.pdb (original pocket)
# 2) 5GAK_mut_k51r.pdb (Arg51 in best PTC-bridging pose + optional G50S in separate file)
def write_e2_pdb(out_name, replace_51=None, replace_50=None):
    sc_copy = copy.deepcopy(struct)
    mc = sc_copy[0]
    if replace_51:
        aa, sc_atoms = replace_51
        r51 = [r for r in mc['E'] if r.id[1] == 51][0]
        for an in list(r51.child_dict.keys()):
            if an not in ('N','CA','C','O'):
                r51.detach_child(an)
        r51.id = (' ', 51, ' ')
        r51.resname = aa
        for an, (coord, el) in sc_atoms.items():
            r51.add(Atom.Atom(an, coord, 30.0, 1.0, ' ', f' {an:<3s}', 0, element=el))
    if replace_50:
        aa, sc_atoms = replace_50
        r50 = mc['E'][50]
        for an in list(r50.child_dict.keys()):
            if an not in ('N','CA','C','O'):
                r50.detach_child(an)
        r50.resname = aa
        for an, (coord, el) in sc_atoms.items():
            r50.add(Atom.Atom(an, coord, 30.0, 1.0, ' ', f' {an:<3s}', 0, element=el))
    io_p = PDBIO()
    io_p.set_structure(sc_copy)
    outp = os.path.join(STRUCT_DIR, out_name)
    io_p.save(outp)
    print(f"  Wrote {outp}")

best_s50 = ser50_poses[0]
write_e2_pdb("5GAK_mut_k51r.pdb", replace_51=("ARG", best_arg['sc']))
write_e2_pdb("5GAK_mut_g50s_k51r.pdb", replace_51=("ARG", best_arg['sc']), replace_50=("SER", best_s50[4]))
write_e2_pdb("5GAK_ctrl_lys51.pdb", replace_51=("LYS", best_lys_c75['sc']))
