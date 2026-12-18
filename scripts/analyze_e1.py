#!/home/fred/ncaa_screen/venv/bin/python3
"""
Track E — Model E1 ([C02] Non-GGQ aRF1 GGW-SQ +2' Gln Catalytic Rescue)
Quantitative all-atom rotamer, VDW clash, and H-bond mutagenesis sweep on:
  - PDB 6D90 (3.20 A, uninhibited mammalian 80S + eRF1 + P-tRNA, ordered A2602)
  - PDB 6XA1 (2.80 A, human 80S + WT GGQ(MEQ185)-SA eRF1 + P-tRNA A76 + nascent chain)
Also saves best-rotamer mutant PDB models for ChimeraX rendering.
"""
import os, math, copy
import numpy as np
from Bio.PDB import PDBParser, PDBIO, Atom, Residue

STRUCT_DIR = "/home/fred/ncaa_screen/research/track_e_3d_modeling/structures"
OUT_DIR = "/home/fred/ncaa_screen/research/track_e_3d_modeling"

VDW = {'C': 1.70, 'N': 1.55, 'O': 1.52, 'S': 1.80, 'P': 1.80, 'MG': 1.73, 'ZN': 1.39}
POLAR = {'N', 'O', 'S'}

# Ideal internal geometries (bond_len, bond_angle_deg, atom_name, element, parent1, parent2, parent3)
# We build sidechains directly from backbone (N, CA, C) using NeRF (Natural Extension Reference Frame)
def nerf(a, b, c, bond_len, bond_angle_deg, torsion_deg):
    """Place atom D given A-B-C coordinates, |C-D|=bond_len, angle(B-C-D), dihedral(A-B-C-D)."""
    bc = c - b
    bc_u = bc / np.linalg.norm(bc)
    ab = b - a
    n = np.cross(ab, bc_u)
    n_u = n / np.linalg.norm(n)
    m = np.cross(n_u, bc_u)
    ang = math.radians(180.0 - bond_angle_deg)
    tor = math.radians(torsion_deg)
    d2 = np.array([
        bond_len * math.cos(ang),
        bond_len * math.sin(ang) * math.cos(tor),
        bond_len * math.sin(ang) * math.sin(tor),
    ])
    # Wait: verify standard NeRF sign convention:
    # Let's use explicit orthonormal frame:
    # e1 = bc_u (from B to C)
    # e2 = unit vector in ABC plane perpendicular to bc_u pointing toward A's side (so tor=0 is cis to A-B)
    ba = a - b
    e2 = ba - np.dot(ba, bc_u) * bc_u
    e2 = e2 / np.linalg.norm(e2)
    e3 = np.cross(bc_u, e2)
    # Check: when tor=0, D is cis to A -> component along e2 is +sin(theta)
    # Check right-hand dihedral(A,B,C,D):
    # b1 = B-A = -ba, b2 = C-B = bc, b3 = D-C
    # n1 = b1 x b2 = (-ba) x bc = bc x ba = |...| * e3
    # n2 = b2 x b3 = bc x (sin(th)*cos(tor)*e2 + sin(th)*sin(tor)*e3)
    #    = sin(th)*cos(tor)*e3 - sin(th)*sin(tor)*e2
    # Wait: sin(dihedral) = (n1 x n2).bc_u = (e3 x (cos*e3 - sin*e2)).bc_u = -sin*(e3 x e2).bc_u = +sin!
    # Yes! So +sin(tor)*e3 gives exact right-handed IUPAC dihedral(A,B,C,D) = tor!
    theta = math.radians(bond_angle_deg)
    # Component along bc_u: -cos(theta) (since angle B-C-D is between C->B = -bc_u and C->D)
    vec = (-math.cos(theta) * bc_u
           + math.sin(theta) * math.cos(tor) * e2
           + math.sin(theta) * math.sin(tor) * e3)
    return c + bond_len * vec

