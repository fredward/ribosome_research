#!/usr/bin/env python3
"""Build Anthropic Claude-Conjectures-style editorial_v2 Figure 1 for Finding 6:
Four-Stage Dismantling of Archaeal ABCE1 & Active-Site Histidine Migration in Sole-Copy Bacterial Pth
(2000x1450 @ 300 DPI PNG + native SVG)."""
import os
import subprocess
from xml.sax.saxutils import escape
from PIL import Image

OUT_DIR = "/home/fred/ncaa_screen/github_release/editorial_v2"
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

def draw_fe4s4_cube(add, cx, cy, state="intact"):
    """Draw a minimal, geometric [4Fe-4S] cluster diamond/cube icon.
    state: 'intact' (slate solid), 'deleted' (dashed empty with X), 'metal_free' (dashed terracotta)."""
    r = 22
    if state == "intact":
        add(f'  <rect x="{cx - r}" y="{cy - r}" width="{2*r}" height="{2*r}" rx="6" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.8"/>')
        # 4 tiny Fe/S nodes inside
        for dx, dy in ((-8, -8), (8, -8), (-8, 8), (8, 8)):
            add(f'  <circle cx="{cx + dx}" cy="{cy + dy}" r="3.6" fill="{SLATE}"/>')
        add(f'  <line x1="{cx-8}" y1="{cy-8}" x2="{cx+8}" y2="{cy+8}" stroke="{SLATE}" stroke-width="1.2"/>')
        add(f'  <line x1="{cx+8}" y1="{cy-8}" x2="{cx-8}" y2="{cy+8}" stroke="{SLATE}" stroke-width="1.2"/>')
    elif state == "deleted":
        add(f'  <rect x="{cx - r}" y="{cy - r}" width="{2*r}" height="{2*r}" rx="6" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.6" stroke-dasharray="4,3"/>')
        add(f'  <path d="M {cx-7} {cy-7} L {cx+7} {cy+7} M {cx+7} {cy-7} L {cx-7} {cy+7}" stroke="{TERRA_DARK}" stroke-width="2.0" stroke-linecap="round"/>')
    else:  # metal_free
        add(f'  <rect x="{cx - r}" y="{cy - r}" width="{2*r}" height="{2*r}" rx="6" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.6" stroke-dasharray="4,3"/>')
        add(f'  <text x="{cx}" y="{cy + 5}" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{TERRA_DARK}">0 Fe</text>')

