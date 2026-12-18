#!/usr/bin/env python3
"""Build Anthropic Claude-Conjectures-style editorial_v2 Figure 1 for Finding 4:
Hypusine-Free Archaeal aIF5A (2000x1450 @ 300 DPI PNG + native SVG)."""
import os
import subprocess
from xml.sax.saxutils import escape
from PIL import Image

OUT_DIR = "/home/fred/ncaa_screen/github_release/editorial_v2"
os.makedirs(OUT_DIR, exist_ok=True)

# Strict Anthropic Warm Archival Palette (ONLY 2 semantic colors + warm neutrals)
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

def build_finding4_svg():
    W, H = 2000, 1450
    p = []
    add = p.append

    add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{STONE_DARK}"/>
    </marker>
    <marker id="arr-slate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{SLATE}"/>
    </marker>
    <marker id="arr-terra" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="{TERRA}"/>
    </marker>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>''')

    # Outer parchment canvas & inner hairline figure card
    add(f'  <rect x="0" y="0" width="{W}" height="{H}" fill="{BG_OUTER}"/>')
    add(f'  <rect x="34" y="30" width="{W-68}" height="{H-60}" rx="10" fill="{BG_CARD}" stroke="{BORDER_CRD}" stroke-width="1.5"/>')

    # =========================================================================
    # PANEL A (Top ~51%): Mechanism Schematic — Normal vs 3 DPANN Phyla
    # =========================================================================
    add(f'  <text x="72" y="82" class="sans" font-size="25" font-weight="700" fill="{INK}">a</text>')
    add(f'  <text x="98" y="82" class="sans" font-size="23" font-weight="500" fill="{INK}">Three archaeal phyla delete the hypusine enzyme and replace Lys51 with unmodified Arg51</text>')

    # Anthropic-style seen (solid) vs proposed (dashed) legend top-right
    add(f'  <rect x="1690" y="64" width="22" height="16" rx="3" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6"/>')
    add(f'  <text x="1720" y="78" class="sans" font-size="17" fill="{MUTED}">seen</text>')
    add(f'  <rect x="1784" y="64" width="22" height="16" rx="3" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6" stroke-dasharray="4,3"/>')
    add(f'  <text x="1814" y="78" class="sans" font-size="17" fill="{MUTED}">proposed</text>')

    # Vertical hairline separating Normal (left) vs Exception (right)
    add(f'  <line x1="1000" y1="118" x2="1000" y2="742" stroke="{RULE}" stroke-width="1.5"/>')

    # --- LEFT SIDE: Most archaea & eukaryotes (Slate Blue) ---
    # Micro cell icon + header
    add(f'  <g transform="translate(415, 134)">')
    add(f'    <ellipse cx="0" cy="0" rx="22" ry="12" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.6" transform="rotate(-18)"/>')
    add(f'    <circle cx="-5" cy="-1" r="3" fill="{SLATE}"/>')
    add(f'    <text x="34" y="7" class="sans" font-size="21" font-weight="600" fill="{SLATE_DARK}">Most archaea and eukaryotes</text>')
    add(f'  </g>')

    # Left-margin row labels (like Anthropic's Genome / mRNA / Protein)
    add(f'  <text x="72" y="218" class="sans" font-size="18" fill="{MUTED}">Genome</text>')
    add(f'  <text x="72" y="455" class="sans" font-size="18" fill="{MUTED}">Ribosome</text>')
    add(f'  <text x="72" y="478" class="sans" font-size="18" fill="{MUTED}">pocket</text>')
    add(f'  <text x="72" y="692" class="sans" font-size="18" fill="{MUTED}">Proteome</text>')

    # Row 1 Left: Operon DS -> aIF5A (seen, solid)
    add(f'  <line x1="200" y1="212" x2="920" y2="212" stroke="{AXIS}" stroke-width="2.5"/>')
    add(f'  <rect x="260" y="188" width="230" height="48" rx="6" fill="{SLATE}" stroke="{SLATE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="375" y="218" text-anchor="middle" class="sans" font-size="18" font-weight="600" fill="#FFFFFF">DS gene (hypusine)</text>')
    add(f'  <rect x="530" y="188" width="265" height="48" rx="6" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.6"/>')
    add(f'  <text x="662" y="218" text-anchor="middle" class="sans" font-size="18" font-weight="600" fill="{SLATE_DARK}">aIF5A gene (Lys51)</text>')

    # DS enzyme arrow down to modification (routed cleanly without touching "Hypusine arm" label)
    add(f'  <line x1="355" y1="238" x2="355" y2="284" stroke="{SLATE}" stroke-width="1.8" marker-end="url(#arr-slate)"/>')
    add(f'  <rect x="275" y="290" width="160" height="38" rx="19" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.5"/>')
    add(f'  <text x="355" y="315" text-anchor="middle" class="sans" font-size="16" font-weight="600" fill="{SLATE_DARK}">DS enzyme</text>')
    add(f'  <path d="M 435 309 Q 478 309 536 382" fill="none" stroke="{SLATE}" stroke-width="1.6" marker-end="url(#arr-slate)"/>')
    add(f'  <text x="456" y="295" class="sans" font-size="15" fill="{SLATE_DARK}">modifies Lys51</text>')

    # Row 2 Left: Ribosome Pocket Schematic (Normal Hypusine 9.5 A)
    # Soft ribosome wall arc on left (25S rRNA A2439)
    add(f'  <path d="M 275 390 Q 320 440 305 515 L 235 515 Q 250 440 215 390 Z" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="262" y="457" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{INK}">25S</text>')
    add(f'  <text x="262" y="477" text-anchor="middle" class="sans" font-size="15" fill="{STONE_DARK}">rRNA</text>')
    add(f'  <text x="262" y="537" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">A2439</text>')

    # P-site tRNA CCA-end on right
    add(f'  <rect x="750" y="375" width="128" height="132" rx="14" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="814" y="430" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{INK}">P-site tRNA</text>')
    add(f'  <text x="814" y="455" text-anchor="middle" class="sans" font-size="15" fill="{STONE_DARK}">C75 · A76</text>')
    add(f'  <text x="814" y="480" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">CCA end</text>')

    # aIF5A hairpin body rising from bottom
    add(f'  <path d="M 520 608 L 520 520 Q 520 478 568 478 Q 616 478 616 520 L 616 608 Z" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.8"/>')
    add(f'  <text x="568" y="558" text-anchor="middle" class="sans" font-size="18" font-weight="700" fill="{SLATE_DARK}">aIF5A</text>')
    add(f'  <text x="568" y="581" text-anchor="middle" class="sans" font-size="15" fill="{SLATE_DARK}">active loop</text>')

    # Extended 9.5 A Hypusine arm (solid = seen in PDB 5GAK)
    add(f'  <line x1="568" y1="478" x2="568" y2="398" stroke="{SLATE}" stroke-width="6" stroke-linecap="round"/>')
    add(f'  <circle cx="568" cy="398" r="19" fill="{SLATE}" stroke="{SLATE_DARK}" stroke-width="1.6"/>')
    add(f'  <text x="568" y="403" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="#FFFFFF">Hpu</text>')
    # Solid H-bond contacts (seen in PDB 5GAK)
    add(f'  <line x1="548" y1="402" x2="314" y2="429" stroke="{SLATE}" stroke-width="2.2"/>')
    add(f'  <line x1="588" y1="402" x2="748" y2="422" stroke="{SLATE}" stroke-width="2.2"/>')
    add(f'  <text x="424" y="403" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{SLATE_DARK}">3.0 Å</text>')
    add(f'  <text x="670" y="400" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{SLATE_DARK}">2.7 Å</text>')
    add(f'  <text x="620" y="362" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{SLATE_DARK}">Hypusine arm (9.5 Å)</text>')

    # Row 3 Left: Proteome outcome (PPP translated smoothly)
    bx_l = 290
    for k in range(11):
        cx = bx_l + k * 46
        is_ppp = k in (4, 5, 6)
        fill_c = SLATE_SOFT if is_ppp else STONE
        strk_c = SLATE if is_ppp else STONE_DARK
        add(f'  <circle cx="{cx}" cy="686" r="17" fill="{fill_c}" stroke="{strk_c}" stroke-width="1.5"/>')
        if is_ppp:
            add(f'  <text x="{cx}" y="692" text-anchor="middle" class="sans" font-size="15" font-weight="700" fill="{SLATE_DARK}">P</text>')
    add(f'  <text x="520" y="728" text-anchor="middle" class="sans" font-size="16" fill="{MUTED}">Poly-proline tracts (PPP) rescued efficiently (1.5% of proteins)</text>')

    # --- RIGHT SIDE: 3 DPANN archaeal phyla (Terracotta) ---
    add(f'  <g transform="translate(1335, 134)">')
    add(f'    <ellipse cx="0" cy="0" rx="22" ry="12" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.6" transform="rotate(-18)"/>')
    add(f'    <circle cx="-5" cy="-1" r="3" fill="{TERRA}"/>')
    add(f'    <text x="34" y="7" class="sans" font-size="21" font-weight="600" fill="{TERRA_DARK}">Three DPANN archaeal phyla</text>')
    add(f'  </g>')

    # Row 1 Right: DS surgically deleted (dashed box with terracotta X!) + aIF5A Arg51 (solid = seen)
    add(f'  <line x1="1065" y1="212" x2="1910" y2="212" stroke="{AXIS}" stroke-width="2.5"/>')
    add(f'  <rect x="1115" y="188" width="235" height="48" rx="6" fill="{BG_CARD}" stroke="{STONE_DARK}" stroke-width="1.6" stroke-dasharray="5,4"/>')
    # Small square with terracotta X inside
    add(f'  <rect x="1132" y="201" width="22" height="22" rx="3" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.4"/>')
    add(f'  <path d="M 1138 207 L 1148 217 M 1148 207 L 1138 217" stroke="{TERRA_DARK}" stroke-width="2.0" stroke-linecap="round"/>')
    add(f'  <text x="1166" y="218" class="sans" font-size="18" fill="{STONE_DARK}">DS not found</text>')

    add(f'  <rect x="1395" y="188" width="320" height="48" rx="6" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="1555" y="218" text-anchor="middle" class="sans" font-size="18" font-weight="600" fill="#FFFFFF">aIF5A (Lys51 → Arg51)</text>')
    add(f'  <text x="1555" y="260" text-anchor="middle" class="sans" font-size="15" fill="{TERRA_DARK}">24/24 Arg51 · 13/13 Gly50 → Ser50 · 0/37 EarP</text>')

    # Row 2 Right: Ribosome Pocket Schematic (Unmodified Arg51 6.9 A — proposed dashed bridge)
    add(f'  <path d="M 1175 385 Q 1220 435 1205 510 L 1135 510 Q 1150 435 1115 385 Z" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="1162" y="452" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{INK}">25S</text>')
    add(f'  <text x="1162" y="472" text-anchor="middle" class="sans" font-size="15" fill="{STONE_DARK}">rRNA</text>')
    add(f'  <text x="1162" y="532" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">A2439 · G2599</text>')

    add(f'  <rect x="1670" y="370" width="128" height="132" rx="14" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="1734" y="425" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{INK}">P-site tRNA</text>')
    add(f'  <text x="1734" y="450" text-anchor="middle" class="sans" font-size="15" fill="{STONE_DARK}">C75 · A76</text>')
    add(f'  <text x="1734" y="475" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">CCA end</text>')

    # aIF5A hairpin (terracotta, solid = seen)
    add(f'  <path d="M 1420 605 L 1420 518 Q 1420 475 1468 475 Q 1516 475 1516 518 L 1516 605 Z" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.8"/>')
    add(f'  <text x="1468" y="555" text-anchor="middle" class="sans" font-size="18" font-weight="700" fill="{TERRA_DARK}">aIF5A</text>')
    add(f'  <text x="1468" y="578" text-anchor="middle" class="sans" font-size="15" fill="{TERRA_DARK}">unmodified</text>')

    # Shorter unmodified Arg51 arm (6.9 A, solid residue, dashed proposed bridge!)
    add(f'  <line x1="1468" y1="478" x2="1468" y2="418" stroke="{TERRA}" stroke-width="6" stroke-linecap="round"/>')
    add(f'  <circle cx="1468" cy="418" r="19" fill="{TERRA_SOFT}" stroke="{TERRA}" stroke-width="1.8" stroke-dasharray="4,3"/>')
    add(f'  <text x="1468" y="423" text-anchor="middle" class="sans" font-size="13" font-weight="700" fill="{TERRA_DARK}">Arg</text>')
    # Proposed dashed contacts bridging BOTH anchors
    add(f'  <line x1="1448" y1="420" x2="1214" y2="434" stroke="{TERRA}" stroke-width="2.2" stroke-dasharray="6,4"/>')
    add(f'  <line x1="1488" y1="420" x2="1668" y2="426" stroke="{TERRA}" stroke-width="2.2" stroke-dasharray="6,4"/>')
    add(f'  <text x="1332" y="410" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{TERRA_DARK}">3.1–3.5 Å</text>')
    add(f'  <text x="1576" y="408" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{TERRA_DARK}">2.8–3.0 Å</text>')
    add(f'  <text x="1468" y="365" text-anchor="middle" class="sans" font-size="17" font-weight="600" fill="{TERRA_DARK}">Unmodified Arg51 (6.9 Å)</text>')
    add(f'  <text x="1468" y="388" text-anchor="middle" class="sans" font-size="15" fill="{MUTED}">directly bridges both anchors (proposed)</text>')

    # Subtle Ser50 secondary rRNA grip annotation on left flank of loop
    add(f'  <path d="M 1420 510 Q 1315 510 1212 490" fill="none" stroke="{TERRA}" stroke-width="1.6" stroke-dasharray="5,4"/>')
    add(f'  <text x="1318" y="544" text-anchor="middle" class="sans" font-size="14" fill="{TERRA_DARK}">Ser50 variant: 2.7 Å</text>')
    add(f'  <text x="1318" y="562" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">rRNA anchor (f__QMZS01)</text>')

    # Row 3 Right: Proteome outcome (PPP purged 2.8x, solid = seen)
    bx_r = 1230
    for k in range(11):
        cx = bx_r + k * 46
        is_purged = k in (4, 5, 6)
        if is_purged:
            add(f'  <circle cx="{cx}" cy="686" r="17" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.6" stroke-dasharray="4,3"/>')
            add(f'  <text x="{cx}" y="691" text-anchor="middle" class="sans" font-size="14" fill="{TERRA}">×</text>')
        else:
            add(f'  <circle cx="{cx}" cy="686" r="17" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.5"/>')
    add(f'  <text x="1468" y="728" text-anchor="middle" class="sans" font-size="16" fill="{TERRA_DARK}">Proteomes purge triple-prolines 2.8× (0.5% of proteins)</text>')

    # Horizontal divider between Panel a and Panels b & c
    add(f'  <line x1="68" y1="766" x2="{W-68}" y2="766" stroke="{RULE}" stroke-width="1.5"/>')

    # =========================================================================
    # PANEL B (Bottom-Left): Real Active-Loop Alignment + Operon Deletion Strip
    # =========================================================================
    add(f'  <text x="72" y="814" class="sans" font-size="25" font-weight="700" fill="{INK}">b</text>')
    add(f'  <text x="98" y="814" class="sans" font-size="22" font-weight="500" fill="{INK}">Active-loop sequences and loss of the adjacent DS gene</text>')

    # 10 verified rows (12-aa focused window around positions 45..56; index 5 = Gly50, index 6 = Lys51)
    rows_b = [
        ("Human eIF5A",       "Eukarya",           "TSKTGKHGHAKV", "DS+", "WT"),
        ("Yeast eIF5A",       "Eukarya",           "TSKTGKHGHAKV", "DS+", "WT"),
        ("Saccharolobus",     "Thermoproteota",    "KAKTGKHGSAKA", "DS+", "WT"),
        ("Sister f__QMZP01",  "Aenigmatarch.",     "KSKPGKHGSAKA", "DS+", "WT"),
        ("f__DTGL01",         "Iainarchaeota",     "KSAPGRHGSAKV", "DS−", "KR"),
        ("g__JAFCFP01",       "Iainarchaeota",     "KSKAGRHGSTKA", "DS−", "KR"),
        ("g__JAHIRU01",       "Aenigmatarch.",     "ISKTGRHGHAKA", "DS−", "KR"),
        ("f__CAYHUI01",       "Nanobdellota",      "KSSTGRHGHAKY", "DS−", "KR"),
        ("g__ARS1285",        "Nanobdellota",      "ISKTGRHGHSKC", "DS−", "KR"),
        ("f__QMZS01",         "34/34 raw reads",   "KRKTSKHGEAKA", "DS−", "GS"),
    ]

    msa_x = 456
    cw = 38
    ch = 28
    cg = 4
    step_x = cw + cg
    ry0 = 876
    rstep = 34

    # Column header markers
    x_pos50 = msa_x + 4 * step_x + cw / 2
    x_pos51 = msa_x + 5 * step_x + cw / 2
    add(f'  <text x="76" y="858" class="sans" font-size="15" font-weight="600" fill="{MUTED}">Lineage</text>')
    add(f'  <text x="{x_pos50}" y="858" text-anchor="middle" class="sans" font-size="14" font-weight="700" fill="{TERRA_DARK}">G50</text>')
    add(f'  <text x="{x_pos51}" y="858" text-anchor="middle" class="sans" font-size="14" font-weight="700" fill="{INK}">K51</text>')
    add(f'  <text x="1020" y="858" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="{MUTED}">DS</text>')

    # Subtle column outline for pos 51 (index 5)
    c51_x = msa_x + 5 * step_x - 3
    add(f'  <rect x="{c51_x}" y="{ry0 - 5}" width="{cw + 6}" height="{len(rows_b)*rstep + 4}" rx="5" fill="none" stroke="{AXIS}" stroke-width="1.2" stroke-dasharray="3,2"/>')

    for i, (org, sub, seq, ds, grp) in enumerate(rows_b):
        y = ry0 + i * rstep
        if i == 4:
            add(f'  <line x1="76" y1="{y - 4}" x2="1095" y2="{y - 4}" stroke="{RULE}" stroke-width="1.5"/>')
        elif i == 9:
            add(f'  <line x1="76" y1="{y - 4}" x2="1095" y2="{y - 4}" stroke="{RULE}" stroke-width="1.2" stroke-dasharray="4,3"/>')

        name_col = SLATE_DARK if grp == "WT" else TERRA_DARK
        add(f'  <text x="76" y="{y + 20}" class="sans" font-size="15" font-weight="600" fill="{name_col}">{esc(org)}</text>')
        add(f'  <text x="256" y="{y + 20}" class="sans" font-size="14" fill="{MUTED}">{esc(sub)}</text>')

        for c, aa in enumerate(seq):
            tx = msa_x + c * step_x
            if c == 5:  # position 51 (K vs R)
                if aa == "K":
                    bg, fg = SLATE, "#FFFFFF"
                else:
                    bg, fg = TERRA, "#FFFFFF"
            elif c == 4 and aa == "S":  # Gly50 -> Ser50
                bg, fg = TERRA_SOFT, TERRA_DARK
            else:
                bg, fg = STONE_SOFT, STONE_DARK
            add(f'  <rect x="{tx}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="{bg}"/>')
            add(f'  <text x="{tx + cw/2}" y="{y + 20}" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="{fg}">{aa}</text>')

        # DS status on right
        if ds == "DS+":
            add(f'  <rect x="984" y="{y + 1}" width="72" height="{ch - 2}" rx="4" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.2"/>')
            add(f'  <text x="1020" y="{y + 19}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{SLATE_DARK}">DS+</text>')
        else:
            add(f'  <rect x="984" y="{y + 1}" width="72" height="{ch - 2}" rx="4" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.2" stroke-dasharray="3,2"/>')
            add(f'  <text x="1020" y="{y + 19}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{TERRA_DARK}">DS−</text>')

    # Compact right-side counts inside Panel b
    add(f'  <line x1="1068" y1="{ry0 + 4*rstep + 4}" x2="1076" y2="{ry0 + 4*rstep + 4}" stroke="{TERRA}" stroke-width="1.5"/>')
    add(f'  <line x1="1076" y1="{ry0 + 4*rstep + 4}" x2="1076" y2="{ry0 + 9*rstep - 10}" stroke="{TERRA}" stroke-width="1.5"/>')
    add(f'  <line x1="1068" y1="{ry0 + 9*rstep - 10}" x2="1076" y2="{ry0 + 9*rstep - 10}" stroke="{TERRA}" stroke-width="1.5"/>')
    add(f'  <text x="1086" y="{ry0 + 6.3*rstep}" class="sans" font-size="15" font-weight="700" fill="{TERRA_DARK}">24/24</text>')
    add(f'  <text x="1086" y="{ry0 + 6.9*rstep}" class="sans" font-size="13" fill="{MUTED}">3 phyla</text>')
    add(f'  <text x="1086" y="{ry0 + 9.6*rstep}" class="sans" font-size="15" font-weight="700" fill="{TERRA_DARK}">13/13</text>')

    # Operon excision strip directly below MSA (y = 1236 .. 1384)
    add(f'  <rect x="76" y="1238" width="1065" height="142" rx="8" fill="{STONE_SOFT}" stroke="{RULE}" stroke-width="1.2"/>')
    add(f'  <text x="98" y="1264" class="sans" font-size="15" font-weight="600" fill="{INK}">Operon comparison at the aIF5A locus</text>')

    # Operon Row 1: DS+ sister
    oy1 = 1300
    add(f'  <text x="98" y="{oy1 + 5}" class="sans" font-size="15" font-weight="600" fill="{SLATE_DARK}">DS+ sisters</text>')
    add(f'  <line x1="250" y1="{oy1}" x2="1115" y2="{oy1}" stroke="{AXIS}" stroke-width="2"/>')
    add(f'  <rect x="275" y="{oy1 - 15}" width="130" height="30" rx="5" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.2"/>')
    add(f'  <text x="340" y="{oy1 + 5}" text-anchor="middle" class="sans" font-size="14" fill="{STONE_DARK}">Flanking gene</text>')
    add(f'  <rect x="440" y="{oy1 - 16}" width="225" height="32" rx="5" fill="{SLATE}" stroke="{SLATE_DARK}" stroke-width="1.3"/>')
    add(f'  <text x="552" y="{oy1 + 5}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="#FFFFFF">DS (hypusine synthase)</text>')
    add(f'  <rect x="700" y="{oy1 - 16}" width="215" height="32" rx="5" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.3"/>')
    add(f'  <text x="807" y="{oy1 + 5}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{SLATE_DARK}">aIF5A (PGKHG · Lys51)</text>')
    add(f'  <rect x="950" y="{oy1 - 15}" width="130" height="30" rx="5" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.2"/>')
    add(f'  <text x="1015" y="{oy1 + 5}" text-anchor="middle" class="sans" font-size="14" fill="{STONE_DARK}">Flanking gene</text>')

    # Operon Row 2: Arg51 archaea
    oy2 = 1350
    add(f'  <text x="98" y="{oy2 + 5}" class="sans" font-size="15" font-weight="600" fill="{TERRA_DARK}">Arg51 archaea</text>')
    add(f'  <line x1="250" y1="{oy2}" x2="1115" y2="{oy2}" stroke="{AXIS}" stroke-width="2"/>')
    add(f'  <rect x="275" y="{oy2 - 15}" width="130" height="30" rx="5" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.2"/>')
    add(f'  <text x="340" y="{oy2 + 5}" text-anchor="middle" class="sans" font-size="14" fill="{STONE_DARK}">Flanking gene</text>')
    add(f'  <rect x="440" y="{oy2 - 16}" width="225" height="32" rx="5" fill="{BG_CARD}" stroke="{TERRA}" stroke-width="1.4" stroke-dasharray="4,3"/>')
    add(f'  <text x="552" y="{oy2 + 5}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{TERRA_DARK}">×  DS deleted (no EarP)</text>')
    add(f'  <rect x="700" y="{oy2 - 16}" width="215" height="32" rx="5" fill="{TERRA}" stroke="{TERRA_DARK}" stroke-width="1.3"/>')
    add(f'  <text x="807" y="{oy2 + 5}" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="#FFFFFF">aIF5A (xGRHG · Arg51)</text>')
    add(f'  <rect x="950" y="{oy2 - 15}" width="130" height="30" rx="5" fill="{STONE}" stroke="{STONE_DARK}" stroke-width="1.2"/>')
    add(f'  <text x="1015" y="{oy2 + 5}" text-anchor="middle" class="sans" font-size="14" fill="{STONE_DARK}">Flanking gene</text>')

    # =========================================================================
    # PANEL C (Bottom-Right): Sidechain Reach & Proteome PPP Control Charts
    # =========================================================================
    cx0 = 1190
    add(f'  <text x="{cx0}" y="814" class="sans" font-size="25" font-weight="700" fill="{INK}">c</text>')
    add(f'  <text x="{cx0 + 26}" y="814" class="sans" font-size="22" font-weight="500" fill="{INK}">Sidechain reach in PDB 5GAK and proteome PPP loss</text>')

    # --- Top Bar Chart: Sidechain Reach (A) ---
    ax1_x = 1410
    ax1_w = 430  # 0 .. 10 A => 43 px per A
    ax1_y = 876
    add(f'  <text x="{cx0}" y="858" class="sans" font-size="16" font-weight="600" fill="{INK}">Max reach from Cα in the ribosome (Å)</text>')

    bars_top = [
        ("Hypusine", "control", 9.5, SLATE, SLATE_DARK, False, "9.5 Å · bridges both"),
        ("Arg51", "unmodified", 7.1, TERRA, TERRA_DARK, False, "7.1 Å · 21 bridging poses"),
        ("Lys51", "unmodified", 6.3, STONE, STONE_DARK, True,  "6.3 Å · 0 of 3,448 poses"),
    ]
    # Vertical dashed minimum bridge reach line at 6.8 A
    x_thresh = ax1_x + 6.8 * (ax1_w / 10.0)
    add(f'  <line x1="{x_thresh}" y1="{ax1_y - 6}" x2="{x_thresh}" y2="{ax1_y + 162}" stroke="{AXIS}" stroke-width="1.4" stroke-dasharray="4,3"/>')
    add(f'  <text x="{x_thresh + 6}" y="{ax1_y + 154}" class="sans" font-size="13" fill="{MUTED}">min bridge (6.8 Å)</text>')

    for idx, (lbl, sub, val, fill, strk, is_dash, ann) in enumerate(bars_top):
        by = ax1_y + idx * 50 + 6
        bw = val * (ax1_w / 10.0)
        add(f'  <text x="{ax1_x - 14}" y="{by + 16}" text-anchor="end" class="sans" font-size="16" font-weight="600" fill="{INK}">{lbl}</text>')
        add(f'  <text x="{ax1_x - 14}" y="{by + 33}" text-anchor="end" class="sans" font-size="13" fill="{MUTED}">{sub}</text>')
        dash_attr = ' stroke-dasharray="5,3"' if is_dash else ''
        add(f'  <rect x="{ax1_x}" y="{by + 2}" width="{bw:.1f}" height="32" rx="3" fill="{fill}" stroke="{strk}" stroke-width="1.4"{dash_attr}/>')
        # Put short clean value text cleanly after bar (or inside if long)
        if val > 8.0:
            add(f'  <text x="{ax1_x + 12}" y="{by + 23}" class="sans" font-size="14" font-weight="600" fill="#FFFFFF">{ann}</text>')
        elif val > 6.6:
            add(f'  <text x="{ax1_x + 12}" y="{by + 23}" class="sans" font-size="14" font-weight="600" fill="#FFFFFF">{ann}</text>')
        else:
            add(f'  <text x="{ax1_x + 12}" y="{by + 23}" class="sans" font-size="14" font-weight="600" fill="{STONE_DARK}">{ann}</text>')

    # Axes for top bar chart
    ax1_bot = ax1_y + 164
    add(f'  <line x1="{ax1_x}" y1="{ax1_y - 4}" x2="{ax1_x}" y2="{ax1_bot}" stroke="{AXIS}" stroke-width="1.4"/>')
    add(f'  <line x1="{ax1_x}" y1="{ax1_bot}" x2="{ax1_x + ax1_w}" y2="{ax1_bot}" stroke="{AXIS}" stroke-width="1.4"/>')
    for t in (0, 2, 4, 6, 8, 10):
        tx = ax1_x + t * (ax1_w / 10.0)
        add(f'  <line x1="{tx}" y1="{ax1_bot}" x2="{tx}" y2="{ax1_bot + 6}" stroke="{AXIS}" stroke-width="1.3"/>')
        add(f'  <text x="{tx}" y="{ax1_bot + 22}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">{t}</text>')
    add(f'  <text x="{ax1_x + ax1_w/2}" y="{ax1_bot + 44}" text-anchor="middle" class="sans" font-size="15" fill="{MUTED}">Reach from Cα (Å)</text>')

    # --- Bottom Bar Chart: Proteome % proteins with PPP ---
    ax2_x = 1410
    ax2_w = 430  # 0 .. 2.0 % => 215 px per 1%
    ax2_y = 1148
    add(f'  <text x="{cx0}" y="1130" class="sans" font-size="16" font-weight="600" fill="{INK}">Proteins containing triple-proline motifs (%)</text>')

    bars_bot = [
        ("DS+ sisters",           "control (n = 11)",       1.47, SLATE, SLATE_DARK, "1.5%"),
        ("Methanonatronarch.",    "DS−, Lys51 (n = 3)",     0.66, STONE, TERRA,      "0.7% · 9–10 sites/genome"),
        ("Arg51 archaea",         "3 DPANN phyla (n = 9)",  0.53, TERRA, TERRA_DARK, "0.5% · 2.8× fewer PPP"),
    ]
    for idx, (lbl, sub, val, fill, strk, ann) in enumerate(bars_bot):
        by = ax2_y + idx * 52 + 6
        bw = val * (ax2_w / 2.0)
        add(f'  <text x="{ax2_x - 14}" y="{by + 16}" text-anchor="end" class="sans" font-size="16" font-weight="600" fill="{INK}">{lbl}</text>')
        add(f'  <text x="{ax2_x - 14}" y="{by + 33}" text-anchor="end" class="sans" font-size="13" fill="{MUTED}">{sub}</text>')
        add(f'  <rect x="{ax2_x}" y="{by + 2}" width="{bw:.1f}" height="32" rx="3" fill="{fill}" stroke="{strk}" stroke-width="1.4"/>')
        add(f'  <text x="{ax2_x + bw + 12:.1f}" y="{by + 23}" class="sans" font-size="15" font-weight="600" fill="{strk}">{ann}</text>')

    ax2_bot = ax2_y + 168
    add(f'  <line x1="{ax2_x}" y1="{ax2_y - 4}" x2="{ax2_x}" y2="{ax2_bot}" stroke="{AXIS}" stroke-width="1.4"/>')
    add(f'  <line x1="{ax2_x}" y1="{ax2_bot}" x2="{ax2_x + ax2_w}" y2="{ax2_bot}" stroke="{AXIS}" stroke-width="1.4"/>')
    for t in (0.0, 0.5, 1.0, 1.5, 2.0):
        tx = ax2_x + t * (ax2_w / 2.0)
        add(f'  <line x1="{tx}" y1="{ax2_bot}" x2="{tx}" y2="{ax2_bot + 6}" stroke="{AXIS}" stroke-width="1.3"/>')
        lbl_t = f"{t:.1f}" if t % 1 else f"{int(t)}"
        add(f'  <text x="{tx}" y="{ax2_bot + 22}" text-anchor="middle" class="sans" font-size="14" fill="{MUTED}">{lbl_t}%</text>')
    add(f'  <text x="{ax2_x + ax2_w/2}" y="{ax2_bot + 44}" text-anchor="middle" class="sans" font-size="15" fill="{MUTED}">Median proteins with PPP per genome</text>')

    add('</svg>')
    svg_path = f"{OUT_DIR}/finding4_hypusine_free_aif5a_fig1.svg"
    png_path = f"{OUT_DIR}/finding4_hypusine_free_aif5a_fig1.png"
    with open(svg_path, "w") as f:
        f.write("\n".join(p))
    subprocess.run([
        "inkscape", svg_path,
        "--export-type=png",
        f"--export-filename={png_path}",
        "--export-width=2000", "--export-height=1450"
    ], check=True)
    # Tag exact 300 DPI metadata
    im = Image.open(png_path)
    im.save(png_path, dpi=(300, 300))
    print("Built:", svg_path, png_path, im.size)

if __name__ == "__main__":
    build_finding4_svg()