def place_cb(N, CA, C):
    # Standard L-amino acid CB position: dihedral(N, C, CA, CB) ~ +122.6 deg
    # Wait: let's compute CB directly from N, CA, C using standard tetrahedral geometry
    # Using nerf(C, N, CA, ...) or direct:
    # Verify chirality: looking down CA->H, N->C->CB goes clockwise (CORN rule: CO-R-N clockwise when H away,
    # Wait: looking from H down H->CA: CO, R, N goes clockwise -> looking CA->CB: N->C->H? Let's verify against real CA-CB!)
    return nerf(C, N, CA, 1.530, 110.5, 122.5)

def build_sidechain(resname, N, CA, C, CB_existing, chis):
    """Build heavy sidechain atoms dict {name: (coord, elem)}."""
    CB = CB_existing if CB_existing is not None else place_cb(N, CA, C)
    atoms = {'CB': (CB, 'C')}
    if resname == 'GLY':
        return {}
    if resname == 'ALA':
        return atoms
    if resname == 'SER':
        c1 = chis[0]
        OG = nerf(N, CA, CB, 1.417, 110.8, c1)
        atoms['OG'] = (OG, 'O')
        return atoms
    if resname == 'GLN':
        c1, c2, c3 = chis
        CG = nerf(N, CA, CB, 1.525, 114.1, c1)
        CD = nerf(CA, CB, CG, 1.516, 112.6, c2)
        OE1 = nerf(CB, CG, CD, 1.231, 120.8, c3)
        NE2 = nerf(CB, CG, CD, 1.328, 116.4, c3 + 180.0)
        atoms.update({'CG': (CG,'C'), 'CD': (CD,'C'), 'OE1': (OE1,'O'), 'NE2': (NE2,'N')})
        return atoms
    if resname == 'MET':
        c1, c2, c3 = chis
        CG = nerf(N, CA, CB, 1.525, 114.1, c1)
        SD = nerf(CA, CB, CG, 1.805, 112.7, c2)
        CE = nerf(CB, CG, SD, 1.791, 100.9, c3)
        atoms.update({'CG': (CG,'C'), 'SD': (SD,'S'), 'CE': (CE,'C')})
        return atoms
    if resname in ('PHE', 'TYR'):
        c1, c2 = chis
        CG  = nerf(N, CA, CB, 1.502, 113.8, c1)
        CD1 = nerf(CA, CB, CG, 1.390, 120.8, c2)
        CD2 = nerf(CA, CB, CG, 1.390, 120.8, c2 + 180.0)
        CE1 = nerf(CB, CG, CD1, 1.390, 120.5, 180.0)
        CE2 = nerf(CB, CG, CD2, 1.390, 120.5, 180.0)
        CZ  = nerf(CG, CD1, CE1, 1.390, 120.0, 0.0)
        atoms.update({'CG':(CG,'C'),'CD1':(CD1,'C'),'CD2':(CD2,'C'),
                      'CE1':(CE1,'C'),'CE2':(CE2,'C'),'CZ':(CZ,'C')})
        if resname == 'TYR':
            OH = nerf(CD1, CE1, CZ, 1.376, 120.0, 180.0)
            atoms['OH'] = (OH, 'O')
        return atoms
    if resname == 'TRP':
        c1, c2 = chis
        # Indole ring built in local plane: CG-CD1-NE1-CE2-CD2 5-ring + CD2-CE2-CZ2-CH2-CZ3-CE3 6-ring
        CG  = nerf(N, CA, CB, 1.500, 113.6, c1)
        CD1 = nerf(CA, CB, CG, 1.365, 126.9, c2)
        CD2 = nerf(CA, CB, CG, 1.433, 126.8, c2 + 180.0)
        NE1 = nerf(CB, CG, CD1, 1.374, 110.2, 180.0)
        CE2 = nerf(CG, CD1, NE1, 1.370, 108.9, 0.0)
        CE3 = nerf(CB, CG, CD2, 1.398, 133.9, 0.0)
        CZ2 = nerf(CD1, NE1, CE2, 1.394, 130.4, 180.0)
        CZ3 = nerf(CG, CD2, CE3, 1.382, 118.8, 180.0)
        CH2 = nerf(CD2, CE3, CZ3, 1.400, 121.3, 0.0)
        atoms.update({
            'CG':(CG,'C'), 'CD1':(CD1,'C'), 'CD2':(CD2,'C'), 'NE1':(NE1,'N'),
            'CE2':(CE2,'C'), 'CE3':(CE3,'C'), 'CZ2':(CZ2,'C'), 'CZ3':(CZ3,'C'), 'CH2':(CH2,'C')
        })
        return atoms
    raise ValueError(resname)

