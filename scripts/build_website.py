#!/home/fred/ncaa_screen/venv/bin/python3
"""
Builds the self-contained, GitHub-Pages-ready static HTML website in
/home/fred/ncaa_screen/github_release/docs/ modeled on Anthropic's
Claude Conjectures editorial layout and visual restraint.
"""
from __future__ import annotations
import html, os, re, shutil
from pathlib import Path

ROOT = Path("/home/fred/ncaa_screen/github_release")
ED_DIR = ROOT / "editorial_v2"
TBL_DIR = ROOT / "tables"
DOCS = ROOT / "docs"
ASSETS_FIG = DOCS / "assets" / "figures"
ASSETS_TBL = DOCS / "assets" / "tables"

FINDINGS = [
    {
        "num": 1,
        "roman": "I",
        "slug": "finding-1.html",
        "md": "finding1_non_ggq_arf1.md",
        "thread": "finding1_thread.md",
        "fig_png": "finding1_non_ggq_arf1_fig1.png",
        "fig_svg": "finding1_non_ggq_arf1_fig1.svg",
        "csvs": [("thread1_non_ggq_arf1.csv", "281 sole-copy non-GGQ archaeal aRF1 entries")],
        "short_hook": "Every known cell finishes building a protein using a release factor carrying the exact three-letter motif GGQ to cut the chain free. We found 278 single-copy archaea across eight lineages—including a cultured 82 °C hot-spring microbe—that replace GGQ with bulky residues and move the catalytic glutamine two positions down the chain.",
        "topics": ["Release factors", "Archaea", "Protein structure", "Inteins"],
        "methods": [
            ("Datasets", "10,122 GTDB R232 archaeal proteomes; raw paired-end Illumina reads SRR17771679 (Zestosphaera tikiterensis NZ3); PDB 6D90 (3.20 Å) and 6XA1 (2.80 Å)."),
            ("Screening", "Profile-HMM search (pyhmmer, Pfam eRF1_1 + eRF1_2) extracting the GGQ catalytic loop and intein insertions (>=80 aa) across all archaeal proteomes."),
            ("Adversarial controls", "Removed 496 aVLRF-1 rescue paralogs (Burroughs & Aravind, 2019); verified zero backup GGQ copies via six-frame genomic TBLASTN; verified GGW codon on 5/5 bidirectional Q38 Illumina reads; confirmed canonical 23S PTC and zero stop-codon readthrough."),
            ("3D modeling", "All-atom rotamer sweeps on PDB 6D90/6XA1 (1,226 clash-free poses, 3.0 Å H-bond to A2602) plus 5-seed de novo Boltz-2 folding across 4 aRF1+PTC complexes (Domain N 0.54–0.82 Å RMSD vs PDB 3VMF; native GGWSQ tracks basal GGQSQ loop within 1.13–1.86 Å vs GGWSA reversion drift 2.90 Å)."),
            ("Overlap audit", "0 of 270 overlap with Anthropic Claude Conjectures Catalog I (Dec 2026); cleanly separated from paralogous aVLRF-1 (Burroughs & Aravind, 2019)."),
        ],
    },
    {
        "num": 2,
        "roman": "II",
        "slug": "finding-2.html",
        "md": "finding2_phage_counterdefense.md",
        "thread": "finding2_thread.md",
        "fig_png": "finding2_phage_counterdefense_fig1.png",
        "fig_svg": "finding2_phage_counterdefense_fig1.svg",
        "fig2_png": "finding2_phage_counterdefense_fig2_3d.png",
        "fig2_caption": "De novo 5-seed Boltz-2 co-folding confirms that phage `bL12` decoys dock the exact host `bL12` pocket on `Retron-Eco9`. **a**, Superposed complexes on `Retron-Eco9` (`NAD+` in amber) showing WT *E. coli* `bL12` CTD (slate, `Eco9↔B ipTM = 0.720`), *Ralstonia* free phage `bL12` (sage, `0.580`), and *Pseudomonas* phage Kremar `RF-1(GGM)–bL12` (terracotta, `0.533`) converging onto the identical acidic/aromatic pocket (`Met1–Gln11` / `Ser223–Gln238`). **b**, Zoom-in on the `Retron-Eco9` ↔ Kremar `RF-1(GGM)–bL12` interface reproducing all four host salt bridges (`Asp3–K97/R100`, `Glu226/Asp235–K111`, `2.5–3.1 Å`) plus a fifth linker salt bridge (`Lys315–Glu71`, `3.3 Å`). **c**, Five-seed `Eco9↔B pair ipTM` and inter-chain salt-bridge counts across all tested partners (including the `6-Ala` control with `0` salt bridges and the weak *Erwinia* `RIIB` tail).",
        "csvs": [("thread2_viral_bl12_chimeras.csv", "45 viral bL12 chimeras & anchor-free heads")],
        "short_hook": "Bacteria stop viral infections by sabotaging their own protein factories—tagging release factors or locking ribosomes into dormant pairs. Across 15,263 viral genomes, phages build free-floating decoy targets mimicking that exact defense checkpoint, alongside 42 giant phages carrying a four-gene kit to keep host ribosomes running.",
        "topics": ["Phages", "Release factors", "Ribosome hibernation", "Bacteria"],
        "methods": [
            ("Datasets", "15,263 NCBI RefSeq viral genomes (722,823 proteins), including 904 jumbo phages (>=200 kb) and 1,996 large viruses (>=100 CDS)."),
            ("Screening", "291 translation-factor, ribosomal-protein, tRNA-ligase, and hibernation Pfam HMMs run with pyhmmer; domain architecture and active-site extraction across all 1,942 viral hits."),
            ("Adversarial controls", "Size-controlled jumbo-phage comparison (42 RaiA+ vs 862 RaiA- >=200 kb); purged false-positive viral RMF (capsid hairpins), viral Prp (prohead proteases), ssrA-flank SmpB, and prophage-boundary host captures."),
            ("De novo 3D modeling", "5-seed Boltz-2 co-folding of Retron-Eco9 + NAD+ with WT host bL12 CTD, 6-Ala negative control, Ralstonia free bL12, Kremar RF-1(GGM)–bL12, Kremar GGQ reversion, and Erwinia RIIB–bL12 tail (30 models)."),
            ("Context & synergy", "Directly complements Beck, May, Davis & Laub (Nov 2026 bioRxiv) showing Retron-Eco9 targets bL12 and RF1/RF2 at GGQ, and Anthropic Conjecture #68 (16S+bS21 phages)."),
            ("Overlap audit", "0 of 270 overlap with Anthropic Claude Conjectures Catalog I (Dec 2026)."),
        ],
    },
    {
        "num": 3,
        "roman": "III",
        "slug": "finding-3.html",
        "md": "finding3_acidophile_fibrillarin.md",
        "thread": "finding3_thread.md",
        "fig_png": "finding3_acidophile_fibrillarin_fig1.png",
        "fig_svg": "finding3_acidophile_fibrillarin_fig1.svg",
        "fig2_png": "finding3_acidophile_fibrillarin_fig2_3d.png",
        "fig2_caption": "Triple-control 5-component de novo co-folding (`Fibrillarin + Nop5 + guide RNA + target RNA + SAH`, `Boltz-2` + `Nucleo v1.0.4`) reveals epistatic active-site lock-in around `K–D–K–N`. **a**, Native *Sulfolobus* `3PLA` `K–D–K–H` control (`ipTM = 0.94`): `Boltz-2` locks catalytic `Lys182(NZ)` onto substrate `U4 O2'` (`2.93–3.12 Å`, `5/5` seeds, `His223 pLDDT 99.0`). **b**, Native hyperacidophile *Picrophilus* `K–D–K–N` (`ipTM = 0.91`): homologous `Lys166(NZ)` remains engaged with `U4 O2'` (`3.62–4.65 Å` `Boltz-2`; `2.35–2.71 Å` `Nucleo`, `Asn205 pLDDT 97.7`). **c**, Single-point `N223H` reversion in *Picrophilus*: forcing `His` back into the acidophile scaffold expels `Lys166(NZ)` to `8.14–8.60 Å` (`+4.33 Å` shift across `5/5` `Boltz-2` seeds; `+0.55 Å` outward shift in `Nucleo`). **d**, Per-seed `Lys(NZ) → U4 O2'` distances across all `25` models (`Boltz-2` and `Nucleo`).",
        "csvs": [("thread3_acidophile_fibrillarin.csv", "97 Thermoplasmataceae Fibrillarin entries & RefSeq controls")],
        "short_hook": "Microbes living in near-battery-acid springs keep an unusually acidic cell interior (pH 4.6), flipping the electric charge on histidine. Across 8,129 archaea, 58 of 59 exceptions to an essential RNA-modifying enzyme's active site occur inside these hyperacidophiles—swapping charged histidine for permanently neutral amino acids.",
        "topics": ["RNA modification", "Archaea", "Protein structure"],
        "methods": [
            ("Datasets", "10,122 GTDB R232 archaeal proteomes (8,129 true Fibrillarins); 6 cultured hyperacidophile RefSeq genomes; PDB 3PLA (2.95 Å, Sulfolobus box C/D RNP + RNA + SAH)."),
            ("Screening", "Pfam Fibrillarin, Nop5, L7Ae, and FtsJ/RlmE profiles across all archaea; full four-residue catalytic-tetrad (K60–D153–K182–H223) extraction."),
            ("Adversarial controls", "Filtered out divergent Class-I methyltransferase cross-hits; contrasted 59/59 crown hyperacidophiles against 32/32 basal moderate-acidophile Thermoplasmataceae; verified box C/D deletion via six-frame TBLASTN and contrasted against Nanoarchaeum equitans (Randau, 2012)."),
            ("3D modeling", "Dunbrack rotamer sweeps on PDB 3PLA plus triple-control 5-component de novo co-folding (Boltz-2 15 models + Nucleo v1.0.4 10 models, ipTM 0.89–0.96) contrasting Sulfolobus WT K–D–K–H, Picrophilus WT K–D–K–N, and Picrophilus N223H."),
            ("Overlap audit", "0 of 270 overlap with Anthropic Claude Conjectures Catalog I (Dec 2026; #261 addresses marine algal mRNA-targeting snoRNAs)."),
        ],
    },
    {
        "num": 4,
        "roman": "IV",
        "slug": "finding-4.html",
        "md": "finding4_hypusine_free_aif5a.md",
        "thread": "finding4_thread.md",
        "fig_png": "finding4_hypusine_free_aif5a_fig1.png",
        "fig_svg": "finding4_hypusine_free_aif5a_fig1.svg",
        "csvs": [("thread4_dsless_aif5a.csv", "57 DS-null Arg51/Ser50, Methanonatronarchaeia & DS+ sister entries")],
        "short_hook": "Every eukaryote and nearly every archaeon relies on a rare chemical modification called hypusine to unstick ribosomes stalled on proline runs. Three independent archaeal lineages deleted the hypusine-making enzyme, swapped the target lysine for ordinary arginine, and purged triple-proline bottlenecks across their proteomes.",
        "topics": ["RNA modification", "Archaea", "Protein structure"],
        "methods": [
            ("Datasets", "10,122 GTDB R232 archaeal proteomes; single-cell raw Illumina reads SRR14170872; 3 complete RefSeq Methanonatronarchaeia genomes; PDB 5GAK (3.88 Å)."),
            ("Screening", "Profile-HMM scans for aIF5A, deoxyhypusine synthase (DS, PF01916), and bacterial EarP (PF10093); operon synteny mapping and proline-normalized proteome PP/PPP motif counting."),
            ("Adversarial controls", "Separated 95 paralogous VGTH copies from 37 sole-copy DS-null genomes; verified DS absence by six-frame TBLASTN; verified TSKHG on 34/34 bidirectional raw Illumina reads and synonymous codon wobble (AGG/AGA, AGC/AGT)."),
            ("3D modeling", "Exhaustive all-atom rotamer sweeps on PDB 5GAK (21/1,450 Arg51 bridging poses vs 0/3,448 Lys51) plus 5-seed de novo Boltz-2 folding of Iainarchaeota Arg51, R51K, and Aenigmatarchaeota Ser50 (N-domain 0.71–0.94 Å RMSD vs 5GAK; Ser50 pre-orders tip within 0.49–1.49 Å of 5GAK)."),
            ("Overlap audit", "0 of 270 overlap with Anthropic Claude Conjectures Catalog I (Dec 2026); extends Sorokin, Makarova & Koonin (2017) by explaining Methanonatronarchaeia via 59% PPP purging."),
        ],
    },
    {
        "num": 5,
        "roman": "V",
        "slug": "finding-5.html",
        "md": "finding5_rrna_rf_coevolution.md",
        "thread": "finding5_thread.md",
        "fig_png": "finding5_rrna_rf_coevolution_fig1.png",
        "fig_svg": "finding5_rrna_rf_coevolution_fig1.svg",
        "fig2_png": "finding5_rrna_rf_coevolution_fig2_3d.png",
        "fig2_caption": "De novo `Boltz-2` and `Nucleo v1.0.4` validation of cross-subunit rRNA–release-factor co-evolution. **a**, `Boltz-2` de novo docking of *Erysipelotrichaceae* `RF2 Met244` (terracotta) directly onto mutated `23S` A-loop base `C2555` (slate) at `3.12–3.63 Å` across `5/5` seeds (`ipTM = 0.504–0.576`). **b**, `Nucleo v1.0.4` RNA-only 3D superpositions showing `23S U2555C` leaves the A-loop intact (`0.12 Å` local, `1.35 Å` global `C4'` RMSD) while archaeal `16S h34 C1054U` perturbs the isolated decoding-latch junction (`rna_pTM 0.445 → 0.322`, `14.6 Å` `C4'` RMSD). **c**, Five-seed `d(RF2 pos244 → 23S base 2555)` distances (top) and `Nucleo ChemMap` reactivity `|Δ|` profiles (bottom), confirming a strictly local site-56 swap in `23S U2555C` versus delocalized perturbation in `16S C1054U`.",
        "csvs": [
            ("thread5_u2555c_rf_coev.csv", "429 bacterial 23S U2555C + paired RF1/RF2 entries"),
            ("thread5_iainarchaeota_c1054u_arf1.csv", "102 Iainarchaeota 16S C1054U + paired aRF1 entries"),
            ("thread5_ptc_2507_2582.csv", "194 three-domain 2507–2582 PTC base-pair entries"),
        ],
        "short_hook": "The RNA core of the ribosome is treated like a fixed hardware bus because essential proteins dock directly onto it. Pairing 171,857 ribosomal RNAs with their release factors shows that single-letter RNA flips on both halves of the ribosome repeatedly force protein factors to re-engineer their contact surfaces to match.",
        "topics": ["Ribosome RNA", "Release factors", "Bacteria", "Archaea"],
        "methods": [
            ("Datasets", "78,087 GTDB R232 23S rRNAs, 95,278 SILVA 138.2 LSU rRNAs, 93,770 GTDB R232 16S rRNAs paired 1-to-1 with 199,923 proteomes; PDB 6OG7 (3.30 Å), 7K00 (2.0 Å), 1VQN (2.4 Å), 6D90 (3.20 Å)."),
            ("Screening", "nhmmer + hmmalign (RF02541/RF02540/RF00177/RF01959) mapped onto exact E. coli 7K00 coordinates with copy-homogeneity verification, joined against RF1, RF2, aRF1, and uL3 alignments."),
            ("Adversarial controls", "Purged all 8 apparent bacterial U2507–A2582 MAGs (mitochondrial/chimeric contigs), zombie 16S–23S pseudo-operons (DTJY01, Arsenophonus, Steffania), and fungal/plant SILVA 28S artifacts; family-stratified co-evolution checks excluding ArfB."),
            ("3D modeling", "All-atom mutagenesis on PDB 6OG7/7K00 plus de novo 5-seed Boltz-2 RF–rRNA co-folding (25 models; Met244→C2555 = 3.12–3.63 Å in 5/5 seeds) and Nucleo v1.0.4 RNA-3D/ChemMap predictions (20 models)."),
            ("Overlap audit", "0 of 270 overlap with Anthropic Claude Conjectures Catalog I (Dec 2026); builds explicitly on Nissley et al. (2023 NAR; 2025 Nat. Microbiol.)."),
        ],
    },
    {
        "num": 6,
        "roman": "VI",
        "slug": "finding-6.html",
        "md": "finding6_abce1_and_pth.md",
        "thread": "finding6_thread.md",
        "fig_png": "finding6_abce1_and_pth_fig1.png",
        "fig_svg": "finding6_abce1_and_pth_fig1.svg",
        "fig2_png": "finding6_abce1_and_pth_fig2_3d.png",
        "fig2_caption": "De novo `Boltz-2` and `Nucleo v1.0.4` 3D validation confirms the `ABCE1` metal-free wedge and **refutes** direct `His94` catalytic-base migration in `Pth`. **Top (ABCE1, 25 Boltz-2 models):** `N1–75` folds cleanly across Stage 1 `8-Cys` *P. abyssi* (`2× SF4`, `pLDDT 92.2`), Stage 2 `4-Cys` *Woesearchaeales* (`1× SF4`, `RMSD 2.2 Å`, `pLDDT 91.5`), and Stage 3 `0-Cys` *Nanosalina* (`pLDDT 86.3`, `+41%` hydrophobic packing + `Asp32–His62` `3.0 Å` salt bridge; `Zn2+` rejected `15–32 Å` away to the Walker-A ATP site in `5/5` seeds). **Bottom (Pth, 10/10 Boltz-2 + Nucleo consensus):** Whereas `Boltz-2` reproduces *E. coli* `3VJR` to `0.25 Å`, in `f__JACRBR01` (`H20R + E94H`), alternating β-strand geometry points `His94` `180°` backward onto the opposite β-sheet face (`12.1 Å` from ancestral `His20 NE2`, `7.9 Å` from `Asp93`, `cos = −0.67` `Boltz-2` / `−0.97` `Nucleo`), refuting direct `His94` general-base substitution while placing `Arg20` directly in the `His20` pocket (`3.1 Å` from `Asp93`, `2.7 Å` from `Gln139`).",
        "csvs": [
            ("thread6_abce1_dismantling.csv", "259 archaeal genomes spanning all four ABCE1 stages"),
            ("thread6_pth_his_migration.csv", "100 bacterial Pth genes (JACRBR01 + Turneriellales controls)"),
        ],
        "short_hook": "After a protein finishes, archaea and eukaryotes split the ribosome apart with an iron-sulfur motor (ABCE1), while bacteria clear dropped-off chains with an enzyme (Pth) conserved in 99.97% of species. Complete archaeal chromosomes dismantle ABCE1 into a folded metal-free wedge all the way to deletion—while 3D folding of sole-copy bacterial Pth catches a 1D sequence trap and reveals an Arg20-rewired active site.",
        "topics": ["Ribosome recycling", "Archaea", "Bacteria", "Protein structure"],
        "methods": [
            ("Datasets", "199,923 GTDB R232 proteomes (120,230 high-completeness bacteria, 4,442 archaea; 2.5M detailed active-site alignments), including 10 complete single-contig archaeal RefSeq chromosomes; PDB 2PTH (1.2 Å), 3VJR, and 3BK7."),
            ("Screening", "99 curated tRNA-modification, ribosome-recycling, and RQC Pfam HMMs streamed via pyhmmer; automated invariant-column breaker scan across 24 catalytic domains."),
            ("Adversarial controls", "BLASTP + six-frame genomic TBLASTN across 27 archaea cleanly filtered 14 short-HMM Fer4_RLI false negatives from true 4-Cys, 0-Cys, and deleted clades; Pth H20R+E94H sole-copy lineage verified Pth=1/PTH2=0/ArfB=0 by TBLASTN and contrasted against 2-copy Turneriellales natural controls."),
            ("De novo 3D modeling", "60 de novo models (25 Boltz-2 ABCE1 across 8/4/0-Cys + Zn2+ negative test; 25 Boltz-2 + 10 Nucleo v1.0.4 Pth–tRNA complexes superposed onto PDB 3VJR and 3BK7)."),
            ("Overlap audit", "0 of 270 overlap with Anthropic Claude Conjectures Catalog I (Dec 2026)."),
        ],
    },
]


