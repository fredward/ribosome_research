#!/usr/bin/env python3
"""
Generate Thread 2 Twitter/Bluesky 16:9 (1600x900, 300 DPI) visual-first figures:
  - t2_fig2_chimeras_and_alignment.png (Domain architectures + Retron-Eco9 callout + Real bL12 MSA)
  - t2_fig3_anti100s_operon_mechanism.png (Host 100S hibernation vs Jumbo-phage 4-gene rescue kit)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Ellipse, FancyArrowPatch, Polygon
from PIL import Image

OUT_DIR = "/home/fred/ncaa_screen/github_release/figures"
os.makedirs(OUT_DIR, exist_ok=True)


# ------------------------------------------------------------------
# FIGURE 2.2: Viral bL12 Domain Architectures + Real bL12 Stalk MSA
# ------------------------------------------------------------------
def build_t2_fig2():
    fig = plt.figure(figsize=(16, 9), dpi=200, facecolor="#ffffff")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(0, 900)
    ax.axis("off")

    # Top header banner
    ax.add_patch(Rectangle((0, 810), 1600, 90, facecolor="#f8fafc", edgecolor="none"))
    ax.plot([0, 1600], [810, 810], color="#cbd5e1", lw=1.8)
    ax.add_patch(Rectangle((0, 892), 1600, 8, facecolor="#0f766e", edgecolor="none"))

    ax.text(42, 862, "Phages Build Anchor-Free 'bL12' Stalk Decoys & Dead RF1 Chimeras",
            fontsize=22.5, fontweight="bold", color="#0f172a", va="center")
    ax.text(42, 829, "0 of 31 viral bL12 proteins keep the ribosome-anchoring tail — yet all conserve the 6-residue docking head",
            fontsize=13.5, color="#475569", va="center")

    # ================================================================
    # TOP HALF: Domain-Architecture Schematics (left) + Retron-Eco9 Box (right)
    # ================================================================
    ax.add_patch(FancyBboxPatch((34, 466), 1030, 326,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#cbd5e1", lw=1.8))
    ax.text(56, 768, "Protein Domain Architectures: Host Stalk Subunit vs Viral Decoys & Chimeras",
            fontsize=14, fontweight="bold", color="#0f172a", va="center")

    tracks = [
        # (label, sublabel, blocks: [(x0, w, text, bg, fg)], right_tag, tag_bg, tag_fg)
        ("Host E. coli bL12", "121 aa (ribosome stalk)",
         [(355, 195, "Ribosome Anchor\n(binds uL10)", "#3b82f6", "#ffffff"),
          (550, 56, "hinge", "#e2e8f0", "#475569"),
          (606, 218, "bL12 Stalk Head\n(6/6 docking residues)", "#0d9488", "#ffffff")],
         "Anchored on ribosome", "#eff6ff", "#1d4ed8"),

        ("Pseudomonas Phages", "Vandenendeviridae (14/15)",
         [(355, 240, "Dead RF-1 (GGQ → GGM)", "#7c3aed", "#ffffff"),
          (606, 218, "bL12 Stalk Head (6/6)", "#0d9488", "#ffffff")],
         "NO ribosome anchor!", "#ffe4e6", "#be123c"),

        ("Enterobacterial Phages", "Schitoviridae (5 phages)",
         [(355, 200, "bL12 Stalk Head (6/6)", "#0d9488", "#ffffff"),
          (565, 259, "Lysis-Inhibitor RIIB (699 aa)", "#d97706", "#ffffff")],
         "NO ribosome anchor!", "#ffe4e6", "#be123c"),

        ("Streptomyces / Gut / Free", "Samistivirus (2×) • Crassvirales",
         [(355, 165, "N-domain / None", "#94a3b8", "#ffffff"),
          (530, 294, "Free bL12 Stalk Head (6/6)", "#0d9488", "#ffffff")],
         "0 / 31 keep anchor!", "#ffe4e6", "#be123c"),
    ]

    for i, (lbl, sub, blocks, rtag, tbg, tfg) in enumerate(tracks):
        yc = 716 - i * 69
        # Row divider
        if i > 0:
            ax.plot([52, 1046], [yc + 34, yc + 34], color="#f1f5f9", lw=1.3)
        ax.text(56, yc + 8, lbl, fontsize=12.5, fontweight="bold", color="#0f172a", va="center")
        ax.text(56, yc - 11, sub, fontsize=10.3, color="#64748b", va="center")

        # Backbone line behind domains
        ax.plot([355, 824], [yc, yc], color="#94a3b8", lw=3.5, zorder=1)
        for bx, bw, btxt, bbg, bfg in blocks:
            bh = 44 if "\n" in btxt else 38
            if btxt == "hinge":
                bh = 22
            ax.add_patch(FancyBboxPatch((bx, yc - bh / 2), bw, bh,
                                        boxstyle="round,pad=0,rounding_size=8",
                                        facecolor=bbg, edgecolor="none", zorder=2))
            ax.text(bx + bw / 2, yc, btxt,
                    fontsize=9.6 if btxt == "hinge" else (10.0 if "\n" in btxt else 10.2),
                    fontweight="bold", color=bfg, ha="center", va="center", linespacing=1.18, zorder=3)

        # Right status pill
        ax.add_patch(FancyBboxPatch((842, yc - 16), 204, 32,
                                    boxstyle="round,pad=0,rounding_size=12",
                                    facecolor=tbg, edgecolor="none", zorder=2))
        ax.text(944, yc, rtag, fontsize=11.0, fontweight="bold", color=tfg, ha="center", va="center", zorder=3)

    # RIGHT CALLOUT CARD: Beck, Davis & Laub (Nov 25, 2026 bioRxiv)
    ax.add_patch(FancyBboxPatch((1086, 466), 480, 326,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#fff1f2", edgecolor="#e11d48", lw=2.2))
    ax.add_patch(FancyBboxPatch((1086, 742), 480, 50,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#be123c", edgecolor="none"))
    ax.add_patch(Rectangle((1086, 742), 480, 20, facecolor="#be123c", edgecolor="none"))
    ax.text(1326, 767, "Why Evolve Dead RF1 + Free bL12?",
            fontsize=14.2, fontweight="bold", color="#ffffff", ha="center", va="center")

    ax.text(1326, 712, "Beck, May, Davis & Laub (Nov 25, 2026 bioRxiv)",
            fontsize=11.6, fontweight="bold", color="#9f1239", ha="center", va="center")

    # Mini flow inside callout card
    ax.add_patch(FancyBboxPatch((1114, 646), 424, 44,
                                boxstyle="round,pad=0,rounding_size=10",
                                facecolor="#ffffff", edgecolor="#fda4af", lw=1.5))
    ax.text(1326, 668, "Bacterial Retron-Eco9 grabs host bL12\nto poison RF1 & RF2 right at GGQ!",
            fontsize=11.4, fontweight="bold", color="#0f172a", ha="center", va="center", linespacing=1.25)

    ax.annotate("", xy=(1326, 614), xytext=(1326, 644),
                arrowprops=dict(arrowstyle="-|>", color="#be123c", lw=2.5))

    ax.add_patch(FancyBboxPatch((1114, 488), 424, 122,
                                boxstyle="round,pad=0,rounding_size=10",
                                facecolor="#f0fdfa", edgecolor="#0d9488", lw=1.8))
    ax.text(1326, 586, "Exact Evolutionary Mirror Image!",
            fontsize=12.6, fontweight="bold", color="#0f766e", ha="center", va="center")
    ax.text(1326, 534,
            "• Soluble bL12 heads float free as decoys\n"
            "  to soak up Retron-Eco9 off the ribosome\n"
            "• Dead RF1(GGM)–bL12 mimics the exact\n"
            "  host target while dodging GGQ attack!",
            fontsize=11.1, color="#1e293b", ha="center", va="center", linespacing=1.35)

    # ================================================================
    # BOTTOM HALF: Real Color-Coded MSA of bL12 Stalk Head (30 aa)
    # ================================================================
    ax.add_patch(FancyBboxPatch((34, 24), 1532, 424,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#cbd5e1", lw=1.8))
    ax.text(56, 424, "Real Sequence Alignment: Viral bL12 Heads Conserve All 6 Functional Docking Residues",
            fontsize=14.2, fontweight="bold", color="#0f172a", va="center")

    # Exact verified 30-aa alignment (cols 4, 5, 9, 12, 20, 23 = K65, V66, K70, R73, K81, K84)
    msa_rows = [
        ("Host E. coli bL12",       "Full stalk protein",      "AGANKVAVIKAVRGATGLGLKEAKDLVESA", "host",  "6 / 6 patch"),
        ("Pseudomonas Phage Kremar","RF-1(GGM) + bL12 chimera","--ASKVLMIKTVRERAGCGLKEAKEAVDKM", "rf1",   "6 / 6  •  RF1: GGM"),
        ("Pseudomonas phiPsa374",   "RF-1(GGM) + bL12 chimera","-IPNKVMMIKNVREKVGCGLKEAKEAIDLY", "rf1",   "6 / 6  •  RF1: GGM"),
        ("Erwinia Phage Frozen",    "RIIB + bL12 chimera",     "NSSNKVAAIKLVRTVGNLGLKQAKDLLEQV", "riib",  "6 / 6  •  RIIB fusion"),
        ("Streptomyces Phage Evy",  "Samistivirus (2× copies)","IGKDKIQVIKELRNITGLGLKDTKDIVDAY", "free",  "6 / 6  •  2× copies"),
        ("Ralstonia Phage RSJ5",    "Standalone free head",    "QGSNKVAAIKAIREATALGLKEAKDIADRV", "free",  "6 / 6  •  65% identical"),
        ("Crassvirales cr126_1",    "Gut phage fusion",        "AGSDKLKVVKVVMETVNVSLKEAKDIVEGV", "free",  "5 / 6  •  gut phage"),
    ]

    patch_cols = {4: "K65", 5: "V66", 9: "K70", 12: "R73", 20: "K81", 23: "K84"}
    x_seq0 = 342
    cw = 33
    ch = 38
    rgap = 7
    y_top = 348

    # Column highlight bars + headers for the 6 conserved docking residues
    tot_h = len(msa_rows) * (ch + rgap) - rgap
    y_bot = y_top - tot_h + ch / 2
    for col, plbl in patch_cols.items():
        xc = x_seq0 + col * cw
        ax.add_patch(FancyBboxPatch((xc - 1, y_bot - 4), cw + 2, tot_h + 10,
                                    boxstyle="round,pad=0,rounding_size=6",
                                    facecolor="#f0fdfa", edgecolor="#0d9488", lw=1.6, zorder=1))
        ax.add_patch(FancyBboxPatch((xc - 2, y_top + 25), cw + 4, 24,
                                    boxstyle="round,pad=0,rounding_size=6",
                                    facecolor="#0f766e", edgecolor="none", zorder=4))
        ax.text(xc + cw / 2, y_top + 37, plbl, fontsize=9.8, fontweight="bold",
                color="#ffffff", ha="center", va="center", zorder=5)

    for idx, (org, sub, seq, rtype, badge) in enumerate(msa_rows):
        yc = y_top - idx * (ch + rgap)
        if rtype == "rf1":
            ax.add_patch(FancyBboxPatch((44, yc - ch / 2 - 2), 1510, ch + 4,
                                        boxstyle="round,pad=0,rounding_size=7",
                                        facecolor="#faf5ff", edgecolor="#d8b4fe", lw=1.2, zorder=0))
        elif rtype == "host":
            ax.add_patch(FancyBboxPatch((44, yc - ch / 2 - 2), 1510, ch + 4,
                                        boxstyle="round,pad=0,rounding_size=7",
                                        facecolor="#f8fafc", edgecolor="#cbd5e1", lw=1.2, zorder=0))

        ax.text(56, yc + 7, org, fontsize=11.8, fontweight="bold",
                fontstyle="italic" if idx > 0 else "normal", color="#0f172a", va="center")
        ax.text(56, yc - 10, sub, fontsize=9.8,
                color="#7c3aed" if rtype == "rf1" else "#64748b",
                fontweight="semibold" if rtype == "rf1" else "normal", va="center")

        for c, aa in enumerate(seq):
            xc = x_seq0 + c * cw
            if c in patch_cols:
                if aa in ("K", "R", "V", "I", "L"):
                    fc, tc = ("#0d9488", "#ffffff")
                else:
                    fc, tc = ("#fef08a", "#854d0e")
                bold = True
            elif aa == "-":
                fc, tc, bold = "#ffffff", "#cbd5e1", False
            elif aa in "KRH":
                fc, tc, bold = "#eff6ff", "#1e40af", False
            elif aa in "DE":
                fc, tc, bold = "#fef2f2", "#991b1b", False
            elif aa in "GP":
                fc, tc, bold = "#f1f5f9", "#475569", False
            else:
                fc, tc, bold = "#f8fafc", "#334155", False

            ax.add_patch(FancyBboxPatch((xc + 1.5, yc - ch / 2 + 3), cw - 3, ch - 6,
                                        boxstyle="round,pad=0,rounding_size=4",
                                        facecolor=fc, edgecolor="none", zorder=2))
            ax.text(xc + cw / 2, yc, aa, fontsize=12.8 if c in patch_cols else 11.8,
                    fontweight="bold" if bold else "semibold",
                    color=tc, ha="center", va="center", family="DejaVu Sans Mono", zorder=3)

        # Right badge
        xb = x_seq0 + 30 * cw + 14
        bcols = {
            "host": ("#e2e8f0", "#0f172a"),
            "rf1":  ("#ede9fe", "#6d28d9"),
            "riib": ("#fef3c7", "#92400e"),
            "free": ("#ccfbf1", "#0f766e"),
        }
        pbg, pfg = bcols[rtype]
        ax.add_patch(FancyBboxPatch((xb, yc - 14), 198, 28,
                                    boxstyle="round,pad=0,rounding_size=11",
                                    facecolor=pbg, edgecolor="none", zorder=2))
        ax.text(xb + 99, yc, badge, fontsize=10.8, fontweight="bold",
                color=pfg, ha="center", va="center", zorder=3)

    tmp_path = "/tmp/t2_fig2_hi.png"
    fig.savefig(tmp_path, dpi=200, facecolor="#ffffff")
    plt.close(fig)
    im = Image.open(tmp_path).resize((1600, 900), Image.LANCZOS)
    im.save(f"{OUT_DIR}/t2_fig2_chimeras_and_alignment.png", dpi=(300, 300))
    print("Saved t2_fig2_chimeras_and_alignment.png", im.size)


# ------------------------------------------------------------------
# FIGURE 2.3: Mechanism Diagram — Host 100S Shutdown vs 4-Gene Phage Rescue Kit
# ------------------------------------------------------------------
def build_t2_fig3():
    fig = plt.figure(figsize=(16, 9), dpi=200, facecolor="#ffffff")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(0, 900)
    ax.axis("off")

    # Header banner
    ax.add_patch(Rectangle((0, 810), 1600, 90, facecolor="#f8fafc", edgecolor="none"))
    ax.plot([0, 1600], [810, 810], color="#cbd5e1", lw=1.8)
    ax.add_patch(Rectangle((0, 892), 1600, 8, facecolor="#1d4ed8", edgecolor="none"))

    ax.text(42, 862, "How 42 Jumbo Phages Defeat Host Ribosome Hibernation & tRNA Attack",
            fontsize=22.5, fontweight="bold", color="#0f172a", va="center")
    ax.text(42, 829, "A coordinated 4-gene translation-rescue kit evolved independently across 13 jumbo-phage lineages",
            fontsize=13.5, color="#475569", va="center")

    # ================================================================
    # LEFT PANEL: Stressed Bacterium Shuts Down Translation
    # ================================================================
    ax.add_patch(FancyBboxPatch((36, 118), 690, 672,
                                boxstyle="round,pad=0,rounding_size=16",
                                facecolor="#fff5f5", edgecolor="#f87171", lw=2.2))
    ax.add_patch(FancyBboxPatch((36, 736), 690, 54,
                                boxstyle="round,pad=0,rounding_size=16",
                                facecolor="#b91c1c", edgecolor="none"))
    ax.add_patch(Rectangle((36, 736), 690, 20, facecolor="#b91c1c", edgecolor="none"))
    ax.text(381, 763, "Host Antiviral Defense: Shut Down Translation",
            fontsize=16.5, fontweight="bold", color="#ffffff", ha="center", va="center")

    # Defense 1: 100S Hibernating Ribosome Dimer cartoon
    ax.add_patch(FancyBboxPatch((64, 424), 634, 290,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#fecaca", lw=1.8))
    ax.text(381, 692, "1. Host Glues Ribosomes Into Inactive 100S Dimers",
            fontsize=14, fontweight="bold", color="#991b1b", ha="center", va="center")

    # Draw two 70S ribosomes (50S + 30S) glued head-to-head by RMF + HPF
    def draw_70s(cx, cy, flip=False):
        s = -1 if flip else 1
        # 50S large subunit (outer)
        ax.add_patch(Ellipse((cx + s * 62, cy), 130, 124, facecolor="#e2e8f0", edgecolor="#64748b", lw=2.2, zorder=2))
        ax.text(cx + s * 66, cy, "50S", fontsize=13.5, fontweight="bold", color="#334155", ha="center", va="center", zorder=3)
        # 30S small subunit (inner, touching center)
        ax.add_patch(Ellipse((cx - s * 18, cy), 82, 108, facecolor="#cbd5e1", edgecolor="#475569", lw=2.2, zorder=3))
        ax.text(cx - s * 18, cy, "30S", fontsize=12.5, fontweight="bold", color="#1e293b", ha="center", va="center", zorder=4)

    draw_70s(246, 560, flip=True)
    draw_70s(516, 560, flip=False)

    # Glue bridge: RMF + HPF in bright red between the two 30S subunits
    ax.add_patch(FancyBboxPatch((336, 526), 90, 68,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#dc2626", edgecolor="#7f1d1d", lw=2.2, zorder=5))
    ax.text(381, 569, "RMF", fontsize=13.5, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=6)
    ax.text(381, 546, "+ HPF", fontsize=12, fontweight="bold", color="#fecaca", ha="center", va="center", zorder=6)

    # "LOCKED ASLEEP" badge below dimer (generously wide!)
    ax.add_patch(FancyBboxPatch((98, 444), 566, 40,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#fee2e2", edgecolor="#ef4444", lw=1.6, zorder=5))
    ax.text(381, 464, "100S Hibernating Dimer — Phage cannot make proteins",
            fontsize=11.8, fontweight="bold", color="#991b1b", ha="center", va="center", zorder=6)

    # Defense 2: Host toxins cleave tRNAs & stall ribosomes
    ax.add_patch(FancyBboxPatch((64, 144), 634, 256,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#ffffff", edgecolor="#fecaca", lw=1.8))
    ax.text(381, 376, "2. Host Toxins Slice tRNAs & Trap Stalled Chains",
            fontsize=14, fontweight="bold", color="#991b1b", ha="center", va="center")

    # Left mini-cartoon: sliced tRNA
    ax.add_patch(FancyBboxPatch((92, 184), 270, 160,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#fef2f2", edgecolor="#fca5a5", lw=1.4))
    # Two halves of a broken L-shaped tRNA
    ax.plot([142, 142, 178], [268, 314, 314], color="#dc2626", lw=7, solid_capstyle="round")
    ax.plot([218, 254, 254], [314, 314, 268], color="#dc2626", lw=7, solid_capstyle="round")
    # Red cut zig-zag / X in middle
    ax.text(198, 312, "✂", fontsize=24, fontweight="bold", color="#b91c1c", ha="center", va="center")
    ax.text(227, 232, "Host ribotoxins cleave\ntRNA anticodon loops",
            fontsize=12, fontweight="semibold", color="#7f1d1d", ha="center", va="center", linespacing=1.3)

    # Right mini-cartoon: dropped-off peptidyl-tRNA
    ax.add_patch(FancyBboxPatch((396, 184), 274, 160,
                                boxstyle="round,pad=0,rounding_size=12",
                                facecolor="#fef2f2", edgecolor="#fca5a5", lw=1.4))
    # tRNA stuck with beaded peptide chain
    ax.plot([466, 466, 512], [268, 312, 312], color="#b45309", lw=6.5, solid_capstyle="round")
    for ci, cx_b in enumerate([532, 552, 572, 592]):
        ax.add_patch(Circle((cx_b, 312), 9, facecolor="#ef4444", edgecolor="#991b1b", lw=1.5))
    ax.text(533, 232, "Stalled peptide–tRNAs\ndeplete free tRNA pool",
            fontsize=12, fontweight="semibold", color="#7f1d1d", ha="center", va="center", linespacing=1.3)

    # ================================================================
    # CENTER VS BADGE
    # ================================================================
    ax.add_patch(Circle((763, 454), 34, facecolor="#0f172a", edgecolor="#ffffff", lw=4, zorder=10))
    ax.text(763, 454, "VS", fontsize=17, fontweight="bold", color="#ffffff", ha="center", va="center", zorder=11)

    # ================================================================
    # RIGHT PANEL: Jumbo-Phage 4-Gene Rescue Kit
    # ================================================================
    ax.add_patch(FancyBboxPatch((800, 118), 764, 672,
                                boxstyle="round,pad=0,rounding_size=16",
                                facecolor="#f0fdfa", edgecolor="#14b8a6", lw=2.2))
    ax.add_patch(FancyBboxPatch((800, 736), 764, 54,
                                boxstyle="round,pad=0,rounding_size=16",
                                facecolor="#0f766e", edgecolor="none"))
    ax.add_patch(Rectangle((800, 736), 764, 20, facecolor="#0f766e", edgecolor="none"))
    ax.text(1182, 763, "Jumbo-Phage 4-Gene Rescue Kit (42 Phages • 13 Lineages)",
            fontsize=16.2, fontweight="bold", color="#ffffff", ha="center", va="center")

    # 4 crisp horizontal mechanism cards (cleanly wrapped inside box bounds!)
    modules = [
        ("1", "Phage RaiA", "100% (42/42)", "#2563eb", "#eff6ff",
         "Blocks 100S Hibernation Dimers",
         "Acidic tail (charge −6) shields the 30S subunit so host RMF\ncannot glue ribosomes into dead 100S hibernating dimers."),
        ("2", "Phage IF3", "98% (41/42)", "#0284c7", "#f0f9ff",
         "Unlocks & Loads Phage mRNAs",
         "Splits vacant 70S ribosomes and selectively loads phage\nmRNAs onto protected 30S subunits (13 of 13 lineages!)."),
        ("3", "T4 Ligase", "100% (42/42)", "#0d9488", "#f0fdfa",
         "Stitches Cleaved tRNAs Back Together",
         "Repairs host-sliced tRNA loops on the spot so translation\nnever stalls under bacterial antiviral ribotoxin attack."),
        ("4", "Phage PTH2", "81% (34/42)", "#d97706", "#fffbeb",
         "Recycles Stuck Peptidyl-tRNAs",
         "Cleaves stalled protein chains off dropped-off tRNAs,\nrefilling the free tRNA pool during late phage synthesis."),
    ]

    for i, (num, name, pct, accent, bg, headline, desc) in enumerate(modules):
        y_top_m = 696 - i * 145
        mh = 128
        ax.add_patch(FancyBboxPatch((826, y_top_m - mh + 18), 712, mh,
                                    boxstyle="round,pad=0,rounding_size=14",
                                    facecolor="#ffffff", edgecolor=accent, lw=2.0))
        # Left colored badge strip
        ax.add_patch(FancyBboxPatch((838, y_top_m - mh + 30), 180, mh - 24,
                                    boxstyle="round,pad=0,rounding_size=10",
                                    facecolor=accent, edgecolor="none"))
        ax.text(928, y_top_m - 20, f"{num}. {name}", fontsize=13.5, fontweight="bold",
                color="#ffffff", ha="center", va="center")
        ax.add_patch(FancyBboxPatch((856, y_top_m - 82), 144, 28,
                                    boxstyle="round,pad=0,rounding_size=8",
                                    facecolor="#ffffff", edgecolor="none", alpha=0.22))
        ax.text(928, y_top_m - 68, pct, fontsize=11.3, fontweight="bold",
                color="#ffffff", ha="center", va="center")

        # Right plain-English mechanism
        ax.text(1038, y_top_m - 15, headline, fontsize=13.6, fontweight="bold",
                color="#0f172a", va="center")
        ax.text(1038, y_top_m - 60, desc, fontsize=11.2, color="#334155",
                va="center", linespacing=1.38)

    # Bottom pan-viral exclusivity banner (generous side margins!)
    ax.add_patch(FancyBboxPatch((36, 26), 1528, 72,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor="#0f172a", edgecolor="none"))
    ax.text(800, 62,
            "Pan-Viral Rule (1,996 Large Viruses):  Phages pick EITHER T4 RNA Ligase OR RtcB to repair tRNAs — almost never both (only 3 of 565)!",
            fontsize=12.4, fontweight="bold", color="#f8fafc", ha="center", va="center")

    tmp_path = "/tmp/t2_fig3_hi.png"
    fig.savefig(tmp_path, dpi=200, facecolor="#ffffff")
    plt.close(fig)
    im = Image.open(tmp_path).resize((1600, 900), Image.LANCZOS)
    im.save(f"{OUT_DIR}/t2_fig3_anti100s_operon_mechanism.png", dpi=(300, 300))
    print("Saved t2_fig3_anti100s_operon_mechanism.png", im.size)


if __name__ == "__main__":
    build_t2_fig2()
    build_t2_fig3()