def build_finding6_svg():
    W, H = 2000, 1450
    p = []
    add = p.append

    add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="arr-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{AXIS}"/>
    </marker>
    <marker id="arr-terra" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{TERRA}"/>
    </marker>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>''')

    # Outer warm parchment canvas & hairline inner card
    add(f'  <rect x="0" y="0" width="{W}" height="{H}" fill="{BG_OUTER}"/>')
    add(f'  <rect x="34" y="30" width="{W-68}" height="{H-60}" rx="10" fill="{BG_CARD}" stroke="{BORDER_CRD}" stroke-width="1.5"/>')

    # =========================================================================
    # PANEL A (Top ~47%): Four-Stage Evolutionary Dismantling of Archaeal ABCE1
    # =========================================================================
    add(f'  <text x="72" y="82" class="sans" font-size="25" font-weight="700" fill="{INK}">a</text>')
    add(f'  <text x="98" y="82" class="sans" font-size="23" font-weight="500" fill="{INK}">Four-stage dismantling of iron-sulfur clusters and deletion of archaeal ABCE1</text>')

    # Anthropic seen vs proposed legend
    add(f'  <rect x="1690" y="64" width="22" height="16" rx="3" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6"/>')
    add(f'  <text x="1720" y="78" class="sans" font-size="17" fill="{MUTED}">seen</text>')
    add(f'  <rect x="1784" y="64" width="22" height="16" rx="3" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6" stroke-dasharray="4,3"/>')
    add(f'  <text x="1814" y="78" class="sans" font-size="17" fill="{MUTED}">proposed</text>')

    # 4 clean columns with generous spacing (w=416, gap=54)
    cols = [
        (72,   "Stage 1 · 8-Cys",    "Most archaea & eukaryotes",   SLATE_DARK, SLATE,      SLATE_SOFT),
        (542,  "Stage 2 · 4-Cys",    "Woesearchaeales (32/32)",     TERRA_DARK, TERRA,      TERRA_SOFT),
        (1012, "Stage 3 · 0-Cys",    "Nanosalinaceae (4/4 RefSeq)", TERRA_DARK, TERRA,      TERRA_SOFT),
        (1482, "Stage 4 · Deleted",  "Micrarchaeales (86/86)",      TERRA_DARK, STONE_DARK, STONE_SOFT),
    ]
    cw = 426
    cy_top = 122
    ch_box = 548

    # Connecting arrows between stages
    for idx in range(3):
        ax1 = cols[idx][0] + cw + 6
        ax2 = cols[idx + 1][0] - 8
        add(f'  <line x1="{ax1}" y1="365" x2="{ax2}" y2="365" stroke="{AXIS}" stroke-width="2.2" marker-end="url(#arr-muted)"/>')

    for i, (x0, tag, clade, col_title, col_strk, col_tint) in enumerate(cols):
        cx = x0 + cw / 2
        # Soft hairline stage panel
        dash_card = ' stroke-dasharray="6,4"' if i == 3 else ''
        add(f'  <rect x="{x0}" y="{cy_top}" width="{cw}" height="{ch_box}" rx="10" fill="{BG_CARD}" stroke="{RULE}" stroke-width="1.5"{dash_card}/>')

        # Stage header
        add(f'  <text x="{cx}" y="{cy_top + 36}" text-anchor="middle" class="sans" font-size="18" font-weight="700" fill="{col_title}">{esc(tag)}</text>')
        add(f'  <text x="{cx}" y="{cy_top + 60}" text-anchor="middle" class="sans" font-size="15.5" fill="{MUTED}">{esc(clade)}</text>')
        add(f'  <line x1="{x0 + 24}" y1="{cy_top + 78}" x2="{x0 + cw - 24}" y2="{cy_top + 78}" stroke="{RULE}" stroke-width="1.2"/>')

        # Top schematic row: Protein domain architecture (seen) or missing gene (dashed)
        dy = cy_top + 118
        if i < 3:
            # N-term Fe-S domain + NBD1 + NBD2
            n_fill = SLATE if i == 0 else (TERRA_SOFT if i == 1 else TERRA)
            n_strk = SLATE_DARK if i == 0 else TERRA_DARK
            n_fg   = "#FFFFFF" if i in (0, 2) else TERRA_DARK
            n_lbl  = "Fe-S (8C)" if i == 0 else ("Fe-S (4C)" if i == 1 else "0-Cys")
            add(f'  <rect x="{x0 + 34}" y="{dy}" width="108" height="42" rx="6" fill="{n_fill}" stroke="{n_strk}" stroke-width="1.5"/>')
            add(f'  <text x="{x0 + 88}" y="{dy + 26}" text-anchor="middle" class="sans" font-size="14" font-weight="700" fill="{n_fg}">{n_lbl}</text>')
            add(f'  <rect x="{x0 + 150}" y="{dy}" width="116" height="42" rx="6" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.4"/>')
            add(f'  <text x="{x0 + 208}" y="{dy + 26}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{INK}">ABC NBD1</text>')
            add(f'  <rect x="{x0 + 274}" y="{dy}" width="118" height="42" rx="6" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.4"/>')
            add(f'  <text x="{x0 + 333}" y="{dy + 26}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{INK}">ABC NBD2</text>')
            len_txt = "593–600 aa · full length" if i == 0 else ("582–584 aa · AR4 &amp; AR15" if i == 1 else "593–603 aa · 23/23 genomes")
            add(f'  <text x="{cx}" y="{dy + 64}" text-anchor="middle" class="sans" font-size="13.5" fill="{MUTED}">{len_txt}</text>')
        else:
            # Stage 4: Anthropic-style [x] ABCE1 not found
            add(f'  <line x1="{x0 + 24}" y1="{dy + 21}" x2="{x0 + cw - 24}" y2="{dy + 21}" stroke="{AXIS}" stroke-width="2"/>')
            add(f'  <rect x="{x0 + 78}" y="{dy}" width="270" height="42" rx="6" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6" stroke-dasharray="5,4"/>')
            add(f'  <rect x="{x0 + 94}" y="{dy + 10}" width="22" height="22" rx="3" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.4"/>')
            add(f'  <path d="M {x0 + 100} {dy + 16} L {x0 + 110} {dy + 26} M {x0 + 110} {dy + 16} L {x0 + 100} {dy + 26}" stroke="{TERRA_DARK}" stroke-width="2"/>')
            add(f'  <text x="{x0 + 128}" y="{dy + 27}" class="sans" font-size="16" fill="{STONE_DARK}">ABCE1 not found</text>')
            add(f'  <text x="{cx}" y="{dy + 64}" text-anchor="middle" class="sans" font-size="13.5" fill="{MUTED}">2 complete 1-contig RefSeq + 4 clades</text>')

        # Middle visual: N-terminal [4Fe-4S] lever-arm state
        my = cy_top + 286
        if i == 0:
            # Outer lever arm housing (solid slate)
            add(f'  <rect x="{x0 + 52}" y="{my - 68}" width="{cw - 104}" height="136" rx="14" fill="{STONE_SOFT}" stroke="{SLATE}" stroke-width="1.6"/>')
            draw_fe4s4_cube(add, cx - 72, my - 12, "intact")
            draw_fe4s4_cube(add, cx + 72, my - 12, "intact")
            add(f'  <text x="{cx - 72}" y="{my + 32}" text-anchor="middle" class="sans" font-size="13.5" font-weight="600" fill="{SLATE_DARK}">Cluster I</text>')
            add(f'  <text x="{cx - 72}" y="{my + 50}" text-anchor="middle" class="sans" font-size="12.5" fill="{MUTED}">Cys 4, 5, 6, 7</text>')
            add(f'  <text x="{cx + 72}" y="{my + 32}" text-anchor="middle" class="sans" font-size="13.5" font-weight="600" fill="{SLATE_DARK}">Cluster II</text>')
            add(f'  <text x="{cx + 72}" y="{my + 50}" text-anchor="middle" class="sans" font-size="12.5" fill="{MUTED}">Cys 1, 2, 3, 8</text>')
            # Bottom description
            add(f'  <text x="{cx}" y="{cy_top + 432}" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{INK}">Two cross-ligated [4Fe-4S] clusters</text>')
            add(f'  <text x="{cx}" y="{cy_top + 456}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">Rigid Fe-S lever swings into ribosome</text>')
            add(f'  <text x="{cx}" y="{cy_top + 478}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">to split 50S and 30S subunits</text>')
            add(f'  <text x="{cx}" y="{cy_top + 516}" text-anchor="middle" class="sans" font-size="13.5" fill="{SLATE_DARK}">7/8 Cys essential in yeast (Barthelme)</text>')

        elif i == 1:
            add(f'  <rect x="{x0 + 52}" y="{my - 68}" width="{cw - 104}" height="136" rx="14" fill="{STONE_SOFT}" stroke="{TERRA}" stroke-width="1.6"/>')
            draw_fe4s4_cube(add, cx - 72, my - 12, "intact")
            draw_fe4s4_cube(add, cx + 72, my - 12, "deleted")
            add(f'  <text x="{cx - 72}" y="{my + 32}" text-anchor="middle" class="sans" font-size="13.5" font-weight="600" fill="{SLATE_DARK}">Cluster I intact</text>')
            add(f'  <text x="{cx - 72}" y="{my + 50}" text-anchor="middle" class="sans" font-size="12.5" fill="{SLATE_DARK}">100% Cys 4–7</text>')
            add(f'  <text x="{cx + 72}" y="{my + 32}" text-anchor="middle" class="sans" font-size="13.5" font-weight="600" fill="{TERRA_DARK}">Cluster II gone</text>')
            add(f'  <text x="{cx + 72}" y="{my + 50}" text-anchor="middle" class="sans" font-size="12.5" fill="{TERRA_DARK}">C1/2/3/8 → L/Q/I/A</text>')
            add(f'  <text x="{cx}" y="{cy_top + 432}" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{INK}">Surgical single-cluster deletion</text>')
            add(f'  <text x="{cx}" y="{cy_top + 456}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">Removes only ABCE1-specific Cluster II;</text>')
            add(f'  <text x="{cx}" y="{cy_top + 478}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">retains ferredoxin-like Cluster I</text>')
            add(f'  <text x="{cx}" y="{cy_top + 516}" text-anchor="middle" class="sans" font-size="13.5" fill="{TERRA_DARK}">Natural evolutionary intermediate</text>')

        elif i == 2:
            add(f'  <rect x="{x0 + 52}" y="{my - 68}" width="{cw - 104}" height="136" rx="14" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.6" stroke-dasharray="5,4"/>')
            draw_fe4s4_cube(add, cx - 72, my - 12, "metal_free")
            draw_fe4s4_cube(add, cx + 72, my - 12, "metal_free")
            add(f'  <text x="{cx}" y="{my + 32}" text-anchor="middle" class="sans" font-size="14" font-weight="700" fill="{TERRA_DARK}">Metal-free lever arm (proposed)</text>')
            add(f'  <text x="{cx}" y="{my + 52}" text-anchor="middle" class="sans" font-size="12.5" fill="{TERRA_DARK}">CP1 → DP  ·  CP2 → YP  (0/8 Cys)</text>')
            add(f'  <text x="{cx}" y="{cy_top + 432}" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{INK}">Iron-sulfur-free full-length ABCE1</text>')
            add(f'  <text x="{cx}" y="{cy_top + 456}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">All 8 cysteines replaced by hydrophobic</text>')
            add(f'  <text x="{cx}" y="{cy_top + 478}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">and aromatic residues (44–47% id.)</text>')
            add(f'  <text x="{cx}" y="{cy_top + 516}" text-anchor="middle" class="sans" font-size="13.5" fill="{TERRA_DARK}">Aerobic hypersaline ectosymbionts</text>')

        else:
            # Stage 4: Alternative recycling box (proposed dashed)
            add(f'  <rect x="{x0 + 52}" y="{my - 68}" width="{cw - 104}" height="136" rx="14" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.6" stroke-dasharray="5,4"/>')
            add(f'  <rect x="{x0 + 82}" y="{my - 46}" width="118" height="36" rx="6" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.4"/>')
            add(f'  <text x="{x0 + 141}" y="{my - 23}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{SLATE_DARK}">aIF6 intact</text>')
            add(f'  <rect x="{x0 + 214}" y="{my - 46}" width="130" height="36" rx="6" fill="{STONE_SOFT}" stroke="{STONE_DARK}" stroke-width="1.4"/>')
            add(f'  <text x="{x0 + 279}" y="{my - 23}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{STONE_DARK}">aRF1 · Pelota</text>')
            add(f'  <text x="{cx}" y="{my + 18}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{TERRA_DARK}">ABCE1-independent bypass</text>')
            add(f'  <text x="{cx}" y="{my + 40}" text-anchor="middle" class="sans" font-size="13" fill="{MUTED}">spontaneous / aEF2 splitting + aIF6</text>')
            add(f'  <text x="{cx}" y="{my + 58}" text-anchor="middle" class="sans" font-size="13" fill="{MUTED}">trapping (proposed)</text>')
            add(f'  <text x="{cx}" y="{cy_top + 432}" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{INK}">Complete chromosomal deletion</text>')
            add(f'  <text x="{cx}" y="{cy_top + 456}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">Zero ABCE1, RRF, or HflX by 6-frame</text>')
            add(f'  <text x="{cx}" y="{cy_top + 478}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">TBLASTN; sisters retain 8–10 Cys WT</text>')
            add(f'  <text x="{cx}" y="{cy_top + 516}" text-anchor="middle" class="sans" font-size="13.5" fill="{MUTED}">Plus 4 independent DPANN / Hadarch. losses</text>')

    # Horizontal divider
    add(f'  <line x1="68" y1="696" x2="{W-68}" y2="696" stroke="{RULE}" stroke-width="1.5"/>')

    # =========================================================================
    # PANEL B (Bottom-Left): Real N-Terminal ABCE1 Cysteine Alignment
    # =========================================================================
    add(f'  <text x="72" y="746" class="sans" font-size="25" font-weight="700" fill="{INK}">b</text>')
    add(f'  <text x="98" y="746" class="sans" font-size="22" font-weight="500" fill="{INK}">N-terminal ABCE1 iron-sulfur motifs across complete genomes</text>')

    # Verified exact sequences:
    # Motif 1 (17 cols): C1=idx1, C2=idx6, C3=idx11, C4=idx15, P=idx16
    # Motif 2 (12 cols): C5=idx0, C6=idx3, C7=idx6, C8=idx10, P=idx11
    abce_rows = [
        ("Human (P61221)",       "Eukarya · WT",    "KCKPKKC-RQECKKSCP", "CIGCGICIKKCP", "8/8", "WT"),
        ("Pyrococcus abyssi",    "Archaea · WT",    "KCNPDKCGHFLCERVCP", "CTGCGICVHKCP", "8/8", "WT"),
        ("Woesearch. AR4",       "19/19 genomes",   "KLKDMQQKLH-IQSICP", "CTGCGICPREAP", "4/8", "C4"),
        ("Woesearch. AR15",      "13/13 genomes",   "KLKDMEKKKH-IQSLCP", "CIGCGICVNAAP", "4/8", "C4"),
        ("Nanosalina",           "RefSeq 1-contig", "KIEPDLARET-VINFDP", "AHKMAINK--YP", "0/8", "C0"),
        ("Nanohalococcus",       "RefSeq 1-contig", "KIEPDLARET-VINFDP", "AHRMAIKK--YP", "0/8", "C0"),
        ("Nanohalobium",         "RefSeq 1-contig", "KIEPELARET-VINYDP", "AHKMAINK--YP", "0/8", "C0"),
        ("Nanohalovita",         "RefSeq 1-contig", "KIEPDLAKET-VIKYDP", "AHKMAINK--YP", "0/8", "C0"),
    ]

    m1_x = 342
    m2_x = 804
    tw = 24
    tg = 2
    step = tw + tg
    ry0 = 838
    rstep = 58
    th = 32

    # Column group headers
    add(f'  <text x="72" y="794" class="sans" font-size="14.5" font-weight="600" fill="{MUTED}">Organism</text>')
    add(f'  <text x="{m1_x + 8.5*step}" y="790" text-anchor="middle" class="sans" font-size="14.5" font-weight="600" fill="{INK}">Motif 1  (C1 · C2 · C3 = Cl. II  |  C4 = Cl. I)</text>')
    add(f'  <text x="{m2_x + 6*step}" y="790" text-anchor="middle" class="sans" font-size="14.5" font-weight="600" fill="{INK}">Motif 2  (C5–C7 = Cl. I  |  C8 = Cl. II)</text>')
    add(f'  <text x="1156" y="794" text-anchor="middle" class="sans" font-size="14.5" font-weight="600" fill="{MUTED}">Cys</text>')

    # Individual C1..C8 labels
    c1_map = {1: ("C1", "II"), 6: ("C2", "II"), 11: ("C3", "II"), 15: ("C4", "I")}
    c2_map = {0: ("C5", "I"), 3: ("C6", "I"), 6: ("C7", "I"), 10: ("C8", "II")}
    for idx_c, (clbl, clus) in c1_map.items():
        cx_ = m1_x + idx_c * step + tw / 2
        col_c = SLATE_DARK if clus == "I" else TERRA_DARK
        add(f'  <text x="{cx_}" y="822" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{col_c}">{clbl}</text>')
    for idx_c, (clbl, clus) in c2_map.items():
        cx_ = m2_x + idx_c * step + tw / 2
        col_c = SLATE_DARK if clus == "I" else TERRA_DARK
        add(f'  <text x="{cx_}" y="822" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{col_c}">{clbl}</text>')

    for i, (org, sub, s1, s2, ccnt, grp) in enumerate(abce_rows):
        y = ry0 + i * rstep
        if i in (2, 4):
            add(f'  <line x1="72" y1="{y - 10}" x2="1186" y2="{y - 10}" stroke="{RULE}" stroke-width="1.4"/>')
        lbl_col = SLATE_DARK if grp == "WT" else TERRA_DARK
        add(f'  <text x="72" y="{y + 15}" class="sans" font-size="15" font-weight="600" fill="{lbl_col}">{esc(org)}</text>')
        add(f'  <text x="72" y="{y + 33}" class="sans" font-size="13" fill="{MUTED}">{esc(sub)}</text>')

        # Motif 1 tiles
        for c, aa in enumerate(s1):
            tx = m1_x + c * step
            if c in c1_map:
                bg, fg = (SLATE, "#FFFFFF") if aa == "C" else (TERRA, "#FFFFFF")
            elif c == 16:  # conserved Pro of CP1/DP
                bg, fg = STONE, INK
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{tw}" height="{th}" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + tw/2}" y="{y + 23}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

        # Ellipsis between Motif 1 and Motif 2
        add(f'  <text x="{m2_x - 12}" y="{y + 23}" text-anchor="middle" class="sans" font-size="16" fill="{AXIS}">·</text>')

        # Motif 2 tiles
        for c, aa in enumerate(s2):
            tx = m2_x + c * step
            if c in c2_map:
                bg, fg = (SLATE, "#FFFFFF") if aa == "C" else (TERRA, "#FFFFFF")
            elif c == 11:  # conserved Pro of CP2/AP/YP
                bg, fg = STONE, INK
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{tw}" height="{th}" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + tw/2}" y="{y + 23}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

        # Cys count badge on right
        if grp == "WT":
            b_fill, b_strk, b_fg = SLATE_SOFT, SLATE, SLATE_DARK
        elif grp == "C4":
            b_fill, b_strk, b_fg = TERRA_SOFT, TERRA, TERRA_DARK
        else:
            b_fill, b_strk, b_fg = TERRA, TERRA_DARK, "#FFFFFF"
        add(f'  <rect x="1126" y="{y + 4}" width="60" height="{th - 4}" rx="4" fill="{b_fill}" stroke="{b_strk}" stroke-width="1.2"/>')
        add(f'  <text x="1156" y="{y + 23}" text-anchor="middle" class="sans" font-size="14" font-weight="700" fill="{b_fg}">{ccnt}</text>')

    # Clean legend strip below ABCE1 alignment
    add(f'  <rect x="72" y="1316" width="1114" height="62" rx="8" fill="{STONE_SOFT}" stroke="{RULE}" stroke-width="1.2"/>')
    add(f'  <rect x="92" y="1337" width="18" height="18" rx="3" fill="{SLATE}"/>')
    add(f'  <text x="118" y="1351" class="sans" font-size="14.5" fill="{INK}">Intact [4Fe-4S] cysteine</text>')
    add(f'  <rect x="330" y="1337" width="18" height="18" rx="3" fill="{TERRA}"/>')
    add(f'  <text x="356" y="1351" class="sans" font-size="14.5" fill="{INK}">Replaced residue</text>')
    add(f'  <text x="530" y="1351" class="sans" font-size="14.5" fill="{MUTED}">Woesearchaeales keep Cluster I (C4–7) intact; Nanosalinaceae replace all 8/8</text>')

    # Vertical hairline separating Panel b and Panel c
    add(f'  <line x1="1218" y1="718" x2="1218" y2="1386" stroke="{RULE}" stroke-width="1.5"/>')

    # =========================================================================
    # PANEL C (Bottom-Right): Companion Discovery — Sole-Copy Bacterial Pth
    # =========================================================================
    cx0 = 1246
    add(f'  <text x="{cx0}" y="746" class="sans" font-size="25" font-weight="700" fill="{INK}">c</text>')
    add(f'  <text x="{cx0 + 26}" y="746" class="sans" font-size="22" font-weight="500" fill="{INK}">Active-site histidine migration in sole-copy Pth</text>')

    # Top active-site schematic (y = 774 .. 996)
    add(f'  <rect x="{cx0}" y="772" width="684" height="222" rx="8" fill="{STONE_SOFT}" stroke="{RULE}" stroke-width="1.2"/>')

    # Left mini-box: Canonical Pth (PDB 2PTH / 3VJR)
    add(f'  <rect x="{cx0 + 16}" y="790" width="302" height="186" rx="8" fill="{BG_CARD}" stroke="{SLATE}" stroke-width="1.4"/>')
    add(f'  <text x="{cx0 + 167}" y="814" text-anchor="middle" class="sans" font-size="15" font-weight="700" fill="{SLATE_DARK}">Canonical Pth (99.97%)</text>')
    # His20 --- 2.7 A --- Asp93 — Glu94
    add(f'  <rect x="{cx0 + 42}" y="838" width="84" height="36" rx="6" fill="{SLATE}" stroke="{SLATE_DARK}" stroke-width="1.3"/>')
    add(f'  <text x="{cx0 + 84}" y="861" text-anchor="middle" class="sans" font-size="14.5" font-weight="700" fill="#FFFFFF">His20</text>')
    add(f'  <text x="{cx0 + 84}" y="892" text-anchor="middle" class="sans" font-size="12.5" fill="{SLATE_DARK}">catalytic base</text>')

    add(f'  <line x1="{cx0 + 126}" y1="856" x2="{cx0 + 178}" y2="856" stroke="{SLATE}" stroke-width="2.2"/>')
    add(f'  <text x="{cx0 + 152}" y="848" text-anchor="middle" class="sans" font-size="12.5" font-weight="600" fill="{SLATE_DARK}">2.7 Å</text>')

    add(f'  <rect x="{cx0 + 180}" y="838" width="116" height="36" rx="6" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="{cx0 + 238}" y="861" text-anchor="middle" class="sans" font-size="14" font-weight="700" fill="{SLATE_DARK}">Asp93 · Glu94</text>')
    add(f'  <text x="{cx0 + 238}" y="892" text-anchor="middle" class="sans" font-size="12.5" fill="{MUTED}">acid + tRNA wall</text>')

    add(f'  <text x="{cx0 + 167}" y="932" text-anchor="middle" class="sans" font-size="13.5" fill="{STONE_DARK}">Met67 wall (3.2 Å from His20)</text>')
    add(f'  <text x="{cx0 + 167}" y="954" text-anchor="middle" class="sans" font-size="13" fill="{MUTED}">Lab His20 → Arg is catalytically dead</text>')

    # Center transition arrow
    add(f'  <line x1="{cx0 + 324}" y1="882" x2="{cx0 + 358}" y2="882" stroke="{TERRA}" stroke-width="2.2" marker-end="url(#arr-terra)"/>')

    # Right mini-box: Chloroflexota f__JACRBR01 (28/28 sole-copy)
    rx = cx0 + 364
    add(f'  <rect x="{rx}" y="790" width="304" height="186" rx="8" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.4"/>')
    add(f'  <text x="{rx + 152}" y="814" text-anchor="middle" class="sans" font-size="15" font-weight="700" fill="{TERRA_DARK}">f__JACRBR01 sole-copy (28/28)</text>')

    add(f'  <rect x="{rx + 22}" y="838" width="84" height="36" rx="6" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.4"/>')
    add(f'  <text x="{rx + 64}" y="861" text-anchor="middle" class="sans" font-size="14.5" font-weight="700" fill="{TERRA_DARK}">Arg20</text>')
    add(f'  <text x="{rx + 64}" y="892" text-anchor="middle" class="sans" font-size="12.5" fill="{TERRA_DARK}">+ Asn67 wall</text>')

    add(f'  <line x1="{rx + 106}" y1="856" x2="{rx + 148}" y2="856" stroke="{TERRA}" stroke-width="2.0" stroke-dasharray="4,3"/>')

    add(f'  <rect x="{rx + 150}" y="838" width="134" height="36" rx="6" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.4"/>')
    add(f'  <text x="{rx + 217}" y="861" text-anchor="middle" class="sans" font-size="14" font-weight="700" fill="#FFFFFF">Asp93 · His94</text>')
    add(f'  <text x="{rx + 217}" y="892" text-anchor="middle" class="sans" font-size="12.5" font-weight="600" fill="{TERRA_DARK}">new His (proposed)</text>')

    add(f'  <text x="{rx + 152}" y="932" text-anchor="middle" class="sans" font-size="13.5" fill="{INK}">1 copy only · zero PTH2 or ArfB</text>')
    add(f'  <text x="{rx + 152}" y="954" text-anchor="middle" class="sans" font-size="13" fill="{TERRA_DARK}">28/28 lock H20R + E94H (24/28 M67N)</text>')

    # Bottom mini alignment: Verified Pth sequences + Turneriella 2-copy control (y = 1018 .. 1380)
    add(f'  <text x="{cx0}" y="1032" class="sans" font-size="15.5" font-weight="600" fill="{INK}">Pth active-site alignment vs 2-copy Turneriella control</text>')

    pth_rows = [
        ("E. coli (2PTH)",      "1 copy · WT",     "TRHNV", "FMN", "HDEL", "WT"),
        ("Basal g__DATLZC01",   "1 copy · WT",     "NRHNV", "YMN", "YDEL", "WT"),
        ("f__JACRBR01 (0154)",  "1 copy · 99%",    "NRRNV", "FNN", "CDHL", "MUT"),
        ("Turneriella Copy 1",  "2 copies · WT",   "TRHNA", "FMN", "HDEV", "WT"),
        ("Turneriella Copy 2",  "2 copies · dead", "NRKNI", "FMD", "HDDI", "CTRL"),
    ]
    px1 = cx0 + 244  # His20 window (5 aa, pos 2 = His20)
    px2 = cx0 + 394  # Met67 window (3 aa, pos 1 = Met67)
    px3 = cx0 + 496  # D93-E94 window (4 aa, pos 1 = D93, pos 2 = E94)
    ptw = 24
    ptg = 2
    pstep = ptw + ptg
    py0 = 1074
    pstep_y = 48

    add(f'  <text x="{cx0}" y="1062" class="sans" font-size="13" font-weight="600" fill="{MUTED}">Genome / copy</text>')
    add(f'  <text x="{px1 + 2*pstep + ptw/2}" y="1062" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{INK}">His20</text>')
    add(f'  <text x="{px2 + 1*pstep + ptw/2}" y="1062" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{INK}">Met67</text>')
    add(f'  <text x="{px3 + 2*pstep + ptw/2}" y="1062" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{TERRA_DARK}">Glu94</text>')

    for i, (lbl, sub, s20, s67, s94, grp) in enumerate(pth_rows):
        y = py0 + i * pstep_y
        if i in (2, 3):
            add(f'  <line x1="{cx0}" y1="{y - 8}" x2="1924" y2="{y - 8}" stroke="{RULE}" stroke-width="1.3"/>')
        lcol = SLATE_DARK if grp == "WT" else (TERRA_DARK if grp == "MUT" else STONE_DARK)
        add(f'  <text x="{cx0}" y="{y + 13}" class="sans" font-size="14" font-weight="600" fill="{lcol}">{esc(lbl)}</text>')
        add(f'  <text x="{cx0}" y="{y + 29}" class="sans" font-size="12.5" fill="{MUTED}">{esc(sub)}</text>')

        # Window 1: His20 (idx 2)
        for c, aa in enumerate(s20):
            tx = px1 + c * pstep
            if c == 2:
                if aa == "H":
                    bg, fg = SLATE, "#FFFFFF"
                elif aa == "R":
                    bg, fg = TERRA, "#FFFFFF"
                else:  # K in dead Copy 2
                    bg, fg = TERRA_SOFT, TERRA_DARK
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{ptw}" height="28" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + ptw/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

        # Window 2: Met67 (idx 1)
        for c, aa in enumerate(s67):
            tx = px2 + c * pstep
            if c == 1:
                bg, fg = (TERRA_SOFT, TERRA_DARK) if aa == "N" else (SLATE_SOFT, SLATE_DARK)
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{ptw}" height="28" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + ptw/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

        # Window 3: Asp93 (idx 1) - Glu94 (idx 2)
        for c, aa in enumerate(s94):
            tx = px3 + c * pstep
            if c == 2:  # Glu94 -> His94
                if aa == "H":
                    bg, fg = TERRA, "#FFFFFF"
                else:
                    bg, fg = SLATE_SOFT, SLATE_DARK
            elif c == 1:  # conserved Asp93
                bg, fg = STONE, INK
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y + 2}" width="{ptw}" height="28" rx="3" fill="{bg}"/>')
            add(f'  <text x="{tx + ptw/2}" y="{y + 21}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{fg}">{aa}</text>')

        # Subtle note next to Turneriella Copy 2
        if grp == "CTRL":
            add(f'  <text x="{px3 + 4*pstep + 8}" y="{y + 21}" class="sans" font-size="13" font-weight="600" fill="{MUTED}">no E94H</text>')

    add(f'  <text x="{cx0}" y="1338" class="sans" font-size="14" fill="{MUTED}">Global control across 136,778 bacteria: E94H occurs in 20/20 sole-copy H20R</text>')
    add(f'  <text x="{cx0}" y="1360" class="sans" font-size="14" fill="{MUTED}">f__JACRBR01 vs 62/133,078 His20 Pth (0.05%) and 0/31 2-copy Turneriellales</text>')

    add('</svg>')
    svg_path = f"{OUT_DIR}/finding6_abce1_and_pth_fig1.svg"
    png_path = f"{OUT_DIR}/finding6_abce1_and_pth_fig1.png"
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
    build_finding6_svg()