def md_inline(text: str) -> str:
    """Convert light inline markdown (code, bold, italic, links) safely to HTML."""
    # Escape HTML first
    s = html.escape(text, quote=False)
    # Links [label](url)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>', s)
    # Inline code `...`
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    # Bold **...**
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # Italic *...*
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def parse_explainer(md_path: Path):
    txt = md_path.read_text(encoding="utf-8")
    lines = txt.splitlines()
    title = ""
    sections = {}
    cur = None
    buf = []
    for line in lines:
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            if cur is not None:
                sections[cur] = "\n".join(buf).strip()
            cur = line[3:].strip().upper()
            buf = []
        else:
            buf.append(line)
    if cur is not None:
        sections[cur] = "\n".join(buf).strip()

    # Extract summary prose & caption from SUMMARY
    sum_raw = sections.get("SUMMARY", "")
    sum_paras = []
    caption = ""
    for blk in re.split(r"\n\s*\n", sum_raw):
        b = blk.strip()
        if not b or b == "---" or b.startswith("!["):
            continue
        if b.startswith("**Fig. 1**") or b.startswith("*Fig. 1"):
            caption = b
        else:
            sum_paras.append(b)
    # Strip leading Fig. 1 prefix from caption for structured rendering
    caption = re.sub(r"^\*\*Fig\.\s*1\*\*\s*", "", caption)
    caption = re.sub(r"^\*Fig\.\s*1\.?\s*", "", caption)
    if caption.startswith("*") and caption.endswith("*"):
        caption = caption[1:-1]
    elif caption.endswith("*") and caption.count("*") % 2 == 1:
        caption = caption[:-1]

    # Parse SUPPORTING EVIDENCE items
    ev_raw = sections.get("SUPPORTING EVIDENCE", "")
    ev_items = []
    for chunk in re.split(r"(?m)^###\s+", ev_raw):
        chunk = chunk.strip()
        if not chunk:
            continue
        clines = chunk.splitlines()
        heading = re.sub(r"^\d+\.\s*", "", clines[0].strip())
        body_txt = "\n".join(clines[1:]).strip()
        paras = []
        lim = ""
        for blk in re.split(r"\n\s*\n", body_txt):
            b = blk.strip()
            if not b or b == "---":
                continue
            if b.startswith(">"):
                clean = re.sub(r"^>\s*", "", b, flags=re.M)
                clean = re.sub(r"^\*\*LIMITATIONS:\*\*\s*", "", clean)
                lim = clean.strip()
            else:
                paras.append(b)
        ev_items.append({"heading": heading, "paras": paras, "limitations": lim})

    # Parse DATA bullets
    data_raw = sections.get("DATA & REPRODUCIBILITY", "")
    data_items = []
    for line in data_raw.splitlines():
        l = line.strip()
        if l.startswith("- "):
            item = l[2:].strip()
            # Rewrite local file:// or ../tables/ links cleanly to assets/
            item = re.sub(r"file:///home/fred/ncaa_screen/github_release/tables/([^)\s]+)", r"assets/tables/\1", item)
            item = re.sub(r"\(\.\./tables/([^)\s]+)\)", r"(assets/tables/\1)", item)
            item = re.sub(r"`\.\./tables/([^`]+)`", r"`assets/tables/\1`", item)
            item = re.sub(r"file:///home/fred/ncaa_screen/github_release/editorial_v2/([^)\s]+)", r"assets/figures/\1", item)
            item = re.sub(r"\((finding\d+[^)]+\.(?:png|svg))\)", r"(assets/figures/\1)", item)
            # Strip non-public local research/ paths to plain code labels
            item = re.sub(r"\[`([^`]+)`\]\(file:///home/fred/ncaa_screen/[^)]+\)", r"`\1`", item)
            item = re.sub(r"\[`([^`]+)`\]\(\.\./scripts/[^)]+\)", r"`\1`", item)
            data_items.append(item)

    return {
        "title": title,
        "significance": sections.get("SIGNIFICANCE IF TRUE", "").strip(),
        "summary_paras": sum_paras,
        "caption": caption.strip(),
        "evidence": ev_items,
        "data_items": data_items,
    }


