#!/usr/bin/env python3
"""Build Anthropic Claude-Conjectures-style editorial_v2 Figure 1 for Finding 5:
Cross-Subunit rRNA <-> Release-Factor Co-Evolution + 2507-2582 Rule (2000x1450 @ 300 DPI PNG + SVG)."""
import os
import io
import json
import base64
import subprocess
from xml.sax.saxutils import escape
import numpy as np
from PIL import Image

OUT_DIR = "/home/fred/ncaa_screen/github_release/editorial_v2"
RENDERS = "/home/fred/ncaa_screen/research/track_e_3d_modeling/work_renders"
os.makedirs(OUT_DIR, exist_ok=True)

BG_OUTER   = "#FAF9F5"
BG_CARD    = "#FDFCFA"
BORDER_CRD = "#E2DFD7"
INK        = "#1F1E1C"
MUTED      = "#6B6860"
RULE       = "#E5E2DA"
AXIS       = "#9C988E"

SLATE      = "#527694"
SLATE_SOFT = "#DCE6EE"
SLATE_DARK = "#2C465C"

TERRA      = "#D96B43"
TERRA_SOFT = "#F8E0D6"
TERRA_DARK = "#8E3A1C"

STONE      = "#DDD9CF"
STONE_SOFT = "#F3F1EB"
STONE_DARK = "#5C5952"

FONT_SANS = "Liberation Sans, DejaVu Sans, sans-serif"
FONT_MONO = "DejaVu Sans Mono, Liberation Mono, monospace"

def esc(s):
    return escape(str(s))

def prepare_parchment_render(img_path, crop_box, target_size):
    """Crop unannotated ChimeraX PNG, convert white background cleanly to warm parchment #FDFCFA,
    and return (data_uri, scale_x, scale_y)."""
    im = Image.open(img_path).convert("RGBA").crop(crop_box)
    arr = np.array(im, dtype=np.float32)
    # Replace pure/near-white background smoothly with #FDFCFA (253, 252, 250)
    # Also gently desaturate neon greens/purples slightly (~25%) toward warm editorial harmony while preserving sulfur yellow
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    is_bg = (r > 246) & (g > 246) & (b > 246)
    arr[is_bg, 0] = 253
    arr[is_bg, 1] = 252
    arr[is_bg, 2] = 250
    out_im = Image.fromarray(arr.astype(np.uint8), "RGBA").resize(target_size, Image.LANCZOS)
    buf = io.BytesIO()
    out_im.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    sx = target_size[0] / (crop_box[2] - crop_box[0])
    sy = target_size[1] / (crop_box[3] - crop_box[1])
    return f"data:image/png;base64,{b64}", sx, sy

