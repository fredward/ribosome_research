#!/usr/bin/env python3
"""
Generate Thread 1 Twitter/Bluesky 16:9 (1600x900, 300 DPI) visual-first figures:
  - t1_fig2_alignment_and_reads.png (Real MSA + Raw Illumina Read Pileup + Intein badge)
  - t1_fig3_3d_plain_english.png (Clean side-by-side 3D renders with plain-English callouts)
"""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/home/fred/ncaa_screen/github_release/figures"
os.makedirs(OUT_DIR, exist_ok=True)

# ------------------------------------------------------------------
# FIGURE 1.2: Real MSA + Zestosphaera Raw Illumina Reads + Intein Badge
# ------------------------------------------------------------------
def build_t1_fig2():
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor="#ffffff")
    # We'll save at dpi=100 for 1600x900 px? Wait: prompt says 1600x900 (16:9, 300 DPI PNG)
    # Wait: in matplotlib, figsize=(16/3, 9/3) at dpi=300 gives exact 1600x900 pixels with 300 DPI metadata!
    # Or render cleanly with PIL / matplotlib figsize=(16,9) dpi=100 and save with dpi=(300,300) OR figsize=(16,9) scaled cleanly.
    # Let's check: PIL save(..., dpi=(300, 300)) on a 1600x900 canvas guarantees EXACT 1600x900 px AND 300 DPI metadata!
    plt.close(fig)

    # Use matplotlib at figsize=(16, 9), dpi=100 -> 1600x900 px (then set 300 DPI metadata with PIL so exact pixel size is 1600x900!)
    # Even better: render at 2x (3200x1800) and LANCZOS downsample to 1600x900 for ultra-crisp anti-aliased text!
    fig = plt.figure(figsize=(16, 9), dpi=200, facecolor="#ffffff")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(0, 900)
    ax.axis("off")

    # Top header banner
    ax.add_patch(Rectangle((0, 808), 1600, 92, facecolor="#f8fafc", edgecolor="none"))
    ax.plot([0, 1600], [808, 808], color="#cbd5e1", lw=1.8)
    ax.add_patch(Rectangle((0, 892), 1600, 8, facecolor="#0d9488", edgecolor="none"))

    ax.text(44, 862, "Breaking the Universal 'GGQ' Release-Factor Loop Across 8 Archaeal Phyla",
            fontsize=22.5, fontweight="bold", color="#0f172a", va="center", family="DejaVu Sans")
    ax.text(44, 828, "Real protein alignments from 278 single-copy archaeal genomes — zero backup GGQ copy in the genome",
            fontsize=13.5, color="#475569", va="center", family="DejaVu Sans")

    # Real verified sequences (20 aa centered on GGQ-SA, pos 8,9,10 = GGX, pos 11 = +1' S, pos 12 = +2' A/Q)
    rows = [
        ("Human", "eRF1 (textbook dogma)",         "DLPKKHGRGGQSALRFARLR", "normal",  "Universal GGQ–SA"),
        ("Pyrococcus furiosus", "Canonical Archaeon", "NVPGKTRAGGQSARRYERIR", "normal",  "Standard Archaeon"),
        ("Basal Zestosphaeraceae", "8 / 8 genomes", "YVPGKHGKGGQSQRRYDRII", "step",    "Stepping stone (+2' Q first!)"),
        ("Zestosphaera tikiterensis NZ3", "82°C cultured isolate!", "YIPGKHSKGGWSQRRYDRII", "hero", "Cultured isolate (GGW–SQ)"),
        ("Aenigmatarchaeota", "108 GGW genomes",    "MVPGKTAAGGWSQMRYLRIR", "breaker", "Trp plug + new Gln"),
        ("Aenigmatarchaeota", "72 GGM genomes",     "TVPGKAIKGGMSQVRYDRIR", "breaker", "Met plug + new Gln"),
        ("Thermoplasmatota", "GGF lineage",         "MVPSKHTKGGFSQQRFERRI", "breaker", "Phe plug + new Gln"),
        ("Nanobdellota", "GGY lineage",             "DVPGKTTKGGYSQQRYARIR", "breaker", "Tyr plug + new Gln"),
        ("Micrarchaeota", "Order CABMEP01 (9/9)",   "TGPSKSTKGGSSAARYQRFV", "ser",     "Polar Ser (no +2' Q needed!)"),
    ]

    # MSA geometry
    x_label = 44
    x_seq0 = 468
    cell_w = 37
    cell_h = 39
    row_gap = 7
    y_top = 720  # center of row 0

    # Column callout headers above MSA
    x_gg = x_seq0 + 8 * cell_w
    x_q0 = x_seq0 + 10 * cell_w
    x_q2 = x_seq0 + 12 * cell_w

    # Highlight brackets behind cols 8-9 (GG), col 10 (Q->X), col 12 (+2' Q)
    total_h = len(rows) * (cell_h + row_gap) - row_gap
    y_bot = y_top - total_h + cell_h / 2

    # Soft column highlights
    ax.add_patch(FancyBboxPatch((x_q0 - 3, y_bot - 6), cell_w + 6, total_h + 14,
                                boxstyle="round,pad=0,rounding_size=8",
                                facecolor="#fff1f2", edgecolor="#e11d48", lw=2.0, zorder=1))
    ax.add_patch(FancyBboxPatch((x_q2 - 3, y_bot - 6), cell_w + 6, total_h + 14,
                                boxstyle="round,pad=0,rounding_size=8",
                                facecolor="#f0fdfa", edgecolor="#0d9488", lw=2.0, zorder=1))

    # Top column annotations (generously spaced, zero overlap!)
    # Left red pill pointing right-down to Col 10 (Q -> W/M/F/Y/S)
    ax.add_patch(FancyBboxPatch((x_seq0 + 82, y_top + 36), 255, 38,
                                boxstyle="round,pad=0,rounding_size=10",
                                facecolor="#e11d48", edgecolor="none", zorder=4))
    ax.text(x_seq0 + 82 + 127.5, y_top + 55, "Broken 'Universal' Gln",
            fontsize=12.5, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=5)
    ax.annotate("", xy=(x_q0 + cell_w / 2, y_top + 24), xytext=(x_seq0 + 335, y_top + 52),
                arrowprops=dict(arrowstyle="-|>", color="#e11d48", lw=2.2, connectionstyle="arc3,rad=-0.18"))

    # Right teal pill pointing left-down to Col 12 (+2' Gln)
    ax.add_patch(FancyBboxPatch((x_q2 + 54, y_top + 36), 342, 38,
                                boxstyle="round,pad=0,rounding_size=10",
                                facecolor="#0d9488", edgecolor="none", zorder=4))
    ax.text(x_q2 + 54 + 171, y_top + 55, "New +2' Gln Rescue (92% vs 16%)",
            fontsize=12.2, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=5)
    ax.annotate("", xy=(x_q2 + cell_w / 2, y_top + 24), xytext=(x_q2 + 56, y_top + 52),
                arrowprops=dict(arrowstyle="-|>", color="#0d9488", lw=2.2, connectionstyle="arc3,rad=0.18"))

    # Biochemical subtle colors for flanking residues
    def bg_for_aa(aa, col, rtype):
        if col in (8, 9):  # GG
            return "#e2e8f0", "#0f172a", True
        if col == 10:  # Q -> W/M/F/Y/S
            if aa == "Q":
                return "#1e293b", "#ffffff", True
            elif aa == "S":
                return "#2563eb", "#ffffff", True
            else:
                return "#e11d48", "#ffffff", True
        if col == 12:  # +2' A -> Q
            if aa == "Q":
                return "#0d9488", "#ffffff", True
            else:
                return "#f1f5f9", "#475569", False
        if col == 11:  # +1' S
            return "#f1f5f9", "#334155", True
        # Flanking pastel by chemistry
        if aa in "KRH":
            return "#eff6ff", "#1e40af", False
        if aa in "DE":
            return "#fef2f2", "#991b1b", False
        if aa in "FWY":
            return "#fefce8", "#854d0e", False
        if aa in "VILM":
            return "#f8fafc", "#334155", False
        if aa in "GP":
            return "#f1f5f9", "#475569", False
        return "#f8fafc", "#334155", False

    # Draw MSA rows
    for idx, (org, sub, seq, rtype, note) in enumerate(rows):
        yc = y_top - idx * (cell_h + row_gap)
        # Highlight hero row (cultured Zestosphaera) and stepping-stone row softly
        if rtype == "hero":
            ax.add_patch(FancyBboxPatch((32, yc - cell_h / 2 - 2), 1536, cell_h + 4,
                                        boxstyle="round,pad=0,rounding_size=8",
                                        facecolor="#fefce8", edgecolor="#eab308", lw=1.8, zorder=0))
        elif rtype == "step":
            ax.add_patch(FancyBboxPatch((32, yc - cell_h / 2 - 2), 1536, cell_h + 4,
                                        boxstyle="round,pad=0,rounding_size=8",
                                        facecolor="#f0fdfa", edgecolor="#99f6e4", lw=1.2, zorder=0))
        elif rtype == "ser":
            ax.add_patch(FancyBboxPatch((32, yc - cell_h / 2 - 2), 1536, cell_h + 4,
                                        boxstyle="round,pad=0,rounding_size=8",
                                        facecolor="#eff6ff", edgecolor="#bfdbfe", lw=1.2, zorder=0))

        # Subtle horizontal divider between normal/stepping stone and breakers
        if idx == 2:
            ax.plot([36, 1564], [yc + cell_h / 2 + 4, yc + cell_h / 2 + 4], color="#cbd5e1", lw=1.1, ls="--")

        # Organism name + subtitle
        is_italic = org not in ("Human",)
        ax.text(x_label, yc + 7, org, fontsize=12.8,
                fontweight="bold" if rtype in ("hero", "normal") else "semibold",
                fontstyle="italic" if is_italic else "normal",
                color="#0f172a", va="center")
        ax.text(x_label, yc - 10, sub, fontsize=10.2,
                color="#b45309" if rtype == "hero" else "#64748b",
                fontweight="bold" if rtype == "hero" else "normal", va="center")

        # Sequence tiles
        for c, aa in enumerate(seq):
            xc = x_seq0 + c * cell_w
            fc, tc, bold = bg_for_aa(aa, c, rtype)
            ax.add_patch(FancyBboxPatch((xc + 2, yc - cell_h / 2 + 3), cell_w - 4, cell_h - 6,
                                        boxstyle="round,pad=0,rounding_size=5",
                                        facecolor=fc, edgecolor="none", zorder=2))
            ax.text(xc + cell_w / 2, yc, aa, fontsize=14 if c in (10, 12) else 12.5,
                    fontweight="bold" if bold else "semibold",
                    color=tc, ha="center", va="center", family="DejaVu Sans Mono", zorder=3)

        # Right-side plain-English note badge
        x_note = x_seq0 + 20 * cell_w + 18
        pill_colors = {
            "normal":  ("#f1f5f9", "#475569"),
            "step":    ("#ccfbf1", "#0f766e"),
            "hero":    ("#fef08a", "#854d0e"),
            "breaker": ("#ffe4e6", "#be123c"),
            "ser":     ("#dbeafe", "#1d4ed8"),
        }
        pbg, pfg = pill_colors[rtype]
        ax.add_patch(FancyBboxPatch((x_note, yc - 14), 332, 28,
                                    boxstyle="round,pad=0,rounding_size=12",
                                    facecolor=pbg, edgecolor="none", zorder=2))
        ax.text(x_note + 166, yc, note, fontsize=11.3, fontweight="bold",
                color=pfg, ha="center", va="center", zorder=3)

    # ------------------------------------------------------------------
    # BOTTOM STRIP: Left = Raw Illumina Read Pileup, Right = 402 aRF1 Inteins
    # ------------------------------------------------------------------
    y_card0 = 28
    card_h = 262

    # LEFT CARD: Zestosphaera Raw Illumina Read Pileup
    ax.add_patch(FancyBboxPatch((36, y_card0), 995, card_h,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#f8fafc", edgecolor="#cbd5e1", lw=1.8))
    ax.add_patch(FancyBboxPatch((36, y_card0 + card_h - 46), 995, 46,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#0f172a", edgecolor="none"))
    ax.add_patch(Rectangle((36, y_card0 + card_h - 46), 995, 18, facecolor="#0f172a", edgecolor="none"))
    ax.text(58, y_card0 + card_h - 23,
            "Raw Sequencing Proof: Cultured Zestosphaera tikiterensis NZ3 (82°C, SRR17771679)",
            fontsize=13.5, fontweight="bold", color="#ffffff", va="center")

    # Codon headers
    x_cod = 270
    bw = 38
    codons = [
        ("GGT", "Gly", "#e2e8f0", "#0f172a"),
        ("GGT", "Gly", "#e2e8f0", "#0f172a"),
        ("TGG", "Trp", "#e11d48", "#ffffff"),
    ]
    for ci, (cod, aa_lbl, cbg, cfg) in enumerate(codons):
        x0 = x_cod + ci * (3 * bw + 14)
        ax.add_patch(FancyBboxPatch((x0, y_card0 + 178), 3 * bw, 28,
                                    boxstyle="round,pad=0,rounding_size=6",
                                    facecolor=cbg, edgecolor="none"))
        ax.text(x0 + 1.5 * bw, y_card0 + 192, f"{cod}  ({aa_lbl})",
                fontsize=11.5, fontweight="bold", color=cfg, ha="center", va="center")

    reads = [
        ("Read 1  (R1, + strand)", "GGTGGTTGG", "Q38"),
        ("Read 2  (R1, + strand)", "GGTGGTTGG", "Q37"),
        ("Read 3  (R2, + strand)", "GGTGGTTGG", "Q38"),
        ("Read 4  (R2, − strand)", "GGTGGTTGG", "Q38"),
        ("Read 5  (R2, − strand)", "GGTGGTTGG", "Q37"),
    ]
    base_col = {"G": ("#dbeafe", "#1e3a8a"), "T": ("#ffe4e6", "#9f1239")}
    for ri, (rlbl, rseq, qstr) in enumerate(reads):
        yr = y_card0 + 150 - ri * 28
        ax.text(56, yr, rlbl, fontsize=11.2, fontweight="semibold", color="#334155", va="center")
        for bi, ch in enumerate(rseq):
            ci = bi // 3
            pos_in_c = bi % 3
            xb = x_cod + ci * (3 * bw + 14) + pos_in_c * bw
            if ci == 2:
                fc, tc = ("#fecdd3", "#9f1239") if ch == "T" else ("#fda4af", "#881337")
            else:
                fc, tc = base_col[ch]
            ax.add_patch(FancyBboxPatch((xb + 2, yr - 10), bw - 4, 21,
                                        boxstyle="round,pad=0,rounding_size=4",
                                        facecolor=fc, edgecolor="none"))
            ax.text(xb + bw / 2, yr, ch, fontsize=11.8, fontweight="bold",
                    color=tc, ha="center", va="center", family="DejaVu Sans Mono")
        ax.text(x_cod + 3 * (3 * bw + 14) + 6, yr, qstr, fontsize=11, fontweight="bold",
                color="#047857", va="center")

    # Right summary callout inside left card
    ax.add_patch(FancyBboxPatch((712, y_card0 + 24), 298, 178,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#ecfdf5", edgecolor="#10b981", lw=1.8))
    ax.text(861, y_card0 + 168, "5 / 5 Bidirectional Reads", fontsize=14, fontweight="bold",
            color="#065f46", ha="center", va="center")
    ax.text(861, y_card0 + 132, "100% match GGW (Trp)\n0 reads show normal GGQ",
            fontsize=12.5, fontweight="semibold", color="#047857", ha="center", va="center", linespacing=1.45)
    ax.text(861, y_card0 + 68, "High-confidence Illumina Q38\nRules out sequencing or\nassembly errors completely",
            fontsize=11.2, color="#334155", ha="center", va="center", linespacing=1.35)

    # RIGHT CARD: First 402 Archaeal aRF1 Inteins
    ax.add_patch(FancyBboxPatch((1054, y_card0), 510, card_h,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#fffbeb", edgecolor="#f59e0b", lw=2.0))
    ax.add_patch(FancyBboxPatch((1054, y_card0 + card_h - 46), 510, 46,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#b45309", edgecolor="none"))
    ax.add_patch(Rectangle((1054, y_card0 + card_h - 46), 510, 18, facecolor="#b45309", edgecolor="none"))
    ax.text(1309, y_card0 + card_h - 23,
            "Bonus: First 402 Release-Factor Inteins",
            fontsize=13.8, fontweight="bold", color="#ffffff", ha="center", va="center")

    # Visual protein splicing diagram inside right card
    y_diag = y_card0 + 168
    ax.add_patch(FancyBboxPatch((1074, y_diag - 20), 112, 40,
                                boxstyle="round,pad=0,rounding_size=8",
                                facecolor="#0f172a", edgecolor="none"))
    ax.text(1130, y_diag, "aRF1 ...GGx", fontsize=11.2, fontweight="bold", color="#ffffff", ha="center", va="center")

    ax.add_patch(FancyBboxPatch((1194, y_diag - 26), 230, 52,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#f59e0b", edgecolor="#92400e", lw=1.8))
    ax.text(1309, y_diag + 9, "Self-Splicing Intein", fontsize=11.8, fontweight="bold", color="#ffffff", ha="center", va="center")
    ax.text(1309, y_diag - 11, "132 mini  •  270 full-length", fontsize=9.8, fontweight="semibold", color="#fef3c7", ha="center", va="center")

    ax.add_patch(FancyBboxPatch((1432, y_diag - 20), 112, 40,
                                boxstyle="round,pad=0,rounding_size=8",
                                facecolor="#0d9488", edgecolor="none"))
    ax.text(1488, y_diag, "SQ... aRF1", fontsize=11.2, fontweight="bold", color="#ffffff", ha="center", va="center")

    # Curved splicing arrow underneath (well clear of text below!)
    arc = FancyArrowPatch((1182, y_diag - 25), (1436, y_diag - 25),
                          connectionstyle="arc3,rad=0.20", arrowstyle="-|>",
                          mutation_scale=15, color="#92400e", lw=2.0, ls="--")
    ax.add_patch(arc)
    ax.text(1309, y_card0 + 96, "Splices cleanly right inside the catalytic loop",
            fontsize=11.5, fontweight="bold", color="#92400e", ha="center", va="center")

    ax.text(1309, y_card0 + 46,
            "Zero release-factor inteins were previously known\nin any organism — 402 discovered across Archaea",
            fontsize=11.4, color="#334155", ha="center", va="center", linespacing=1.4)

    tmp_path = "/tmp/t1_fig2_hi.png"
    fig.savefig(tmp_path, dpi=200, facecolor="#ffffff")
    plt.close(fig)
    im = Image.open(tmp_path).resize((1600, 900), Image.LANCZOS)
    im.save(f"{OUT_DIR}/t1_fig2_alignment_and_reads.png", dpi=(300, 300))
    print("Saved t1_fig2_alignment_and_reads.png", im.size)


# ------------------------------------------------------------------
# FIGURE 1.3: Clean Side-by-Side 3D Atomic Close-Up (Plain English!)
# ------------------------------------------------------------------
def build_t1_fig3():
    with open("/home/fred/ncaa_screen/research/track_e_3d_modeling/work_renders/e1_coords.json") as f:
        coords = json.load(f)

    wt_im = Image.open("/home/fred/ncaa_screen/research/track_e_3d_modeling/work_renders/e1_wt.png").convert("RGBA")
    mut_im = Image.open("/home/fred/ncaa_screen/research/track_e_3d_modeling/work_renders/e1_mut.png").convert("RGBA")

    # Crop tight around the molecule (e1_wt is 1160x1220; molecule sits roughly x=[190..1000], y=[170..1050])
    # Let's crop x=[155..1015] (width 860), y=[150..1030] (height 880) so we preserve aspect and zoom nicely!
    cx0, cy0, cx1, cy1 = 155, 145, 1015, 1025
    cw, ch = cx1 - cx0, cy1 - cy0  # 860 x 880
    wt_crop = wt_im.crop((cx0, cy0, cx1, cy1))
    mut_crop = mut_im.crop((cx0, cy0, cx1, cy1))

    # Target panel image box: 640 x 655
    tw, th = 640, 655
    sx = tw / cw
    sy = th / ch
    wt_res = wt_crop.resize((tw, th), Image.LANCZOS)
    mut_res = mut_crop.resize((tw, th), Image.LANCZOS)

    def map_pt(panel_ox, panel_oy, pt):
        return (panel_ox + (pt[0] - cx0) * sx, panel_oy + (pt[1] - cy0) * sy)

    # Compose on a 3200x1800 hi-res canvas (2x) and downsample to 1600x900 for razor-sharp rendering!
    W, H = 1600, 900
    canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    def get_font(sz, bold=False):
        p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        return ImageFont.truetype(p, sz)

    F_TITLE = get_font(28, True)
    F_SUB   = get_font(17, False)
    F_PTIT  = get_font(21, True)
    F_PSUB  = get_font(15, False)
    F_CALL  = get_font(16, True)
    F_CALLS = get_font(14, False)
    F_LEG   = get_font(14, True)

    # Top banner
    draw.rectangle([0, 0, W, 8], fill=(13, 148, 136, 255))
    draw.rectangle([0, 8, W, 92], fill=(248, 250, 252, 255))
    draw.line([(0, 92), (W, 92)], fill=(203, 213, 225, 255), width=2)
    draw.text((38, 18), "How the New Glutamine Rescues Termination Inside the Ribosome", font=F_TITLE, fill=(15, 23, 42, 255))
    draw.text((38, 56), "Atomic 3D close-up of normal release factor (GGQ–SA) vs archaeal breaker (GGW–SQ) in the ribosome active site (PDB 6D90)",
              font=F_SUB, fill=(71, 85, 105, 255))

    # Two side-by-side cards
    cards = [
        (32, 108, 784, 830, "Normal Release Factor (GGQ–SA)", "Textbook termination across Bacteria, Archaea & Humans",
         (71, 85, 105, 255), (241, 245, 249, 255)),
        (816, 108, 1568, 830, "Archaeal Breaker (GGW–SQ)", "Bulky Trp plugs the old pocket; new +2' Gln rescues RNA contact",
         (13, 148, 136, 255), (240, 253, 250, 255)),
    ]
    for x0, y0, x1, y1, title, sub, acc_col, hdr_bg in cards:
        draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=2)
        draw.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 62], radius=13, fill=hdr_bg)
        draw.rectangle([x0 + 1, y0 + 42, x1 - 1, y0 + 62], fill=hdr_bg)
        draw.line([(x0, y0 + 62), (x1, y0 + 62)], fill=(203, 213, 225, 255), width=2)
        draw.rounded_rectangle([x0 + 14, y0 + 12, x0 + 22, y0 + 50], radius=4, fill=acc_col)
        draw.text((x0 + 34, y0 + 10), title, font=F_PTIT, fill=(15, 23, 42, 255))
        draw.text((x0 + 34, y0 + 37), sub, font=F_PSUB, fill=(71, 85, 105, 255))

    # Paste 3D crops centered cleanly inside each card
    ox_l, oy_l = 88, 172
    ox_r, oy_r = 872, 172
    canvas.alpha_composite(wt_res, (ox_l, oy_l))
    canvas.alpha_composite(mut_res, (ox_r, oy_r))

    # Helper to draw multi-line callout pill with crisp leader line
    def draw_callout(box_xy, target_xy, lines, fg, border, bg):
        overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        bx, by = box_xy
        tx, ty = target_xy
        # Measure text
        dims = [od.textbbox((0, 0), ln, font=F_CALL if i == 0 else F_CALLS) for i, ln in enumerate(lines)]
        tw_t = max(d[2] - d[0] for d in dims)
        th_t = sum((d[3] - d[1]) for d in dims) + (len(lines) - 1) * 5
        pad_x, pad_y = 13, 9
        rx0, ry0 = bx - tw_t / 2 - pad_x, by - th_t / 2 - pad_y
        rx1, ry1 = bx + tw_t / 2 + pad_x, by + th_t / 2 + pad_y
        # Leader line from box center to target
        od.line([(bx, by), (tx, ty)], fill=border, width=3)
        od.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=border, outline=(255, 255, 255, 255), width=2)
        od.rounded_rectangle([rx0, ry0, rx1, ry1], radius=10, fill=bg, outline=border, width=2)
        cy = ry0 + pad_y - 1
        for i, ln in enumerate(lines):
            f = F_CALL if i == 0 else F_CALLS
            bb = od.textbbox((0, 0), ln, font=f)
            lw_t = bb[2] - bb[0]
            od.text((bx - lw_t / 2, cy), ln, font=f, fill=fg if i == 0 else (51, 65, 85, 255))
            cy += (bb[3] - bb[1]) + 5
        canvas.alpha_composite(overlay)

    # LEFT PANEL CALLOUTS (WT GGQ-SA)
    pt_a2602_l = map_pt(ox_l, oy_l, coords["wt"]["A2602"])
    pt_a187_l  = map_pt(ox_l, oy_l, coords["wt"]["A187"])
    pt_q185_l  = map_pt(ox_l, oy_l, coords["wt"]["Q185"])
    pt_a76_l   = map_pt(ox_l, oy_l, coords["wt"]["A76"])

    draw_callout((210, 224), pt_a2602_l,
                 ["Ribosome RNA (A2602)"],
                 (3, 105, 161, 255), (2, 132, 199, 255), (240, 249, 255, 245))
    draw_callout((618, 252), pt_a187_l,
                 ["Short Ala (+2' site)", "Too short to reach RNA (4.1 Å)"],
                 (71, 85, 105, 255), (100, 116, 139, 255), (248, 250, 252, 245))
    draw_callout((588, 728), pt_q185_l,
                 ["Canonical Gln reaches in", "Positions water to release protein"],
                 (154, 52, 18, 255), (234, 88, 12, 255), (255, 247, 237, 245))
    draw_callout((174, 620), pt_a76_l,
                 ["Growing protein", "(P-site tRNA end)"],
                 (146, 64, 14, 255), (217, 119, 6, 255), (255, 251, 235, 245))

    # RIGHT PANEL CALLOUTS (Modeled GGW-SQ)
    pt_a2602_r = map_pt(ox_r, oy_r, coords["mut"]["A2602"])
    pt_q187_r  = map_pt(ox_r, oy_r, coords["mut"]["Q187"])
    pt_bond_r  = map_pt(ox_r, oy_r, coords["mut"]["d_q2_2602"])
    pt_w185_r  = map_pt(ox_r, oy_r, coords["mut"]["W185"])
    pt_a76_r   = map_pt(ox_r, oy_r, coords["mut"]["A76"])

    draw_callout((995, 224), pt_a2602_r,
                 ["Ribosome RNA (A2602)"],
                 (3, 105, 161, 255), (2, 132, 199, 255), (240, 249, 255, 245))
    draw_callout((1392, 258), pt_q187_r,
                 ["New Gln two steps over!", "3.0 Å H-bond to ribosome RNA"],
                 (15, 118, 110, 255), (13, 148, 136, 255), (240, 253, 250, 248))
    draw_callout((1392, 728), pt_w185_r,
                 ["Bulky Trp plugs old pocket", "Replaces Gln with hydrophobic wedge"],
                 (107, 33, 168, 255), (147, 51, 234, 255), (250, 245, 255, 248))
    draw_callout((958, 620), pt_a76_r,
                 ["Growing protein", "(P-site tRNA end)"],
                 (146, 64, 14, 255), (217, 119, 6, 255), (255, 251, 235, 245))

    # Bottom clean legend strip
    draw.rectangle([0, 846, W, 900], fill=(248, 250, 252, 255))
    draw.line([(0, 846), (W, 846)], fill=(203, 213, 225, 255), width=2)
    legend_items = [
        ((56, 189, 248, 255), "Ribosome active-site RNA"),
        ((245, 158, 11, 255), "P-site tRNA (growing protein)"),
        ((249, 115, 22, 255), "Normal release factor (GGQ–SA)"),
        ((147, 51, 234, 255), "Archaeal Trp plug"),
        ((13, 148, 136, 255), "Rescue +2' Gln (3.0 Å H-bond)"),
    ]
    lx = 70
    for col, lbl in legend_items:
        draw.rounded_rectangle([lx, 864, lx + 20, 884], radius=5, fill=col)
        draw.text((lx + 28, 865), lbl, font=F_LEG, fill=(30, 41, 59, 255))
        bb = draw.textbbox((0, 0), lbl, font=F_LEG)
        lx += (bb[2] - bb[0]) + 62

    canvas.convert("RGB").save(f"{OUT_DIR}/t1_fig3_3d_plain_english.png", dpi=(300, 300))
    print("Saved t1_fig3_3d_plain_english.png", canvas.size)


if __name__ == "__main__":
    build_t1_fig2()
    build_t1_fig3()
