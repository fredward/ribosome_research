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
        "fig2_png": "finding1_non_ggq_arf1_fig2_3d.png",
        "fig2_caption": "Explicit-solvent cryo-EM ribosome MD (`8IP8`, `2.9 Å`, `3 × 2.5 ns`, `83.7k` atoms, whole-residue free PTC) proves `+2 Gln186` staples the eRF1 loop to keep the catalytic water pocket open. **a**, Final `2.5 ns` frames superposed on `28S U2506 / C2452 / A2451 + P-tRNA A76`: natural *Zestosphaera* `GGWSQ` (left) staples the upstream hairpin via `+2 Gln186` (`65%` HB to `His179–Arg181`), pinning `Trp184` back on `U2506/C2452` (`3.15–3.48 Å`) so `4.91` catalytic waters stay open (`1.74/10` Trp atoms in `5 Å`); knockout `GGWSA` (`+2 Q→A`, right) breaks the helix cap (`95% → 8%`) and flips `Trp184` `+124°` onto `A2451.N3` (`93%` HB, `3.12 Å`) and `A76` (`3.20 Å`), plugging the cavity (`10/10` Trp atoms, `1.33` waters). **b**, Equilibrium MD traces (`0.5–2.5 ns`, `5 × 400 ps` blocks): position-184 heavy atoms inside `5 Å` (`GGWSA 10.0/10` vs `WT 3.44` vs `GGWSQ 1.74`, `p_blk5 = 2.8 × 10⁻⁷`), mean PTC waters (`WT 5.11`, `GGWSQ 4.91`, `GGWSA 1.33`), and loop `Cα` RMSD (`GGWSQ 0.44 ± 0.02 Å` vs `WT 0.68 ± 0.01 Å` vs `GGWSA 1.07 ± 0.03 Å`, `p_blk5 = 7.2 × 10⁻⁷`). Both Trp runs start from identical clash-free rotamers; both still widen `184.N–A76.O2'` (`6.3–6.4 Å` vs WT `3.00 Å`).",
        "csvs": [("thread1_non_ggq_arf1.csv", "281 sole-copy non-GGQ archaeal aRF1 entries")],
        "short_hook": "Every known cell finishes building a protein using a release factor carrying the exact three-letter motif GGQ to cut the chain free. We found 278 single-copy archaea across eight lineages—including a cultured 82 °C hot-spring microbe—that replace GGQ with bulky residues and move the catalytic glutamine two positions down the chain.",
        "topics": ["Release factors", "Archaea", "Protein structure", "Inteins"],
        "methods": [
            ("Datasets", "10,122 GTDB R232 archaeal proteomes; raw paired-end Illumina reads SRR17771679 (Zestosphaera tikiterensis NZ3); cryo-EM PDB 8IP8 (2.90 Å WT), 6D90 (3.20 Å), and 6XA1 (2.80 Å)."),
            ("Screening", "Profile-HMM search (pyhmmer, Pfam eRF1_1 + eRF1_2) extracting the GGQ catalytic loop and intein insertions (>=80 aa) across all archaeal proteomes."),
            ("Adversarial controls", "Removed 496 aVLRF-1 rescue paralogs (Burroughs & Aravind, 2019); verified zero backup GGQ copies via six-frame genomic TBLASTN; verified GGW codon on 5/5 bidirectional Q38 Illumina reads; confirmed canonical 23S PTC and zero stop-codon readthrough."),
            ("3D modeling & MD", "Explicit-solvent cryo-EM MD on accommodated WT 8IP8 (3 × 2.5 ns, 83.7k atoms, Amber14/TIP3P-FB; GGWSQ 4.91 waters & 0.44 Å loop RMSD vs GGWSA 1.33 waters & 10/10 plugged cavity, p_blk5 = 2.84e-7), Track 2A cryo-EM-templated Nucleo (rna_pTM 0.738, ipTM 0.507), and Wave 1/2B Boltz-2 folding (exposing 33.7 Å excised-PTC collapse)."),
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
        "fig2_caption": "Track 2B Mega-Complex `Boltz-2` competition and host trimer modeling confirm that Phage Kremar `RF1-GGM::bL12` seizes canonical `Retron-Eco9 Site 1` and expels host `bL12`. **a**, Head-to-head `566`-token competition (`model_0`, `conf = 0.730`, `ipTM = 0.590`, `pTM = 0.787`): Kremar locks onto canonical `Site 1` (`Met1–Gln11 / Glu226–Asp235`, `10–11/13` residues, `454–471` atom pairs including `364` avidity contacts + `2` salt bridges from its fused `RF1-GGM` domain), expelling host *E. coli* `bL12-CTD` (`0/13` at Site 1 in `5/5` seeds) `~81 Å` away to secondary `Site 2` (`Asp176–Asp184`, `83–95` pairs). **b**, Full `768`-token host trimer (`Eco9 · bL12 · full RF1 + NAD+`, `model_0`, `conf = 0.734`): `RF1` Domain 1 (`α3: T64–E81`) sequesters `6/6` canonical `bL12` patch residues (`ipTM = 0.61`, `4/5` seeds) to block `Eco9 Site 1` (`0/13`), while `Eco9` directly engages `RF1` Domain 1 (`119–297` pairs, `5/5` seeds). **c**, Five-seed head-to-head `Eco9` atom contacts (`< 4.5 Å`, left: Kremar wins Site 1 in top-2 models `m0–m1` at `5.4×` host contacts; `m2–m4` dock peripherally while host `bL12` stays at Site 2 in `5/5` seeds) and Wave 1 pairwise `Eco9↔B ipTM` + salt-bridge counts (right).",
        "csvs": [("thread2_viral_bl12_chimeras.csv", "45 viral bL12 chimeras & anchor-free heads")],
        "short_hook": "Bacteria stop viral infections by sabotaging their own protein factories—tagging release factors or locking ribosomes into dormant pairs. Across 15,263 viral genomes, phages build free-floating decoy targets mimicking that exact defense checkpoint, alongside 42 giant phages carrying a four-gene kit to keep host ribosomes running.",
        "topics": ["Phages", "Release factors", "Ribosome hibernation", "Bacteria"],
        "methods": [
            ("Datasets", "15,263 NCBI RefSeq viral genomes (722,823 proteins), including 904 jumbo phages (>=200 kb) and 1,996 large viruses (>=100 CDS)."),
            ("Screening", "291 translation-factor, ribosomal-protein, tRNA-ligase, and hibernation Pfam HMMs run with pyhmmer; domain architecture and active-site extraction across all 1,942 viral hits."),
            ("Adversarial controls", "Size-controlled jumbo-phage comparison (42 RaiA+ vs 862 RaiA- >=200 kb); purged false-positive viral RMF (capsid hairpins), viral Prp (prohead proteases), ssrA-flank SmpB, and prophage-boundary host captures."),
            ("De novo 3D modeling", "Wave 1 pairwise 5-seed Boltz-2 co-folding (30 models) plus Track 2B Mega-Complex Boltz-2: 566-tok head-to-head competition (Eco9+bL12+Kremar+NAD; Kremar seizes Site 1 in top-2 models at 5.4× contacts, host bL12 expelled ~81 Å in 5/5) and 768-tok full host trimer (Eco9+bL12+RF1+NAD)."),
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
        "fig2_caption": "Three-way explicit-protonation MD (`7.5 ns`: `wt_ASN` vs neutral `pH 7 HIE` vs cationic `pH 4.6 HIP⁺¹`) and a sub-Å `3PLA` `5`-chain `Boltz-2` control separate co-adapted `Asn205` catalysis from pure pH `4.6` electrostatic repulsion. **a**, Aligned `2.5 ns` active-site frames (`Fibrillarin + SAH + A3/U4 RNA`): native *Picrophilus* `wt_ASN` (left) locks `N205–K166` (`2.84 Å`, `98%` HB) and `K166–U4.O2'` (`3.06 Å`, `96%` HB, `0.00` waters), whereas doubly protonated `HIP⁺¹` at pH `4.6` (right) repels `K166` (`HIP⁺¹–K166 = 5.60 Å`, `+2.21 Å` vs `HIE`) and breaks the triad (`K166–U4 → 5.76 Å`, `12%` HB). **b**, Equilibrium MD traces (`0–2.5 ns`, `5` blocks): `K166(NZ)→U4(O2')` (top) shows co-adapted pocket disruption even with neutral `HIE` (`5.20 Å`, `0%` HB, `p_blk5 = 1.33 × 10⁻⁴`, `2.36` waters) and late-trajectory expulsion in `HIP⁺¹` (`3.60 → 5.76 Å`); `pos205→K166(NZ)` (bottom) isolates **`+2.21 Å` pure electrostatic repulsion** (`3.39 → 5.60 Å`, `p_blk5 = 0.0024`). Bottom right callout: Track 2B `5`-chain `3PLA` holoenzyme control (`Boltz-2`, `680` tokens, `conf = 0.928`, Fib `0.45 Å`, catalytic RNA `0.63 Å`, `SAH 0.30 Å`, `K182–U4.O2' = 3.01 Å`).",
        "csvs": [("thread3_acidophile_fibrillarin.csv", "97 Thermoplasmataceae Fibrillarin entries & RefSeq controls")],
        "short_hook": "Microbes living in near-battery-acid springs keep an unusually acidic cell interior (pH 4.6), flipping the electric charge on histidine. Across 8,129 archaea, 58 of 59 exceptions to an essential RNA-modifying enzyme's active site occur inside these hyperacidophiles—swapping charged histidine for permanently neutral amino acids.",
        "topics": ["RNA modification", "Archaea", "Protein structure"],
        "methods": [
            ("Datasets", "10,122 GTDB R232 archaeal proteomes (8,129 true Fibrillarins); 6 cultured hyperacidophile RefSeq genomes; PDB 3PLA (2.95 Å, Sulfolobus box C/D RNP + RNA + SAH)."),
            ("Screening", "Pfam Fibrillarin, Nop5, L7Ae, and FtsJ/RlmE profiles across all archaea; full four-residue catalytic-tetrad (K60–D153–K182–H223) extraction."),
            ("Adversarial controls", "Filtered out divergent Class-I methyltransferase cross-hits; contrasted 59/59 crown hyperacidophiles against 32/32 basal moderate-acidophile Thermoplasmataceae; verified box C/D deletion via six-frame TBLASTN and contrasted against Nanoarchaeum equitans (Randau, 2012)."),
            ("3D modeling & MD", "Three-way explicit-protonation MD (7.5 ns: wt_ASN vs neutral pH 7 HIE vs pH 4.6 HIP+1; separating pocket co-adaptation p_blk5 = 1.33e-4 from +2.21 Å pure HIP+1 repulsion p_blk5 = 0.0024), Track 2B 5-chain 3PLA Boltz-2 control (conf 0.928, Fib 0.45 Å, cat6bp RNA 0.63 Å), plus Wave 1 Boltz-2/Nucleo triple controls."),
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
        "fig2_png": "finding4_hypusine_free_aif5a_fig2_3d.png",
        "fig2_caption": "Explicit-solvent `5GAK` `80S` E-site MD (`3 × 2.5 ns`, `51.4k` atoms, `59` whole-residue free E-site residues) validates *Aenigmarchaeota* `G50S + Lys51` as a rotamer-independent `25S` rRNA clamp and water bridge. **a**, Final `2.5 ns` frame of `G50S + Lys51` in the `5GAK` E-site: `Ser50.OG` clamps `25S G2968.O2'` (`2.84 Å`, `98%` strict HB, invariant from `75%` in v1 to `98%` in v2, locking the `Thr49–Gly53` turn), while unmodified `Lys51.NZ` binds `P-tRNA A76.OP2` (`3.30 Å` mean, `69%` HB) and recruits a `C75` bridging water (`57%` of frames). **b**, Equilibrium MD traces (`0.5–2.5 ns`): `pos50→25S rRNA` minimum heavy-atom distance (`G50S 2.83 ± 0.02 Å` vs `WT Gly50 3.50 ± 0.01 Å`, `p_blk5 = 4.0 × 10⁻⁸`) and contact occupancies (`Ser50.OG→G2968.O2'` `98%` vs `0%`, `p_blk5 = 1.04 × 10⁻⁶`; `pos51↔C75` bridging water `57%` vs `21%`; dual bridge `≤ 4.0 Å` `88%`). Honest v1/v2 reconciliation: `Arg51` vs `Lys51` bridging flipped with initial `χ₁` (`trans` in v1 → `97.5%` `C75` bridge vs `g⁻` in v2 → `25S` polyphosphate wall clamp `A2808 94%`), demonstrating `2.5 ns` kinetic rotamer trapping.",
        "csvs": [("thread4_dsless_aif5a.csv", "57 DS-null Arg51/Ser50, Methanonatronarchaeia & DS+ sister entries")],
        "short_hook": "Every eukaryote and nearly every archaeon relies on a rare chemical modification called hypusine to unstick ribosomes stalled on proline runs. Three independent archaeal lineages deleted the hypusine-making enzyme, swapped the target lysine for ordinary arginine, and purged triple-proline bottlenecks across their proteomes.",
        "topics": ["RNA modification", "Archaea", "Protein structure"],
        "methods": [
            ("Datasets", "10,122 GTDB R232 archaeal proteomes; single-cell raw Illumina reads SRR14170872; 3 complete RefSeq Methanonatronarchaeia genomes; PDB 5GAK (3.88 Å)."),
            ("Screening", "Profile-HMM scans for aIF5A, deoxyhypusine synthase (DS, PF01916), and bacterial EarP (PF10093); operon synteny mapping and proline-normalized proteome PP/PPP motif counting."),
            ("Adversarial controls", "Separated 95 paralogous VGTH copies from 37 sole-copy DS-null genomes; verified DS absence by six-frame TBLASTN; verified TSKHG on 34/34 bidirectional raw Illumina reads and synonymous codon wobble (AGG/AGA, AGC/AGT)."),
            ("3D modeling & MD", "Explicit-solvent 5GAK 80S E-site MD (3 × 2.5 ns, 51k atoms, whole-residue free E-site; G50S→G2968.O2' 98.0% strict HB, p_blk5 = 1.04e-6, + 57% C75 bridging waters; exposing Arg51/Lys51 2.5 ns kinetic rotamer trapping), Track 2A templated Nucleo (ipTM 0.713), plus Wave 1 Boltz-2 and 5GAK rotamer sweeps."),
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
        "fig2_caption": "`100%` unrestrained `6OG7` A-loop cryo-EM MD (`3 × 2.5 ns`, `158k` atoms) and Track 2A cryo-EM-templated `Nucleo v1.0.4` PTC docking confirm triple Watson–Crick rescue and direct `Met244 Sδ···C2555.N4` engagement. **a**, Unrestrained `23S` A-loop (`2551–2558`, RMSD `0.75–1.12 Å`): mismatch `C2555 + Y244` (left) crowds the loop and breaks `Arg245.O···C2555.N4` (`6%` HB, `3.88 Å`, `p_blk5 = 8.78 × 10⁻⁷` vs WT `99%`), whereas coevolved `C2555 + M244` (right, `0.94 ns` snapshot) relieves crowding to restore a triple Watson–Crick lock (`Arg245.O···N4` `2.83 Å`, `N···N3` `3.05 Å`, `NE/NH2···O2` `2.80–2.83 Å`). **b**, Track 2A `Nucleo v1.0.4` docking of full *Erysipelotrichales* `RF2` onto `6OG7`-templated `116`-nt `23S` PTC (`pLDDT 76.22`, `rna_pTM 0.753`, `ipTM 0.534`), placing `GGQ Gln251` on `U2584/U2585` (`2.14 Å`) and `RF2 244–258` facing `C2555`. **c**, Unrestrained MD equilibrium occupancy and time traces (`0–2.5 ns`): `9.3×` rescue of `Arg245.O···2555` (`56%` overall / `85%–100%` in `0.5–1.7 ns` vs `6%` mismatch), total H-bonds/frame (`2.50–3.15` in State 1; `2.04` mean vs `1.33`, `p_W = 5.5 × 10⁻⁷`), and a `1.65 ns` two-state switch into direct `Met244 Sδ···C2555.N4` contact (`min 2.99 Å`, `p_blk5 = 0.0046`).",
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
            ("3D modeling & MD", "100% unrestrained 6OG7 A-loop MD (3 × 2.5 ns, 158k atoms; 9.3× Arg245.O···C2555 rescue, triple WC lock, and 1.65 ns Met244 Sδ···C2555 switch min 2.99 Å, p_blk5 = 0.0046), Track 2A cryo-EM-templated Nucleo PTC docking (rna_pTM 0.753, ipTM 0.534), plus Wave 1 Boltz-2/Nucleo ChemMap."),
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
        "fig2_caption": "Track 2B full `~1,030`-token `ABCE1 + cognate aRF1 + 2×ATP` splitting complexes across 3 FeS dismantling stages (vs cryo-EM `3JAG`) and the `10/10` `Pth His94` refutation. **a**, Full splitting series (`20` models + `10` conflict-free `clean0cys` re-runs): Stage 1 `8-Cys` *P. abyssi* (`2× SF4`, `conf 0.837`, `AB ipTM 0.682`, `5/5` canonical `3JAG` `C-dom` lock) and Stage 2 `4-Cys` *Woesearchaeales* (`1× SF4`, `conf 0.803`, `5/5` canonical `3JAG` lock, `8–11/13` contacts) both engage `aRF1 C-domain` rigidly; Stage 3 `0-Cys` *Nanosalina* (`clean0cys`, `0× SF4`) closes `2×ATP` (`20/20`) and retains `aRF1 C-domain` docking (`6/10` across both `0-Cys` species) with a more plastic free wedge (`FeS pLDDT 57–62`). **b**, `Pth` `f__JACRBR01` (`H20R + E94H`) vs *E. coli* `3VJR` (`0.25 Å` RMSD): `10/10` `Boltz-2 + Nucleo` models show alternating `β`-strand geometry points `His94` `180°` onto the opposite `β`-face (`12.1 Å` from ancestral `His20`, `7.9 Å` from `Asp93`, `β-cos −0.96`), refuting direct `His94` base migration while placing `Arg20` in the cleft (`3.1 Å` to `Asp93`, `2.7 Å` to `Gln139`). **c**, Quantitative metrics: `2×ATP` pocket `ipTM` (`0.93–0.97`, `20/20` closed at `11.1 Å` vs `14.5 Å` `3JAG`), `aRF1 C-domain` docking rates, and `Pth` cleft orientation (`cos θ` vs distance to `Asp93 OD`).",
        "csvs": [
            ("thread6_abce1_dismantling.csv", "259 archaeal genomes spanning all four ABCE1 stages"),
            ("thread6_pth_his_migration.csv", "100 bacterial Pth genes (JACRBR01 + Turneriellales controls)"),
        ],
        "short_hook": "After a protein finishes, archaea and eukaryotes split the ribosome apart with an iron-sulfur motor (ABCE1), while bacteria clear dropped-off chains with an enzyme (Pth) conserved in 99.97% of species. Complete archaeal chromosomes dismantle ABCE1 into a folded metal-free wedge all the way to deletion—while 3D folding of sole-copy bacterial Pth catches a 1D sequence trap and reveals an Arg20-rewired active site.",
        "topics": ["Ribosome recycling", "Archaea", "Bacteria", "Protein structure"],
        "methods": [
            ("Datasets", "199,923 GTDB R232 proteomes (120,230 high-completeness bacteria, 4,442 archaea; 2.5M detailed active-site alignments), including 10 complete single-contig archaeal RefSeq chromosomes; PDB 3JAG (cryo-EM splitting complex), 2PTH (1.2 Å), 3VJR, and 3BK7."),
            ("Screening", "99 curated tRNA-modification, ribosome-recycling, and RQC Pfam HMMs streamed via pyhmmer; automated invariant-column breaker scan across 24 catalytic domains."),
            ("Adversarial controls", "BLASTP + six-frame genomic TBLASTN across 27 archaea cleanly filtered 14 short-HMM Fer4_RLI false negatives from true 4-Cys, 0-Cys, and deleted clades; Pth H20R+E94H sole-copy lineage verified Pth=1/PTH2=0/ArfB=0 by TBLASTN and contrasted against 2-copy Turneriellales natural controls."),
            ("De novo 3D modeling", "90 de novo models: Track 2B ~1,030-tok ABCE1+aRF1+2×ATP splitting complexes (20 models across 8/4/0-Cys + 10 conflict-free clean0cys re-runs vs 3JAG), plus Wave 1 ABCE1 monomer/Zn2+ tests (25 models) and Boltz-2/Nucleo Pth–tRNA complexes (35 models, 10/10 His94 refutation)."),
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
            item = re.sub(r"`\.\./scripts/([^`]+)`", r"`scripts/\1`", item)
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
          reads, whole-chromosome controls, <strong>43.0 ns of explicit-solvent cryo-EM molecular
          dynamics</strong>, <strong>275 de novo &amp; templated 3D atomic models</strong>, and
          Anthropic&rsquo;s <em>Claude Conjectures</em> Catalog I (<code>0 of 270</code> overlaps),
          and is paired with its explicit limitations and downloadable data.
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
          <span>43.0 ns MD &middot; 275 3D Models</span>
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
          available, experimental 3D structure mapping, <strong>43.0 ns explicit-solvent cryo-EM
          MD</strong>, <strong>275 Boltz-2 &amp; Nucleo 3D models</strong>, and literature/preprint
          auditing&mdash;while <strong>21+ apparent discoveries</strong> (including zombie rRNA
          pseudo-operons, Code-25 translation artifacts, paralog traps, and structural false leads)
          were explicitly retracted and logged.
        </p>
        <a class="btn-ghost" href="methods.html">Read Brief Methods &amp; Debunk Log &rarr;</a>
      </div>
      <div class="mini-metrics">
        <div class="mini-metric"><div class="val">199,923</div><div class="lbl">GTDB R232 Proteomes</div></div>
        <div class="mini-metric"><div class="val">171,857</div><div class="lbl">Prokaryotic 16S &amp; 23S</div></div>
        <div class="mini-metric"><div class="val">15,263</div><div class="lbl">RefSeq Viral Genomes</div></div>
        <div class="mini-metric"><div class="val">10 PDBs</div><div class="lbl">1.2–3.9 &Aring; Cryo-EM/X-ray</div></div>
        <div class="mini-metric"><div class="val">43.0 ns</div><div class="lbl">Explicit-Solvent Cryo-EM MD</div></div>
        <div class="mini-metric"><div class="val">275</div><div class="lbl">De Novo &amp; Templated 3D</div></div>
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
        fig2_toc = '<li><a href="#figure2"><span class="toc-num">03b</span><span>Figure 2 (3D + MD)</span></a></li>'
        fig2_html = f"""
      <figure id="figure2" class="figure-block">
        <div class="figure-frame">
          <img src="assets/figures/{f['fig2_png']}" alt="Figure 2 (3D structural and MD validation) for Finding {f['roman']}">
          <button class="zoom-btn" title="Zoom figure" aria-label="Zoom figure">&#x2922;</button>
        </div>
        <figcaption class="figure-caption">
          <div class="fig-label">Fig. 2 &middot; 3D Structural &amp; MD Validation</div>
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
        <a class="rail-btn" href="assets/tables/colab_md_and_megacomplex_summary.csv" download><span>CSV: Cryo-EM MD &amp; Mega</span><span>&darr;</span></a>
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
            <tr><td>All-Atom 3D Mutagenesis</td><td>10 cryo-EM / X-ray PDB structures (1.2–3.88 &Aring;, incl. <code>8IP8</code> &amp; <code>3JAG</code>)</td><td>Dunbrack rotamer sweeps, clash/H-bond audits, ChimeraX models</td></tr>
            <tr><td>De Novo 3D Co-Folding (Wave 1)</td><td>39 target complexes &times; 5 seeds = 195 models (31 Boltz-2 v2.2.1 + 8 Nucleo v1.0.4)</td><td>Independent two-model structural validation, ChemMap RNA reactivity, salt-bridge &amp; active-site geometry</td></tr>
            <tr><td>Cryo-EM Explicit-Solvent MD</td><td>43.0 ns across 25 trajectories (OpenMM 8.5, Amber14 + TIP3P-FB + 0.15 M KCl)</td><td>Whole-residue free active-site dynamics (<code>8IP8</code>, <code>3PLA</code>, <code>5GAK</code>, <code>6OG7</code>), explicit pH 4.6 <code>HIP+1</code> protonation, 5-block Welch statistics</td></tr>
            <tr><td>Mega-Complex Boltz-2</td><td>11 targets &times; 5 seeds = 55 models (up to 1,047 tokens, incl. 2 <code>clean0cys</code> MSA re-runs)</td><td>Full <code>ABCE1+aRF1+2&times;ATP</code> splitting complexes, <code>Eco9</code> head-to-head decoy competition &amp; host trimer, 5-chain <code>3PLA</code> holoenzyme</td></tr>
            <tr><td>Cryo-EM RNA-Templated Nucleo</td><td>5 targets &times; 5 samples = 25 models (Nucleo v1.0.4 post-CASP RNA templates)</td><td>Cryo-EM-templated 23S PTC + <code>RF2</code>/<code>aRF1</code> docking and <code>P-tRNA</code> + <code>aIF5A</code> complexes</td></tr>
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
              <th>3D Modeling, MD &amp; Mega-Complexes</th>
              <td>Active-site substitutions were modeled onto 10 experimental cryo-EM and crystal structures (PDB <code>8IP8</code>, <code>6D90</code>, <code>6XA1</code>, <code>5GAK</code>, <code>6OG7</code>, <code>7K00</code>, <code>1VQN</code>, <code>3PLA</code>, <code>2PTH</code>, <code>3VJR</code>, plus <code>3JAG</code> benchmarking) and stress-tested via 43.0 ns explicit-solvent OpenMM MD (Amber14 + TIP3P-FB + 0.15 M KCl, runtime-verified whole-residue free pockets, 5-block Welch tests) alongside 275 de novo and RNA-templated <code>Boltz-2 v2.2.1</code> and <code>Nucleo v1.0.4</code> models.</td>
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
        <div class="debunk-card">
          <h4>6. Structural &amp; MD stress-test catches (retracted 6D90, 0-Cys MSA conflict, Arg51 rotamer trapping &amp; excised PTC collapse)</h4>
          <p>Rigorous auditing of our GPU MD and mega-complex campaign caught four subtle failure modes before publication: (i) retiring retracted <code>PDB 6D90</code> (<code>eRF1 AAQ</code>) for the accommodated <code>2.9 &Aring;</code> WT cryo-EM structure <code>8IP8</code> refined Finding I&rsquo;s <code>+2 Gln186</code> mechanism to an intra-loop hairpin staple + water-cavity rescue (while transparently flagging the wider <code>184.N&ndash;A76.O2&apos;</code> gap); (ii) diagnosing a <code>96%</code> <code>8-Cys</code> homolog contamination in local MSAs that artificially collapsed Stage 3 <code>0-Cys ABCE1</code> FeS <code>pLDDT</code>, resolved via conflict-free N-masked <code>clean0cys</code> Nanohaloarchaeota re-runs; (iii) catching <code>2.5 ns</code> kinetic rotamer trapping of <code>Arg51</code> vs <code>Lys51</code> between v1 (<code>trans</code>) and v2 (<code>g&minus;</code>) in <code>5GAK</code> E-site MD while confirming <code>G50S</code> clamping is invariant; and (iv) reporting an honest negative for de novo <code>Boltz-2</code> on excised <code>116</code>-nt PTC + <code>P-tRNA</code> (<code>33.7 &Aring;</code> RNA collapse across 10/10 models), establishing that full-ribosome cryo-EM MD is strictly required.</p>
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
            <tr><th>Core Software</th><td>Python &ge; 3.10, <code>pyhmmer</code>, <code>HMMER 3</code>, <code>Infernal</code>, <code>Biopython</code>, <code>matplotlib</code>, <code>UCSF ChimeraX</code>, <code>OpenMM 8.5</code> (<code>Amber14</code>/<code>TIP3P-FB</code>), <code>Boltz-2 v2.2.1</code>, <code>Nucleo v1.0.4</code>.</td></tr>
            <tr><th>Verified CSV Tables</th><td>All 11 lightweight CSV tables (including <code>colab_3d_validation_summary.csv</code> across 195 Wave-1 models and <code>colab_md_and_megacomplex_summary.csv</code> across 43.0 ns MD + 80 Track 2A/2B models) are bundled directly under <code>docs/assets/tables/</code> (and <code>tables/</code> in the repository root) for immediate inspection without downloading multi-gigabyte databases.</td></tr>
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
          <li>43.0 ns cryo-EM MD (25 runs)</li>
          <li>275 de novo &amp; templated 3D models</li>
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
    for extra_csv in ("colab_3d_validation_summary.csv", "colab_md_and_megacomplex_summary.csv"):
        if (TBL_DIR / extra_csv).exists():
            shutil.copy2(TBL_DIR / extra_csv, ASSETS_TBL / extra_csv)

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
