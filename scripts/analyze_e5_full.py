import os, subprocess
import numpy as np
from Bio.PDB import PDBParser

STRUCTS = "/home/fred/ncaa_screen/research/track_e_3d_modeling/structures"
wt_fib_pdb = f"{STRUCTS}/e5_3pla_fib_wt.pdb"

# Verify exact 3PLA Fibrillarin catalytic tetrad residue numbers (K60, D153, K182, H223) and surrounding pocket
pp = PDBParser(QUIET=True)
m_wt = pp.get_structure("WT", wt_fib_pdb)[0]
fib = m_wt['E']
sub = m_wt['I']
sah = [r for r in fib.get_residues() if r.get_resname().strip() == 'SAH'][0]

print("=== 3PLA Fibrillarin Chain E Tetrad Verification ===")
for rnum in [60, 150, 153, 182, 223]:
    if (' ', rnum, ' ') in fib:
        print(f"  Chain E res {rnum}: {fib[(' ', rnum, ' ')].get_resname()}")

# Full Dunbrack rotamer sweep for H223N, H223T, and control H223Q/H223S in ChimeraX
cx_py = f"""
import numpy as np
from chimerax.core.commands import run

STRUCTS = "{STRUCTS}"
wt_pdb = "{wt_fib_pdb}"
lib = session.rotamers.library('Dunbrack')

# First inspect WT H223 H-bonds & clashes
run(session, "close all")
m = run(session, f"open {{wt_pdb}}")[0]
print("\\n=== WT 3PLA H223 H-bonds & clashes ===")
run(session, "hbonds /E:223 log true")
run(session, "clashes /E:223 overlapCutoff 0.4 hbondAllowance 0.4 log true")
run(session, "hbonds /E:60,153,182,223 restrict /I:3,4|/E:60,153,182,223,301 log true")

for mut_aa, out_name in [('ASN', 'e5_3pla_H223N.pdb'), ('THR', 'e5_3pla_H223T.pdb')]:
    run(session, "close all")
    m = run(session, f"open {{wt_pdb}}")[0]
    res = [r for r in m.residues if r.chain_id == 'E' and r.number == 223][0]
    rparams = lib.rotamer_params(mut_aa, res.phi, res.psi)
    print(f"\\n=== ROTAMER SWEEP: Fibrillarin H223 -> {{mut_aa}} ({{len(rparams)}} Dunbrack rotamers; phi={{res.phi:.1f}}, psi={{res.psi:.1f}}) ===")
    rows = []
    for idx, rp in enumerate(rparams, 1):
        run(session, "close all")
        m = run(session, f"open {{wt_pdb}}")[0]
        run(session, f"swapaa /E:223 {{mut_aa}} criteria {{idx}} rotLib Dunbrack log false")
        cl6 = run(session, "clashes /E:223 overlapCutoff 0.6 hbondAllowance 0.4 log false")
        cl4 = run(session, "clashes /E:223 overlapCutoff 0.4 hbondAllowance 0.4 log false")
        hb = run(session, "hbonds /E:223 log false")
        n6 = len(cl6) if cl6 else 0
        n4 = len(cl4) if cl4 else 0
        nhb = len(hb) if hb else 0
        r223 = [r for r in m.residues if r.chain_id == 'E' and r.number == 223][0]
        rk60 = [r for r in m.residues if r.chain_id == 'E' and r.number == 60][0]
        rk182 = [r for r in m.residues if r.chain_id == 'E' and r.number == 182][0]
        rd153 = [r for r in m.residues if r.chain_id == 'E' and r.number == 153][0]
        ra3 = [r for r in m.residues if r.chain_id == 'I' and r.number == 3][0]
        ru4 = [r for r in m.residues if r.chain_id == 'I' and r.number == 4][0]
        a3_o2 = ra3.find_atom("O2'").coord
        u4_o2 = ru4.find_atom("O2'").coord
        u4_o4 = ru4.find_atom("O4'").coord
        k60_nz = rk60.find_atom("NZ").coord
        k182_nz = rk182.find_atom("NZ").coord
        if mut_aa == 'ASN':
            od1 = r223.find_atom("OD1").coord
            nd2 = r223.find_atom("ND2").coord
            d_od1_a3 = float(np.linalg.norm(od1 - a3_o2))
            d_nd2_a3 = float(np.linalg.norm(nd2 - a3_o2))
            d_a3 = min(d_od1_a3, d_nd2_a3)
            d_u4o4 = min(float(np.linalg.norm(od1 - u4_o4)), float(np.linalg.norm(nd2 - u4_o4)))
            d_u4o2 = min(float(np.linalg.norm(od1 - u4_o2)), float(np.linalg.norm(nd2 - u4_o2)))
            d_k60 = min(float(np.linalg.norm(od1 - k60_nz)), float(np.linalg.norm(nd2 - k60_nz)))
            d_k182 = min(float(np.linalg.norm(od1 - k182_nz)), float(np.linalg.norm(nd2 - k182_nz)))
            # Check H-bonds specifically to substrate RNA chain I or K60/K182
            hb_sub = run(session, "hbonds /E:223 restrict /I|/E:60,153,182 log false")
            nhb_sub = len(hb_sub) if hb_sub else 0
            print(f"  Rot #{{idx:2d}} (p={{rp.p:.3f}}, chi={{[round(c,1) for c in rp.chis]}}): cl>0.6={{n6:2d}}, cl>0.4={{n4:2d}}, hb={{nhb}} (sub/tet={{nhb_sub}}) | OD1/ND2..A3:O2'={{d_od1_a3:.2f}}/{{d_nd2_a3:.2f}} | ..U4:O4'={{d_u4o4:.2f}} | ..U4:O2'={{d_u4o2:.2f}} | ..K60={{d_k60:.2f}} | ..K182={{d_k182:.2f}}")
            rows.append((n6, n4, d_a3, -rp.p, idx))
        else:
            og1 = r223.find_atom("OG1").coord
            cg2 = r223.find_atom("CG2").coord
            d_a3 = float(np.linalg.norm(og1 - a3_o2))
            d_u4o4 = float(np.linalg.norm(og1 - u4_o4))
            d_u4o2 = float(np.linalg.norm(og1 - u4_o2))
            d_k60 = float(np.linalg.norm(og1 - k60_nz))
            d_k182 = float(np.linalg.norm(og1 - k182_nz))
            hb_sub = run(session, "hbonds /E:223 restrict /I|/E:60,153,182 log false")
            nhb_sub = len(hb_sub) if hb_sub else 0
            print(f"  Rot #{{idx:2d}} (p={{rp.p:.3f}}, chi={{[round(c,1) for c in rp.chis]}}): cl>0.6={{n6:2d}}, cl>0.4={{n4:2d}}, hb={{nhb}} (sub/tet={{nhb_sub}}) | OG1..A3:O2'={{d_a3:.2f}} | ..U4:O4'={{d_u4o4:.2f}} | ..U4:O2'={{d_u4o2:.2f}} | ..K60={{d_k60:.2f}} | ..K182={{d_k182:.2f}}")
            rows.append((n6, n4, d_a3, -rp.p, idx))
    rows.sort()
    best_idx = rows[0][4]
    run(session, "close all")
    m = run(session, f"open {{wt_pdb}}")[0]
    run(session, f"swapaa /E:223 {{mut_aa}} criteria {{best_idx}} rotLib Dunbrack log true")
    print(f"  --- Detailed H-bonds & clashes for selected {{mut_aa}} Rot #{{best_idx}} ---")
    run(session, "hbonds /E:223 log true")
    run(session, "clashes /E:223 overlapCutoff 0.4 hbondAllowance 0.4 log true")
    run(session, f"save {{STRUCTS}}/{{out_name}} models #1")
    print(f"  --> Saved {{STRUCTS}}/{{out_name}}")
"""

with open("/tmp/e5_rot_sweep2.py", "w") as f:
    f.write(cx_py)

res = subprocess.run(["/usr/bin/chimerax", "--nogui", "--offscreen", "--exit", "--cmd", "runscript /tmp/e5_rot_sweep2.py"], capture_output=True, text=True)
print(res.stdout)
if res.stderr:
    print("STDERR:", res.stderr[:500])