def parse_thread(th_path: Path):
    txt = th_path.read_text(encoding="utf-8")
    posts = []
    # Split on **Post N** or ### Post N or numbered headings
    blocks = re.split(r"(?m)^(?:#{2,3}\s+Post\s+\d+.*|\*\*Post\s+\d+[^*]*\*\*|\d+/\d+.*)", txt)
    # Better: capture lines after headings or post markers
    cur = None
    cur_lines = []
    for line in txt.splitlines():
        m = re.match(r"^(?:#{2,3}\s+.*Post\s+(\d+)|\*\*Post\s+(\d+)|###\s+(\d+)/)", line.strip())
        if m:
            if cur is not None:
                body = "\n".join(cur_lines).strip()
                if body:
                    posts.append(body)
            cur = m.group(1) or m.group(2) or m.group(3)
            cur_lines = []
        elif cur is not None:
            if line.strip().startswith("---") or line.strip().startswith("[Attach:"):
                continue
            if line.strip().startswith(">"):
                cur_lines.append(re.sub(r"^>\s*", "", line.strip()))
            elif line.strip():
                cur_lines.append(line.strip())
    if cur is not None:
        body = "\n".join(cur_lines).strip()
        if body:
            posts.append(body)
    return posts


def cover_svg() -> str:
    """Original calm archival geometric cover plate (ribosomal rosette in slate & terracotta)."""
    return """<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Geometric ribosomal rosette illustration">
  <rect width="400" height="400" fill="#FAF9F5"/>
  <g transform="translate(200,200)">
    <!-- Outer archival rings -->
    <circle r="168" fill="none" stroke="#E4E1D8" stroke-width="1"/>
    <circle r="142" fill="none" stroke="#CFCBC0" stroke-width="1" stroke-dasharray="4 4"/>
    <circle r="108" fill="#E4ECF2" fill-opacity="0.55" stroke="#4E7391" stroke-width="1.2"/>
    <circle r="68" fill="#F7E1D8" fill-opacity="0.72" stroke="#D4663E" stroke-width="1.2"/>
    <!-- 12 radial RNA stem-loop petals -->
    <g stroke="#4E7391" stroke-width="1.2" fill="#E4ECF2" fill-opacity="0.65">
      <ellipse cx="0" cy="-126" rx="18" ry="34"/>
      <ellipse cx="0" cy="-126" rx="18" ry="34" transform="rotate(60)"/>
      <ellipse cx="0" cy="-126" rx="18" ry="34" transform="rotate(120)"/>
      <ellipse cx="0" cy="-126" rx="18" ry="34" transform="rotate(180)"/>
      <ellipse cx="0" cy="-126" rx="18" ry="34" transform="rotate(240)"/>
      <ellipse cx="0" cy="-126" rx="18" ry="34" transform="rotate(300)"/>
    </g>
    <!-- 6 alternating terracotta exception petals (dashed outer accent) -->
    <g stroke="#D4663E" stroke-width="1.2" fill="#F7E1D8" fill-opacity="0.82">
      <ellipse cx="0" cy="-122" rx="14" ry="30" transform="rotate(30)"/>
      <ellipse cx="0" cy="-122" rx="14" ry="30" transform="rotate(90)"/>
      <ellipse cx="0" cy="-122" rx="14" ry="30" transform="rotate(150)"/>
      <ellipse cx="0" cy="-122" rx="14" ry="30" transform="rotate(210)"/>
      <ellipse cx="0" cy="-122" rx="14" ry="30" transform="rotate(270)"/>
      <ellipse cx="0" cy="-122" rx="14" ry="30" transform="rotate(330)"/>
    </g>
    <!-- Inner catalytic pocket motif -->
    <circle r="44" fill="#FDFCFA" stroke="#1F1E1C" stroke-width="1.1"/>
    <circle r="24" fill="none" stroke="#D4663E" stroke-width="1.3" stroke-dasharray="3 3"/>
    <circle r="8" fill="#D4663E"/>
    <circle cx="-30" cy="0" r="4.5" fill="#4E7391"/>
    <circle cx="30" cy="0" r="4.5" fill="#4E7391"/>
    <circle cx="0" cy="-30" r="4.5" fill="#4E7391"/>
    <circle cx="0" cy="30" r="4.5" fill="#4E7391"/>
  </g>
</svg>"""


