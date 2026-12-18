#!/usr/bin/env python3
"""
Generate Thread 3 Twitter/Bluesky 16:9 (1600x900, 300 DPI) visual-first figures:
  - t3_fig1_toc.png (Single-focus Ultra-Simple TOC for Hyperacidophile Fibrillarin pH 4.6 switch)
  - t3_fig2_tree_and_alignment.png (Thermoplasmataceae cladogram + real 4-block catalytic MSA)
  - t3_fig3_3d_and_ph_curve.png (Zoomed 3D active site WT His vs Asn + clean pH titration curve)
"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch, Arc
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/home/fred/ncaa_screen/github_release/figures"
os.makedirs(OUT_DIR, exist_ok=True)


# ------------------------------------------------------------------
# FIGURE 3.1: Ultra-Simple Single-Focus TOC (pH 4.6 Histidine Trap)
# ------------------------------------------------------------------
def build_t3_fig1():
    fig = plt.figure(figsize=(16, 9), dpi=200, facecolor="#ffffff")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(0, 900)
    ax.axis("off")

    # Top accent bar + title
    ax.add_patch(Rectangle((0, 890), 1600, 10, facecolor="#0d9488", edgecolor="none"))
    ax.add_patch(Rectangle((0, 796), 1600, 94, facecolor="#f8fafc", edgecolor="none"))
    ax.plot([0, 1600], [796, 796], color="#cbd5e1", lw=1.8)

    ax.text(800, 858, "How Acid-Loving Archaea Beat the pH 4.6 Histidine Trap",
            fontsize=25, fontweight="bold", color="#0f172a", ha="center", va="center")
    ax.text(800, 820, "Rewriting the 'invariant' K–D–K–H active site of RNA methyltransferase Fibrillarin",
            fontsize=14.8, color="#475569", ha="center", va="center")

    # 3 Big Clean Panels
    panels = [
        (46,  "#f8fafc", "#64748b", "#334155", "1. Normal Cells (pH 7)", "Universal K–D–K–H"),
        (574, "#fff1f2", "#e11d48", "#be123c", "2. Acid-Lovers (pH 4.6!)", "Histidine Protonation Trap"),
        (1102,"#f0fdfa", "#0d9488", "#0f766e", "3. Evolution's Fix (58 / 59)", "Neutral K–D–K–N / T"),
    ]
    pw, ph, py0 = 452, 622, 134

    for px, bg, border, hdr, ptitle, psub in panels:
        ax.add_patch(FancyBboxPatch((px, py0), pw, ph,
                                    boxstyle="round,pad=0,rounding_size=18",
                                    facecolor=bg, edgecolor=border, lw=2.5))
        ax.add_patch(FancyBboxPatch((px, py0 + ph - 82), pw, 82,
                                    boxstyle="round,pad=0,rounding_size=18",
                                    facecolor=hdr, edgecolor="none"))
        ax.add_patch(Rectangle((px, py0 + ph - 82), pw, 26, facecolor=hdr, edgecolor="none"))
        ax.text(px + pw / 2, py0 + ph - 28, ptitle, fontsize=17.5, fontweight="bold",
                color="#ffffff", ha="center", va="center")
        ax.text(px + pw / 2, py0 + ph - 60, psub, fontsize=13.5, fontweight="semibold",
                color="#e2e8f0" if hdr == "#334155" else ("#ffe4e6" if hdr == "#be123c" else "#ccfbf1"),
                ha="center", va="center")

    # Connecting arrows between panels
    for ax_x in (514, 1042):
        ax.add_patch(Circle((ax_x + 22, py0 + ph / 2), 26, facecolor="#0f172a", edgecolor="#ffffff", lw=3.5, zorder=10))
        ax.text(ax_x + 22, py0 + ph / 2, "→", fontsize=24, fontweight="bold", color="#ffffff",
                ha="center", va="center", zorder=11)

    # Helper for RNA target ribbon across the top of each active-site pocket
    def draw_pocket_base(cx):
        # RNA strand arc
        ax.add_patch(FancyBboxPatch((cx - 165, 566), 330, 54,
                                    boxstyle="round,pad=0,rounding_size=22",
                                    facecolor="#dbeafe", edgecolor="#3b82f6", lw=2.2))
        ax.text(cx, 593, "Target RNA (2'-OH)", fontsize=14, fontweight="bold", color="#1e3a8a", ha="center", va="center")
        # Neighboring Lys60 (+1) on right
        ax.add_patch(Circle((cx + 104, 412), 54, facecolor="#0891b2", edgecolor="#155e75", lw=2.5))
        ax.text(cx + 104, 422, "Lys60", fontsize=14.5, fontweight="bold", color="#ffffff", ha="center", va="center")
        ax.text(cx + 104, 396, "(+1)", fontsize=14, fontweight="bold", color="#cffafe", ha="center", va="center")

    # PANEL 1 DIAGRAM: Neutral His (0) cleanly H-bonds RNA next to Lys60 (+1)
    c1 = 46 + pw / 2
    draw_pocket_base(c1)
    ax.add_patch(Circle((c1 - 104, 412), 54, facecolor="#9333ea", edgecolor="#581c87", lw=2.5, zorder=3))
    ax.text(c1 - 104, 422, "His223", fontsize=14.5, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=4)
    ax.text(c1 - 104, 396, "(neutral)", fontsize=12.5, fontweight="bold", color="#f3e8ff", ha="center", va="center", zorder=4)
    # Clean green dashed H-bond BEHIND pill!
    ax.plot([c1 - 104, c1 - 80], [468, 562], color="#059669", lw=4.5, ls="--", zorder=1)
    ax.add_patch(FancyBboxPatch((c1 - 186, 496), 152, 34, boxstyle="round,pad=0,rounding_size=9",
                                facecolor="#ecfdf5", edgecolor="#10b981", lw=1.8, zorder=4))
    ax.text(c1 - 110, 513, "Clean H-bond", fontsize=11.5, fontweight="bold", color="#065f46", ha="center", va="center", zorder=5)
    # Clean spacing note between His & Lys
    ax.plot([c1 - 46, c1 + 46], [412, 412], color="#94a3b8", lw=2.5, ls=":", zorder=1)
    ax.text(c1, 434, "3.5 Å", fontsize=12, fontweight="bold", color="#475569", ha="center", va="center", zorder=4)
    # Caption box
    ax.add_patch(FancyBboxPatch((c1 - 196, 166), 392, 134, boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#cbd5e1", lw=1.6))
    ax.text(c1, 256, "Works in Neutral Cells", fontsize=15, fontweight="bold", color="#0f172a", ha="center", va="center")
    ax.text(c1, 206, "Neutral Histidine guides RNA\nmethylation across Humans,\nYeast & 99.2% of Archaea.",
            fontsize=12.8, color="#334155", ha="center", va="center", linespacing=1.35)

    # PANEL 2 DIAGRAM: Acidic pH 4.6 -> HisH+ (+1) clashes electrically with Lys60 (+1)!
    c2 = 574 + pw / 2
    draw_pocket_base(c2)
    ax.add_patch(Circle((c2 - 104, 412), 54, facecolor="#e11d48", edgecolor="#881337", lw=3.0, zorder=3))
    ax.text(c2 - 104, 422, "HisH+", fontsize=15.5, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=4)
    ax.text(c2 - 104, 396, "(+1!)", fontsize=14, fontweight="bold", color="#ffe4e6", ha="center", va="center", zorder=4)
    # Acid H+ badge attacking His (widened cleanly!)
    ax.add_patch(FancyBboxPatch((c2 - 198, 496), 192, 36, boxstyle="round,pad=0,rounding_size=10",
                                facecolor="#ffe4e6", edgecolor="#e11d48", lw=2.0, zorder=4))
    ax.text(c2 - 102, 514, "pH 4.6: +H⁺ (98%!)", fontsize=11.5, fontweight="bold", color="#be123c", ha="center", va="center", zorder=5)
    # Vivid red repulsion double-arrow between HisH+ (+1) and Lys60 (+1)
    ax.annotate("", xy=(c2 + 44, 412), xytext=(c2 - 44, 412),
                arrowprops=dict(arrowstyle="<->", color="#dc2626", lw=4.5))
    ax.add_patch(FancyBboxPatch((c2 - 92, 326), 184, 36, boxstyle="round,pad=0,rounding_size=9",
                                facecolor="#dc2626", edgecolor="none", zorder=4))
    ax.text(c2, 344, "+1 ↔ +1 CLASH!", fontsize=12, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=5)
    # Caption box
    ax.add_patch(FancyBboxPatch((c2 - 196, 166), 392, 134, boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#fda4af", lw=1.8))
    ax.text(c2, 256, "Acid Poisons the Active Site", fontsize=15, fontweight="bold", color="#be123c", ha="center", va="center")
    ax.text(c2, 206, "Inside Picrophilus (pH 4.6), His\nturns 98% positive — repelling\nneighboring Lys60 just 3.5 Å away!",
            fontsize=12.6, color="#334155", ha="center", va="center", linespacing=1.35)

    # PANEL 3 DIAGRAM: Neutral Asn / Thr (0) eliminates charge & restores clean bonds!
    c3 = 1102 + pw / 2
    draw_pocket_base(c3)
    ax.add_patch(Circle((c3 - 104, 412), 54, facecolor="#059669", edgecolor="#065f46", lw=3.0, zorder=3))
    ax.text(c3 - 104, 422, "Asn / Thr", fontsize=14, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=4)
    ax.text(c3 - 104, 396, "(0 charge)", fontsize=12, fontweight="bold", color="#d1fae5", ha="center", va="center", zorder=4)
    # Clean green H-bonds BEHIND pills!
    ax.plot([c3 - 104, c3 - 80], [468, 562], color="#059669", lw=4.5, ls="--", zorder=1)
    ax.plot([c3 - 46, c3 + 46], [412, 412], color="#0d9488", lw=4.0, ls="--", zorder=1)
    ax.add_patch(FancyBboxPatch((c3 - 188, 496), 160, 34, boxstyle="round,pad=0,rounding_size=9",
                                facecolor="#ecfdf5", edgecolor="#10b981", lw=1.8, zorder=4))
    ax.text(c3 - 108, 513, "H-bonds RNA", fontsize=11.5, fontweight="bold", color="#065f46", ha="center", va="center", zorder=5)
    ax.add_patch(FancyBboxPatch((c3 - 92, 326), 184, 36, boxstyle="round,pad=0,rounding_size=9",
                                facecolor="#0d9488", edgecolor="none", zorder=4))
    ax.text(c3, 344, "Always Neutral!", fontsize=12, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=5)
    # Caption box
    ax.add_patch(FancyBboxPatch((c3 - 196, 166), 392, 134, boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#5eead4", lw=1.8))
    ax.text(c3, 256, "pH-Proof Catalysis", fontsize=15, fontweight="bold", color="#0f766e", ha="center", va="center")
    ax.text(c3, 206, "100% of extreme acidophiles swap\nHis → Asn (54) or Thr (5) —\n0% charged at every pH!",
            fontsize=12.6, color="#334155", ha="center", va="center", linespacing=1.35)

    # Bottom sleek dark footer pill (generous margins!)
    ax.add_patch(FancyBboxPatch((74, 32), 1452, 68,
                                boxstyle="round,pad=0,rounding_size=34",
                                facecolor="#0f172a", edgecolor="none"))
    ax.text(800, 66,
            "Picrophilus (grows at pH 0.7, inside pH 4.6)  •  Ferroplasma  •  Acidiplasma  •  Oxyplasma  •  58 / 59 Acidophile Breakers",
            fontsize=12.6, fontweight="bold", color="#f8fafc", ha="center", va="center")

    tmp_path = "/tmp/t3_fig1_hi.png"
    fig.savefig(tmp_path, dpi=200, facecolor="#ffffff")
    plt.close(fig)
    im = Image.open(tmp_path).resize((1600, 900), Image.LANCZOS)
    im.save(f"{OUT_DIR}/t3_fig1_toc.png", dpi=(300, 300))
    print("Saved t3_fig1_toc.png", im.size)


# ------------------------------------------------------------------
# FIGURE 3.2: Thermoplasmataceae Cladogram + Real 4-Block Fibrillarin MSA
# ------------------------------------------------------------------
def build_t3_fig2():
    fig = plt.figure(figsize=(16, 9), dpi=200, facecolor="#ffffff")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(0, 900)
    ax.axis("off")

    # Header banner
    ax.add_patch(Rectangle((0, 810), 1600, 90, facecolor="#f8fafc", edgecolor="none"))
    ax.plot([0, 1600], [810, 810], color="#cbd5e1", lw=1.8)
    ax.add_patch(Rectangle((0, 892), 1600, 8, facecolor="#059669", edgecolor="none"))

    ax.text(42, 862, "100% of Extreme Acid-Loving Relatives Swap Catalytic His → Asn or Thr",
            fontsize=22.2, fontweight="bold", color="#0f172a", va="center")
    ax.text(42, 829, "Evolutionary switch across Thermoplasmataceae (left) and real Fibrillarin active-site alignments (right)",
            fontsize=13.5, color="#475569", va="center")

    # ================================================================
    # LEFT PANEL: Clean Phylogenetic Cladogram of Thermoplasmataceae
    # ================================================================
    ax.add_patch(FancyBboxPatch((32, 30), 634, 756,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#cbd5e1", lw=1.8))
    ax.text(56, 760, "Thermoplasmataceae Family Tree", fontsize=15.5, fontweight="bold", color="#0f172a", va="center")
    ax.text(56, 734, "58 of 59 non-singleton breakers across all 8,129 Archaea live in this clade",
            fontsize=11.0, color="#475569", va="center")

    # Background group shading: Moderate Acidophiles (top) vs Extreme Hyperacidophiles (bottom)
    ax.add_patch(FancyBboxPatch((52, 542), 594, 164,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#f8fafc", edgecolor="#cbd5e1", lw=1.4))
    ax.text(632, 688, "Moderate Acidophiles (cell pH ~5.6–6.5)",
            fontsize=10.5, fontweight="bold", color="#475569", ha="right", va="center")

    ax.add_patch(FancyBboxPatch((52, 62), 594, 444,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#f0fdfa", edgecolor="#14b8a6", lw=1.8))
    ax.text(632, 488, "Extreme Hyperacidophiles (cell pH ~4.6–5.5)",
            fontsize=10.8, fontweight="bold", color="#0f766e", ha="right", va="center")

    # Draw crisp rectangular cladogram branches
    ax.plot([76, 76], [280, 624], color="#475569", lw=3.0)
    ax.plot([76, 122], [624, 624], color="#475569", lw=3.0)
    ax.plot([122, 122], [566, 654], color="#475569", lw=2.6)
    basal_leaves = [
        (654, "Thermoplasma", "5 / 5", "K–D–K–H", "#475569", "#e2e8f0"),
        (610, "Cuniculiplasma", "17 / 17", "K–D–K–H", "#475569", "#e2e8f0"),
        (566, "3 Basal Genera", "10 / 10", "K–D–K–H", "#475569", "#e2e8f0"),
    ]
    for ly, name, cnt, tet, fg, bg in basal_leaves:
        ax.plot([122, 168], [ly, ly], color="#475569", lw=2.4)
        ax.add_patch(Circle((168, ly), 5.5, facecolor="#475569", edgecolor="none", zorder=5))
        ax.text(182, ly, name, fontsize=12.2, fontweight="bold",
                fontstyle="italic" if "Basal" not in name else "normal", color="#0f172a", va="center")
        ax.text(448, ly, cnt, fontsize=11.0, fontweight="semibold", color="#64748b", ha="right", va="center")
        ax.add_patch(FancyBboxPatch((462, ly - 13), 166, 26,
                                    boxstyle="round,pad=0,rounding_size=9",
                                    facecolor=bg, edgecolor="none"))
        ax.text(545, ly, f"100% {tet}", fontsize=11.0, fontweight="bold", color=fg, ha="center", va="center")

    # Crown Hyperacidophile branch with vivid EVOLUTIONARY SWITCH marker (wide enough!)
    ax.plot([76, 146], [280, 280], color="#059669", lw=3.5)
    ax.add_patch(FancyBboxPatch((54, 504), 358, 32,
                                boxstyle="round,pad=0,rounding_size=10",
                                facecolor="#059669", edgecolor="#065f46", lw=1.6, zorder=6))
    ax.text(233, 520, "Evolutionary Switch: His → Asn / Thr",
            fontsize=11.0, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=7)
    ax.annotate("", xy=(112, 286), xytext=(112, 502),
                arrowprops=dict(arrowstyle="-|>", color="#059669", lw=2.0, ls="--"))

    # Vertical crown spine at x=146 from y=98 to y=444
    ax.plot([146, 146], [98, 444], color="#059669", lw=3.0)
    crown_leaves = [
        (444, "Picrophilus oshimae", "2 / 2",   "K–D–K–N", "#065f46", "#a7f3d0", True),
        (386, "Ferroplasma",         "11 / 11", "K–D–K–N", "#065f46", "#d1fae5", False),
        (328, "Acidiplasma",         "3 / 3",   "K–D–K–N", "#065f46", "#d1fae5", False),
        (270, "Oxyplasma",           "3 / 3",   "K–D–K–N", "#065f46", "#d1fae5", False),
        (212, "Thermogymnomonas",    "1 / 1",   "K–D–K–N", "#065f46", "#d1fae5", False),
        (154, "7 Acidophile Genera", "34 / 34", "K–D–K–N", "#065f46", "#d1fae5", False),
        (98,  "JACWAH01 + WAQW01",   "5 / 5",   "K–D–K–T", "#0f766e", "#ccfbf1", False),
    ]
    for ly, name, cnt, tet, fg, bg, is_hero in crown_leaves:
        bcol = "#0f766e" if tet == "K–D–K–T" else "#059669"
        ax.plot([146, 178], [ly, ly], color=bcol, lw=2.6)
        ax.add_patch(Circle((178, ly), 6, facecolor=bcol, edgecolor="none", zorder=5))
        if is_hero:
            ax.add_patch(FancyBboxPatch((184, ly - 22), 448, 44,
                                        boxstyle="round,pad=0,rounding_size=9",
                                        facecolor="#fefce8", edgecolor="#eab308", lw=1.6, zorder=1))
            ax.text(192, ly + 8, name, fontsize=12.0, fontweight="bold", fontstyle="italic",
                    color="#0f172a", va="center", zorder=3)
            ax.text(192, ly - 10, "pH 0.7 outside • pH 4.6 inside", fontsize=9.0, fontweight="bold",
                    color="#b45309", va="center", zorder=3)
        else:
            ax.text(192, ly, name, fontsize=12.0, fontweight="bold",
                    fontstyle="italic" if name not in ("7 Acidophile Genera", "JACWAH01 + WAQW01") else "normal",
                    color="#0f172a", va="center", zorder=3)
        ax.text(448, ly, cnt, fontsize=10.8,
                fontweight="bold" if is_hero else "semibold",
                color="#b45309" if is_hero else "#475569", ha="right", va="center", zorder=3)
        ax.add_patch(FancyBboxPatch((462, ly - 13), 166, 26,
                                    boxstyle="round,pad=0,rounding_size=9",
                                    facecolor=bg, edgecolor=bcol, lw=1.2, zorder=3))
        ax.text(545, ly, f"100% {tet}", fontsize=11.0, fontweight="bold", color=fg, ha="center", va="center", zorder=4)

    # ================================================================
    # RIGHT PANEL: REAL Color-Coded 4-Block Catalytic Tetrad MSA
    # ================================================================
    ax.add_patch(FancyBboxPatch((688, 30), 880, 756,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#cbd5e1", lw=1.8))
    ax.text(712, 760, "Real Fibrillarin Active-Site Alignment Across Life",
            fontsize=15.5, fontweight="bold", color="#0f172a", va="center")
    ax.text(712, 734, "First 3 catalytic residues stay 100% invariant — ONLY titratable His223 swaps to neutral Asn/Thr!",
            fontsize=11.0, color="#475569", va="center")

    # Verified real 4-block sequences: (org, sub, k60_5aa, d153_5aa, k182_5aa, h223_7aa, rtype)
    # Taking 5-aa windows centered on K60 (idx 2), D153 (idx 2), K182 (idx 2), and 7-aa around H223 (idx 3)!
    msa_rows = [
        ("Human",               "FBL (Eukaryote)",   "RSKLA", "FADVA", "SIKAN", "ERDHAVV", "std"),
        ("Yeast",               "Nop1 (Eukaryote)",  "RSKLA", "FADVA", "SIKAN", "ERDHCIV", "std"),
        ("Sulfolobus",          "3PLA (Archaeon)",   "RSKLA", "YVDIA", "AIKSR", "DKDHAMI", "std"),
        ("Thermoplasma",        "Moderate acidophile","RSKLA","YQDIS", "VLKTR", "DTDHYLI", "mod"),
        ("Cuniculiplasma",      "Moderate acidophile","RSKLS","YQDIS", "ILKAT", "HKGHFLL", "mod"),
        ("Picrophilus oshimae", "pH 4.6 inside!",    "RSKLA", "YQDIA", "KIKA-", "DIGNYLV", "hero"),
        ("Ferroplasma",         "Hyperacidophile",   "RSKLG", "YQDIA", "IIKAR", "DIGNYFV", "mutN"),
        ("Acidiplasma",         "Hyperacidophile",   "RSKLA", "YQDIA", "ILKLK", "DSGNFL-", "mutN"),
        ("Oxyplasma",           "Hyperacidophile",   "RSKLS", "YQDIS", "IIKVR", "DKSNYLV", "mutN"),
        ("JACWAH01 (MAG)",      "Hyperacidophile",   "RSKLA", "YQDIS", "VLKIR", "HMNTFML", "mutT"),
    ]

    # Layout of the 4 sequence blocks inside x=[930..1548]
    cw = 25.5
    ch = 44
    rgap = 12
    y_top = 626
    bx_starts = [934, 1076, 1218, 1364]  # widths: 127.5, 127.5, 127.5, 178.5
    block_meta = [
        ("Lys60", 2, "#0891b2", "#ecfeff", "Invariant"),
        ("Asp153", 2, "#e11d48", "#fff1f2", "Invariant"),
        ("Lys182", 2, "#2563eb", "#eff6ff", "Invariant"),
        ("His223 → N / T", 3, "#059669", "#ecfdf5", "pH 4.6 Switch!"),
    ]

    tot_h = len(msa_rows) * (ch + rgap) - rgap
    y_bot = y_top - tot_h + ch / 2

    # Column highlight rectangles + top headers
    for bi, (blbl, key_idx, bcol, bbg, bsub) in enumerate(block_meta):
        kx = bx_starts[bi] + key_idx * cw
        ax.add_patch(FancyBboxPatch((kx - 2, y_bot - 5), cw + 4, tot_h + 12,
                                    boxstyle="round,pad=0,rounding_size=6",
                                    facecolor=bbg, edgecolor=bcol, lw=2.0, zorder=1))
        # Block header pill
        bw_hdr = (7 * cw) if bi == 3 else (5 * cw)
        ax.add_patch(FancyBboxPatch((bx_starts[bi], y_top + 38), bw_hdr, 44,
                                    boxstyle="round,pad=0,rounding_size=9",
                                    facecolor=bcol if bi == 3 else "#f1f5f9",
                                    edgecolor=bcol, lw=1.6, zorder=4))
        ax.text(bx_starts[bi] + bw_hdr / 2, y_top + 67, blbl,
                fontsize=11.5, fontweight="bold",
                color="#ffffff" if bi == 3 else "#0f172a", ha="center", va="center", zorder=5)
        ax.text(bx_starts[bi] + bw_hdr / 2, y_top + 48, bsub,
                fontsize=9.2, fontweight="semibold",
                color="#d1fae5" if bi == 3 else "#475569", ha="center", va="center", zorder=5)

    for idx, (org, sub, s1, s2, s3, s4, rtype) in enumerate(msa_rows):
        yc = y_top - idx * (ch + rgap)
        if idx == 5:
            ax.plot([706, 1550], [yc + ch / 2 + 6, yc + ch / 2 + 6], color="#059669", lw=1.6, ls="--")
        if rtype == "hero":
            ax.add_patch(FancyBboxPatch((704, yc - ch / 2 - 2), 846, ch + 4,
                                        boxstyle="round,pad=0,rounding_size=8",
                                        facecolor="#fefce8", edgecolor="#eab308", lw=1.6, zorder=0))

        is_it = org not in ("Human", "Yeast", "JACWAH01 (MAG)")
        ax.text(712, yc + 8, org, fontsize=11.8, fontweight="bold",
                fontstyle="italic" if is_it else "normal", color="#0f172a", va="center")
        ax.text(712, yc - 10, sub, fontsize=9.8,
                color="#b45309" if rtype == "hero" else "#64748b",
                fontweight="bold" if rtype == "hero" else "normal", va="center")

        for bi, bseq in enumerate([s1, s2, s3, s4]):
            key_idx = block_meta[bi][1]
            for c, aa in enumerate(bseq):
                xc = bx_starts[bi] + c * cw
                if c == key_idx:
                    if bi == 0:
                        fc, tc = "#0891b2", "#ffffff"
                    elif bi == 1:
                        fc, tc = "#e11d48", "#ffffff"
                    elif bi == 2:
                        fc, tc = "#2563eb", "#ffffff"
                    else:
                        if aa == "H":
                            fc, tc = "#9333ea", "#ffffff"
                        elif aa == "N":
                            fc, tc = "#059669", "#ffffff"
                        else:
                            fc, tc = "#0d9488", "#ffffff"
                    bold = True
                elif aa == "-":
                    fc, tc, bold = "#ffffff", "#cbd5e1", False
                else:
                    fc, tc, bold = "#f8fafc", "#334155", False

                ax.add_patch(FancyBboxPatch((xc + 1.5, yc - ch / 2 + 4), cw - 3, ch - 8,
                                            boxstyle="round,pad=0,rounding_size=4",
                                            facecolor=fc, edgecolor="none", zorder=2))
                ax.text(xc + cw / 2, yc, aa, fontsize=13.0 if c == key_idx else 11.2,
                        fontweight="bold" if bold else "semibold",
                        color=tc, ha="center", va="center", family="DejaVu Sans Mono", zorder=3)

    # Bottom clean summary pill inside right panel (generous side padding!)
    ax.add_patch(FancyBboxPatch((712, 46), 832, 34,
                                boxstyle="round,pad=0,rounding_size=10",
                                facecolor="#ecfdf5", edgecolor="#10b981", lw=1.4))
    ax.text(1128, 63,
            "All 59 hyperacidophiles keep full-length Fibrillarin + Nop5 + L7Ae (verified in 6 RefSeq genomes)",
            fontsize=10.0, fontweight="bold", color="#065f46", ha="center", va="center")

    tmp_path = "/tmp/t3_fig2_hi.png"
    fig.savefig(tmp_path, dpi=200, facecolor="#ffffff")
    plt.close(fig)
    im = Image.open(tmp_path).resize((1600, 900), Image.LANCZOS)
    im.save(f"{OUT_DIR}/t3_fig2_tree_and_alignment.png", dpi=(300, 300))
    print("Saved t3_fig2_tree_and_alignment.png", im.size)


# ------------------------------------------------------------------
# FIGURE 3.3: Zoomed 3D Active Site (WT His vs Asn) + Minimal pH Curve
# ------------------------------------------------------------------
def build_t3_fig3():
    with open("/tmp/e5_render/e5_coords.json") as f:
        coords = json.load(f)

    # First generate the crisp minimal titration curve as a clean PNG (590x720) with legend well below x-axis!
    fig = plt.figure(figsize=(5.9, 7.2), dpi=200, facecolor="#ffffff")
    ax = fig.add_axes([0.16, 0.24, 0.78, 0.66])
    ph = np.linspace(2.8, 8.2, 400)
    f_60 = 100.0 / (1.0 + 10.0 ** (ph - 6.0))
    f_65 = 100.0 / (1.0 + 10.0 ** (ph - 6.5))
    f_nt = np.zeros_like(ph)

    # Shaded Picrophilus intracellular pH 4.6 zone
    ax.axvspan(4.35, 4.85, color="#ffe4e6", alpha=0.85, zorder=0)
    ax.axvline(4.6, color="#e11d48", lw=2.2, ls="--", zorder=1)
    # Normal cell pH 7.0 line
    ax.axvline(7.0, color="#94a3b8", lw=1.6, ls=":", zorder=1)

    ax.fill_between(ph, f_60, f_65, color="#c084fc", alpha=0.28, zorder=2)
    ax.plot(ph, f_65, color="#9333ea", lw=3.6, label="Normal His223 (pKa ~6.5)", zorder=4)
    ax.plot(ph, f_60, color="#a855f7", lw=2.2, ls="--", label="His223 lower bound (pKa 6.0)", zorder=3)
    ax.plot(ph, f_nt, color="#059669", lw=4.2, label="Acidophile Asn / Thr (0% always!)", zorder=5)

    # Highlight the 98% charged point at pH 4.6
    y46 = 100.0 / (1.0 + 10.0 ** (4.6 - 6.5))
    ax.scatter([4.6], [y46], s=110, color="#dc2626", edgecolor="#ffffff", lw=2.0, zorder=6)
    ax.scatter([4.6], [0.0], s=110, color="#059669", edgecolor="#ffffff", lw=2.0, zorder=6)

    # Plain-English callout boxes on curve
    ax.annotate("Picrophilus cell\ninterior (pH 4.6):\nHis is 98% charged!",
                xy=(4.6, y46), xytext=(5.25, 81),
                fontsize=10.5, fontweight="bold", color="#9f1239",
                bbox=dict(boxstyle="round,pad=0.45", facecolor="#fff1f2", edgecolor="#e11d48", lw=1.8),
                arrowprops=dict(arrowstyle="-|>", color="#e11d48", lw=2.0, connectionstyle="arc3,rad=0.15"),
                zorder=7)

    ax.annotate("Normal cells (pH 7)\nHis mostly neutral",
                xy=(7.0, 24), xytext=(5.55, 42),
                fontsize=9.8, fontweight="semibold", color="#475569",
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8fafc", edgecolor="#94a3b8", lw=1.3),
                arrowprops=dict(arrowstyle="-|>", color="#64748b", lw=1.6),
                zorder=7)

    ax.annotate("Asn / Thr stays 0% charged\nat EVERY pH (zero clash!)",
                xy=(4.6, 1.5), xytext=(5.1, 14),
                fontsize=10.2, fontweight="bold", color="#065f46",
                bbox=dict(boxstyle="round,pad=0.4", facecolor="#ecfdf5", edgecolor="#059669", lw=1.8),
                arrowprops=dict(arrowstyle="-|>", color="#059669", lw=2.0),
                zorder=7)

    ax.set_xlim(3.0, 8.0)
    ax.set_ylim(-6, 108)
    ax.set_xlabel("Intracellular pH", fontsize=13.5, fontweight="bold", color="#0f172a", labelpad=8)
    ax.set_ylabel("Positively Charged (+1) State (%)", fontsize=13, fontweight="bold", color="#0f172a", labelpad=6)
    ax.set_title("Why Histidine Fails at pH 4.6", fontsize=15.5, fontweight="bold", color="#0f172a", pad=12)
    ax.tick_params(labelsize=11.5, colors="#334155")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94a3b8")
    ax.spines["bottom"].set_color("#94a3b8")
    ax.grid(axis="y", color="#f1f5f9", lw=1.2)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.02, -0.17), frameon=False, fontsize=10.5, ncol=1)

    curve_path = "/tmp/t3_ph_curve.png"
    fig.savefig(curve_path, dpi=200, facecolor="#ffffff")
    plt.close(fig)

    # Compose final 1600x900 canvas using PIL
    W, H = 1600, 900
    canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    def get_font(sz, bold=False):
        p = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        return ImageFont.truetype(p, sz)

    F_TITLE = get_font(27, True)
    F_SUB   = get_font(16, False)
    F_PTIT  = get_font(19, True)
    F_PSUB  = get_font(14, False)
    F_CALL  = get_font(15, True)
    F_CALLS = get_font(13, False)

    # Header banner
    draw.rectangle([0, 0, W, 8], fill=(5, 150, 105, 255))
    draw.rectangle([0, 8, W, 90], fill=(248, 250, 252, 255))
    draw.line([(0, 90), (W, 90)], fill=(203, 213, 225, 255), width=2)
    draw.text((38, 17), "3D Active Site & pH Chemistry: Why Acid-Lovers Must Drop Histidine",
              font=F_TITLE, fill=(15, 23, 42, 255))
    draw.text((38, 54), "Atomic Fibrillarin active site (PDB 3PLA) + protonation curve showing the pH 4.6 electrical clash",
              font=F_SUB, fill=(71, 85, 105, 255))

    # Left column: Two stacked crisp 3D panels (Top = WT His223, Bottom = Hyperacidophile Asn223)
    # x=[32..960] (width 928), Top y=[108..480] (height 372), Bottom y=[498..870] (height 372)
    wt_raw = Image.open("/tmp/e5_render/e5_wt.png").convert("RGBA")
    mut_raw = Image.open("/tmp/e5_render/e5_h223n.png").convert("RGBA")

    # Crop e5 renders tightly around active site: x=[40..840] (800), y=[100..590] (490)
    cx0, cy0, cx1, cy1 = 40, 100, 840, 590
    cw_c, ch_c = cx1 - cx0, cy1 - cy0  # 800 x 490
    tw, th = 504, 308  # exact aspect 1.636
    sx, sy = tw / cw_c, th / ch_c
    wt_crop = wt_raw.crop((cx0, cy0, cx1, cy1)).resize((tw, th), Image.LANCZOS)
    mut_crop = mut_raw.crop((cx0, cy0, cx1, cy1)).resize((tw, th), Image.LANCZOS)

    def map_e5(ox, oy, pt):
        return (ox + (pt[0] - cx0) * sx, oy + (pt[1] - cy0) * sy)

    def draw_card(x0, y0, x1, y1, title, sub, bar_col, hdr_bg):
        draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=2)
        draw.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 54], radius=13, fill=hdr_bg)
        draw.rectangle([x0 + 1, y0 + 36, x1 - 1, y0 + 54], fill=hdr_bg)
        draw.line([(x0, y0 + 54), (x1, y0 + 54)], fill=(203, 213, 225, 255), width=2)
        draw.rounded_rectangle([x0 + 14, y0 + 10, x0 + 22, y0 + 44], radius=4, fill=bar_col)
        draw.text((x0 + 34, y0 + 8), title, font=F_PTIT, fill=(15, 23, 42, 255))
        draw.text((x0 + 34, y0 + 32), sub, font=F_PSUB, fill=(71, 85, 105, 255))

    draw_card(32, 106, 956, 480,
              "Normal Fibrillarin (His223) — Electrical Clash at pH 4.6",
              "Positively charged His (+1) sits just 3.5 Å from positively charged Lys60 (+1)!",
              (225, 29, 72, 255), (255, 241, 242, 255))
    draw_card(32, 498, 956, 872,
              "Hyperacidophile Fix (Asn223) — Neutral & Clash-Free",
              "Uncharged Asn forms clean polar bonds to BOTH RNA and Lys60 at any pH",
              (5, 150, 105, 255), (240, 253, 250, 255))

    # Paste 3D crops on the left inside each card, leaving right side [560..944] for big clean plain-English callouts!
    ox_t, oy_t = 46, 166
    ox_b, oy_b = 46, 558
    canvas.alpha_composite(wt_crop, (ox_t, oy_t))
    canvas.alpha_composite(mut_crop, (ox_b, oy_b))

    # Subtle vertical border around 3D render window
    draw.rounded_rectangle([ox_t, oy_t, ox_t + tw, oy_t + th], radius=8, outline=(226, 232, 240, 255), width=2)
    draw.rounded_rectangle([ox_b, oy_b, ox_b + tw, oy_b + th], radius=8, outline=(226, 232, 240, 255), width=2)

    # Helper to draw crisp right-hand callout card with leader line to exact 3D atom
    def draw_right_callout(rx0, ry0, rw, rh, target_xy, lines, fg, border, bg):
        overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        tx, ty = target_xy
        # Anchor point on left edge of callout box
        ax_pt = rx0
        ay_pt = ry0 + rh / 2
        od.line([(ax_pt, ay_pt), (tx, ty)], fill=border, width=3)
        od.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=border, outline=(255, 255, 255, 255), width=2)
        od.rounded_rectangle([rx0, ry0, rx0 + rw, ry0 + rh], radius=10, fill=bg, outline=border, width=2)
        cy = ry0 + 10
        for i, ln in enumerate(lines):
            f = F_CALL if i == 0 else F_CALLS
            od.text((rx0 + 14, cy), ln, font=f, fill=fg if i == 0 else (51, 65, 85, 255))
            bb = od.textbbox((0, 0), ln, font=f)
            cy += (bb[3] - bb[1]) + 6
        canvas.alpha_composite(overlay)

    # TOP PANEL CALLOUTS (WT His223)
    draw_right_callout(576, 174, 364, 72, map_e5(ox_t, oy_t, coords["wt"]["U4_O2"]),
                       ["Target RNA (methylation site)", "Guided by Lys182 + SAM methyl donor"],
                       (30, 64, 175, 255), (37, 99, 235, 255), (239, 246, 255, 245))
    draw_right_callout(576, 266, 364, 86, map_e5(ox_t, oy_t, coords["wt"]["Res223"]),
                       ["His223 turns +1 at pH 4.6!", "Purple ring picks up H⁺ and repels", "positively charged Lys60 (3.5 Å away)"],
                       (159, 18, 57, 255), (225, 29, 72, 255), (255, 241, 242, 248))
    draw_right_callout(576, 372, 364, 78, map_e5(ox_t, oy_t, coords["wt"]["K60"]),
                       ["Catalytic Lys60 (+1 charge)", "Sits right next to His223 — red dashes", "mark the +1 / +1 electrical clash"],
                       (14, 116, 144, 255), (8, 145, 178, 255), (236, 254, 255, 245))

    # BOTTOM PANEL CALLOUTS (Mutant Asn223)
    draw_right_callout(576, 566, 364, 72, map_e5(ox_b, oy_b, coords["mut"]["A3_O2"]),
                       ["Clean H-bond to RNA (3.6 Å)", "Green Asn oxygen holds RNA in place"],
                       (6, 95, 70, 255), (5, 150, 105, 255), (236, 253, 245, 245))
    draw_right_callout(576, 658, 364, 86, map_e5(ox_b, oy_b, coords["mut"]["Res223"]),
                       ["Neutral Asn223 (0 charge!)", "Replaces Histidine with zero clashes", "— never protonates even at pH 4.6"],
                       (6, 95, 70, 255), (5, 150, 105, 255), (236, 253, 245, 248))
    draw_right_callout(576, 764, 364, 78, map_e5(ox_b, oy_b, coords["mut"]["K60"]),
                       ["Stabilizes Lys60 (3.5 Å H-bond)", "Converts electrical repulsion into a", "helpful polar attraction (teal dashes)"],
                       (14, 116, 144, 255), (8, 145, 178, 255), (236, 254, 255, 245))

    # Right column card: Minimal Titration Curve
    draw.rounded_rectangle([976, 106, 1568, 872], radius=14, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=2)
    curve_im = Image.open(curve_path).convert("RGBA").resize((576, 704), Image.LANCZOS)
    canvas.alpha_composite(curve_im, (984, 134))

    canvas.convert("RGB").save(f"{OUT_DIR}/t3_fig3_3d_and_ph_curve.png", dpi=(300, 300))
    print("Saved t3_fig3_3d_and_ph_curve.png", canvas.size)


if __name__ == "__main__":
    build_t3_fig1()
    build_t3_fig2()
    build_t3_fig3()
