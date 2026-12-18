#!/home/fred/ncaa_screen/venv/bin/python3
"""
Generate Anthropic 'Claude Conjectures'-style unified single-figure presentations
(2000x1450 @ 300 DPI PNG + crisp vector SVG) for Findings 1, 2, and 3.
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (
    FancyBboxPatch, Rectangle, Circle, Ellipse, Polygon, FancyArrowPatch
)
from PIL import Image

OUT_DIR = "/home/fred/ncaa_screen/github_release/editorial_v2"
RENDER_DIR = "/tmp/editorial_v2_3d"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Anthropic Claude Conjectures Color Palette
# ---------------------------------------------------------------------------
PARCHMENT   = "#FAF9F5"
CARD_BG     = "#FDFCFA"
CARD_BORDER = "#E2DFD7"
INK         = "#1F1E1C"
MUTED       = "#6B6860"
RULE        = "#E5E2DA"

SLATE       = "#527694"
SLATE_TINT  = "#DCE6EE"
SLATE_DARK  = "#2C465C"

TERRA       = "#D96B43"
TERRA_TINT  = "#F8E0D6"
TERRA_DARK  = "#8E3A1C"

STONE       = "#DDD9CF"
STONE_LIGHT = "#F2EFE8"
STONE_DARK  = "#9B9589"

SANS = "DejaVu Sans"
MONO = "DejaVu Sans Mono"

plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = SANS


def new_editorial_canvas():
    """Create a 2000x1450 canvas (10.0 x 7.25 in @ 200 dpi -> 2000x1450 px)."""
    fig = plt.figure(figsize=(10.0, 7.25), dpi=200, facecolor=PARCHMENT)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 725)
    ax.axis("off")

    ax.add_patch(Rectangle((0, 0), 1000, 725, facecolor=PARCHMENT, edgecolor="none", zorder=0))
    ax.add_patch(FancyBboxPatch(
        (22, 22), 956, 681,
        boxstyle="round,pad=0,rounding_size=8",
        facecolor=CARD_BG, edgecolor=CARD_BORDER, linewidth=1.0, zorder=1
    ))
    return fig, ax


def panel_heading(ax, x, y, letter, title):
    """Draw lowercase bold panel letter + calm regular sentence-case title."""
    ax.text(x, y, letter, fontsize=10.5, fontweight="bold", color=INK,
            va="baseline", ha="left", family=SANS, zorder=10)
    ax.text(x + 15, y, title, fontsize=9.6, fontweight="normal", color=INK,
            va="baseline", ha="left", family=SANS, zorder=10)


def draw_seen_proposed_legend(ax, x_start=826, y=675):
    """Exact Anthropic 2-item top-right legend with crisp spacing: [solid] seen  [dashed] proposed."""
    # Item 1: seen
    ax.add_patch(FancyBboxPatch(
        (x_start, y - 4.0), 11.0, 8.0,
        boxstyle="round,pad=0,rounding_size=1.8",
        facecolor=CARD_BG, edgecolor=MUTED, linewidth=0.9, linestyle="-", zorder=10
    ))
    ax.text(x_start + 15.0, y, "seen", fontsize=7.5, color=MUTED,
            va="center", ha="left", family=SANS, zorder=10)
    # Item 2: proposed
    x2 = x_start + 55.0
    ax.add_patch(FancyBboxPatch(
        (x2, y - 4.0), 11.0, 8.0,
        boxstyle="round,pad=0,rounding_size=1.8",
        facecolor=CARD_BG, edgecolor=MUTED, linewidth=0.9, linestyle=(0, (2.2, 1.5)), zorder=10
    ))
    ax.text(x2 + 15.0, y, "proposed", fontsize=7.5, color=MUTED,
            va="center", ha="left", family=SANS, zorder=10)


def box(ax, x, y, w, h, fc, ec, lw=0.95, ls="-", r=4.0, z=4):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z
    ))


def arrow(ax, x0, y0, x1, y1, color=MUTED, lw=1.0, ls="-", rad=0.0, ms=8.5, z=6):
    ax.add_patch(FancyArrowPatch(
        (x0, y0), (x1, y1),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>", mutation_scale=ms,
        color=color, linewidth=lw, linestyle=ls, zorder=z
    ))


def save_figure(fig, basename):
    png_path = os.path.join(OUT_DIR, f"{basename}.png")
    svg_path = os.path.join(OUT_DIR, f"{basename}.svg")
    fig.savefig(svg_path, facecolor=PARCHMENT)
    tmp_png = f"/tmp/{basename}_raw.png"
    fig.savefig(tmp_png, dpi=200, facecolor=PARCHMENT)
    plt.close(fig)
    im = Image.open(tmp_png)
    if im.size != (2000, 1450):
        im = im.resize((2000, 1450), Image.LANCZOS)
    im.save(png_path, dpi=(300, 300))
    print(f"Saved {basename}.png ({im.size}, 300 DPI) + .svg")


# ===========================================================================
# FIGURE 1: Non-GGQ Sole-Copy Archaeal aRF1 ([C02])
# ===========================================================================
def build_finding1():
    fig, ax = new_editorial_canvas()

    # -----------------------------------------------------------------------
    # PANEL a (top ~52%, y=[346..686])
    # -----------------------------------------------------------------------
    panel_heading(ax, 44, 672, "a",
                  "278 sole-copy archaea replace GGQ with a bulky residue and a new +2' glutamine")
    draw_seen_proposed_legend(ax, x_start=826, y=675)

    ax.plot([500, 500], [362, 650], color=RULE, lw=0.9, zorder=2)

    def draw_ribosome_base(cx, cy, tint_fc, edge_c, is_right=False):
        # Large subunit (upper dome)
        ax.add_patch(Ellipse((cx, cy + 28), 228, 120, facecolor=tint_fc,
                             edgecolor=edge_c, lw=0.95, zorder=2))
        # Small subunit (lower dome)
        ax.add_patch(Ellipse((cx, cy - 52), 186, 56, facecolor=STONE_LIGHT,
                             edgecolor=STONE_DARK, lw=0.85, zorder=2))
        # mRNA horizontal track through cleft
        ax.plot([cx - 126, cx + 126], [cy - 26, cy - 26], color=STONE_DARK, lw=1.2, zorder=3)
        box(ax, cx + 14, cy - 35, 62, 18, SLATE_TINT if not is_right else TERRA_TINT,
            SLATE_DARK if not is_right else TERRA_DARK, lw=0.85, r=2.5, z=5)
        ax.text(cx + 45, cy - 26, "UAA/G/A", fontsize=6.6, fontweight="semibold",
                color=SLATE_DARK if not is_right else TERRA_DARK, ha="center", va="center", zorder=6)
        ax.text(cx - 122, cy - 17, "mRNA", fontsize=6.7, color=MUTED, ha="left", va="bottom", zorder=4)

        # P-site tRNA (clean minimalist L-shape in warm stone)
        trna_x = [cx - 56, cx - 56, cx - 32, cx - 32, cx - 44, cx - 44]
        trna_y = [cy - 22, cy + 34, cy + 34, cy + 22, cy + 22, cy - 22]
        ax.add_patch(Polygon(list(zip(trna_x, trna_y)), closed=True,
                             facecolor=STONE, edgecolor=STONE_DARK, lw=0.85, zorder=4))
        ax.text(cx - 62, cy + 5, "P-tRNA", fontsize=6.5, color=MUTED, ha="right", va="center", zorder=5)

        # Growing peptide chain (4 neutral beads extending up-left)
        for bx, by in [(cx - 44, cy + 44), (cx - 55, cy + 54),
                       (cx - 70, cy + 60), (cx - 86, cy + 60)]:
            ax.add_patch(Circle((bx, by), 5.4, facecolor=STONE, edgecolor=STONE_DARK, lw=0.8, zorder=5))

        # Catalytic RNA A2602 pocket (cleanly spaced left of catalytic loop!)
        box(ax, cx - 36, cy + 51, 56, 17, SLATE_TINT, SLATE_DARK, lw=0.85, r=3.0, z=5)
        ax.text(cx - 8, cy + 59.5, "RNA A2602", fontsize=6.4, fontweight="semibold",
                color=SLATE_DARK, ha="center", va="center", zorder=6)

    # ===== LEFT SIDE: Most life (Slate Blue) =====
    ax.text(266, 646, "Most life (textbook termination)", fontsize=8.8, fontweight="semibold",
            color=SLATE_DARK, ha="center", va="center", zorder=8)
    draw_ribosome_base(246, 514, "#EDF2F6", SLATE, is_right=False)

    # Canonical aRF1 body docked in A-site (solid slate blue)
    box(ax, 272, 496, 64, 48, SLATE, SLATE_DARK, lw=0.95, r=8.0, z=5)
    ax.text(304, 525, "aRF1", fontsize=8.4, fontweight="bold", color=CARD_BG, ha="center", va="center", zorder=6)
    ax.text(304, 510, "sole copy", fontsize=6.5, color="#E6EEF5", ha="center", va="center", zorder=6)

    # Catalytic loop tip: G-G-Q-S-A (cleanly separated right of RNA A2602!)
    box(ax, 278, 560, 74, 21, SLATE_TINT, SLATE_DARK, lw=0.95, r=4.0, z=6)
    ax.text(315, 570.5, "G-G-Q-S-A", fontsize=7.5, fontweight="bold", family=MONO,
            color=SLATE_DARK, ha="center", va="center", zorder=7)
    ax.plot([308, 308], [544, 560], color=SLATE_DARK, lw=1.0, zorder=5)

    # Gln reaches cleanly to active site (solid seen)
    arrow(ax, 278, 566, 224, 548, color=SLATE_DARK, lw=1.1, ls="-", rad=0.14, ms=8)
    ax.text(360, 570, "Gln positions water\nat active site", fontsize=7.1, color=MUTED,
            ha="left", va="center", linespacing=1.22, zorder=6)

    # Outcome row at bottom of Panel a (Left)
    arrow(ax, 246, 430, 246, 405, color=SLATE_DARK, lw=1.0, ls="-", ms=8)
    box(ax, 132, 372, 228, 30, SLATE_TINT, SLATE_DARK, lw=0.95, ls="-", r=5.0, z=5)
    ax.text(246, 387, "Finished protein released cleanly", fontsize=7.7, fontweight="semibold",
            color=SLATE_DARK, ha="center", va="center", zorder=6)

    # ===== RIGHT SIDE: 278 sole-copy archaea (Terracotta) =====
    ax.text(738, 646, "278 sole-copy archaea (8 phyla, zero GGQ backup)", fontsize=8.8,
            fontweight="semibold", color=TERRA_DARK, ha="center", va="center", zorder=8)
    draw_ribosome_base(716, 514, "#F5F2EB", STONE_DARK, is_right=True)

    # Variant aRF1 body docked in A-site (solid terracotta, seen)
    box(ax, 742, 496, 64, 48, TERRA, TERRA_DARK, lw=0.95, r=8.0, z=5)
    ax.text(774, 525, "aRF1", fontsize=8.4, fontweight="bold", color=CARD_BG, ha="center", va="center", zorder=6)
    ax.text(774, 510, "sole copy", fontsize=6.5, color="#FCECE6", ha="center", va="center", zorder=6)

    # Catalytic loop: G-G-W-S-Q (cleanly separated from RNA A2602!)
    box(ax, 748, 560, 76, 21, TERRA_TINT, TERRA_DARK, lw=0.95, r=4.0, z=6)
    ax.text(786, 570.5, "G-G-W-S-Q", fontsize=7.5, fontweight="bold", family=MONO,
            color=TERRA_DARK, ha="center", va="center", zorder=7)
    ax.plot([778, 778], [544, 560], color=TERRA_DARK, lw=1.0, zorder=5)

    ax.text(832, 570, "Bulky Trp/Met/Phe/Tyr\nplugs slot 0 (seen)", fontsize=7.0,
            color=TERRA_DARK, ha="left", va="center", linespacing=1.22, zorder=6)

    # Dashed arc from +2' Q to RNA A2602 (3.0 A, proposed!)
    arrow(ax, 796, 581, 738, 581, color=TERRA_DARK, lw=1.15, ls=(0, (2.6, 1.8)), rad=0.32, ms=8.5)
    box(ax, 760, 597, 152, 27, TERRA_TINT, TERRA_DARK, lw=0.95, ls=(0, (2.6, 1.8)), r=4.0, z=6)
    ax.text(836, 610.5, "New +2' Gln swings 3.0 Å\nto A2602 (92% vs 16%)", fontsize=6.8,
            color=TERRA_DARK, ha="center", va="center", linespacing=1.20, zorder=7)

    # Outcome row at bottom of Panel a (Right — dashed proposed!)
    arrow(ax, 716, 430, 716, 405, color=TERRA_DARK, lw=1.0, ls=(0, (2.6, 1.8)), ms=8)
    box(ax, 592, 372, 248, 30, TERRA_TINT, TERRA_DARK, lw=0.95, ls=(0, (2.6, 1.8)), r=5.0, z=5)
    ax.text(716, 387, "Relocated +2' Gln rescues hydrolysis", fontsize=7.7, fontweight="semibold",
            color=TERRA_DARK, ha="center", va="center", zorder=6)

    ax.plot([42, 958], [346, 346], color=RULE, lw=0.9, zorder=2)

    # -----------------------------------------------------------------------
    # PANEL b (bottom-left, x=[44..586], y=[42..328]): Real 2-Color MSA
    # -----------------------------------------------------------------------
    panel_heading(ax, 44, 326, "b", "Catalytic-loop alignment across canonical and variant archaea")

    msa_rows = [
        ("Human",                    "eRF1 (control)",      "KKHGRGGQSALRFAR", "std"),
        ("Pyrococcus furiosus",      "canonical archaeon",  "GKTRAGGQSARRYER", "std"),
        ("Basal Zestosphaeraceae",   "8/8 stepping stone",  "GKHGKGGQSQRRYDR", "step"),
        ("Zestosphaera tikiterensis","82 °C isolate (NZ3)", "GKHSKGGWSQRRYDR", "hero"),
        ("Aenigmatarchaeota",        "108 GGW / 72 GGM",    "GKTAAGGWSQMRYLR", "mut"),
        ("Thermoplasmatota",         "GGF lineage",         "SKHTKGGFSQQRFER", "mut"),
        ("Micrarchaeota",            "CABMEP01 (9/9)",      "SKSTKGGSSAARYQR", "ser"),
    ]

    x_lbl = 46
    x_seq = 236
    cw = 17.5
    rh = 27.5
    y_top = 266

    x_c7 = x_seq + 7 * cw
    x_c9 = x_seq + 9 * cw
    tot_h = len(msa_rows) * rh
    y_bot = y_top - tot_h + rh / 2

    box(ax, x_c7 - 1.5, y_bot - 3, cw + 3, tot_h + 6, "#FBF2EE", TERRA, lw=0.75, r=3.0, z=2)
    box(ax, x_c9 - 1.5, y_bot - 3, cw + 3, tot_h + 6, "#FBF2EE", TERRA, lw=0.75, r=3.0, z=2)

    ax.text(x_c7 + cw / 2 - 4, y_top + 27, "slot 0\n(Q → X)", fontsize=7.0, fontweight="semibold",
            color=TERRA_DARK, ha="right", va="center", linespacing=1.12, zorder=6)
    ax.plot([x_c7 + cw / 2, x_c7 + cw / 2], [y_top + 15, y_top + 20], color=TERRA_DARK, lw=0.8, zorder=5)

    ax.text(x_c9 + cw / 2 + 4, y_top + 27, "+2' rescue\n(92% vs 16%)", fontsize=7.0, fontweight="semibold",
            color=TERRA_DARK, ha="left", va="center", linespacing=1.12, zorder=6)
    ax.plot([x_c9 + cw / 2, x_c9 + cw / 2], [y_top + 15, y_top + 20], color=TERRA_DARK, lw=0.8, zorder=5)

    x_tag = x_seq + 15 * cw + 12
    ax.text(x_tag, y_top + 22, "motif", fontsize=7.0, color=MUTED, ha="left", va="center")

    for i, (org, sub, seq, kind) in enumerate(msa_rows):
        yc = y_top - i * rh
        if i == 2:
            ax.plot([46, 574], [yc + rh / 2, yc + rh / 2], color=RULE, lw=0.8, ls="--", zorder=2)
        if kind == "hero":
            box(ax, 42, yc - rh / 2 + 1.5, 536, rh - 3, "#FAF3EC", "#E5C6B5", lw=0.8, r=3.5, z=1)

        it = "italic" if org != "Human" else "normal"
        ax.text(x_lbl, yc + 4.2, org, fontsize=7.6,
                fontweight="semibold" if kind in ("hero", "std") else "normal",
                fontstyle=it, color=INK, va="center", zorder=5)
        ax.text(x_lbl, yc - 5.8, sub, fontsize=6.5,
                color=TERRA_DARK if kind == "hero" else MUTED, va="center", zorder=5)

        for c, aa in enumerate(seq):
            xc = x_seq + c * cw
            if c == 7:
                if aa == "Q":
                    fc, tc, fw = SLATE, CARD_BG, "bold"
                elif aa == "S":
                    fc, tc, fw = TERRA_TINT, TERRA_DARK, "bold"
                else:
                    fc, tc, fw = TERRA, CARD_BG, "bold"
                box(ax, xc + 1.0, yc - 9.2, cw - 2.0, 18.4, fc, "none", lw=0, r=2.8, z=3)
            elif c == 9:
                if aa == "Q":
                    fc = TERRA_TINT if kind == "step" else TERRA
                    tc = TERRA_DARK if kind == "step" else CARD_BG
                    fw = "bold"
                    box(ax, xc + 1.0, yc - 9.2, cw - 2.0, 18.4, fc, "none", lw=0, r=2.8, z=3)
                else:
                    tc, fw = MUTED, "normal"
            elif c in (5, 6):
                box(ax, xc + 1.0, yc - 9.2, cw - 2.0, 18.4, STONE_LIGHT, "none", lw=0, r=2.5, z=3)
                tc, fw = INK, "semibold"
            else:
                tc, fw = "#4F4D47", "normal"

            ax.text(xc + cw / 2, yc, aa, fontsize=8.0 if c in (7, 9) else 7.4,
                    fontweight=fw, color=tc, family=MONO, ha="center", va="center", zorder=4)

        motif_lbl = f"{seq[5:8]}–{seq[8:10]}"
        mcol = SLATE_DARK if kind == "std" else (TERRA_DARK if kind != "step" else INK)
        ax.text(x_tag, yc, motif_lbl, fontsize=7.4, fontweight="semibold", family=MONO,
                color=mcol, ha="left", va="center", zorder=5)

    ax.text(46, 52, "Bulky variants (W/M/F/Y) carry +2' Gln in 92% of clades (vs 16% in canonical GGQ); CABMEP01 fixes polar GGS–SA.",
            fontsize=6.8, color=MUTED, va="center", ha="left")

    # -----------------------------------------------------------------------
    # PANEL c (bottom-right, x=[606..956], y=[42..328]): Warm 3D Active Site
    # -----------------------------------------------------------------------
    panel_heading(ax, 606, 326, "c", "Modeled GGW–SQ active site (PDB 6D90)")

    im3d = Image.open(f"{RENDER_DIR}/f1_ggwsq_3d.png").convert("RGBA")
    with open(f"{RENDER_DIR}/f1_coords.json") as f:
        c1 = json.load(f)
    cx0, cy0, cx1, cy1 = 170, 130, 820, 790
    crop = im3d.crop((cx0, cy0, cx1, cy1))

    fx0, fy0, fw, fh = 612, 106, 342, 202
    box(ax, fx0, fy0, fw, fh, CARD_BG, RULE, lw=0.85, r=5.0, z=2)

    img_h = 192
    img_w = img_h * ((cx1 - cx0) / (cy1 - cy0))
    ix0 = fx0 + (fw - img_w) / 2.0 - 6
    iy0 = fy0 + (fh - img_h) / 2.0
    ax.imshow(crop, extent=[ix0, ix0 + img_w, iy0, iy0 + img_h], zorder=3, interpolation="lanczos")

    def map_f1(pt):
        mx = ix0 + ((pt[0] - cx0) / (cx1 - cx0)) * img_w
        my = iy0 + (1.0 - (pt[1] - cy0) / (cy1 - cy0)) * img_h
        return mx, my

    p_a2602 = map_f1(c1["A2602"])
    p_q187  = map_f1(c1["Q187"])
    p_w185  = map_f1(c1["W185"])
    p_a76   = map_f1(c1["A76"])

    def callout_3d(tx, ty, lx, ly, text, col, ha="left"):
        ax.plot([lx + (-2 if ha == "right" else 2), tx], [ly, ty], color=col, lw=0.85, zorder=7)
        ax.add_patch(Circle((tx, ty), 2.3, facecolor=col, edgecolor=CARD_BG, lw=0.6, zorder=8))
        ax.text(lx, ly, text, fontsize=6.9, fontweight="semibold", color=col,
                ha=ha, va="center", linespacing=1.18, zorder=8)

    callout_3d(p_a2602[0], p_a2602[1], 682, 286, "RNA A2602", SLATE_DARK, ha="right")
    callout_3d(p_a76[0],   p_a76[1],   684, 146, "P-tRNA\n(A76)", MUTED, ha="right")
    callout_3d(p_q187[0],  p_q187[1],  860, 276, "+2' Gln187\n3.0 Å to A2602", TERRA_DARK, ha="left")
    callout_3d(p_w185[0],  p_w185[1],  860, 166, "Trp185 plug\n(0 clashes)", TERRA_DARK, ha="left")

    # Clean, non-overlapping archival verification box below 3D view
    box(ax, 612, 46, 342, 50, STONE_LIGHT, RULE, lw=0.8, r=4.5, z=2)
    ax.text(624, 80, "Raw reads (SRR17771679): 5 of 5 Q38 reads confirm GGW",
            fontsize=6.8, color=INK, va="center", ha="left", zorder=5)
    ax.text(624, 61, "First release-factor inteins: 402 inserted inside the aRF1 loop",
            fontsize=6.8, color=MUTED, va="center", ha="left", zorder=5)

    save_figure(fig, "finding1_non_ggq_arf1_fig1")


# ===========================================================================
# FIGURE 2: Phage Counter-Defense Against Retron-Eco9 & 100S Hibernation
# ===========================================================================
def build_finding2():
    fig, ax = new_editorial_canvas()

    # -----------------------------------------------------------------------
    # PANEL a (top ~50%, y=[352..686])
    # -----------------------------------------------------------------------
    panel_heading(ax, 44, 672, "a",
                  "Phages encode anchor-free bL12 decoys and a four-gene translation rescue kit")
    draw_seen_proposed_legend(ax, x_start=826, y=675)

    ax.plot([472, 472], [366, 650], color=RULE, lw=0.9, zorder=2)

    # ===== LEFT SIDE: Host antiviral defense (Slate Blue) =====
    ax.text(256, 646, "Host antiviral defense (Retron-Eco9 and 100S shutdown)",
            fontsize=8.5, fontweight="semibold", color=SLATE_DARK, ha="center", va="center", zorder=8)

    # Host ribosome + anchored bL12 stalk (solid seen, generously spaced!)
    ax.add_patch(Ellipse((126, 560), 108, 76, facecolor="#EDF2F6", edgecolor=SLATE, lw=0.95, zorder=2))
    ax.add_patch(Ellipse((126, 505), 92, 38, facecolor=STONE_LIGHT, edgecolor=STONE_DARK, lw=0.85, zorder=2))
    ax.text(126, 562, "Host\nribosome", fontsize=7.5, fontweight="semibold", color=SLATE_DARK,
            ha="center", va="center", linespacing=1.18, zorder=4)

    # Anchored bL12 stalk sticking right off 50S
    box(ax, 174, 560, 62, 18, SLATE_TINT, SLATE_DARK, lw=0.85, r=3.0, z=4)
    ax.text(205, 569, "uL10 anchor", fontsize=6.1, color=SLATE_DARK, ha="center", va="center", zorder=5)
    ax.plot([236, 248], [569, 569], color=SLATE_DARK, lw=1.2, zorder=4)
    box(ax, 248, 557, 50, 24, SLATE, SLATE_DARK, lw=0.95, r=4.0, z=5)
    ax.text(273, 569, "bL12\nhead", fontsize=6.8, fontweight="bold", color=CARD_BG,
            ha="center", va="center", linespacing=1.08, zorder=6)

    # Retron-Eco9 (Beck, Davis & Laub, Nov 2026)
    box(ax, 326, 586, 126, 34, SLATE_TINT, SLATE_DARK, lw=0.95, r=5.0, z=5)
    ax.text(389, 608, "Retron-Eco9", fontsize=7.6, fontweight="bold", color=SLATE_DARK, ha="center", va="center", zorder=6)
    ax.text(389, 595, "Beck, Davis & Laub 2026", fontsize=6.1, color=MUTED, ha="center", va="center", zorder=6)

    arrow(ax, 326, 598, 299, 576, color=SLATE_DARK, lw=1.05, ls="-", rad=0.12, ms=8)
    arrow(ax, 389, 586, 389, 540, color=SLATE_DARK, lw=1.05, ls="-", ms=8)

    box(ax, 324, 496, 130, 42, SLATE_TINT, SLATE_DARK, lw=0.95, r=5.0, z=5)
    ax.text(389, 524, "ADP-ribosylates", fontsize=7.2, fontweight="semibold", color=SLATE_DARK, ha="center", va="center", zorder=6)
    ax.text(389, 509, "RF1 / RF2 at GGQ", fontsize=7.2, color=INK, ha="center", va="center", zorder=6)

    arrow(ax, 389, 496, 389, 469, color=SLATE_DARK, lw=1.0, ls="-", ms=8)
    box(ax, 318, 442, 142, 24, STONE_LIGHT, STONE_DARK, lw=0.85, r=4.0, z=5)
    ax.text(389, 454, "Phage translation halted", fontsize=7.0, fontweight="semibold", color=INK, ha="center", va="center", zorder=6)

    # Second host defense lane at bottom-left (2 clean wrapped lines!)
    box(ax, 54, 372, 404, 54, "#F5F7F9", SLATE, lw=0.85, r=5.0, z=3)
    ax.text(68, 412, "Parallel host shutdowns:", fontsize=7.2, fontweight="semibold", color=SLATE_DARK, va="center", zorder=5)
    ax.text(68, 396, "1. RMF + HPF lock host ribosomes into inactive 100S dimers", fontsize=6.7, color=MUTED, va="center", zorder=5)
    ax.text(68, 382, "2. Host antiviral ribotoxins cleave tRNA anticodon loops", fontsize=6.7, color=MUTED, va="center", zorder=5)

    # ===== RIGHT SIDE: Phage counter-weapons (Terracotta) =====
    ax.text(722, 646, "Phage counter-weapons across 15,263 viral genomes",
            fontsize=8.5, fontweight="semibold", color=TERRA_DARK, ha="center", va="center", zorder=8)

    # Top box: Soluble Retron-Eco9 decoy
    box(ax, 492, 488, 462, 138, "#FDF7F4", "#E5C6B5", lw=0.85, r=6.0, z=2)
    ax.text(506, 612, "1. Soluble bL12 decoys (0 of 31 viral bL12 keep the ribosome anchor)",
            fontsize=7.4, fontweight="semibold", color=TERRA_DARK, va="center", zorder=4)

    box(ax, 506, 546, 98, 34, TERRA, TERRA_DARK, lw=0.95, r=4.5, z=5)
    ax.text(555, 568, "Dead RF-1", fontsize=7.5, fontweight="bold", color=CARD_BG, ha="center", va="center", zorder=6)
    ax.text(555, 555, "GGQ → GGM", fontsize=6.6, family=MONO, color="#FCECE6", ha="center", va="center", zorder=6)
    box(ax, 606, 546, 78, 34, TERRA_TINT, TERRA_DARK, lw=0.95, r=4.5, z=5)
    ax.text(645, 568, "bL12 head", fontsize=7.4, fontweight="bold", color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.text(645, 555, "6/6 patch", fontsize=6.5, color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.text(595, 531, "14/15 Vandenendeviridae (seen)", fontsize=6.6, color=MUTED, ha="center", va="center", zorder=5)

    arrow(ax, 688, 563, 734, 563, color=TERRA_DARK, lw=1.15, ls=(0, (2.6, 1.8)), ms=8.5)
    box(ax, 738, 536, 202, 54, TERRA_TINT, TERRA_DARK, lw=0.95, ls=(0, (2.6, 1.8)), r=5.0, z=5)
    ax.text(839, 574, "Proposed soluble decoy", fontsize=7.4, fontweight="bold", color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.text(839, 552, "Binds Retron-Eco9 off the ribosome\nwhile GGM dodges GGQ modification",
            fontsize=6.6, color=INK, ha="center", va="center", linespacing=1.22, zorder=6)

    ax.text(506, 504, "Also seen: 5 Schitoviridae RIIB–bL12 fusions and free bL12 heads (Streptomyces, gut)",
            fontsize=6.4, color=MUTED, va="center", zorder=5)

    # Bottom box: Jumbo-phage 4-gene anti-100S rescue kit
    box(ax, 492, 372, 462, 102, "#FDF7F4", "#E5C6B5", lw=0.85, r=6.0, z=2)
    ax.text(506, 460, "2. Four-gene anti-100S rescue kit (42 jumbo phages across 13 lineages)",
            fontsize=7.4, fontweight="semibold", color=TERRA_DARK, va="center", zorder=4)

    genes = [
        ("RaiA", "blocks 100S", 506, 84),
        ("IF3", "loads 30S", 598, 74),
        ("T4 ligase", "repairs tRNA", 680, 92),
        ("PTH2", "recycles tRNA", 780, 86),
    ]
    for gname, gsub, gx, gw in genes:
        box(ax, gx, 412, gw, 32, TERRA, TERRA_DARK, lw=0.9, r=4.0, z=5)
        ax.text(gx + gw / 2, 433, gname, fontsize=7.5, fontweight="bold", color=CARD_BG, ha="center", va="center", zorder=6)
        ax.text(gx + gw / 2, 420, gsub, fontsize=6.2, color="#FCECE6", ha="center", va="center", zorder=6)

    arrow(ax, 870, 428, 892, 428, color=TERRA_DARK, lw=1.05, ls=(0, (2.6, 1.8)), ms=8)
    box(ax, 894, 408, 48, 40, TERRA_TINT, TERRA_DARK, lw=0.9, ls=(0, (2.6, 1.8)), r=4.0, z=5)
    ax.text(918, 428, "70S\nactive", fontsize=6.7, fontweight="semibold", color=TERRA_DARK,
            ha="center", va="center", linespacing=1.15, zorder=6)

    ax.text(506, 390, "Co-occurs across 13 lineages; proposed to sustain phage translation under host stress",
            fontsize=6.4, color=MUTED, va="center", zorder=5)

    ax.plot([42, 958], [352, 352], color=RULE, lw=0.9, zorder=2)

    # -----------------------------------------------------------------------
    # PANEL b (bottom-left, x=[44..602], y=[42..334]): Domain Arch + 6-Residue MSA
    # -----------------------------------------------------------------------
    panel_heading(ax, 44, 332, "b", "Viral bL12 domains drop the anchor yet conserve all six docking residues")

    arch_rows = [
        ("E. coli bL12",       "host stalk",     [("uL10 anchor", 74, SLATE_TINT, SLATE_DARK), ("bL12 head", 74, SLATE, CARD_BG)], "anchored"),
        ("Vandenendeviridae",  "14/15 phages",   [("RF-1 (GGM)", 80, TERRA_TINT, TERRA_DARK), ("bL12 head", 74, TERRA, CARD_BG)], "no anchor"),
        ("Schitoviridae",      "5 phages",       [("bL12 head", 74, TERRA, CARD_BG), ("RIIB (699 aa)", 80, STONE_LIGHT, INK)], "no anchor"),
        ("Free viral heads",   "16 phages",      [("no anchor", 74, CARD_BG, MUTED), ("bL12 head", 74, TERRA, CARD_BG)], "0/31 anchored"),
    ]
    y_a0 = 300
    for idx, (lbl, sub, segs, status) in enumerate(arch_rows):
        ya = y_a0 - idx * 24.5
        ax.text(46, ya + 2.5, lbl, fontsize=7.3, fontweight="semibold",
                fontstyle="italic" if idx == 0 else "normal", color=INK, va="center")
        ax.text(46, ya - 6.5, sub, fontsize=6.2, color=MUTED, va="center")

        ax.plot([178, 344], [ya, ya], color=STONE_DARK, lw=1.0, zorder=2)
        cur_x = 178
        for s_lbl, s_w, s_fc, s_tc in segs:
            is_missing = (s_lbl == "no anchor")
            ls_b = (0, (2.2, 1.6)) if is_missing else "-"
            ec_b = STONE_DARK if is_missing else (SLATE_DARK if s_fc in (SLATE, SLATE_TINT) else (TERRA_DARK if s_fc in (TERRA, TERRA_TINT) else STONE_DARK))
            box(ax, cur_x, ya - 8.5, s_w, 17, s_fc, ec_b, lw=0.85, ls=ls_b, r=3.0, z=4)
            ax.text(cur_x + s_w / 2, ya, s_lbl, fontsize=6.7,
                    fontweight="semibold" if not is_missing else "normal",
                    color=s_tc, ha="center", va="center", zorder=5)
            cur_x += s_w + 6

        ax.text(354, ya, status, fontsize=6.9,
                fontweight="semibold" if idx > 0 else "normal",
                color=TERRA_DARK if idx > 0 else SLATE_DARK, va="center", ha="left")

    ax.plot([46, 594], [206, 206], color=RULE, lw=0.75, zorder=2)
    ax.text(46, 194, "bL12 docking-patch alignment (6 conserved factor-binding residues highlighted)",
            fontsize=7.0, fontweight="semibold", color=MUTED, va="center")

    dock_rows = [
        ("E. coli bL12",         "NKVAVIKAVRGATGLGLKEAKDLVES", "host"),
        ("Phage Kremar",         "SKVLMIKTVRERAGCGLKEAKEAVDK", "phage"),
        ("Phage phiPsa374",      "NKVMMIKNVREKVGCGLKEAKEAIDL", "phage"),
        ("Phage Frozen (RIIB)",  "NKVAAIKLVRTVGNLGLKQAKDLLEQ", "phage"),
        ("Phage RSJ5 (free)",    "NKVAAIKAIREATALGLKEAKDIADR", "phage"),
    ]
    patch_cols = {1, 2, 6, 9, 17, 20}

    x_dseq = 176
    dcw = 15.8
    drh = 22.0
    yd_top = 156

    # Clean non-overlapping column headers (combine adjacent K65/V66 neatly!)
    ax.text(x_dseq + 2.0 * dcw, yd_top + 16.5, "K65·V66", fontsize=6.1, fontweight="bold",
            color=TERRA_DARK, ha="center", va="center", zorder=5)
    for col, plbl in [(6, "K70"), (9, "R73"), (17, "K81"), (20, "K84")]:
        xc = x_dseq + col * dcw
        ax.text(xc + dcw / 2, yd_top + 16.5, plbl, fontsize=6.2, fontweight="bold",
                color=TERRA_DARK, ha="center", va="center", zorder=5)

    for idx, (org, seq, kind) in enumerate(dock_rows):
        yc = yd_top - idx * drh
        ax.text(46, yc, org, fontsize=7.1,
                fontweight="semibold" if idx == 0 else "normal",
                fontstyle="italic" if idx == 0 else "normal", color=INK, va="center")
        for c, aa in enumerate(seq):
            xc = x_dseq + c * dcw
            if c in patch_cols:
                fc = SLATE if kind == "host" else TERRA
                box(ax, xc + 0.8, yc - 7.5, dcw - 1.6, 15.0, fc, "none", lw=0, r=2.2, z=3)
                tc, fw = CARD_BG, "bold"
            else:
                tc, fw = "#57544D", "normal"
            ax.text(xc + dcw / 2, yc, aa, fontsize=7.3 if c in patch_cols else 6.9,
                    fontweight=fw, color=tc, family=MONO, ha="center", va="center", zorder=4)

    # -----------------------------------------------------------------------
    # PANEL c (bottom-right, x=[626..956], y=[42..334]): Minimalist Bar Chart
    # -----------------------------------------------------------------------
    panel_heading(ax, 626, 332, "c", "Four-gene kit enriched in RaiA+ jumbo phages")

    axc = fig.add_axes([0.715, 0.145, 0.236, 0.262], facecolor=CARD_BG)
    genes_c = ["IF1", "bS21", "RtcB", "PTH2", "IF3", "T4 ligase"]
    raia_pos = [0.0, 2.4, 2.4, 81.0, 97.6, 100.0]
    raia_neg = [9.9, 12.4, 13.2, 19.0, 6.6, 26.6]

    y_pos = np.array([0.0, 1.0, 2.0, 3.35, 4.35, 5.35])
    bh = 0.34

    axc.barh(y_pos + bh / 2, raia_pos, height=bh, color=TERRA, edgecolor=TERRA_DARK, lw=0.65,
             label="RaiA+ (n = 42, 13 lineages)", zorder=3)
    axc.barh(y_pos - bh / 2, raia_neg, height=bh, color=STONE, edgecolor=STONE_DARK, lw=0.65,
             label="RaiA− control (n = 862)", zorder=3)

    axc.axhline(2.68, color=RULE, lw=0.9, ls="--", zorder=1)
    axc.text(104, 2.46, "alternative guild", fontsize=6.3, color=MUTED, ha="right", va="top", style="italic")

    for yp, vp, vn in zip(y_pos, raia_pos, raia_neg):
        axc.text(vp + 2.2, yp + bh / 2, f"{round(vp)}%", fontsize=6.6, fontweight="semibold",
                 color=TERRA_DARK, va="center", ha="left")
        axc.text(vn + 2.2, yp - bh / 2, f"{round(vn)}%", fontsize=6.3,
                 color=MUTED, va="center", ha="left")

    axc.set_yticks(y_pos)
    axc.set_yticklabels(genes_c, fontsize=7.5, color=INK)
    axc.set_xlim(0, 118)
    axc.set_xticks([0, 25, 50, 75, 100])
    axc.set_xticklabels(["0", "25", "50", "75", "100"], fontsize=7.1, color=MUTED)
    axc.set_xlabel("Jumbo phages with gene (%)", fontsize=7.2, color=MUTED, labelpad=3)
    axc.spines["top"].set_visible(False)
    axc.spines["right"].set_visible(False)
    axc.spines["left"].set_color(STONE_DARK)
    axc.spines["bottom"].set_color(STONE_DARK)
    axc.spines["left"].set_linewidth(0.75)
    axc.spines["bottom"].set_linewidth(0.75)
    axc.tick_params(axis="both", length=2.5, width=0.7, colors=MUTED)
    axc.tick_params(axis="y", length=0, colors=INK)

    axc.legend(loc="upper left", bbox_to_anchor=(-0.03, 1.18), frameon=False,
               fontsize=6.7, ncol=1, handlelength=1.1, handletextpad=0.5, labelspacing=0.22)

    ax.text(626, 48, "Large viruses (n = 1,996): T4 ligase & RtcB co-occur in only 3 of 565.",
            fontsize=6.4, color=MUTED, va="center", ha="left")

    save_figure(fig, "finding2_phage_counterdefense_fig1")


# ===========================================================================
# FIGURE 3: Extreme Acidophile Fibrillarin Active-Site Switch ([D2-1]+[D2-2])
# ===========================================================================
def build_finding3():
    fig, ax = new_editorial_canvas()

    # -----------------------------------------------------------------------
    # PANEL a (top ~50%, y=[352..686])
    # -----------------------------------------------------------------------
    panel_heading(ax, 44, 672, "a",
                  "Extreme acidophiles replace catalytic His223 to escape acid protonation")
    draw_seen_proposed_legend(ax, x_start=826, y=675)

    ax.plot([458, 458], [366, 650], color=RULE, lw=0.9, zorder=2)

    # ===== LEFT SIDE: Neutral & moderate-acid archaea (Slate Blue) =====
    ax.text(248, 646, "Neutral and moderate-acid archaea (cell pH ~5.6–7.0)",
            fontsize=8.5, fontweight="semibold", color=SLATE_DARK, ha="center", va="center", zorder=8)

    box(ax, 134, 588, 228, 28, SLATE_TINT, SLATE_DARK, lw=0.95, r=8.0, z=4)
    ax.text(248, 602, "Target RNA (2'-OH methylation site)", fontsize=7.6, fontweight="semibold",
            color=SLATE_DARK, ha="center", va="center", zorder=6)

    ax.add_patch(Circle((176, 502), 33, facecolor=SLATE, edgecolor=SLATE_DARK, lw=0.95, zorder=4))
    ax.text(176, 508, "His223", fontsize=8.0, fontweight="bold", color=CARD_BG, ha="center", va="center", zorder=6)
    ax.text(176, 493, "neutral (0)", fontsize=6.6, color="#E6EEF5", ha="center", va="center", zorder=6)

    ax.add_patch(Circle((320, 502), 33, facecolor=SLATE_TINT, edgecolor=SLATE_DARK, lw=0.95, zorder=4))
    ax.text(320, 508, "Lys60", fontsize=8.0, fontweight="bold", color=SLATE_DARK, ha="center", va="center", zorder=6)
    ax.text(320, 493, "charged (+1)", fontsize=6.5, color=SLATE_DARK, ha="center", va="center", zorder=6)

    ax.plot([176, 196], [535, 588], color=SLATE_DARK, lw=1.2, ls="-", zorder=3)
    ax.text(132, 562, "H-bond\n3.1 Å", fontsize=6.8, color=SLATE_DARK, ha="center", va="center", linespacing=1.15, zorder=6)
    ax.plot([209, 287], [502, 502], color=MUTED, lw=0.95, ls=":", zorder=3)
    ax.text(248, 514, "3.5 Å (3PLA)", fontsize=6.8, color=MUTED, ha="center", va="center", zorder=6)

    arrow(ax, 248, 454, 248, 424, color=SLATE_DARK, lw=1.0, ls="-", ms=8)
    box(ax, 120, 384, 256, 36, SLATE_TINT, SLATE_DARK, lw=0.95, ls="-", r=5.0, z=4)
    ax.text(248, 409, "Canonical K–D–K–H catalysis", fontsize=7.6, fontweight="semibold",
            color=SLATE_DARK, ha="center", va="center", zorder=6)
    ax.text(248, 394, "Conserved across eukaryotes and 99% of archaea", fontsize=6.5,
            color=MUTED, ha="center", va="center", zorder=6)

    # ===== RIGHT SIDE: Extreme acidophiles, cell pH 4.6 (Terracotta) =====
    ax.text(712, 646, "Extreme acidophiles (Picrophilus, Ferroplasma; cell pH 4.6)",
            fontsize=8.5, fontweight="semibold", color=TERRA_DARK, ha="center", va="center", zorder=8)

    # Sub-block 1: Proposed protonation trap (dashed!)
    box(ax, 478, 462, 204, 160, "#FDF7F4", TERRA_DARK, lw=0.9, ls=(0, (2.6, 1.8)), r=6.0, z=2)
    ax.text(580, 608, "If His223 were kept at pH 4.6", fontsize=7.3, fontweight="semibold",
            color=TERRA_DARK, ha="center", va="center", zorder=6)

    ax.add_patch(Circle((528, 536), 26, facecolor=TERRA_TINT, edgecolor=TERRA_DARK, lw=0.95, ls=(0, (2.4, 1.6)), zorder=4))
    ax.text(528, 542, "HisH+", fontsize=7.5, fontweight="bold", color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.text(528, 529, "98% (+1)", fontsize=6.3, color=TERRA_DARK, ha="center", va="center", zorder=6)

    ax.add_patch(Circle((632, 536), 26, facecolor=SLATE_TINT, edgecolor=SLATE_DARK, lw=0.9, zorder=4))
    ax.text(632, 542, "Lys60", fontsize=7.5, fontweight="bold", color=SLATE_DARK, ha="center", va="center", zorder=6)
    ax.text(632, 529, "(+1)", fontsize=6.4, color=SLATE_DARK, ha="center", va="center", zorder=6)

    ax.add_patch(FancyArrowPatch((556, 536), (604, 536), arrowstyle="<->", mutation_scale=8,
                                 color=TERRA_DARK, lw=1.2, ls=(0, (2.4, 1.6)), zorder=6))
    ax.text(580, 554, "3.5 Å", fontsize=6.5, color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.text(580, 484, "+1 / +1 electrostatic clash\ndestabilizes active site", fontsize=6.8,
            color=TERRA_DARK, ha="center", va="center", linespacing=1.22, zorder=6)

    arrow(ax, 686, 542, 714, 542, color=TERRA_DARK, lw=1.2, ls="-", ms=9)

    # Sub-block 2: Observed Asn/Thr fix (solid seen + dashed mechanism)
    box(ax, 718, 462, 236, 160, "#FDF7F4", "#E5C6B5", lw=0.9, r=6.0, z=2)
    ax.text(836, 608, "Crown Thermoplasmataceae fix", fontsize=7.3, fontweight="semibold",
            color=TERRA_DARK, ha="center", va="center", zorder=6)

    box(ax, 744, 574, 184, 20, SLATE_TINT, SLATE_DARK, lw=0.85, r=5.0, z=4)
    ax.text(836, 584, "Target RNA (2'-OH)", fontsize=6.9, fontweight="semibold", color=SLATE_DARK, ha="center", va="center", zorder=6)

    ax.add_patch(Circle((770, 514), 25, facecolor=TERRA, edgecolor=TERRA_DARK, lw=0.95, zorder=4))
    ax.text(770, 520, "Asn/Thr", fontsize=7.1, fontweight="bold", color=CARD_BG, ha="center", va="center", zorder=6)
    ax.text(770, 507, "0% charge", fontsize=6.0, color="#FCECE6", ha="center", va="center", zorder=6)

    ax.add_patch(Circle((902, 514), 25, facecolor=SLATE_TINT, edgecolor=SLATE_DARK, lw=0.9, zorder=4))
    ax.text(902, 520, "Lys60", fontsize=7.4, fontweight="bold", color=SLATE_DARK, ha="center", va="center", zorder=6)
    ax.text(902, 507, "(+1)", fontsize=6.3, color=SLATE_DARK, ha="center", va="center", zorder=6)

    ax.plot([770, 788], [539, 574], color=TERRA_DARK, lw=1.1, ls=(0, (2.4, 1.6)), zorder=3)
    ax.text(746, 557, "3.6 Å", fontsize=6.2, color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.plot([795, 877], [514, 514], color=TERRA_DARK, lw=1.1, ls=(0, (2.4, 1.6)), zorder=3)
    ax.text(836, 526, "3.5 Å H-bond", fontsize=6.4, color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.text(836, 476, "58 of 59 archaeal breakers (seen)", fontsize=6.6, color=MUTED, ha="center", va="center", zorder=6)

    # Outcome box (Right — dashed proposed, WITH zorder=6 on text!)
    arrow(ax, 836, 458, 836, 424, color=TERRA_DARK, lw=1.0, ls=(0, (2.6, 1.8)), ms=8)
    box(ax, 668, 384, 286, 36, TERRA_TINT, TERRA_DARK, lw=0.95, ls=(0, (2.6, 1.8)), r=5.0, z=4)
    ax.text(811, 409, "pH-invariant neutral active site", fontsize=7.6, fontweight="semibold",
            color=TERRA_DARK, ha="center", va="center", zorder=6)
    ax.text(811, 394, "Neutral polar bonds replace titratable imidazole at pH 4.6", fontsize=6.4,
            color=INK, ha="center", va="center", zorder=6)

    ax.plot([42, 958], [352, 352], color=RULE, lw=0.9, zorder=2)

    # -----------------------------------------------------------------------
    # PANEL b (bottom-left, x=[44..592], y=[42..334]): Cladogram + 4-Col Alignment
    # -----------------------------------------------------------------------
    panel_heading(ax, 44, 332, "b", "Active-site switch tracks the crown hyperacidophile clade")

    tree_rows = [
        ("Human (FBL)",          "outgroup", "SKL", "ADV", "IKA", "RDHAV", "out"),
        ("Sulfolobus (3PLA)",    "outgroup", "SKL", "VDI", "IKS", "KDHAM", "out"),
        ("Thermoplasma",         "5/5",      "SKL", "QDI", "LKT", "TDHYL", "basal"),
        ("Cuniculiplasma",       "17/17",    "SKL", "QDI", "LKA", "KGHFL", "basal"),
        ("3 basal genera",       "10/10",    "SKL", "QDI", "LKA", "KDHYL", "basal"),
        ("Picrophilus oshimae",  "2/2 pH4.6","SKL", "QDI", "IKA", "IGNYL", "hero"),
        ("Ferroplasma",          "11/11",    "SKL", "QDI", "IKA", "IGNYF", "crown"),
        ("Acidiplasma",          "3/3",      "SKL", "QDI", "LKL", "SGNFL", "crown"),
        ("Oxyplasma",            "3/3",      "SKL", "QDI", "IKV", "KSNYL", "crown"),
        ("JACWAH01 (K-D-K-T)",   "4/4",      "SKL", "QDI", "LKI", "MNTFM", "crownT"),
    ]

    y_t0 = 292
    trh = 22.8
    ys = [y_t0 - i * trh for i in range(len(tree_rows))]

    ax.plot([48, 48], [ys[9], ys[0]], color=STONE_DARK, lw=0.95, zorder=3)
    for i in (0, 1):
        ax.plot([48, 90], [ys[i], ys[i]], color=STONE_DARK, lw=0.95, zorder=3)
    y_basal_mid = 0.5 * (ys[2] + ys[4])
    y_crown_mid = 0.5 * (ys[5] + ys[9])
    ax.plot([48, 62], [0.5 * (y_basal_mid + y_crown_mid), 0.5 * (y_basal_mid + y_crown_mid)], color=SLATE_DARK, lw=1.1, zorder=3)
    ax.plot([62, 62], [y_crown_mid, y_basal_mid], color=SLATE_DARK, lw=1.1, zorder=3)

    ax.plot([62, 76], [y_basal_mid, y_basal_mid], color=SLATE, lw=1.1, zorder=3)
    ax.plot([76, 76], [ys[4], ys[2]], color=SLATE, lw=1.1, zorder=3)
    for i in (2, 3, 4):
        ax.plot([76, 90], [ys[i], ys[i]], color=SLATE, lw=1.1, zorder=3)
        ax.add_patch(Circle((90, ys[i]), 2.1, facecolor=SLATE, edgecolor="none", zorder=5))

    ax.plot([62, 76], [y_crown_mid, y_crown_mid], color=TERRA, lw=1.4, zorder=4)
    ax.add_patch(Circle((69, y_crown_mid), 2.8, facecolor=TERRA, edgecolor=CARD_BG, lw=0.7, zorder=6))
    ax.plot([76, 76], [ys[9], ys[5]], color=TERRA, lw=1.3, zorder=4)
    for i in range(5, 10):
        ax.plot([76, 90], [ys[i], ys[i]], color=TERRA, lw=1.3, zorder=4)
        ax.add_patch(Circle((90, ys[i]), 2.1, facecolor=TERRA, edgecolor="none", zorder=5))

    ax.plot([96, 586], [0.5 * (ys[4] + ys[5]), 0.5 * (ys[4] + ys[5])], color=RULE, lw=0.85, ls="--", zorder=2)

    # Shifted slightly left so right K-D-K-N badge fits cleanly inside highlight box!
    bx = [272, 330, 388, 448]
    acw = 14.8
    hdrs = [("K60", 1, SLATE_DARK), ("D153", 1, SLATE_DARK), ("K182", 1, SLATE_DARK), ("H223 → N/T", 2, TERRA_DARK)]
    for bi, (hlbl, kidx, hcol) in enumerate(hdrs):
        cx_h = bx[bi] + (2.5 if bi == 3 else 1.5) * acw
        ax.text(cx_h, y_t0 + 18, hlbl, fontsize=6.9, fontweight="bold", color=hcol, ha="center", va="center")

    kx223 = bx[3] + 2 * acw
    box(ax, kx223 - 1.5, ys[9] - 10, acw + 3, (ys[0] - ys[9]) + 20, "#FBF2EE", TERRA, lw=0.75, r=3.0, z=1)

    for i, (org, cnt, s1, s2, s3, s4, kind) in enumerate(tree_rows):
        yc = ys[i]
        if kind == "hero":
            box(ax, 94, yc - trh / 2 + 1.5, 492, trh - 3, "#FAF3EC", "#E5C6B5", lw=0.75, r=3.0, z=1)

        is_it = org not in ("Human (FBL)", "3 basal genera", "JACWAH01 (K-D-K-T)")
        ax.text(97, yc, org, fontsize=7.1,
                fontweight="semibold" if kind in ("hero", "out") else "normal",
                fontstyle="italic" if is_it else "normal", color=INK, va="center", zorder=5)
        ax.text(264, yc, cnt, fontsize=6.3,
                color=TERRA_DARK if kind == "hero" else MUTED, ha="right", va="center", zorder=5)

        for bi, bseq in enumerate([s1, s2, s3, s4]):
            kidx = hdrs[bi][1]
            for c, aa in enumerate(bseq):
                xc = bx[bi] + c * acw
                if c == kidx:
                    if bi < 3:
                        box(ax, xc + 0.8, yc - 7.5, acw - 1.6, 15.0, SLATE_TINT, "none", lw=0, r=2.2, z=3)
                        tc, fw = SLATE_DARK, "bold"
                    else:
                        fc = SLATE if aa == "H" else TERRA
                        box(ax, xc + 0.8, yc - 7.5, acw - 1.6, 15.0, fc, "none", lw=0, r=2.2, z=3)
                        tc, fw = CARD_BG, "bold"
                else:
                    tc, fw = "#66635B", "normal"
                ax.text(xc + acw / 2, yc, aa, fontsize=7.5 if c == kidx else 6.8,
                        fontweight=fw, color=tc, family=MONO, ha="center", va="center", zorder=4)

        tet_col = SLATE_DARK if kind in ("out", "basal") else TERRA_DARK
        tet_txt = "K-D-K-H" if kind in ("out", "basal") else ("K-D-K-T" if kind == "crownT" else "K-D-K-N")
        ax.text(532, yc, tet_txt, fontsize=6.7, fontweight="semibold", family=MONO,
                color=tet_col, va="center", ha="left", zorder=5)

    ax.text(46, 52, "Basal genera: 32 of 32 keep K–D–K–H. Crown hyperacidophiles: 59 of 59 swap His223 to Asn (54) or Thr (5).",
            fontsize=6.6, color=MUTED, va="center", ha="left")

    # -----------------------------------------------------------------------
    # PANEL c (bottom-right, x=[614..956], y=[42..334]): Titration Curve + 3PLA Inset
    # -----------------------------------------------------------------------
    panel_heading(ax, 614, 332, "c", "His223 protonates at pH 4.6; Asn stays neutral")

    axp = fig.add_axes([0.662, 0.262, 0.286, 0.172], facecolor=CARD_BG)
    ph = np.linspace(3.0, 8.0, 300)
    f_his = 100.0 / (1.0 + 10.0 ** (ph - 6.5))
    f_nt = np.zeros_like(ph)

    axp.axvspan(4.4, 4.8, color=TERRA_TINT, alpha=0.85, zorder=1)
    axp.axvline(4.6, color=TERRA, lw=1.0, ls="--", zorder=2)
    axp.axvline(7.0, color=RULE, lw=0.9, ls=":", zorder=1)

    axp.plot(ph, f_his, color=SLATE, lw=2.0, zorder=3)
    axp.plot(ph, f_nt, color=TERRA, lw=2.0, zorder=4)

    y46 = 100.0 / (1.0 + 10.0 ** (4.6 - 6.5))
    axp.scatter([4.6], [y46], s=26, color=SLATE_DARK, edgecolor=CARD_BG, lw=0.8, zorder=5)
    axp.scatter([4.6], [0.0], s=26, color=TERRA_DARK, edgecolor=CARD_BG, lw=0.8, zorder=5)

    # Zero-overlap direct labels on titration curve!
    axp.annotate("His223: 98% charged\nat pH 4.6", xy=(4.66, y46), xytext=(5.98, 97),
                 fontsize=6.2, fontweight="semibold", color=SLATE_DARK, va="center", ha="left",
                 linespacing=1.15,
                 arrowprops=dict(arrowstyle="-|>", color=SLATE_DARK, lw=0.8, shrinkA=2, shrinkB=3))
    axp.text(7.06, 44, "pH 7\nneutral", fontsize=6.0, color=MUTED, ha="left", va="center", linespacing=1.1)
    axp.text(4.92, 13, "Asn / Thr: 0% at all pH", fontsize=6.4,
             fontweight="semibold", color=TERRA_DARK, va="center", ha="left")

    axp.set_xlim(3.0, 8.0)
    axp.set_ylim(-8, 114)
    axp.set_yticks([0, 50, 100])
    axp.set_yticklabels(["0", "50", "100"], fontsize=6.7, color=MUTED)
    axp.set_xticks([3, 4, 5, 6, 7, 8])
    axp.set_xticklabels(["3", "4", "5", "6", "7", "8"], fontsize=6.7, color=MUTED)
    axp.set_xlabel("Intracellular pH", fontsize=6.9, color=MUTED, labelpad=2)
    axp.set_ylabel("Charged (%)", fontsize=6.9, color=MUTED, labelpad=3)
    axp.spines["top"].set_visible(False)
    axp.spines["right"].set_visible(False)
    axp.spines["left"].set_color(STONE_DARK)
    axp.spines["bottom"].set_color(STONE_DARK)
    axp.spines["left"].set_linewidth(0.75)
    axp.spines["bottom"].set_linewidth(0.75)
    axp.tick_params(axis="both", length=2.2, width=0.7, colors=MUTED)

    # Bottom half of Panel c: Tightly cropped 3PLA H223N inset (zero stray atoms!)
    im3 = Image.open(f"{RENDER_DIR}/f3_fib_h223n_3d.png").convert("RGBA")
    cx0, cy0, cx1, cy1 = 45, 80, 590, 550
    crop3 = im3.crop((cx0, cy0, cx1, cy1))

    box(ax, 614, 70, 340, 86, CARD_BG, RULE, lw=0.85, r=4.5, z=2)
    ix0, iy0, iw, ih = 620, 74, 148, 78
    ax.imshow(crop3, extent=[ix0, ix0 + iw, iy0, iy0 + ih], zorder=3, interpolation="lanczos", aspect="auto")
    ax.add_patch(Rectangle((ix0, iy0), iw, ih, facecolor="none", edgecolor=RULE, lw=0.65, zorder=4))

    ax.text(780, 141, "PDB 3PLA (H223N model)", fontsize=7.1, fontweight="semibold", color=INK, va="center", zorder=5)
    ax.text(780, 123, "Asn223 forms neutral contacts:", fontsize=6.6, color=MUTED, va="center", zorder=5)
    ax.text(780, 108, "• 3.6 Å to RNA A3 2'-OH", fontsize=6.6, fontweight="semibold", color=TERRA_DARK, va="center", zorder=5)
    ax.text(780, 93,  "• 3.5 Å to Lys60 (0 clashes)", fontsize=6.6, fontweight="semibold", color=SLATE_DARK, va="center", zorder=5)
    ax.text(780, 79,  "Lys60, Asp153, Lys182 intact", fontsize=6.4, color=MUTED, va="center", zorder=5)

    ax.text(614, 52, "Separate clade loss: 66 of 66 ANME-1c archaea delete box C/D.",
            fontsize=6.5, color=MUTED, va="center", ha="left")

    save_figure(fig, "finding3_acidophile_fibrillarin_fig1")


if __name__ == "__main__":
    build_finding1()
    build_finding2()
    build_finding3()