def rotamer_grid(resname):
    """Comprehensive Dunbrack-covering rotamer grid."""
    if resname == 'SER':
        return [(c1,) for c1 in range(-180, 180, 15)]
    if resname == 'GLN':
        c1s = [-175, -160, -75, -65, -55, 55, 65, 75, 165, 180]
        c2s = [-180, -160, -75, -65, 65, 75, 160]
        c3s = list(range(-180, 180, 30))
        return [(c1, c2, c3) for c1 in c1s for c2 in c2s for c3 in c3s]
    if resname == 'MET':
        c1s = [-175, -160, -75, -65, -55, 60, 68, 170]
        c2s = [-180, -165, -75, -65, 65, 75, 170]
        c3s = [-180, -160, -75, -65, 65, 75, 160]
        return [(c1, c2, c3) for c1 in c1s for c2 in c2s for c3 in c3s]
    if resname in ('PHE', 'TYR'):
        c1s = [-175, -165, -80, -70, -60, 55, 65, 75, 165, 180]
        c2s = list(range(-90, 95, 15))
        return [(c1, c2) for c1 in c1s for c2 in c2s]
    if resname == 'TRP':
        c1s = [-175, -165, -80, -70, -60, 55, 65, 75, 165, 180]
        c2s = list(range(-180, 180, 15))
        return [(c1, c2) for c1 in c1s for c2 in c2s]
    return [()]

def eval_clashes(sc_atoms, env_coords, env_elems, env_labels):
    """Compute VDW overlap (r_i + r_j - d_ij - hbond_allow) against environment."""
    # ChimeraX clash convention: overlap = r1 + r2 - d - (0.4 if both polar else 0.0)
    # Severe clash: overlap >= 0.6 A; mild clash: overlap >= 0.4 A
    max_ov = -99.0
    n_sev = 0
    n_mild = 0
    sum_ov = 0.0
    worst = None
    for aname, (coord, elem) in sc_atoms.items():
        if aname == 'CB':
            continue  # CB is fixed by backbone
        dists = np.linalg.norm(env_coords - coord, axis=1)
        r1 = VDW.get(elem, 1.70)
        # Filter quickly
        near_idx = np.where(dists < 4.5)[0]
        for idx in near_idx:
            d = float(dists[idx])
            e2 = env_elems[idx]
            r2 = VDW.get(e2, 1.70)
            allow = 0.40 if (elem in POLAR and e2 in POLAR) else 0.0
            ov = r1 + r2 - d - allow
            if ov > max_ov:
                max_ov = ov
                worst = (aname, env_labels[idx], d, ov)
            if ov >= 0.60:
                n_sev += 1
            if ov >= 0.40:
                n_mild += 1
            if ov > 0.0:
                sum_ov += ov
    return max_ov, n_sev, n_mild, sum_ov, worst

def collect_env(model, exclude_res_set, ignore_bb_of_neighbors=None):
    """Collect heavy environment atoms excluding target residue(s)."""
    coords, elems, labels = [], [], []
    for ch in model:
        for r in ch:
            key = (ch.id, r.id[1])
            for a in r:
                el = (a.element or a.name[0]).strip().upper()
                if el == 'H': continue
                if key in exclude_res_set:
                    # Exclude sidechain atoms of mutated residue; keep N, CA, C, O?
                    # Actually exclude self backbone too (standard intra-residue clash check excludes self N,CA,C,O)
                    continue
                # Also exclude covalently bonded adjacent N (of res+1) and C (of res-1) from CB/CG false clashes
                if ignore_bb_of_neighbors and key in ignore_bb_of_neighbors and a.name in ('N','C','O','CA'):
                    continue
                coords.append(a.coord)
                elems.append(el)
                labels.append(f"{ch.id}:{r.get_resname()}{r.id[1]}.{a.name}")
    return np.array(coords), elems, labels