def topbar(crumb: str, active: str = "") -> str:
    return f"""<header class="topbar">
  <div class="topbar-left">
    <a class="topbar-brand" href="index.html">TRANSLATION ATLAS</a>
    <span class="topbar-sep">/</span>
    <span class="topbar-crumb">{html.escape(crumb)}</span>
  </div>
  <nav class="topbar-right">
    <a class="topbar-link {'active' if active=='catalog' else ''}" href="index.html#catalog">Catalog</a>
    <a class="topbar-link {'active' if active=='methods' else ''}" href="methods.html">Brief Methods</a>
    <a class="topbar-pill" href="methods.html#transparency">Controls &amp; Debunks</a>
  </nav>
</header>"""


def build_index(parsed_map):
    topic_set = ["Release factors", "Ribosome RNA", "Phages", "RNA modification", "Ribosome recycling", "Archaea", "Bacteria"]
    pills_html = ['<button class="filter-pill active" data-topic="all">All (6)</button>']
    for t in topic_set:
        pills_html.append(f'<button class="filter-pill" data-topic="{html.escape(t.lower())}">{html.escape(t)}</button>')

    rows_html = []
    for f in FINDINGS:
        p = parsed_map[f["num"]]
        topics_attr = ",".join(t.lower() for t in f["topics"])
        tags = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in f["topics"])
        rows_html.append(f"""
        <a class="finding-row" href="{f['slug']}" data-topics="{html.escape(topics_attr)}">
          <div>
            <div class="finding-num">Finding {f['roman']}</div>
            <h3 class="finding-row-title">{html.escape(p['title'])}</h3>
            <p class="finding-row-hook">{html.escape(f['short_hook'])}</p>
            <div class="tag-row">{tags}</div>
          </div>
          <div class="finding-thumb">
            <img src="assets/figures/{f['fig_png']}" alt="Figure 1 preview for Finding {f['roman']}" loading="lazy">
          </div>
          <div class="finding-arrow" aria-hidden="true">&rarr;</div>
        </a>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Translation Atlas — Natural Exceptions to Textbook Ribosome Biology</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  {topbar("CATALOG I · 200,000 GENOMES", active="catalog")}

  <section class="hero-split">
    <div class="hero-left">
      <div class="hero-inner">
        <h1 class="hero-title">Translation<br>Atlas</h1>
        <div class="hero-rule"></div>
        <p class="hero-copy">
          Every living cell builds its proteins on the same molecular assembly line&mdash;the
          <strong>ribosome</strong>&mdash;guided by a handful of chemical switches long thought too
          essential for evolution to change. We scanned <strong>199,923 microbial genomes</strong>,
          <strong>171,857 ribosomal RNAs</strong>, and <strong>15,263 viruses</strong> to look for
          places where nature broke those textbook rules anyway.
        </p>
        <p class="hero-copy">
          Below are six verified exceptions&mdash;from hot-spring microbes that finish proteins
          without life&rsquo;s universal &ldquo;cut&rdquo; signal to viruses that build decoy
          ribosome pieces to foil bacterial immunity. Every claim was stress-tested against raw DNA
          reads, whole-chromosome controls, 3D atomic models, and Anthropic&rsquo;s
          <em>Claude Conjectures</em> Catalog I (<code>0 of 270</code> overlaps), and is paired with
          its explicit limitations and downloadable data.
        </p>
        <div class="hero-actions">
          <a class="btn-dark" href="#catalog">Explore Findings</a>
          <a class="btn-ghost" href="methods.html">Brief Methods</a>
        </div>
      </div>
    </div>

    <div class="hero-right">
      <div class="cover-art">{cover_svg()}</div>
      <div class="cover-meta">
        <div class="cover-kicker">Catalog I &middot; Translation Biology</div>
        <h2 class="cover-name">Ribosome Exceptions</h2>
        <p class="cover-date">December 2026</p>
        <div class="cover-stats">
          <span>6 Curated Findings</span>
          <span>21+ Artifacts Purged</span>
          <span>0 / 270 Overlap</span>
        </div>
      </div>
    </div>
  </section>

  <main class="catalog-wrap" id="catalog">
    <div class="section-eyebrow">Catalog I &middot; Six Curated Findings</div>
    <h2 class="section-heading">Natural exceptions to universal translation rules</h2>

    <div class="filter-bar">
      <div class="filter-pills">{''.join(pills_html)}</div>
      <input id="catalog-search" class="search-input" type="search" placeholder="Filter by gene, clade, motif..." aria-label="Filter findings">
    </div>

    <div class="finding-list">
      {''.join(rows_html)}
    </div>

    <section class="methods-strip">
      <div>
        <div class="section-eyebrow">Methods &amp; Transparency</div>
        <h3>Hostile validation before claiming novelty</h3>
        <p>
          Large-scale genomic screens produce convincing artifacts unless attacked adversarially.
          Every hit in this catalog passed six-frame DNA verification, raw Illumina read checks where
          available, experimental 3D structure mapping, and literature/preprint auditing—while
          <strong>21+ apparent discoveries</strong> (including zombie rRNA pseudo-operons, Code-25
          translation artifacts, and paralog traps) were explicitly retracted and logged.
        </p>
        <a class="btn-ghost" href="methods.html">Read Brief Methods &amp; Debunk Log &rarr;</a>
      </div>
      <div class="mini-metrics">
        <div class="mini-metric"><div class="val">199,923</div><div class="lbl">GTDB R232 Proteomes</div></div>
        <div class="mini-metric"><div class="val">171,857</div><div class="lbl">Prokaryotic 16S &amp; 23S</div></div>
        <div class="mini-metric"><div class="val">15,263</div><div class="lbl">RefSeq Viral Genomes</div></div>
        <div class="mini-metric"><div class="val">9 PDBs</div><div class="lbl">1.2–3.9 &Aring; 3D Templates</div></div>
      </div>
    </section>
  </main>

  <footer class="footer">
    TRANSLATION ATLAS &middot; OPEN COMPARATIVE GENOMICS &amp; 3D STRUCTURAL SURVEY &middot; MIT LICENSE &middot; DECEMBER 2026
  </footer>
  <script src="app.js"></script>
</body>
</html>
"""


def build_finding_page(idx: int, f: dict, parsed: dict, posts: list[str]) -> str:
    prev_link = f'<a href="{FINDINGS[idx-1]["slug"]}">&larr; Finding {FINDINGS[idx-1]["roman"]}</a>' if idx > 0 else '<a href="index.html#catalog">&larr; All Findings</a>'
    next_link = f'<a href="{FINDINGS[idx+1]["slug"]}">Finding {FINDINGS[idx+1]["roman"]} &rarr;</a>' if idx + 1 < len(FINDINGS) else '<a href="methods.html">Brief Methods &rarr;</a>'

    topics_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in f["topics"])
    sum_html = "\n".join(f"<p>{md_inline(p)}</p>" for p in parsed["summary_paras"])

    ev_blocks = []
    for i, ev in enumerate(parsed["evidence"], 1):
        ps = "\n".join(f"<p>{md_inline(p)}</p>" for p in ev["paras"])
        lim_html = ""
        if ev["limitations"]:
            lim_html = f"""
            <div class="limitations-box">
              <div class="limitations-label">Limitations</div>
              <p>{md_inline(ev['limitations'])}</p>
            </div>"""
        ev_blocks.append(f"""
        <details class="evidence-item" {'open' if i == 1 else ''}>
          <summary class="evidence-summary">
            <span><span class="evidence-idx">0{i}</span>{md_inline(ev['heading'])}</span>
            <span class="evidence-chevron">+</span>
          </summary>
          <div class="evidence-body">
            {ps}
            {lim_html}
          </div>
        </details>""")

    method_rows = "\n".join(
        f"<tr><th>{html.escape(k)}</th><td>{md_inline(v)}</td></tr>"
        for k, v in f["methods"]
    )
    data_lis = "\n".join(f"<li>{md_inline(d)}</li>" for d in parsed["data_items"])

    csv_btns = "\n".join(
        f'<a class="rail-btn" href="assets/tables/{html.escape(fn)}" download><span>CSV: {html.escape(fn.split("_",1)[1].replace(".csv","")[:14])}</span><span>&darr;</span></a>'
        for fn, _ in f["csvs"]
    )

    thread_cards = []
    for ti, post in enumerate(posts, 1):
        thread_cards.append(f"""
        <div class="thread-post">
          <div class="thread-meta"><span>POST {ti} / {len(posts)}</span><span>{len(post)} chars</span></div>
          <div class="thread-post-body">{html.escape(post)}</div>
        </div>""")

    fig2_html = ""
    fig2_toc = ""
    if f.get("fig2_png"):
        fig2_toc = '<li><a href="#figure2"><span class="toc-num">03b</span><span>Figure 2 (3D)</span></a></li>'
        fig2_html = f"""
      <figure id="figure2" class="figure-block">
        <div class="figure-frame">
          <img src="assets/figures/{f['fig2_png']}" alt="Figure 2 (De novo 3D validation) for Finding {f['roman']}">
          <button class="zoom-btn" title="Zoom figure" aria-label="Zoom figure">&#x2922;</button>
        </div>
        <figcaption class="figure-caption">
          <div class="fig-label">Fig. 2 &middot; De Novo 3D Validation</div>
          <div class="fig-text">{md_inline(f.get('fig2_caption', ''))}</div>
        </figcaption>
      </figure>"""

    cite_str = f"Translation Atlas (2026). Finding {f['roman']}: {parsed['title']}. Catalog I: Ribosome Exceptions (GTDB R232 / NCBI RefSeq survey)."

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Finding {f['roman']} — {html.escape(parsed['title'])}</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  {topbar(f"CATALOG I · FINDING {f['roman']}")}

  <div class="reader-grid">
    <aside class="rail-left">
      <div class="rail-sticky">
        <ul class="toc-list">
          <li><a class="active" href="#summary"><span class="toc-num">01</span><span>Summary</span></a></li>
          <li><a href="#figure1"><span class="toc-num">02</span><span>Figure 1</span></a></li>
          <li><a href="#evidence"><span class="toc-num">03</span><span>Supporting evidence</span></a></li>
          {fig2_toc}
          <li><a href="#methods"><span class="toc-num">04</span><span>Brief methods</span></a></li>
          <li><a href="#data"><span class="toc-num">05</span><span>Data &amp; code</span></a></li>
        </ul>
        <div class="rail-label">Topics</div>
        <div class="tag-row">{topics_html}</div>
        <div class="rail-label">All Findings</div>
        <ul class="toc-list">
          {"".join(f'<li><a class="{"active" if x["num"]==f["num"] else ""}" href="{x["slug"]}"><span class="toc-num">{x["roman"]}</span><span>Finding {x["roman"]}</span></a></li>' for x in FINDINGS)}
        </ul>
      </div>
    </aside>

    <main class="reader-main">
      <div class="prev-next">
        {prev_link}
        {next_link}
      </div>

      <h1 class="article-title">{html.escape(parsed['title'])}</h1>
      <div class="title-rule"></div>

      <section class="significance-box" aria-label="Significance if true">
        <div class="sig-header">
          <span class="sig-label">Significance if true</span>
          <button class="sig-toggle" aria-expanded="true" title="Collapse or expand">&times;</button>
        </div>
        <p class="sig-body">{md_inline(parsed['significance'])}</p>
      </section>

      <section id="summary" class="summary-prose">
        {sum_html}
      </section>

      <figure id="figure1" class="figure-block">
        <div class="figure-frame">
          <img src="assets/figures/{f['fig_png']}" alt="Figure 1 for Finding {f['roman']}">
          <button class="zoom-btn" title="Zoom figure" aria-label="Zoom figure">&#x2922;</button>
        </div>
        <figcaption class="figure-caption">
          <div class="fig-label">Fig. 1</div>
          <div class="fig-text">{md_inline(parsed['caption'])}</div>
        </figcaption>
      </figure>

      <section id="evidence">
        <div class="section-bar">
          <h2>Supporting evidence</h2>
          <button class="accordion-all-btn">OPEN ALL</button>
        </div>
        {''.join(ev_blocks)}
      </section>
      {fig2_html}

      <section id="methods">
        <div class="section-bar">
          <h2>Brief methods</h2>
          <a class="accordion-all-btn" href="methods.html" style="text-decoration:none;">FULL PIPELINE &rarr;</a>
        </div>
        <table class="method-table">
          <tbody>
            {method_rows}
          </tbody>
        </table>
      </section>

      <section id="data">
        <div class="section-bar">
          <h2>Data &amp; reproducibility</h2>
        </div>
        <ul class="data-list">
          {data_lis}
        </ul>
      </section>
    </main>

    <aside class="rail-right">
      <div class="rail-sticky">
        <div class="rail-label">Download &amp; Share</div>
        {csv_btns}
        <a class="rail-btn" href="assets/tables/colab_3d_validation_summary.csv" download><span>CSV: 3D Folding (195)</span><span>&darr;</span></a>
        <a class="rail-btn" href="assets/figures/{f['fig_svg']}" download><span>Vector Fig. 1 (SVG)</span><span>&darr;</span></a>
        <button class="rail-btn primary" id="open-thread-btn"><span>Read Thread ({len(posts)})</span><span>&rarr;</span></button>
        <button class="rail-btn" id="copy-cite-btn" data-cite="{html.escape(cite_str, quote=True)}"><span>Copy Citation</span><span>&#x2398;</span></button>

        <div class="rail-label">Provenance</div>
        <ul class="rail-meta" style="padding-left:16px;">
          <li>December 2026</li>
          <li>Computational &amp; 3D structural</li>
          <li>0 / 270 overlap with Claude Conjectures</li>
        </ul>
      </div>
    </aside>
  </div>

  <!-- Lightbox Modal -->
  <div class="modal-backdrop" id="fig-modal" role="dialog" aria-modal="true">
    <div class="modal-img-wrap">
      <button class="modal-close">CLOSE</button>
      <img id="fig-modal-img" src="" alt="">
    </div>
  </div>

  <!-- Thread Modal -->
  <div class="modal-backdrop" id="thread-modal" role="dialog" aria-modal="true">
    <div class="modal-card">
      <button class="modal-close">CLOSE</button>
      <div class="section-eyebrow">Finding {f['roman']} &middot; Copy-Paste Thread</div>
      <h3 style="font-family:var(--serif);font-weight:400;margin:0 0 14px;">Calm X / Bluesky Thread (&le;280 chars)</h3>
      <button class="btn-dark" id="copy-thread-btn" style="margin-bottom:18px;cursor:pointer;">Copy All Posts</button>
      {''.join(thread_cards)}
    </div>
  </div>

  <div class="toast" id="toast">COPIED</div>
  <footer class="footer">
    TRANSLATION ATLAS &middot; FINDING {f['roman']} &middot; <a href="index.html">BACK TO CATALOG</a> &middot; <a href="methods.html">BRIEF METHODS</a>
  </footer>
  <script src="app.js"></script>