def build_finding5_svg():
    W, H = 2000, 1450
    p = []
    add = p.append

    add(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{STONE_DARK}"/>
    </marker>
    <marker id="arr-terra" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{TERRA}"/>
    </marker>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>''')

    # Outer parchment canvas & hairline inner card
    add(f'  <rect x="0" y="0" width="{W}" height="{H}" fill="{BG_OUTER}"/>')
    add(f'  <rect x="34" y="30" width="{W-68}" height="{H-60}" rx="10" fill="{BG_CARD}" stroke="{BORDER_CRD}" stroke-width="1.5"/>')

    # =========================================================================
    # PANEL A (Top ~49%): Two-Subunit Ribosome Co-Evolution Schematic
    # =========================================================================
    add(f'  <text x="72" y="82" class="sans" font-size="25" font-weight="700" fill="{INK}">a</text>')
    add(f'  <text x="98" y="82" class="sans" font-size="23" font-weight="500" fill="{INK}">Single ribosomal RNA letter flips force release factors to co-evolve across both subunits</text>')

    # seen vs proposed legend top-right
    add(f'  <rect x="1690" y="64" width="22" height="16" rx="3" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6"/>')
    add(f'  <text x="1720" y="78" class="sans" font-size="17" fill="{MUTED}">seen</text>')
    add(f'  <rect x="1784" y="64" width="22" height="16" rx="3" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6" stroke-dasharray="4,3"/>')
    add(f'  <text x="1814" y="78" class="sans" font-size="17" fill="{MUTED}">proposed</text>')

    # Vertical hairline separating Large Subunit (left) vs Small Subunit (right)
    add(f'  <line x1="1000" y1="118" x2="1000" y2="718" stroke="{RULE}" stroke-width="1.5"/>')

    # --- LEFT HALF: Large Subunit (23S rRNA in 8 bacterial phyla) ---
    add(f'  <text x="530" y="138" text-anchor="middle" class="sans" font-size="21" font-weight="600" fill="{INK}">Large subunit (23S rRNA · 8 bacterial phyla)</text>')

    # Left-margin row labels
    add(f'  <text x="72" y="255" class="sans" font-size="17" fill="{MUTED}">23S A-loop</text>')
    add(f'  <text x="72" y="402" class="sans" font-size="17" fill="{MUTED}">Interface</text>')
    add(f'  <text x="72" y="555" class="sans" font-size="17" fill="{MUTED}">Release</text>')
    add(f'  <text x="72" y="577" class="sans" font-size="17" fill="{MUTED}">factors</text>')

    # Sub-column 1 (Canonical, Slate): center x = 340
    add(f'  <text x="340" y="176" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{SLATE_DARK}">Canonical bacteria</text>')
    # RNA arc
    add(f'  <path d="M 225 270 Q 340 205 455 270" fill="none" stroke="{STONE_DARK}" stroke-width="5" stroke-linecap="round"/>')
    add(f'  <rect x="275" y="220" width="130" height="44" rx="8" fill="{SLATE}" stroke="{SLATE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="340" y="248" text-anchor="middle" class="sans" font-size="19" font-weight="700" fill="#FFFFFF">U2555</text>')
    # Solid H-bond (seen in PDB 6OG7)
    add(f'  <line x1="340" y1="264" x2="340" y2="480" stroke="{SLATE}" stroke-width="2.4"/>')
    add(f'  <rect x="242" y="368" width="196" height="46" rx="6" fill="{BG_CARD}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="340" y="388" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{SLATE_DARK}">2.8 Å backbone H-bond</text>')
    add(f'  <text x="340" y="406" text-anchor="middle" class="sans" font-size="13" fill="{MUTED}">U2555 N3-H ··· Arg245 O</text>')
    # RF1 & RF2 canonical box
    add(f'  <rect x="215" y="482" width="250" height="122" rx="10" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.6"/>')
    add(f'  <text x="340" y="514" text-anchor="middle" class="sans" font-size="18" font-weight="700" fill="{SLATE_DARK}">RF1 and RF2</text>')
    add(f'  <rect x="240" y="532" width="200" height="48" rx="6" fill="{BG_CARD}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="340" y="554" text-anchor="middle" class="sans" font-size="16" font-weight="600" fill="{SLATE_DARK}">Conserved Tyr / Phe244</text>')
    add(f'  <text x="340" y="572" text-anchor="middle" class="sans" font-size="13" fill="{MUTED}">packs against U2555 O4</text>')

    # Transition arrow between Canonical and Flipped
    add(f'  <line x1="482" y1="242" x2="546" y2="242" stroke="{TERRA}" stroke-width="2.5" marker-end="url(#arr-terra)"/>')
    add(f'  <text x="514" y="226" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{TERRA_DARK}">flip</text>')

    # Sub-column 2 (Flipped U2555->C, Terracotta): center x = 745
    add(f'  <text x="745" y="176" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{TERRA_DARK}">57 bacterial families (8 phyla)</text>')
    add(f'  <path d="M 615 270 Q 745 205 875 270" fill="none" stroke="{STONE_DARK}" stroke-width="5" stroke-linecap="round"/>')
    add(f'  <rect x="680" y="220" width="130" height="44" rx="8" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="745" y="248" text-anchor="middle" class="sans" font-size="19" font-weight="700" fill="#FFFFFF">C2555</text>')
    # Broken old bond on right + new proposed dashed sulfur bond on left
    add(f'  <line x1="785" y1="264" x2="785" y2="478" stroke="{AXIS}" stroke-width="1.8" stroke-dasharray="4,4"/>')
    add(f'  <circle cx="785" cy="330" r="11" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.4"/>')
    add(f'  <path d="M 780 325 L 790 335 M 790 325 L 780 335" stroke="{TERRA_DARK}" stroke-width="1.8"/>')
    add(f'  <text x="804" y="335" class="sans" font-size="14" fill="{MUTED}">old bond broken</text>')

    add(f'  <line x1="715" y1="264" x2="715" y2="480" stroke="{TERRA}" stroke-width="2.6" stroke-dasharray="6,4"/>')
    add(f'  <rect x="572" y="368" width="234" height="48" rx="6" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.5" stroke-dasharray="5,3"/>')
    add(f'  <text x="689" y="388" text-anchor="middle" class="sans" font-size="15" font-weight="700" fill="{TERRA_DARK}">New 3.3 Å sulfur H-bond</text>')
    add(f'  <text x="689" y="406" text-anchor="middle" class="sans" font-size="13" fill="{TERRA_DARK}">C2555 N4-H ··· Met244 Sδ (proposed)</text>')

    # RF1 & RF2 co-evolved boxes (seen = solid)
    add(f'  <rect x="572" y="482" width="346" height="122" rx="10" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.6"/>')
    add(f'  <text x="745" y="512" text-anchor="middle" class="sans" font-size="17" font-weight="700" fill="{TERRA_DARK}">Both paralogs abandon Tyr244</text>')
    add(f'  <rect x="590" y="528" width="148" height="54" rx="6" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.4"/>')
    add(f'  <text x="664" y="552" text-anchor="middle" class="sans" font-size="16" font-weight="700" fill="#FFFFFF">RF1: Tyr → Met</text>')
    add(f'  <text x="664" y="572" text-anchor="middle" class="sans" font-size="13" fill="{TERRA_SOFT}">or His / Cys</text>')
    add(f'  <rect x="752" y="528" width="148" height="54" rx="6" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.4"/>')
    add(f'  <text x="826" y="552" text-anchor="middle" class="sans" font-size="16" font-weight="700" fill="#FFFFFF">RF2: Tyr → Met</text>')
    add(f'  <text x="826" y="572" text-anchor="middle" class="sans" font-size="13" fill="{TERRA_SOFT}">or His / Lys</text>')

    add(f'  <text x="530" y="656" text-anchor="middle" class="sans" font-size="16" fill="{MUTED}">Met244 evolved independently 7× across 6 bacterial phyla (56/56 Erysipelotrichaceae copies)</text>')

    # --- RIGHT HALF: Small Subunit (16S rRNA in Archaeal Iainarchaeales) ---
    add(f'  <text x="1485" y="138" text-anchor="middle" class="sans" font-size="21" font-weight="600" fill="{INK}">Small subunit (16S rRNA · Archaeal Iainarchaeales)</text>')

    # Sub-column 1 (Basal Iainarchaeota, Slate): center x = 1235
    add(f'  <text x="1235" y="176" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{SLATE_DARK}">Basal Iainarchaeota</text>')
    add(f'  <path d="M 1125 270 Q 1235 205 1345 270" fill="none" stroke="{STONE_DARK}" stroke-width="5" stroke-linecap="round"/>')
    add(f'  <rect x="1170" y="220" width="130" height="44" rx="8" fill="{SLATE}" stroke="{SLATE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="1235" y="248" text-anchor="middle" class="sans" font-size="19" font-weight="700" fill="#FFFFFF">C1054</text>')
    add(f'  <line x1="1235" y1="264" x2="1235" y2="480" stroke="{SLATE}" stroke-width="2.4"/>')
    add(f'  <rect x="1142" y="368" width="186" height="46" rx="6" fill="{BG_CARD}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="1235" y="388" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{SLATE_DARK}">Decoding latch contact</text>')
    add(f'  <text x="1235" y="406" text-anchor="middle" class="sans" font-size="13" fill="{MUTED}">16S C1054 ··· aRF1</text>')

    add(f'  <rect x="1115" y="482" width="240" height="122" rx="10" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.6"/>')
    add(f'  <text x="1235" y="514" text-anchor="middle" class="sans" font-size="18" font-weight="700" fill="{SLATE_DARK}">Canonical aRF1</text>')
    add(f'  <rect x="1135" y="532" width="96" height="48" rx="6" fill="{BG_CARD}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="1183" y="561" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="{SLATE_DARK}">NIKS-K</text>')
    add(f'  <rect x="1241" y="532" width="94" height="48" rx="6" fill="{BG_CARD}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="1288" y="561" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="{SLATE_DARK}">YRCD</text>')

    # Transition arrow
    add(f'  <line x1="1370" y1="242" x2="1434" y2="242" stroke="{TERRA}" stroke-width="2.5" marker-end="url(#arr-terra)"/>')
    add(f'  <text x="1402" y="226" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{TERRA_DARK}">flip</text>')

    # Sub-column 2 (Crown Iainarchaeales, Terracotta): center x = 1690
    add(f'  <text x="1690" y="176" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{TERRA_DARK}">Crown Iainarchaeales (82/83)</text>')
    add(f'  <path d="M 1565 270 Q 1690 205 1815 270" fill="none" stroke="{STONE_DARK}" stroke-width="5" stroke-linecap="round"/>')
    add(f'  <rect x="1625" y="220" width="130" height="44" rx="8" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="1690" y="248" text-anchor="middle" class="sans" font-size="19" font-weight="700" fill="#FFFFFF">U1054</text>')

    add(f'  <line x1="1690" y1="264" x2="1690" y2="480" stroke="{TERRA}" stroke-width="2.6" stroke-dasharray="6,4"/>')
    add(f'  <rect x="1552" y="368" width="276" height="48" rx="6" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.5" stroke-dasharray="5,3"/>')
    add(f'  <text x="1690" y="388" text-anchor="middle" class="sans" font-size="15" font-weight="700" fill="{TERRA_DARK}">Remodeled stop-codon contact</text>')
    add(f'  <text x="1690" y="406" text-anchor="middle" class="sans" font-size="13" fill="{TERRA_DARK}">co-adapted decoding latch (proposed)</text>')

    add(f'  <rect x="1518" y="482" width="344" height="122" rx="10" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.6"/>')
    add(f'  <text x="1690" y="512" text-anchor="middle" class="sans" font-size="17" font-weight="700" fill="{TERRA_DARK}">Rewired aRF1 decoding domain</text>')
    add(f'  <rect x="1536" y="528" width="146" height="54" rx="6" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.4"/>')
    add(f'  <text x="1609" y="552" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#FFFFFF">NIKS-K → P</text>')
    add(f'  <text x="1609" y="572" text-anchor="middle" class="sans" font-size="13" fill="{TERRA_SOFT}">92% of archaea</text>')
    add(f'  <rect x="1696" y="528" width="148" height="54" rx="6" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.4"/>')
    add(f'  <text x="1770" y="552" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="#FFFFFF">YRCD → YWCD</text>')
    add(f'  <text x="1770" y="572" text-anchor="middle" class="sans" font-size="13" fill="{TERRA_SOFT}">fixed in crown</text>')

    add(f'  <text x="1485" y="656" text-anchor="middle" class="sans" font-size="16" fill="{MUTED}">Fixed across 24/25 crown families · accounts for 144/156 archaeal NIKS-P genomes</text>')

    # Horizontal divider
    add(f'  <line x1="68" y1="712" x2="{W-68}" y2="712" stroke="{RULE}" stroke-width="1.5"/>')

    # =========================================================================
    # PANEL B (Bottom-Left): Paired RNA + Release-Factor Alignments
    # =========================================================================
    add(f'  <text x="72" y="762" class="sans" font-size="25" font-weight="700" fill="{INK}">b</text>')
    add(f'  <text x="98" y="762" class="sans" font-size="22" font-weight="500" fill="{INK}">Paired ribosomal RNA and release-factor sequences</text>')

    # --- Sub-table B1: Bacteria 23S U2555->C + RF1 + RF2 (x=72 .. 668) ---
    add(f'  <text x="72" y="802" class="sans" font-size="16" font-weight="600" fill="{INK}">Bacteria (50S): 23S A-loop and RF1 / RF2</text>')
    bac_rows = [
        ("E. coli",          "control",       "UGUUCGC", "TFRS", "VYRA", True),
        ("Faecalicoccus",    "Bacillota",     "UGUCCGC", "TMRA", "TKRA", False),
        ("Neochristensen.",  "Bacillota",     "UGUCCGC", "THRS", "THRS", False),
        ("g__JAACPI01",      "Patescibact.",  "UGUCCGC", "TMHS", "TMHS", False),
        ("Gaiellaceae",      "Actinomycet.",  "UGUCCGC", "VMRS", "TYRA", False),
        ("Caldilineaceae",   "Chloroflex.",   "CGUCCAC", "IMRS", "TFRS", False),
        ("Pseudothermotoga", "Thermotog.",    "UGUCCGC", "TCKA", "TFRA", False),
    ]
    b_rna_x = 266
    b_rf1_x = 468
    b_rf2_x = 576
    tw = 24
    th = 28
    tg = 2
    by0 = 848
    bstep = 48

    add(f'  <text x="72" y="834" class="sans" font-size="13" font-weight="600" fill="{MUTED}">Lineage</text>')
    add(f'  <text x="{b_rna_x + 3*(tw+tg) + tw/2}" y="834" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{TERRA_DARK}">2555</text>')
    add(f'  <text x="{b_rf1_x + 1*(tw+tg) + tw/2}" y="834" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{INK}">RF1 244</text>')
    add(f'  <text x="{b_rf2_x + 1*(tw+tg) + tw/2}" y="834" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{INK}">RF2 244</text>')

    for i, (sp, phy, rna, rf1, rf2, is_ref) in enumerate(bac_rows):
        y = by0 + i * bstep
        if i == 1:
            add(f'  <line x1="72" y1="{y - 8}" x2="680" y2="{y - 8}" stroke="{RULE}" stroke-width="1.3"/>')
        add(f'  <text x="72" y="{y + 13}" class="sans" font-size="14" font-weight="600" fill="{SLATE_DARK if is_ref else INK}">{esc(sp)}</text>')
        add(f'  <text x="72" y="{y + 29}" class="sans" font-size="12" fill="{MUTED}">{esc(phy)}</text>')

        for c, nt in enumerate(rna):
            tx = b_rna_x + c * (tw + tg)
            if c == 3:
                bg, fg = (SLATE, "#FFFFFF") if nt == "U" else (TERRA, "#FFFFFF")
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{tw}" height="{th}" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + tw/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{nt}</text>')

        for bx, seq in ((b_rf1_x, rf1), (b_rf2_x, rf2)):
            for c, aa in enumerate(seq):
                tx = bx + c * (tw + tg)
                if c == 1:  # pos 244
                    if aa in ("Y", "F"):
                        bg, fg = (SLATE, "#FFFFFF") if is_ref else (SLATE_SOFT, SLATE_DARK)
                    elif aa == "M":
                        bg, fg = TERRA, "#FFFFFF"
                    else:
                        bg, fg = TERRA_SOFT, TERRA_DARK
                else:
                    bg, fg = STONE_SOFT, STONE_DARK
                add(f'  <rect x="{tx}" y="{y + 2}" width="{tw}" height="{th}" rx="3" fill="{bg}"/>')
                add(f'  <text x="{tx + tw/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

    add(f'  <text x="72" y="1214" class="sans" font-size="14" fill="{MUTED}">Dark terracotta = Met244 (#1 convergent rescue); soft terracotta = His / Cys / Lys</text>')
    add(f'  <text x="72" y="1236" class="sans" font-size="14" fill="{MUTED}">Scanned across 78,087 23S rRNAs (57 bacterial families with U2555 → C)</text>')

    # Vertical sub-divider inside Panel b
    add(f'  <line x1="696" y1="790" x2="696" y2="1248" stroke="{RULE}" stroke-width="1.2"/>')

    # --- Sub-table B2: Archaea 16S C1054->U + aRF1 (x=714 .. 1250) ---
    add(f'  <text x="714" y="802" class="sans" font-size="16" font-weight="600" fill="{INK}">Archaea (30S): 16S C1054 and aRF1</text>')
    arc_rows = [
        ("o__JAGGVJ01",     "basal",     "UGCAUG", "NIKSK", "YRCD", True),
        ("o__JAADDC01",     "basal 6/6", "UGCAUG", "NIKDK", "YRCD", True),
        ("Iainarchaeaceae", "crown 10/10","UGUAUG","NIKSP", "YWCD", False),
        ("f__JAAZKV01",     "crown 15/15","UGUAUG","NIKSP", "YWCD", False),
        ("f__VGJJ01",       "crown 8/8", "UGUAUG", "NIKSP", "YWCD", False),
        ("f__GCA-2688035",  "crown 9/9", "UGUAUG", "NIKSP", "YWCD", False),
        ("f__JAFCCW01",     "crown",     "UGUAUG", "NIKDP", "YWCD", False),
    ]
    a_rna_x  = 862
    a_niks_x = 1028
    a_yxc_x  = 1166
    twa = 22
    tga = 2

    add(f'  <text x="714" y="834" class="sans" font-size="13" font-weight="600" fill="{MUTED}">Iainarchaeota</text>')
    add(f'  <text x="{a_rna_x + 2*(twa+tga) + twa/2}" y="834" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{TERRA_DARK}">1054</text>')
    add(f'  <text x="{a_niks_x + 4*(twa+tga) + twa/2}" y="834" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{INK}">+1</text>')
    add(f'  <text x="{a_yxc_x + 1*(twa+tga) + twa/2}" y="834" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{INK}">YxCD</text>')

    for i, (cl, st, rna, niks, yxc, is_bas) in enumerate(arc_rows):
        y = by0 + i * bstep
        if i == 2:
            add(f'  <line x1="714" y1="{y - 8}" x2="1264" y2="{y - 8}" stroke="{RULE}" stroke-width="1.3"/>')
        add(f'  <text x="714" y="{y + 13}" class="sans" font-size="14" font-weight="600" fill="{SLATE_DARK if is_bas else INK}">{esc(cl)}</text>')
        add(f'  <text x="714" y="{y + 29}" class="sans" font-size="12" fill="{MUTED}">{esc(st)}</text>')

        for c, nt in enumerate(rna):
            tx = a_rna_x + c * (twa + tga)
            bg, fg = ((SLATE, "#FFFFFF") if nt == "C" else (TERRA, "#FFFFFF")) if c == 2 else (STONE_SOFT, STONE_DARK)
            add(f'  <rect x="{tx}" y="{y + 2}" width="{twa}" height="{th}" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + twa/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{nt}</text>')

        for c, aa in enumerate(niks):
            tx = a_niks_x + c * (twa + tga)
            if c == 4:
                bg, fg = (SLATE, "#FFFFFF") if is_bas else (TERRA, "#FFFFFF")
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{twa}" height="{th}" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + twa/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

        for c, aa in enumerate(yxc):
            tx = a_yxc_x + c * (twa + tga)
            if c == 1:
                bg, fg = (SLATE, "#FFFFFF") if aa == "R" else (TERRA, "#FFFFFF")
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{twa}" height="{th}" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + twa/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

    add(f'  <text x="714" y="1214" class="sans" font-size="14" fill="{MUTED}">Scanned across 93,770 16S rRNAs paired with archaeal aRF1</text>')
    add(f'  <text x="714" y="1236" class="sans" font-size="14" fill="{MUTED}">Crown C1054 → U locks NIKS-P + YWCD across 24/25 families</text>')

    # Clean bottom summary strip spanning Panel b for 2507-2582 PTC rule? Wait — put 2507-2582 cleanly in Panel c bottom,
    # and add a calm 1-line summary box at the bottom of Panel b so b & c align cleanly at y=1380!
    add(f'  <rect x="72" y="1272" width="1192" height="106" rx="8" fill="{STONE_SOFT}" stroke="{RULE}" stroke-width="1.2"/>')
    add(f'  <text x="96" y="1302" class="sans" font-size="16" font-weight="600" fill="{INK}">Independent confirmation in both domains of life</text>')
    add(f'  <text x="96" y="1330" class="sans" font-size="15" fill="{STONE_DARK}">•  Bacterial 23S U2555 → C (57 families, including mesophilic gut Erysipelotrichaceae) extends Nissley et al. (2023) from hot-spring archaea</text>')
    add(f'  <text x="96" y="1356" class="sans" font-size="15" fill="{STONE_DARK}">•  Archaeal 16S C1054 → U in Iainarchaeales co-varies with two direct decoding motifs in aRF1 (NIKS-K → P and YRCD → YWCD)</text>')

    # =========================================================================
    # PANEL C (Bottom-Right): 3D Atomic Close-Up (6OG7) + 2507-2582 Inset
    # =========================================================================
    cx0 = 1300
    add(f'  <text x="{cx0}" y="762" class="sans" font-size="25" font-weight="700" fill="{INK}">c</text>')
    add(f'  <text x="{cx0 + 26}" y="762" class="sans" font-size="22" font-weight="500" fill="{INK}">Atomic sulfur bond (PDB 6OG7) and 2507–2582 rule</text>')

    # Embed crisp ChimeraX 3D render e3_mut.png on parchment background with generous margins for zero-overlap callouts
    e3_crop = (20, 270, 1100, 1080)  # 1080 x 810 (exact 4:3)
    e3_w, e3_h = 548, 411
    data_uri, sx, sy = prepare_parchment_render(f"{RENDERS}/e3_mut.png", e3_crop, (e3_w, e3_h))
    ox, oy = 1350, 790
    add(f'  <rect x="{cx0}" y="782" width="632" height="428" rx="8" fill="{BG_CARD}" stroke="{RULE}" stroke-width="1.2"/>')
    add(f'  <image x="{ox}" y="{oy}" width="{e3_w}" height="{e3_h}" xlink:href="{data_uri}"/>')

    with open(f"{RENDERS}/e3_coords.json") as f:
        e3c = json.load(f)["mut"]
    def p3(pt):
        return (ox + (pt[0] - e3_crop[0]) * sx, oy + (pt[1] - e3_crop[1]) * sy)

    def calm_callout(lx, ly, txt, anchor, target_pt, col_line, col_txt, bold=False):
        tx, ty = p3(target_pt)
        # Soft parchment halo behind label so text is 100% legible even near a molecule edge
        est_w = len(txt) * 8.4 + 14
        if anchor == "start":
            rx0 = lx - 6
            ex = (lx + est_w - 10) if tx > (lx + est_w / 2) else (lx - 4)
        elif anchor == "end":
            rx0 = lx - est_w + 6
            ex = (lx - est_w + 10) if tx < (lx - est_w / 2) else (lx + 4)
        else:
            rx0, ex = lx - est_w / 2, lx
        add(f'  <line x1="{ex:.1f}" y1="{ly - 4}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{col_line}" stroke-width="1.5"/>')
        add(f'  <circle cx="{tx:.1f}" cy="{ty:.1f}" r="3.8" fill="{col_line}"/>')
        add(f'  <rect x="{rx0:.1f}" y="{ly - 17}" width="{est_w:.1f}" height="23" rx="4" fill="{BG_CARD}" fill-opacity="0.92"/>')
        fw = "700" if bold else "600"
        add(f'  <text x="{lx}" y="{ly}" text-anchor="{anchor}" class="sans" font-size="14.5" font-weight="{fw}" fill="{col_txt}">{esc(txt)}</text>')

    calm_callout(1560, 818, "23S C2555 (flipped)",       "middle", e3c["C2555"],   TERRA,      TERRA_DARK, bold=True)
    calm_callout(1316, 868, "RF2 Met244 (Sδ)",           "start",  e3c["M244"],    SLATE,      SLATE_DARK, bold=True)
    calm_callout(1316, 945, "New 3.3 Å sulfur H-bond",   "start",  e3c["d_n4_sd"], TERRA,      TERRA_DARK, bold=True)
    calm_callout(1735, 1112,"Old backbone bond lost",    "start",  e3c["d_n3_o"],  STONE_DARK, MUTED,      bold=False)
    calm_callout(1340, 1178,"RF2 Arg245",                "start",  e3c["R245"],    STONE_DARK, STONE_DARK, bold=False)

    # Bottom miniature inset: 2507-2582 Minor-Groove O2 Rule (y = 1226 .. 1378)
    add(f'  <rect x="{cx0}" y="1226" width="632" height="152" rx="8" fill="{STONE_SOFT}" stroke="{RULE}" stroke-width="1.2"/>')
    add(f'  <text x="{cx0 + 18}" y="1252" class="sans" font-size="15" font-weight="600" fill="{INK}">Active-site 2507–2582 base-pair rule (PDB 7K00)</text>')

    # Left mini box: U-A (slate, fits)
    add(f'  <rect x="{cx0 + 16}" y="1266" width="292" height="98" rx="6" fill="{BG_CARD}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="{cx0 + 30}" y="1290" class="sans" font-size="15" font-weight="700" fill="{SLATE_DARK}">U2507–A2582  ·  0 clashes</text>')
    add(f'  <text x="{cx0 + 30}" y="1313" class="sans" font-size="13.5" fill="{STONE_DARK}">Keeps 2.8 Å O2···G2553 anchor</text>')
    add(f'  <text x="{cx0 + 30}" y="1334" class="sans" font-size="13.5" fill="{MUTED}">Evolved ≥12× (4 archaeal phyla,</text>')
    add(f'  <text x="{cx0 + 30}" y="1352" class="sans" font-size="13.5" fill="{MUTED}">diatoms, organelles · 0 bacteria)</text>')

    # Right mini box: G-C (terracotta, clash)
    add(f'  <rect x="{cx0 + 324}" y="1266" width="292" height="98" rx="6" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.3"/>')
    add(f'  <text x="{cx0 + 338}" y="1290" class="sans" font-size="15" font-weight="700" fill="{TERRA_DARK}">G2507–C2582  ·  1.95 Å clash</text>')
    add(f'  <text x="{cx0 + 338}" y="1313" class="sans" font-size="13.5" fill="{STONE_DARK}">Two NH2 groups collide head-on</text>')
    add(f'  <text x="{cx0 + 338}" y="1334" class="sans" font-size="13.5" fill="{MUTED}">Micrarchaeota remodels U2555,</text>')
    add(f'  <text x="{cx0 + 338}" y="1352" class="sans" font-size="13.5" fill="{MUTED}">C2452, and uL3 together</text>')

    add('</svg>')
    svg_path = f"{OUT_DIR}/finding5_rrna_rf_coevolution_fig1.svg"
    png_path = f"{OUT_DIR}/finding5_rrna_rf_coevolution_fig1.png"
    with open(svg_path, "w") as f:
        f.write("\n".join(p))
    subprocess.run([
        "inkscape", svg_path,
        "--export-type=png",
        f"--export-filename={png_path}",
        "--export-width=2000", "--export-height=1450"
    ], check=True)
    im = Image.open(png_path)
    im.save(png_path, dpi=(300, 300))
    print("Built:", svg_path, png_path, im.size)

if __name__ == "__main__":
    build_finding5_svg()