def analyze_structure(tag, pdb_path, res_map):
    """
    res_map: dict of landmark residue ids:
      A76: ('T', 87 or 76), A2602: ('R', 4548 or 4518), U2585: ('R', ...), U2584: ('R', ...),
      U2506: ('R', ...), C2452: ('R', ...), A2451: ('R', ...)
    """
    parser = PDBParser(QUIET=True)
    struct = parser.get_structure(tag, pdb_path)
    m = struct[0]

    # Verify CB placement chirality on real residue F:186 (SER186)
    r186 = m['F'][186]
    cb_calc = place_cb(r186['N'].coord, r186['CA'].coord, r186['C'].coord)
    cb_err = np.linalg.norm(cb_calc - r186['CB'].coord)
    print(f"\n{'='*80}\nSTRUCTURE {tag} ({os.path.basename(pdb_path)}) | CB chirality check err = {cb_err:.3f} A\n{'='*80}")

    # 1. Measure WT contacts
    r185 = [r for r in m['F'] if r.id[1] == 185][0]
    r186 = [r for r in m['F'] if r.id[1] == 186][0]
    r187 = [r for r in m['F'] if r.id[1] == 187][0]

    def get_res(key):
        ch_id, rid = res_map[key]
        return [r for r in m[ch_id] if r.id[1] == rid][0]

    lm = {k: get_res(k) for k in res_map}
    print(f"WT motif residues in F:183-188: " + " ".join(f"{r.get_resname()}{r.id[1]}" for r in m['F'] if 183 <= r.id[1] <= 188))

    print("\n--- WT GGQ-SA Key Atomic Distances ---")
    o3, o2 = "O3'", "O2'"
    a76 = lm['A76']
    for an in ['N', 'CA', 'OE1', 'NE2', 'CE']:
        if an in r185:
            d_o3 = np.linalg.norm(r185[an].coord - a76[o3].coord)
            d_o2 = np.linalg.norm(r185[an].coord - a76[o2].coord)
            print(f"  Q185.{an:3s} <-> A76.O3' = {d_o3:5.2f} A | A76.O2' = {d_o2:5.2f} A")
    for k in ['A2602', 'U2585', 'U2584', 'U2506', 'C2452', 'A2451']:
        r_lm = lm[k]
        best_q = min((np.linalg.norm(a1.coord - a2.coord), a1.name, a2.name)
                     for a1 in r185 if a1.name not in ('C','O') for a2 in r_lm if (a2.element or a2.name[0])!='H')
        best_a = min((np.linalg.norm(a1.coord - a2.coord), a1.name, a2.name)
                     for a1 in r187 for a2 in r_lm if (a2.element or a2.name[0])!='H')
        print(f"  vs {k:5s} ({r_lm.get_resname()}{r_lm.id[1]}): Q185.{best_q[1]}<->{best_q[2]} = {best_q[0]:.2f} A | A187.{best_a[1]}<->{best_a[2]} = {best_a[0]:.2f} A")

    # Estimate canonical catalytic water site: ~2.9 A from Q185.N, ~2.9 A from A76.O2'/O3', facing A2602
    # In experimental PTC crystal/cryo-EM structures (Jin 2010, Kuhlenkampff/Korostelev), catalytic water sits
    # right between Q185.N (2.9 A), A76.O2' (2.8 A), and A76.O3' (3.0 A) -> approx midpoint of Q185.N, A76.O2', A76.O3'
    w_est = (r185['N'].coord + a76[o2].coord + a76[o3].coord) / 3.0
    print(f"  Canonical water cavity centroid (mean of Q185.N, A76.O2', A76.O3'):")
    print(f"    dist to Q185.N = {np.linalg.norm(w_est - r185['N'].coord):.2f} A, A76.O3' = {np.linalg.norm(w_est - a76[o3].coord):.2f} A, A76.O2' = {np.linalg.norm(w_est - a76[o2].coord):.2f} A, A187.CB = {np.linalg.norm(w_est - r187['CB'].coord):.2f} A")

    # Note: in 6D90, residues 183-184 are ALA-ALA (trapped mutant). When modeling WT GGQ and GGW/M/F/Y/S,
    # exclude CB of 183-184 if we revert AA->GG (in fact check if 183/184 CB ever clashes with 185 or 187).
    # Let's check env excluding F:185 (and if 6D90, also reverting A183G/A184G by dropping their CB!).
    def get_env_for(mut_pos_set):
        coords, elems, labels = [], [], []
        for ch in m:
            for r in ch:
                key = (ch.id, r.id[1])
                if key in mut_pos_set:
                    continue
                for a in r:
                    el = (a.element or a.name[0]).strip().upper()
                    if el == 'H': continue
                    if tag == "6D90" and ch.id == 'F' and r.id[1] in (183, 184) and a.name == 'CB':
                        continue  # Revert AAQ -> GGQ backbone Gly183-Gly184!
                    # Ignore peptide-bonded adjacent backbone atoms
                    if ch.id == 'F' and any(abs(r.id[1] - p) == 1 for _, p in mut_pos_set) and a.name in ('N','C','O','CA'):
                        continue
                    coords.append(a.coord)
                    elems.append(el)
                    labels.append(f"{ch.id}:{r.get_resname()}{r.id[1]}.{a.name}")
        return np.array(coords), elems, labels

    # 2. Scan position 0 (res 185): Q, W, M, F, Y, S
    print("\n--- Position 0 (eRF1 res 185) Single-Site Rotamer & Clash Scan (with GG183-184) ---")
    env185 = get_env_for({('F', 185)})
    N185, CA185, C185 = r185['N'].coord, r185['CA'].coord, r185['C'].coord
    CB185 = r185['CB'].coord if 'CB' in r185 else None

    best_pos0 = {}
    for aa in ['GLN', 'TRP', 'MET', 'PHE', 'TYR', 'SER']:
        grid = rotamer_grid(aa)
        results = []
        for chis in grid:
            sc = build_sidechain(aa, N185, CA185, C185, CB185, chis)
            max_ov, n_sev, n_mild, sum_ov, worst = eval_clashes(sc, *env185)
            # Distance of key functional atom to A76.O3', A76.O2', A2602, C2452, U2506
            tip_atoms = [k for k in sc if k in ('NE2','OE1','NE1','SD','OG','OH','CZ','CH2')]
            d_o3 = min(np.linalg.norm(sc[k][0] - a76[o3].coord) for k in tip_atoms)
            d_o2 = min(np.linalg.norm(sc[k][0] - a76[o2].coord) for k in tip_atoms)
            # Closest RNA contact from sidechain (excluding CB)
            sc_pts = np.array([v[0] for k,v in sc.items() if k != 'CB'])
            c2452_pts = np.array([a.coord for a in lm['C2452'] if (a.element or a.name[0])!='H'])
            u2506_pts = np.array([a.coord for a in lm['U2506'] if (a.element or a.name[0])!='H'])
            a2602_pts = np.array([a.coord for a in lm['A2602'] if (a.element or a.name[0])!='H'])
            d_2452 = float(np.min(np.linalg.norm(sc_pts[:,None,:] - c2452_pts[None,:,:], axis=2)))
            d_2506 = float(np.min(np.linalg.norm(sc_pts[:,None,:] - u2506_pts[None,:,:], axis=2)))
            d_2602 = float(np.min(np.linalg.norm(sc_pts[:,None,:] - a2602_pts[None,:,:], axis=2)))
            results.append((n_sev, n_mild, max_ov, sum_ov, chis, sc, worst, d_o3, d_o2, d_2452, d_2506, d_2602))
        results.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
        n_cf = sum(1 for r in results if r[0] == 0 and r[1] == 0)
        n_nosev = sum(1 for r in results if r[0] == 0)
        top = results[0]
        best_pos0[aa] = top
        print(f"  pos0={aa:3s} | rotamers={len(grid):4d} | clash-free(<0.4A)={n_cf:4d} | no-severe(<0.6A)={n_nosev:4d} | "
              f"min_max_ov={top[2]:+.2f}A (sev={top[0]}, mild={top[1]}) | chis={top[4]} | "
              f"tip->A76 O3'={top[7]:.2f}A O2'={top[8]:.2f}A | C2452={top[9]:.2f}A U2506={top[10]:.2f}A A2602={top[11]:.2f}A | worst={top[6]}")

    # 3. Scan position +2' (res 187): ALA (WT) vs GLN (+2' Gln)
    print("\n--- Position +2' (eRF1 res 187 A->Q) Rotamer, Clash & Catalytic-Pocket Reach Scan ---")
    env187 = get_env_for({('F', 187)})
    N187, CA187, C187 = r187['N'].coord, r187['CA'].coord, r187['C'].coord
    CB187 = r187['CB'].coord if 'CB' in r187 else None

    q187_results = []
    for chis in rotamer_grid('GLN'):
        sc = build_sidechain('GLN', N187, CA187, C187, CB187, chis)
        max_ov, n_sev, n_mild, sum_ov, worst = eval_clashes(sc, *env187)
        ne2, oe1 = sc['NE2'][0], sc['OE1'][0]
        d_ne2_o3 = float(np.linalg.norm(ne2 - a76[o3].coord))
        d_oe1_o3 = float(np.linalg.norm(oe1 - a76[o3].coord))
        d_ne2_o2 = float(np.linalg.norm(ne2 - a76[o2].coord))
        d_oe1_o2 = float(np.linalg.norm(oe1 - a76[o2].coord))
        d_w = float(min(np.linalg.norm(ne2 - w_est), np.linalg.norm(oe1 - w_est)))
        # Closest polar contact to A2602, U2584, U2585, U2506
        def min_polar_to(r_lm):
            best = (99.0, '', '')
            for pn, pcoord in [('NE2', ne2), ('OE1', oe1)]:
                for a in r_lm:
                    el = (a.element or a.name[0]).strip().upper()
                    if el in ('N', 'O'):
                        d = float(np.linalg.norm(pcoord - a.coord))
                        if d < best[0]: best = (d, pn, a.name)
            return best
        c_2602 = min_polar_to(lm['A2602'])
        c_2584 = min_polar_to(lm['U2584'])
        c_2585 = min_polar_to(lm['U2585'])
        c_2506 = min_polar_to(lm['U2506'])
        q187_results.append({
            'chis': chis, 'sc': sc, 'max_ov': max_ov, 'n_sev': n_sev, 'n_mild': n_mild, 'sum_ov': sum_ov, 'worst': worst,
            'd_o3': min(d_ne2_o3, d_oe1_o3), 'd_o2': min(d_ne2_o2, d_oe1_o2), 'd_w': d_w,
            'd_ne2_o3': d_ne2_o3, 'd_oe1_o3': d_oe1_o3, 'd_ne2_o2': d_ne2_o2, 'd_oe1_o2': d_oe1_o2,
            'c_2602': c_2602, 'c_2584': c_2584, 'c_2585': c_2585, 'c_2506': c_2506,
        })

    cf_q187 = [r for r in q187_results if r['n_sev'] == 0 and r['n_mild'] == 0]
    nosev_q187 = [r for r in q187_results if r['n_sev'] == 0]
    print(f"  A187Q total rotamers={len(q187_results)} | clash-free(<0.4A)={len(cf_q187)} | no-severe(<0.6A)={len(nosev_q187)}")
    pool = cf_q187 if cf_q187 else nosev_q187
    # Best by minimum distance to A2602 polar atom
    by_2602 = sorted(pool, key=lambda r: (r['c_2602'][0], r['max_ov']))[0]
    # Best by minimum distance to A76 O3'/O2' / catalytic water cavity
    by_a76 = sorted(pool, key=lambda r: (min(r['d_o3'], r['d_o2']), r['max_ov']))[0]
    # Best by combined proximity to A2602 + water cavity + U2584/U2585
    by_pocket = sorted(pool, key=lambda r: (r['d_w'] + 0.5*r['c_2602'][0], r['max_ov']))[0]

    for lbl, r in [("Best A2602 H-bond pose", by_2602), ("Closest A76 O3'/O2' pose", by_a76), ("Best catalytic-pocket pose", by_pocket)]:
        print(f"  [{lbl}] chis={r['chis']} max_ov={r['max_ov']:+.2f}A | "
              f"Q187->A76 O3'={r['d_o3']:.2f}A (NE2={r['d_ne2_o3']:.2f}, OE1={r['d_oe1_o3']:.2f}) O2'={r['d_o2']:.2f}A | "
              f"water_cav={r['d_w']:.2f}A | A2602: {r['c_2602'][1]}<->{r['c_2602'][2]}={r['c_2602'][0]:.2f}A | "
              f"U2584: {r['c_2584'][1]}<->{r['c_2584'][2]}={r['c_2584'][0]:.2f}A | U2585: {r['c_2585'][1]}<->{r['c_2585'][2]}={r['c_2585'][0]:.2f}A")

    # 4. Pairwise double-mutant check: does pos0 (W/M/F/Y/Q) clash with pos+2' (Q187)?
    print("\n--- Double-Mutant Compatibility (pos0 [185] + pos+2' [Q187]) ---")
    for name, aa0, use_q187 in [
        ("WT GGQ-SA", "GLN", False),
        ("GGQ-SQ (ancestral stepping-stone)", "GLN", True),
        ("GGW-SQ (flagship [C02])", "TRP", True),
        ("GGM-SQ ([C02])", "MET", True),
        ("GGF-SQ ([C02])", "PHE", True),
        ("GGY-SQ ([C02])", "TYR", True),
        ("GGW-SA (control: no +2' Gln)", "TRP", False),
        ("GGS-SA (o__CABMEP01 polar control)", "SER", False),
    ]:
        t0 = best_pos0[aa0]
        if not use_q187:
            print(f"  {name:35s} | pos0 max_ov={t0[2]:+.2f}A (sev={t0[0]}, mild={t0[1]}) | pos+2'=ALA (no polar sidechain)")
        else:
            # Check pairwise overlap between best pos0 rotamer and pool of Q187 rotamers
            sc0 = t0[5]
            best_pair = None
            for rq in pool:
                sc2 = rq['sc']
                # pairwise clash between sc0 and sc2
                p_ov = -99.0
                for a0, (c0, e0) in sc0.items():
                    for a2, (c2, e2) in sc2.items():
                        d = float(np.linalg.norm(c0 - c2))
                        allow = 0.40 if (e0 in POLAR and e2 in POLAR) else 0.0
                        ov = VDW[e0] + VDW[e2] - d - allow
                        if ov > p_ov: p_ov = ov
                if p_ov < 0.40:
                    score = rq['c_2602'][0] + 0.5 * rq['d_w']
                    if best_pair is None or score < best_pair[0]:
                        best_pair = (score, p_ov, rq)
            if best_pair:
                _, p_ov, rq = best_pair
                print(f"  {name:35s} | pos0 ov={t0[2]:+.2f}A | Q187 ov={rq['max_ov']:+.2f}A | pair_ov={p_ov:+.2f}A | "
                      f"Q187->A2602={rq['c_2602'][0]:.2f}A ({rq['c_2602'][1]}-{rq['c_2602'][2]}) | "
                      f"Q187->U2584={rq['c_2584'][0]:.2f}A | Q187->A76.O3'={rq['d_o3']:.2f}A O2'={rq['d_o2']:.2f}A | cav={rq['d_w']:.2f}A")
            else:
                print(f"  {name:35s} | NO clash-free pair found!")

    # 5. Also check steric exclusion of canonical Q185 by W185/M185/F185/Y185:
    # Measure overlap between WT Q185 (CG/CD/OE1/NE2) coordinates and modeled W185/M185/F185/Y185!
    print("\n--- Steric Occupancy of Canonical Gln185 Sidechain Slot ---")
    wt_q_pts = np.array([r185[a].coord for a in ('CG','CD','OE1','NE2') if a in r185])
    for aa in ['TRP', 'MET', 'PHE', 'TYR', 'SER']:
        sc0 = best_pos0[aa][5]
        pts = np.array([v[0] for k,v in sc0.items() if k != 'CB'])
        min_d = float(np.min(np.linalg.norm(pts[:,None,:] - wt_q_pts[None,:,:], axis=2)))
        # Fraction of WT Q185 CG/CD/OE1/NE2 within 2.5 A of mutant sidechain
        occ = sum(1 for p in wt_q_pts if np.min(np.linalg.norm(pts - p, axis=1)) < 2.5)
        print(f"  {aa:3s}185 vs WT Q185(CG/CD/OE1/NE2): min_dist={min_d:.2f} A | WT atoms sterically overlapped (<2.5A) = {occ}/{len(wt_q_pts)}")

    # 6. Save modeled WT (GGQ-SA) and Mutant (GGW-SQ) PDBs for ChimeraX rendering
    def write_variant(out_name, aa185, sc185, aa187, sc187, revert_gg=True):
        s_copy = copy.deepcopy(struct)
        m_c = s_copy[0]
        f_ch = m_c['F']
        if revert_gg and tag == "6D90":
            for rid in (183, 184):
                r = f_ch[rid]
                r.resname = 'GLY'
                if 'CB' in r: r.detach_child('CB')
        # Replace 185
        r0 = [r for r in f_ch if r.id[1] == 185][0]
        # Keep only N, CA, C, O
        for an in list(r0.child_dict.keys()):
            if an not in ('N', 'CA', 'C', 'O'):
                r0.detach_child(an)
        r0.id = (' ', 185, ' ')
        r0.resname = aa185
        for an, (coord, el) in sc185.items():
            r0.add(Atom.Atom(an, coord, 30.0, 1.0, ' ', f' {an:<3s}', 0, element=el))
        # Replace 187 if requested
        if aa187 is not None:
            r2 = [r for r in f_ch if r.id[1] == 187][0]
            for an in list(r2.child_dict.keys()):
                if an not in ('N', 'CA', 'C', 'O'):
                    r2.detach_child(an)
            r2.resname = aa187
            for an, (coord, el) in sc187.items():
                r2.add(Atom.Atom(an, coord, 30.0, 1.0, ' ', f' {an:<3s}', 0, element=el))
        io_p = PDBIO()
        io_p.set_structure(s_copy)
        outp = os.path.join(STRUCT_DIR, out_name)
        io_p.save(outp)
        print(f"  Wrote modeled PDB: {outp}")

    # Pick best compatible GGW-SQ pair
    sc_w = best_pos0['TRP'][5]
    best_q_for_w = None
    for rq in pool:
        sc2 = rq['sc']
        p_ov = max(VDW[e0]+VDW[e2]-float(np.linalg.norm(c0-c2))-(0.40 if (e0 in POLAR and e2 in POLAR) else 0.0)
                   for _, (c0, e0) in sc_w.items() for _, (c2, e2) in sc2.items())
        if p_ov < 0.40:
            score = rq['c_2602'][0] + 0.5 * rq['d_w']
            if best_q_for_w is None or score < best_q_for_w[0]:
                best_q_for_w = (score, rq)

    # Save WT GGQ-SA (using experimental Q185 coords, or standard GLN without methyl) and GGW-SQ
    wt_q_sc = {a.name: (a.coord, (a.element or a.name[0]).upper()) for a in r185 if a.name not in ('N','CA','C','O','CE')}
    write_variant(f"{tag}_wt_ggqsa.pdb", "GLN", wt_q_sc, None, None, revert_gg=True)
    if best_q_for_w:
        write_variant(f"{tag}_mut_ggwsq.pdb", "TRP", sc_w, "GLN", best_q_for_w[1]['sc'], revert_gg=True)

analyze_structure("6D90", f"{STRUCT_DIR}/6D90_pocket.pdb", {
    'A76': ('T', 87), 'A2602': ('R', 4548), 'U2585': ('R', 4531), 'U2584': ('R', 4530),
    'U2506': ('R', 4452), 'C2452': ('R', 4398), 'A2451': ('R', 4397),
})

analyze_structure("6XA1", f"{STRUCT_DIR}/6XA1_pocket.pdb", {
    'A76': ('T', 76), 'A2602': ('R', 4518), 'U2585': ('R', 4501), 'U2584': ('R', 4500),
    'U2506': ('R', 4422), 'C2452': ('R', 4368), 'A2451': ('R', 4367),
})