</body>
</html>
"""


def build_methods_page() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Brief Methods &amp; Transparency — Translation Atlas</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  {topbar("BRIEF METHODS & CONTROLS", active="methods")}

  <div class="reader-grid">
    <aside class="rail-left">
      <div class="rail-sticky">
        <ul class="toc-list">
          <li><a class="active" href="#overview"><span class="toc-num">01</span><span>Screen scale</span></a></li>
          <li><a href="#pipeline"><span class="toc-num">02</span><span>Validation pipeline</span></a></li>
          <li><a href="#transparency"><span class="toc-num">03</span><span>Debunked artifacts</span></a></li>
          <li><a href="#overlap"><span class="toc-num">04</span><span>Novelty &amp; overlap</span></a></li>
          <li><a href="#reproduce"><span class="toc-num">05</span><span>Reproducibility</span></a></li>
        </ul>
      </div>
    </aside>

    <main class="reader-main">
      <div class="prev-next">
        <a href="index.html#catalog">&larr; Back to Catalog</a>
        <a href="finding-1.html">Finding I &rarr;</a>
      </div>

      <h1 class="article-title">Brief methods, controls, and debunked artifacts</h1>
      <div class="title-rule"></div>

      <section id="overview" class="summary-prose">
        <p>
          All six curated findings come from a unified, local-compute comparative genomics and structural
          modeling survey executed against public GTDB R232, SILVA 138.2, NCBI RefSeq, SRA, and RCSB PDB
          datasets. Rather than scanning a single gene family in isolation, we built linked SQLite atlases
          spanning ribosomal RNAs, ribosomal proteins, translation factors, rRNA/tRNA modification enzymes,
          and viral proteomes so every candidate mutation could be tested directly for co-evolving partners.
        </p>

        <table class="scale-table">
          <thead>
            <tr><th>Atlas Track</th><th>Dataset &amp; Scale</th><th>Primary Output</th></tr>
          </thead>
          <tbody>
            <tr><td>Translation Factors &amp; Inteins</td><td>199,923 GTDB R232 proteomes (2.1M factor hits, 1.1M GTPases, 354k intein leads)</td><td>Release factors, aIF5A/DS, initiation factors, active-site alignments</td></tr>
            <tr><td>Virosphere Translation</td><td>15,263 NCBI RefSeq viruses (722,823 proteins &times; 291 HMMs)</td><td>Viral bL12 chimeras, jumbo-phage anti-100S guilds, tRNA ligases</td></tr>
            <tr><td>Ribosomal Proteins &amp; MTases</td><td>199,923 GTDB R232 proteomes &times; 71 RP, MTase &amp; protease HMMs</td><td>Fibrillarin tetrads, box C/D loss, bL12 epistasis, bL32/bL31/bridges</td></tr>
            <tr><td>3-Domain + Prokaryotic 23S</td><td>95,278 SILVA 138.2 LSU + 78,087 GTDB R232 23S rRNAs</td><td>Copy-verified Domain V / PTC / A-loop / SRL / H69 atlas + 4-way joins</td></tr>
            <tr><td>Prokaryotic 16S Decoding</td><td>93,770 GTDB R232 16S rRNAs (88,481 bacteria, 5,289 archaea)</td><td>Decoding center (C1054, U1498, C1402), h45 &times; KsgA, anti-SD tails</td></tr>
            <tr><td>tRNA-Mod &amp; Quality Control</td><td>199,923 GTDB R232 proteomes &times; 99 tRNA-mod &amp; RQC/recycling HMMs</td><td>2.5M alignments: ABCE1 Fe-S dismantling, Pth His20 migration, MnmA</td></tr>
            <tr><td>All-Atom 3D Mutagenesis</td><td>9 cryo-EM / X-ray PDB structures (1.2–3.88 &Aring;)</td><td>Dunbrack rotamer sweeps, clash/H-bond audits, ChimeraX models</td></tr>
            <tr><td>De Novo 3D Co-Folding</td><td>39 target complexes &times; 5 seeds = 195 models (31 Boltz-2 v2.2.1 + 8 Nucleo v1.0.4)</td><td>Independent two-model structural validation, ChemMap RNA reactivity, salt-bridge &amp; active-site geometry</td></tr>
          </tbody>
        </table>
      </section>

      <section id="pipeline">
        <div class="section-bar"><h2>Validation pipeline</h2></div>
        <table class="method-table">
          <tbody>
            <tr>
              <th>HMM &amp; rRNA Alignment</th>
              <td>Proteomes were streamed directly from GTDB R232 tarballs through <code>pyhmmer</code> against curated Pfam-A profiles (<code>E &le; 1e-5</code>) with full match-column extraction. rRNAs were extracted via <code>nhmmer</code> and aligned onto exact <em>E. coli</em> <code>7K00</code> coordinates using <code>hmmalign</code> (<code>RF02541</code>, <code>RF02540</code>, <code>RF00177</code>, <code>RF01959</code>), flagging multi-copy heterogeneity explicitly.</td>
            </tr>
            <tr>
              <th>Six-Frame DNA &amp; Raw Reads</th>
              <td>Every claimed gene loss (<code>DS</code>, <code>ABCE1</code>, <code>Pelota</code>, <code>PTH2</code>, <code>ArfB</code>, <code>Fibrillarin</code>, <code>Prp</code>, <code>Rrp</code>) and single-copy active-site breaker was re-checked with <code>BLASTP</code> and raw six-frame chromosomal <code>TBLASTN</code> to rule out annotation misses or fragmented paralogs. Cultured and single-cell flagship alleles (<em>Zestosphaera</em> <code>GGW</code>, <code>TSKHG</code>) were verified directly on raw bidirectional Illumina reads from NCBI SRA.</td>
            </tr>
            <tr>
              <th>Phylogenetic Controls</th>
              <td>Every trait enrichment was tested against closely related sister clades within the same family or order (and stratified across taxonomic ranks) to separate convergent evolution from single-clade phylogenetic hitchhiking.</td>
            </tr>
            <tr>
              <th>3D Atomic Modeling</th>
              <td>Active-site substitutions were modeled onto experimental cryo-EM and crystal structures (PDB <code>6D90</code>, <code>6XA1</code>, <code>5GAK</code>, <code>6OG7</code>, <code>7K00</code>, <code>1VQN</code>, <code>3PLA</code>, <code>2PTH</code>, <code>3VJR</code>) using backbone-dependent Dunbrack rotamer sweeps, van der Waals clash screening, H-bond geometry checks, and headless UCSF ChimeraX rendering.</td>
            </tr>
          </tbody>
        </table>
      </section>

      <section id="transparency">
        <div class="section-bar"><h2>What we tested &amp; debunked</h2></div>
        <p style="color:var(--ink-soft);margin-bottom:18px;">
          To keep false positives out of the catalog, every lead underwent adversarial stress testing.
          More than 21 apparent discoveries were explicitly refuted or retracted during this program, including:
        </p>

        <div class="debunk-card">
          <h4>1. Conserved 16S–23S &ldquo;zombie&rdquo; pseudo-operons (DTJY01, UBA6077, Arsenophonus, Steffania)</h4>
          <p>Apparent radical mutations across catalytic decoding bases (<code>G530A</code>, <code>G926A</code>, <code>C1054A</code>, <code>A1408G</code>) proved to be decaying minor-copy pseudogenes sitting alongside intact canonical 16S/23S operons that automated pipelines had selected as representatives.</p>
        </div>
        <div class="debunk-card">
          <h4>2. All eight apparent bacterial 23S U2507–A2582 MAGs</h4>
          <p>Auditing every hit against 12,666 SILVA references showed eukaryotic mitochondrial contigs, cross-phylum chimeras, and pseudogenes—establishing zero genuine bacterial clade flips across 65,216 bacterial 23S genomes.</p>
        </div>
        <div class="debunk-card">
          <h4>3. Retraction of uL11 R65K as a universal bacterial sarcin–ricin loop law</h4>
          <p>An association that appeared strong in an initial 2,128-genome screen collapsed under family-stratified testing at 65,216-genome scale and reversed direction in <em>Arenicellales</em>.</p>
        </div>
        <div class="debunk-card">
          <h4>4. Genetic Code 25 (UGA &rarr; Gly) translation artifacts &amp; paralog traps</h4>
          <p>Apparent <code>G &rarr; W</code> active-site substitutions in <em>Absconditabacterales</em> and <em>UBA6164</em> (<code>SmpB</code>, <code>TGT</code>, <code>TsaD</code>, <code>TrmD</code>) traced to Table 4 translation of Code-25 <code>UGA</code> codons. Separately, 496 <code>aVLRF-1</code> paralogs, 95 <code>VGTH</code> <code>aIF5A</code> paralogs, 14 short-HMM <code>Fer4_RLI</code> false negatives, bacterial <code>Ter</code>-operon <code>PELOTA_1</code> fusions, and archaeal <code>acVLRF1</code> <code>Balon</code> cross-hits were cleanly filtered out.</p>
        </div>
        <div class="debunk-card">
          <h4>5. Direct Pth His94 catalytic-base migration refuted by de novo 3D co-folding</h4>
          <p>In sole-copy <em>Chloroflexota</em> <code>f__JACRBR01</code> <code>Pth</code> (Finding VI), <code>Glu94 &rarr; His</code> co-occurs 100% with <code>His20 &rarr; Arg</code> directly adjacent to catalytic <code>Asp93</code> in 1D sequence. However, 10/10 independent de novo <code>Boltz-2</code> and <code>Nucleo v1.0.4</code> models show that alternating &beta;-strand geometry points <code>His94</code> 180&deg; backward onto the opposite face of the central &beta;-sheet (<code>12.1 &Aring;</code> from ancestral <code>His20 NE2</code>, <code>7.9 &Aring;</code> from <code>Asp93</code>), refuting direct general-base replacement without &beta;-sheet unfolding and pointing instead to <code>Arg20&ndash;Asp93&ndash;Gln139</code> pocket remodeling.</p>
        </div>
      </section>

      <section id="overlap">
        <div class="section-bar"><h2>Literature, bioRxiv &amp; Claude Conjectures audit</h2></div>
        <p style="color:var(--ink-soft);">
          All six findings were audited against peer-reviewed journals, <code>bioRxiv</code> preprints through December 2026,
          scientific social media, and all <strong>270 conjectures</strong> of Anthropic&rsquo;s <em>Claude Conjectures</em>
          Catalog I (<em>Genome Gazing</em>, Dec 17, 2026). Direct overlap with <em>Claude Conjectures</em> is
          <strong>0 of 270</strong>. Adjacent complementary entries (<code>#68</code> phage 16S+bS21, <code>#219</code> nitroplast RlmH,
          <code>#295</code> SRP-less uL29 divergence, <code>#291</code>/<code>#302</code> bacterial stop reassignments) and landmark prior
          papers (Burroughs &amp; Aravind 2019; Sorokin, Makarova &amp; Koonin 2017; Nissley et al. 2023, 2025; Beck, Davis &amp; Laub
          Nov 2026; Barthelme et al. 2007) are cited directly on each finding page.
        </p>
      </section>

      <section id="reproduce">
        <div class="section-bar"><h2>Reproducibility &amp; downloads</h2></div>
        <table class="method-table">
          <tbody>
            <tr><th>Core Software</th><td>Python &ge; 3.10, <code>pyhmmer</code>, <code>HMMER 3</code>, <code>Infernal</code>, <code>Biopython</code>, <code>matplotlib</code>, <code>UCSF ChimeraX</code>, <code>Boltz-2 v2.2.1</code>, <code>Nucleo v1.0.4</code>.</td></tr>
            <tr><th>Verified CSV Tables</th><td>All 10 lightweight CSV tables (including <code>colab_3d_validation_summary.csv</code> across 195 de novo 3D models) are bundled directly under <code>docs/assets/tables/</code> (and <code>tables/</code> in the repository root) for immediate inspection without downloading multi-gigabyte databases.</td></tr>
            <tr><th>License</th><td>MIT License. All figures, CSV tables, and screening scripts may be reused freely with attribution.</td></tr>
          </tbody>
        </table>
      </section>
    </main>

    <aside class="rail-right">
      <div class="rail-sticky">
        <div class="rail-label">Quick Navigation</div>
        <a class="rail-btn" href="index.html#catalog"><span>All 6 Findings</span><span>&rarr;</span></a>
        <a class="rail-btn" href="finding-1.html"><span>Start at Finding I</span><span>&rarr;</span></a>
        <div class="rail-label">Summary Metrics</div>
        <ul class="rail-meta" style="padding-left:16px;">
          <li>199,923 GTDB R232 genomes</li>
          <li>93,770 16S + 78,087 23S</li>
          <li>15,263 RefSeq viruses</li>
          <li>21+ artifacts purged</li>
          <li>0 / 270 Claude Conjectures overlap</li>
        </ul>
      </div>
    </aside>
  </div>

  <footer class="footer">
    TRANSLATION ATLAS &middot; BRIEF METHODS &amp; TRANSPARENCY &middot; <a href="index.html">BACK TO CATALOG</a>
  </footer>
  <script src="app.js"></script>
</body>
</html>
"""


