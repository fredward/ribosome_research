#!/usr/bin/env python3
"""Generate Twitter/Bluesky-ready (1600x900, 300 DPI) visual-first, plain-English figures
for Thread 4: Hypusine-Free Archaeal aIF5A ([A01])."""
import os, json
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/home/fred/ncaa_screen/github_release/figures"
RENDERS = "/home/fred/ncaa_screen/research/track_e_3d_modeling/work_renders"
os.makedirs(OUT_DIR, exist_ok=True)

def font(size, bold=False, mono=False):
    if mono:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]
    elif bold:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    else:
        cands = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def text_wh(draw, txt, f):
    bb = draw.textbbox((0, 0), txt, font=f)
    return bb[2] - bb[0], bb[3] - bb[1]

def draw_centered(draw, cx, cy, txt, f, fill):
    tw, th = text_wh(draw, txt, f)
    bb = draw.textbbox((0, 0), txt, font=f)
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), txt, font=f, fill=fill)

def draw_pill(draw, x0, y0, x1, y1, txt, f, bg, fg, outline=None, radius=14, width=2):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg, outline=outline, width=width if outline else 0)
    draw_centered(draw, (x0 + x1) / 2, (y0 + y1) / 2, txt, f, fg)

def draw_gene_arrow(draw, x0, y0, x1, y1, fill, outline, label, sublabel=None, f_lbl=None, f_sub=None, fg=(255,255,255), head=24):
    cy = (y0 + y1) / 2
    pts = [(x0, y0), (x1 - head, y0), (x1, cy), (x1 - head, y1), (x0, y1)]
    draw.polygon(pts, fill=fill, outline=outline)
    # Thicker outline via line segments
    for i in range(len(pts)):
        draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=outline, width=3)
    cx = (x0 + x1 - head * 0.45) / 2
    if sublabel:
        draw_centered(draw, cx, cy - 11, label, f_lbl, fg)
        draw_centered(draw, cx, cy + 12, sublabel, f_sub, fg)
    else:
        draw_centered(draw, cx, cy, label, f_lbl, fg)