def main():
    ASSETS_FIG.mkdir(parents=True, exist_ok=True)
    ASSETS_TBL.mkdir(parents=True, exist_ok=True)

    # Copy figures & CSV tables cleanly into self-contained docs/assets/
    for f in FINDINGS:
        for fn in (f["fig_png"], f["fig_svg"]):
            shutil.copy2(ED_DIR / fn, ASSETS_FIG / fn)
        if f.get("fig2_png") and (ED_DIR / f["fig2_png"]).exists():
            shutil.copy2(ED_DIR / f["fig2_png"], ASSETS_FIG / f["fig2_png"])
        for fn, _ in f["csvs"]:
            shutil.copy2(TBL_DIR / fn, ASSETS_TBL / fn)
    if (TBL_DIR / "colab_3d_validation_summary.csv").exists():
        shutil.copy2(TBL_DIR / "colab_3d_validation_summary.csv", ASSETS_TBL / "colab_3d_validation_summary.csv")

    parsed_map = {}
    posts_map = {}
    for f in FINDINGS:
        parsed_map[f["num"]] = parse_explainer(ED_DIR / f["md"])
        posts_map[f["num"]] = parse_thread(ED_DIR / f["thread"])

    # Write index.html, finding-1..6.html, methods.html
    (DOCS / "index.html").write_text(build_index(parsed_map), encoding="utf-8")
    for idx, f in enumerate(FINDINGS):
        html_str = build_finding_page(idx, f, parsed_map[f["num"]], posts_map[f["num"]])
        (DOCS / f["slug"]).write_text(html_str, encoding="utf-8")
    (DOCS / "methods.html").write_text(build_methods_page(), encoding="utf-8")

    print("Built static website cleanly in:", DOCS)
    for p in sorted(DOCS.glob("*.html")):
        print(f"  {p.name:20s} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