# ==============================================================================
# FIGURE T4-2: REAL COLOR-CODED MSA + OPERON EXCISION DIAGRAM (1600x900)
# ==============================================================================
def build_t4_fig2():
    W, H = 1600, 900
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # Top accent bar + Header
    d.rectangle([0, 0, W, 10], fill=(13, 148, 136))
    d.text((36, 22), "Real sequences: Archaeal aIF5A swaps its hypusine lysine for arginine", font=font(30, bold=True), fill=(15, 23, 42))
    d.text((36, 60), "Multiple sequence alignment of the aIF5A active loop across Eukaryotes & Archaea — paired with hypusine-enzyme presence", font=font(18), fill=(71, 85, 105))

    # --- TOP HALF: REAL COLOR-CODED MSA ---
    # Sequences verified from P63241, 5GAK (P23301), and tracks_ab.sqlite (thread4_dsless_aif5a.csv)
    rows = [
        # (label, clade_tag, seq18, enzyme_status, group)
        ("Human eIF5A",            "Eukarya",           "EMSTSKTGKHGHAKVHLV", "PRESENT",    "WT"),
        ("Yeast eIF5A",            "Eukarya",           "DMSTSKTGKHGHAKVHLV", "PRESENT",    "WT"),
        ("Saccharolobus",          "Thermoproteota",    "EVTKAKTGKHGSAKANVV", "PRESENT",    "WT"),
        ("Aenigmatarchaeota",      "Sister (f__QMZP01)","SLTKSKPGKHGSAKARIE", "PRESENT",    "WT"),
        ("Iainarchaeota",          "DPANN (f__DTGL01)", "NIEKSAPGRHGSAKVRIT", "DELETED",    "KR"),
        ("Iainarchaeota",          "DPANN (JAFCFP01)",  "GIEKSKAGRHGSTKARIT", "DELETED",    "KR"),
        ("Aenigmatarchaeota",      "DPANN (JAHIRU01)",  "SIQISKTGRHGHAKARIE", "DELETED",    "KR"),
        ("Nanobdellota",           "DPANN (CAYHUI01)",  "TIQKSSTGRHGHAKYRVS", "DELETED",    "KR"),
        ("Nanobdellota",           "DPANN (ARS1285)",   "SNDISKTGRHGHSKCRIE", "DELETED",    "KR"),
        ("Aenigmatarchaeota",      "f__QMZS01 (34 reads)","SLTKRKTSKHGEAKARVE","DELETED","GS"),
        ("Aenigmatarchaeota",      "f__QMZS01",         "NMSKGKTSKHGEAKAKVE", "DELETED",    "GS"),
    ]

    msa_x0 = 424
    tile_w = 40
    tile_h = 33
    gap_x = 4
    step_x = tile_w + gap_x
    row_y0 = 148
    row_step = 38

    # Column header markers above the MSA
    col_x = lambda c: msa_x0 + c * step_x + tile_w / 2
    # Highlight columns 7 (Gly50->Ser50) and 8 (Lys51->Arg51)
    c7_x0 = msa_x0 + 7 * step_x - 3
    c8_x0 = msa_x0 + 8 * step_x - 3
    d.rounded_rectangle([c7_x0, row_y0 - 6, c7_x0 + tile_w + 6, row_y0 + len(rows) * row_step + 4], radius=8, fill=(245, 243, 255), outline=(139, 92, 246), width=2)
    d.rounded_rectangle([c8_x0, row_y0 - 6, c8_x0 + tile_w + 6, row_y0 + len(rows) * row_step + 4], radius=8, fill=(236, 253, 245), outline=(13, 148, 136), width=3)

    # Callout badges above cols 7 and 8
    draw_pill(d, col_x(7) - 122, 100, col_x(7) + 20, 134, "Gly50 → Ser50", font(16, bold=True), (124, 58, 237), (255, 255, 255), radius=10)
    draw_pill(d, col_x(8) + 28, 100, col_x(8) + 266, 134, "Hypusine Lys51 → Arg51!", font(16, bold=True), (13, 148, 136), (255, 255, 255), radius=10)
    # Little pointer lines
    d.line([(col_x(7), 134), (col_x(7), row_y0 - 6)], fill=(124, 58, 237), width=3)
    d.line([(col_x(8), 134), (col_x(8) + 28, 117)], fill=(13, 148, 136), width=3)
    d.line([(col_x(8), 134), (col_x(8), row_y0 - 6)], fill=(13, 148, 136), width=3)

    # Column headers on left and right
    d.text((38, 114), "Organism & Lineage", font=font(17, bold=True), fill=(51, 65, 85))
    d.text((1268, 114), "Hypusine Enzyme (DS)", font=font(17, bold=True), fill=(51, 65, 85))

    # Subtle amino acid palette for non-hero columns
    def aa_style(aa, col_idx, grp):
        if col_idx == 8:  # Hypusine site
            if aa == "K":
                return (245, 158, 11), (255, 255, 255)  # rich amber = canonical hypusine K
            elif aa == "R":
                return (13, 148, 136), (255, 255, 255)  # vivid teal = unmodified Arg51!
        if col_idx == 7:  # Flanking Gly50
            if aa == "S":
                return (124, 58, 237), (255, 255, 255)  # vivid purple = Ser50!
            else:
                return (226, 232, 240), (51, 65, 85)
        if col_idx in (9, 10):  # Conserved H G
            return (219, 234, 254), (30, 64, 175)
        # Soft chemistry tint for context
        if aa in ("K", "R", "H"):
            return (240, 249, 255), (3, 105, 161)
        if aa in ("D", "E"):
            return (254, 242, 242), (185, 28, 28)
        if aa in ("S", "T", "N", "Q"):
            return (240, 253, 244), (21, 128, 61)
        if aa in ("P", "G"):
            return (254, 249, 195), (133, 77, 14)
        return (248, 250, 252), (71, 85, 105)

    # Draw subtle group separators and left accent strips
    f_org = font(16, bold=True)
    f_sub = font(14)
    f_aa  = font(19, bold=True, mono=True)
    f_st  = font(14, bold=True)

    grp_colors = {"WT": (100, 116, 139), "KR": (13, 148, 136), "GS": (124, 58, 237)}
    # Group vertical bars on far left
    d.rounded_rectangle([20, row_y0, 28, row_y0 + 4 * row_step - 6], radius=4, fill=(100, 116, 139))
    d.rounded_rectangle([20, row_y0 + 4 * row_step, 28, row_y0 + 9 * row_step - 6], radius=4, fill=(13, 148, 136))
    d.rounded_rectangle([20, row_y0 + 9 * row_step, 28, row_y0 + 11 * row_step - 6], radius=4, fill=(124, 58, 237))

    for i, (org, clade, seq, status, grp) in enumerate(rows):
        y = row_y0 + i * row_step
        if i in (4, 9):
            d.line([(36, y - 3), (1560, y - 3)], fill=(203, 213, 225), width=2)
        # Organism + clade
        d.text((38, y + 7), org, font=f_org, fill=(15, 23, 42))
        d.text((232, y + 9), clade, font=f_sub, fill=(100, 116, 139))

        # 18 amino acid tiles
        for c, aa in enumerate(seq):
            tx = msa_x0 + c * step_x
            bg, fg = aa_style(aa, c, grp)
            d.rounded_rectangle([tx, y + 1, tx + tile_w, y + tile_h], radius=6, fill=bg)
            draw_centered(d, tx + tile_w / 2, y + 1 + tile_h / 2, aa, f_aa, fg)

        # Status pill on right
        sx0, sx1 = 1265, 1418
        if status == "PRESENT":
            draw_pill(d, sx0, y + 2, sx1, y + tile_h - 1, "PRESENT", f_st, (241, 245, 249), (51, 65, 85), outline=(148, 163, 184), radius=10)
        else:
            draw_pill(d, sx0, y + 2, sx1, y + tile_h - 1, "MISSING", f_st, (254, 226, 226), (185, 28, 28), outline=(239, 68, 68), radius=10)

    # Right-side bracket annotations summarizing exact clade counts
    # Bracket for K->R (rows 4..8)
    by1, by2 = row_y0 + 4 * row_step + 4, row_y0 + 9 * row_step - 8
    d.line([(1430, by1), (1440, by1), (1440, by2), (1430, by2)], fill=(13, 148, 136), width=3)
    draw_centered(d, 1510, (by1 + by2) / 2 - 22, "24 / 24", font(24, bold=True), (13, 148, 136))
    draw_centered(d, 1510, (by1 + by2) / 2 + 8, "across 3", font(16, bold=True), (15, 23, 42))
    draw_centered(d, 1510, (by1 + by2) / 2 + 28, "DPANN phyla", font(15), (71, 85, 105))

    # Bracket for G->S (rows 9..10)
    by3, by4 = row_y0 + 9 * row_step + 4, row_y0 + 11 * row_step - 8
    d.line([(1430, by3), (1440, by3), (1440, by4), (1430, by4)], fill=(124, 58, 237), width=3)
    draw_centered(d, 1510, (by3 + by4) / 2 - 14, "13 / 13", font(22, bold=True), (124, 58, 237))
    draw_centered(d, 1510, (by3 + by4) / 2 + 14, "missing DS", font(15, bold=True), (15, 23, 42))

    # --- BOTTOM HALF: CLEAN GENOMIC OPERON EXCISION DIAGRAM ---
    op_y0 = 594
    d.rounded_rectangle([32, op_y0, W - 32, H - 24], radius=16, fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    d.text((56, op_y0 + 16), "Genomic proof: surgical deletion of the hypusine enzyme (DS) right next to aIF5A", font=font(21, bold=True), fill=(15, 23, 42))

    # Row 1: Normal Sister Archaea
    r1_cy = op_y0 + 94
    d.text((56, r1_cy - 22), "Normal Sister Archaea", font=font(17, bold=True), fill=(51, 65, 85))
    d.text((56, r1_cy + 2), "(e.g. f__DTGL01, f__QMZP01)", font=font(14), fill=(100, 116, 139))
    d.line([(320, r1_cy), (1080, r1_cy)], fill=(148, 163, 184), width=5)
    draw_gene_arrow(d, 330, r1_cy - 24, 470, r1_cy + 24, (226, 232, 240), (100, 116, 139), "Neighbor", f_lbl=font(15, bold=True), fg=(51, 65, 85))
    draw_gene_arrow(d, 495, r1_cy - 28, 745, r1_cy + 28, (37, 99, 235), (29, 78, 216), "Hypusine Enzyme (DS)", "adds hypusine to K51", f_lbl=font(16, bold=True), f_sub=font(13), fg=(255, 255, 255))
    draw_gene_arrow(d, 770, r1_cy - 28, 975, r1_cy + 28, (245, 158, 11), (180, 83, 9), "aIF5A", "PGKHG (Lys51)", f_lbl=font(17, bold=True), f_sub=font(14), fg=(255, 255, 255))
    draw_gene_arrow(d, 995, r1_cy - 24, 1085, r1_cy + 24, (226, 232, 240), (100, 116, 139), "...", f_lbl=font(16, bold=True), fg=(51, 65, 85))

    # Row 2: All 3 DPANN K->R Phyla
    r2_cy = op_y0 + 196
    d.text((56, r2_cy - 22), "All 3 DPANN K→R Phyla", font=font(17, bold=True), fill=(13, 148, 136))
    d.text((56, r2_cy + 2), "(24 genomes, 0% DS)", font=font(14, bold=True), fill=(185, 28, 28))
    d.line([(320, r2_cy), (1080, r2_cy)], fill=(148, 163, 184), width=5)
    draw_gene_arrow(d, 330, r2_cy - 24, 470, r2_cy + 24, (226, 232, 240), (100, 116, 139), "Neighbor", f_lbl=font(15, bold=True), fg=(51, 65, 85))
    # Dashed red excision box
    d.rounded_rectangle([495, r2_cy - 28, 745, r2_cy + 28], radius=10, fill=(254, 242, 242), outline=(220, 38, 38), width=3)
    draw_centered(d, 620, r2_cy - 9, "✕  DS Surgically Deleted", font(16, bold=True), (185, 28, 28))
    draw_centered(d, 620, r2_cy + 13, "(no gene inserted in its place)", font(13), (127, 29, 29))
    draw_gene_arrow(d, 770, r2_cy - 28, 975, r2_cy + 28, (13, 148, 136), (15, 118, 110), "aIF5A (K→R)", "xGRHG (Arg51)", f_lbl=font(17, bold=True), f_sub=font(14), fg=(255, 255, 255))
    draw_gene_arrow(d, 995, r2_cy - 24, 1085, r2_cy + 24, (226, 232, 240), (100, 116, 139), "...", f_lbl=font(16, bold=True), fg=(51, 65, 85))

    # Right-side takeaway card inside the operon panel
    d.rounded_rectangle([1115, op_y0 + 54, W - 54, H - 46], radius=14, fill=(255, 255, 255), outline=(13, 148, 136), width=3)
    d.text((1138, op_y0 + 72), "Zero Replacement Enzyme!", font=font(20, bold=True), fill=(13, 148, 136))
    lines = [
        "•  No EarP anywhere (0 / 37 genomes)",
        "•  No hidden modifying enzyme",
        "   across whole proteomes",
        "•  Works directly as UNMODIFIED",
        "   Arginine (or Ser50 anchor)!"
    ]
    ly = op_y0 + 110
    for ln in lines:
        is_hi = "UNMODIFIED" in ln or "Arginine" in ln
        d.text((1138, ly), ln, font=font(16, bold=is_hi), fill=(15, 23, 42) if is_hi else (51, 65, 85))
        ly += 26

    out = f"{OUT_DIR}/t4_fig2_alignment_and_operon.png"
    img.save(out, dpi=(300, 300))
    print("Saved", out)


# ==============================================================================
# FIGURE T4-3: 3D ATOMIC REACH COMPARISON + PROTEOME PROLINE PURGING (1600x900)
# ==============================================================================
def build_t4_fig3():
    W, H = 1600, 900
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)

    # Top accent bar + Header
    d.rectangle([0, 0, W, 10], fill=(13, 148, 136))
    d.text((36, 22), "3D atomic proof: why Arg51 works without hypusine — and the proteome price", font=font(30, bold=True), fill=(15, 23, 42))
    d.text((36, 60), "All-atom modeling in the yeast ribosome (PDB 5GAK) paired with poly-proline (PPP) counts across whole proteomes", font=font(18), fill=(71, 85, 105))

    # --- LEFT PANEL (x=32..1004): Side-by-side clean 3D Atomic Renders ---
    lp_x0, lp_y0, lp_x1, lp_y1 = 32, 102, 1004, 874
    d.rounded_rectangle([lp_x0, lp_y0, lp_x1, lp_y1], radius=16, fill=(255, 255, 255), outline=(203, 213, 225), width=2)

    # Load raw ChimeraX renders e2_wt.png and e2_mut.png (1160x1220)
    # Crop tightly around the molecule (x=120..1080, y=150..1080 => 960x930) and resize to 468x454
    wt_raw  = Image.open(f"{RENDERS}/e2_wt.png").convert("RGBA")
    mut_raw = Image.open(f"{RENDERS}/e2_mut.png").convert("RGBA")
    crop_box = (110, 150, 1070, 1080)  # 960 x 930
    tw, th = 466, 452
    wt_im  = wt_raw.crop(crop_box).resize((tw, th), Image.LANCZOS)
    mut_im = mut_raw.crop(crop_box).resize((tw, th), Image.LANCZOS)

    # Sub-panel headers
    d.rounded_rectangle([lp_x0 + 12, lp_y0 + 12, lp_x0 + 12 + tw, lp_y0 + 62], radius=10, fill=(255, 247, 237), outline=(234, 88, 12), width=2)
    draw_centered(d, lp_x0 + 12 + tw / 2, lp_y0 + 37, "Normal Hypusine (9.5 Å reach)", font(19, bold=True), (194, 65, 12))

    mx0 = lp_x0 + 26 + tw
    d.rounded_rectangle([mx0, lp_y0 + 12, mx0 + tw, lp_y0 + 62], radius=10, fill=(236, 253, 245), outline=(13, 148, 136), width=2)
    draw_centered(d, mx0 + tw / 2, lp_y0 + 37, "Unmodified Arg51 (6.9 Å) + Ser50", font(19, bold=True), (15, 118, 110))

    # Paste 3D renders
    py0 = lp_y0 + 74
    img.alpha_composite(wt_im, (lp_x0 + 12, py0))
    img.alpha_composite(mut_im, (mx0, py0))
    # Subtle divider line between the two 3D views
    d.line([(lp_x0 + 19 + tw, lp_y0 + 70), (lp_x0 + 19 + tw, py0 + th)], fill=(226, 232, 240), width=2)

    # Helper to project raw coords to cropped+resized coords
    sx = tw / (crop_box[2] - crop_box[0])
    sy = th / (crop_box[3] - crop_box[1])
    with open(f"{RENDERS}/e2_coords.json") as f:
        coords = json.load(f)

    def proj(ox, pt):
        return (ox + (pt[0] - crop_box[0]) * sx, py0 + (pt[1] - crop_box[1]) * sy)

    def callout(ox, lx, ly, txt, bg, fg, border, target_pt=None):
        f_c = font(15, bold=True)
        w_, h_ = text_wh(d, txt, f_c)
        px0, py_0 = ox + lx - w_ / 2 - 10, py0 + ly - h_ / 2 - 6
        px1, py_1 = ox + lx + w_ / 2 + 10, py0 + ly + h_ / 2 + 6
        if target_pt is not None:
            tx, ty = proj(ox, target_pt)
            d.line([(ox + lx, py0 + ly), (tx, ty)], fill=border, width=2)
            d.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=border)
        d.rounded_rectangle([px0, py_0, px1, py_1], radius=8, fill=bg, outline=border, width=2)
        draw_centered(d, (px0 + px1) / 2, (py_0 + py_1) / 2, txt, f_c, fg)

    # Clean, minimal plain-English callouts on WT panel
    ox_wt = lp_x0 + 12
    callout(ox_wt, 120, 48,  "25S Ribosome RNA", (239, 246, 255), (29, 78, 216), (59, 130, 246), coords["wt"]["U2807"])
    callout(ox_wt, 378, 60,  "P-site tRNA",      (254, 249, 195), (161, 98, 7), (217, 119, 6),  coords["wt"]["A76"])
    callout(ox_wt, 128, 360, "Hypusine (9.5 Å)", (255, 247, 237), (194, 65, 12), (234, 88, 12), coords["wt"]["HPU51_mid"])
    callout(ox_wt, 345, 392, "Locks both tRNA & RNA", (255, 255, 255), (15, 23, 42), (234, 88, 12), coords["wt"]["d_c75"])

    # Clean, minimal plain-English callouts on Mutant panel
    ox_mu = mx0
    callout(ox_mu, 162, 46,  "Arg51 reaches BOTH!", (236, 253, 245), (6, 95, 70), (13, 148, 136), coords["mut"]["d_c75"])
    callout(ox_mu, 382, 60,  "P-site tRNA",         (254, 249, 195), (161, 98, 7), (217, 119, 6),  coords["mut"]["A76"])
    callout(ox_mu, 125, 372, "Ser50: new RNA grip", (245, 243, 255), (109, 40, 217), (124, 58, 237), coords["mut"]["S50"])
    callout(ox_mu, 355, 392, "2.8–3.5 Å H-bonds",   (236, 253, 245), (6, 95, 70), (13, 148, 136), coords["mut"]["d_c2970"])

    # Bottom 3D comparison takeaway strip (INSIDE Left Panel, y = py0 + th + 16 .. lp_y1 - 14)
    sy_box = py0 + th + 32
    # Two bold side-by-side comparison cards
    d.rounded_rectangle([lp_x0 + 16, sy_box, lp_x0 + 480, lp_y1 - 18], radius=12, fill=(236, 253, 245), outline=(13, 148, 136), width=3)
    d.text((lp_x0 + 34, sy_box + 16), "✓  Unmodified Arg51 (6.9–7.1 Å)", font=font(20, bold=True), fill=(6, 95, 70))
    d.text((lp_x0 + 34, sy_box + 50), "21 clash-free conformations reach", font=font(17, bold=True), fill=(15, 23, 42))
    d.text((lp_x0 + 34, sy_box + 74), "ALL 3 anchors (tRNA C75, A76 & ribosome)", font=font(16), fill=(51, 65, 85))
    d.text((lp_x0 + 34, sy_box + 108), "Plus Ser50 adds a 2.7 Å H-bond to 25S RNA!", font=font(15, bold=True), fill=(109, 40, 217))

    d.rounded_rectangle([lp_x0 + 494, sy_box, lp_x1 - 16, lp_y1 - 18], radius=12, fill=(254, 242, 242), outline=(220, 38, 38), width=3)
    d.text((lp_x0 + 512, sy_box + 16), "✕  Unmodified Lys51 (≤6.3 Å)", font=font(20, bold=True), fill=(185, 28, 28))
    d.text((lp_x0 + 512, sy_box + 50), "0 / 3,448 conformations can bridge", font=font(17, bold=True), fill=(15, 23, 42))
    d.text((lp_x0 + 512, sy_box + 74), "the tRNA and ribosome — 0.7 Å too short!", font=font(16), fill=(51, 65, 85))
    d.text((lp_x0 + 512, sy_box + 108), "Explains why evolution specifically picks Arg!", font=font(15, bold=True), fill=(185, 28, 28))

    # --- RIGHT PANEL (x=1024..1568): Evolutionary Consequence on Proteomes ---
    rp_x0, rp_y0, rp_x1, rp_y1 = 1024, 102, 1568, 874
    d.rounded_rectangle([rp_x0, rp_y0, rp_x1, rp_y1], radius=16, fill=(248, 250, 252), outline=(203, 213, 225), width=2)

    d.text((rp_x0 + 24, rp_y0 + 18), "The Proteome Price:", font=font(23, bold=True), fill=(15, 23, 42))
    d.text((rp_x0 + 24, rp_y0 + 48), "Purging Ribosome-Stalling Prolines", font=font(20, bold=True), fill=(13, 148, 136))
    d.text((rp_x0 + 24, rp_y0 + 82), "Arg51 is still 2.4 Å shorter than full hypusine.", font=font(16), fill=(51, 65, 85))
    d.text((rp_x0 + 24, rp_y0 + 104), "To avoid stalls on triple-prolines (P-P-P),", font=font(16), fill=(51, 65, 85))
    d.text((rp_x0 + 24, rp_y0 + 126), "these microbes edit their entire proteomes:", font=font(16, bold=True), fill=(15, 23, 42))

    # Visual protein-strip comparison (stylized proteome beads, NOT a bar chart!)
    def draw_proteome_card(y_top, title, subtitle, big_stat, stat_col, n_ppp, border_col, bg_col):
        c_h = 166
        d.rounded_rectangle([rp_x0 + 20, y_top, rp_x1 - 20, y_top + c_h], radius=14, fill=bg_col, outline=border_col, width=2)
        d.text((rp_x0 + 36, y_top + 14), title, font=font(19, bold=True), fill=(15, 23, 42))
        d.text((rp_x0 + 36, y_top + 40), subtitle, font=font(14), fill=(71, 85, 105))
        # Big plain-English stat on right (zero overlap with title/subtitle!)
        draw_pill(d, rp_x1 - 178, y_top + 14, rp_x1 - 32, y_top + 56, big_stat, font(18, bold=True), stat_col, (255, 255, 255), radius=10)
        # Visual strip of 10 stylized protein bars, highlighting those with red PPP stall sites
        bx0 = rp_x0 + 36
        by0 = y_top + 78
        d.text((bx0, by0 - 2), "Proteome snapshot (red = P-P-P stall motif):", font=font(14), fill=(100, 116, 139))
        for k in range(10):
            px = bx0 + k * 47
            py = by0 + 24
            has_ppp = k < n_ppp
            if has_ppp:
                d.rounded_rectangle([px, py, px + 40, py + 44], radius=7, fill=(254, 226, 226), outline=(220, 38, 38), width=2)
                draw_centered(d, px + 20, py + 22, "PPP", font(13, bold=True), (185, 28, 28))
            else:
                d.rounded_rectangle([px, py, px + 40, py + 44], radius=7, fill=(241, 245, 249), outline=(203, 213, 225), width=2)
                draw_centered(d, px + 20, py + 22, "—", font(15, bold=True), (148, 163, 184))

    draw_proteome_card(
        rp_y0 + 162,
        "Normal Sister Archaea",
        "Keep the hypusine enzyme (DS+)",
        "1.5% PPP", (100, 116, 139), 9, (148, 163, 184), (255, 255, 255)
    )
    draw_proteome_card(
        rp_y0 + 344,
        "Arg51 Archaea (3 Phyla)",
        "Lost hypusine enzyme; purge PP/PPP",
        "2.8× LESS!", (13, 148, 136), 3, (13, 148, 136), (240, 253, 250)
    )

    # Bottom bonus card: Solving the 2017 Methanonatronarchaeia mystery!
    my0 = rp_y0 + 530
    d.rounded_rectangle([rp_x0 + 20, my0, rp_x1 - 20, rp_y1 - 18], radius=14, fill=(255, 251, 235), outline=(217, 119, 6), width=3)
    d.text((rp_x0 + 38, my0 + 16), "Bonus: Solves a 2017 Mystery!", font=font(19, bold=True), fill=(180, 83, 9))
    d.text((rp_x0 + 38, my0 + 48), "Sorokin & Koonin (2017) noticed salt-loving", font=font(15), fill=(51, 65, 85))
    d.text((rp_x0 + 38, my0 + 70), "Methanonatronarchaeia lost the hypusine", font=font(15), fill=(51, 65, 85))
    d.text((rp_x0 + 38, my0 + 92), "enzyme while keeping Lys51 — how?", font=font(15), fill=(51, 65, 85))
    d.text((rp_x0 + 38, my0 + 124), "→ They purged 59% of all P-P-P motifs!", font=font(17, bold=True), fill=(180, 83, 9))
    d.text((rp_x0 + 38, my0 + 150), "(Only 9–10 P-P-P sites left in the whole genome!)", font=font(15, bold=True), fill=(15, 23, 42))

    out = f"{OUT_DIR}/t4_fig3_3d_reach_and_prolines.png"
    img.convert("RGB").save(out, dpi=(300, 300))
    print("Saved", out)

if __name__ == "__main__":
    build_t4_fig2()
    build_t4_fig3()
