# Breaking "Universal" Rules of the Ribosome Across 200,000 Genomes

**A global, open-data comparative genomics and 3D structural atlas of natural exceptions to textbook translation biology — across `199,923` GTDB R232 bacterial & archaeal genomes, `93,770` 16S rRNAs, `78,087` 23S rRNAs, `95,278` SILVA LSU rRNAs, and `15,263` RefSeq viruses — stress-tested with `43.0 ns` of explicit-solvent cryo-EM molecular dynamics (`25` trajectories) and `275` de novo & RNA-templated 3D atomic models (`Boltz-2 v2.2.1` & `Nucleo v1.0.4`).**

Every discovery below survived hostile validation: raw sequencing read checks, 6-frame genomic DNA searches, synonymous codon-wobble verification, contamination purging, explicit-solvent ribosome MD, and multi-seed 3D co-folding on experimental cryo-EM and crystal structures.

---

## Visual Showcase — Six Editorial Findings (`editorial_v2/`)

Each finding below includes a unified editorial **Figure 1** (mechanism schematic + alignments + controls), a brand-new **Figure 2 (3D + MD)** plate (explicit-solvent cryo-EM MD and/or Track 2A/2B `Boltz-2` + `Nucleo` structural validation), a structured explainer with explicit **Limitations**, a copy-paste X/Bluesky thread (`≤280` chars/post), and verified CSV data tables (including [`colab_3d_validation_summary.csv`](tables/colab_3d_validation_summary.csv) and [`colab_md_and_megacomplex_summary.csv`](tables/colab_md_and_megacomplex_summary.csv)). All six findings were cross-checked against Anthropic's *Claude Conjectures* (*Catalog I: Genome Gazing*, Dec 17, 2026; 270 conjectures) with **0 of 270** direct overlaps.

| # | Finding | Unified Editorial Figure | Explainer, Fig. 2 (3D + MD), Thread & Verified Data |
| :-: | :--- | :---: | :--- |
| **1** | **Breaking the Universal `GGQ` Stop Motif in Archaea** — `278` sole-copy archaeal release factors (`aRF1`) across 8 phyla (including cultured 82 °C *Zestosphaera tikiterensis*, `5/5` Q38 Illumina reads) replace `GGQ` with `GGW`/`GGM`/`GGF`/`GGY` + `+2'` `Gln`. In `8IP8` (`2.9 Å`) cryo-EM MD (`3 × 2.5 ns`), `+2 Gln186` staples the loop (`0.44` vs `1.07 Å`) and keeps `4.91` PTC waters open vs `1.33` in `GGWSA` (`p_blk5 = 2.84 × 10⁻⁷`). Plus `402` `aRF1` inteins. | ![Finding 1](editorial_v2/finding1_non_ggq_arf1_fig1.png) | [Explainer](editorial_v2/finding1_non_ggq_arf1.md) • [Fig. 2 (3D + MD)](editorial_v2/finding1_non_ggq_arf1_fig2_3d.png) • [Thread](editorial_v2/finding1_thread.md) • [`CSV`](tables/thread1_non_ggq_arf1.csv) |
| **2** | **Phage `bL12` Decoys Mirroring Retron-Eco9 & Anti-100S Rescue Kits** — `0/31` viral `bL12` proteins retain the ribosome-anchoring tail yet conserve all 6 docking residues, including `14/15` *Pseudomonas* *Vandenendeviridae* fusing dead `RF-1(GGM)` to `bL12`. In `566`-tok Mega-Complex `Boltz-2` competition, Phage Kremar seizes `Eco9` Site 1 (`5.4×` host contacts) and expels host `bL12` `~81 Å` in `5/5` seeds. Plus a 4-gene anti-100S guild across 42 jumbo phages. | ![Finding 2](editorial_v2/finding2_phage_counterdefense_fig1.png) | [Explainer](editorial_v2/finding2_phage_counterdefense.md) • [Fig. 2 (3D + MD)](editorial_v2/finding2_phage_counterdefense_fig2_3d.png) • [Thread](editorial_v2/finding2_thread.md) • [`CSV`](tables/thread2_viral_bl12_chimeras.csv) |
| **3** | **Hyperacidophile `Fibrillarin` Escapes the pH 4.6 Histidine Trap** — Extreme acidophiles (*Picrophilus*, *Ferroplasma*, cytoplasm pH 4.6) replace Fibrillarin's catalytic `His223` (`K–D–K–H → K–D–K–N/T`, `58/59` archaeal breakers). 3-way explicit-protonation MD (`7.5 ns`: `wt_ASN` vs `pH 7 HIE` vs `pH 4.6 HIP⁺¹`) separates co-adapted dry `Asn205` catalysis (`96%` HB) from `+2.21 Å` pure `HIP⁺¹` repulsion (`p_blk5 = 0.0024`), benchmarked by a `0.45 Å` 5-chain `3PLA` control. Plus box C/D deletion in `66/66` `ANME-1c`. | ![Finding 3](editorial_v2/finding3_acidophile_fibrillarin_fig1.png) | [Explainer](editorial_v2/finding3_acidophile_fibrillarin.md) • [Fig. 2 (3D + MD)](editorial_v2/finding3_acidophile_fibrillarin_fig2_3d.png) • [Thread](editorial_v2/finding3_thread.md) • [`CSV`](tables/thread3_acidophile_fibrillarin.csv) |
| **4** | **Hypusine-Free Archaeal `aIF5A` via Unmodified Arginine & `G50S`** — `37` DPANN archaea across 3 phyla delete `DS` and remodel `aIF5A` (`24` `Arg51`, `13` `G50S + Lys51`), purging triple-prolines (`PPP`) `2.8×` (and `59%` in *Methanonatronarchaeia*). `5GAK` 80S E-site MD (`3 × 2.5 ns`) confirms `G50S` as a rotamer-independent `25S G2968.O2'` clamp (`98%` strict HB, `p_blk5 = 1.04 × 10⁻⁶`) with `57%` `C75` bridging waters, while flagging `2.5 ns` `Arg51` rotamer trapping. | ![Finding 4](editorial_v2/finding4_hypusine_free_aif5a_fig1.png) | [Explainer](editorial_v2/finding4_hypusine_free_aif5a.md) • [Fig. 2 (3D + MD)](editorial_v2/finding4_hypusine_free_aif5a_fig2_3d.png) • [Thread](editorial_v2/finding4_thread.md) • [`CSV`](tables/thread4_dsless_aif5a.csv) |
| **5** | **Cross-Subunit rRNA ↔ Release-Factor Co-Evolution (`23S` & `16S`)** — Bacterial `23S U2555→C` across 8 phyla drives both `RF1`/`RF2` to swap `Tyr244→Met`; `100%` unrestrained `6OG7` A-loop MD (`3 × 2.5 ns`) shows `Y244M` rescues `Arg245.O···C2555` `9.3×` (`6% → 56%`), unlocks a triple WC lock (`2.5–3.2` HBs/frame), and switches at `1.65 ns` to direct `Met244 Sδ···C2555.N4` (`min 2.99 Å`, `p_blk5 = 0.0046`), backed by templated `Nucleo` (`rna_pTM 0.753`). Plus *Iainarchaeales* `16S C1054U` + `NIKS-P` and the `2507–2582` rule. | ![Finding 5](editorial_v2/finding5_rrna_rf_coevolution_fig1.png) | [Explainer](editorial_v2/finding5_rrna_rf_coevolution.md) • [Fig. 2 (3D + MD)](editorial_v2/finding5_rrna_rf_coevolution_fig2_3d.png) • [Thread](editorial_v2/finding5_thread.md) • [`23S CSV`](tables/thread5_u2555c_rf_coev.csv) • [`16S CSV`](tables/thread5_iainarchaeota_c1054u_arf1.csv) • [`PTC CSV`](tables/thread5_ptc_2507_2582.csv) |
| **6** | **Four-Stage Dismantling of Archaeal `ABCE1` & Rewired Bacterial `Pth`** — Archaeal `ABCE1` steps from `8-Cys` → `4-Cys` (`32/32` *Woesearchaeales*) → `0-Cys` (`4/4` complete RefSeq *Nanosalinaceae*) → deletion (`86/86` *Micrarchaeales*); `~1,030`-tok Mega-Complex `Boltz-2` closes `2×ATP` (`20/20`) and locks `aRF1 C-dom` in Stage 1 (`5/5`), Stage 2 (`5/5`), and `clean0cys` Stage 3 (`6/10`, plastic wedge). In `f__JACRBR01` `Pth` (`H20R+E94H`), `10/10` `Boltz-2 + Nucleo` models **refute** direct `His94` base migration (`180°` opposite β-face) and reveal `Arg20–Asp93–Gln139` rewiring. | ![Finding 6](editorial_v2/finding6_abce1_and_pth_fig1.png) | [Explainer](editorial_v2/finding6_abce1_and_pth.md) • [Fig. 2 (3D + MD)](editorial_v2/finding6_abce1_and_pth_fig2_3d.png) • [Thread](editorial_v2/finding6_thread.md) • [`ABCE1 CSV`](tables/thread6_abce1_dismantling.csv) • [`Pth CSV`](tables/thread6_pth_his_migration.csv) |

---

## What Was Screened

| Atlas Track | Dataset & Scale | Core Script / Data |
| :--- | :--- | :--- |
| **Tracks A + B (Translation Factors & Inteins)** | `199,923` GTDB R232 proteomes (`2.1M` factor hits, `1.1M` GTPases, `354k` intein candidates) | [`scripts/run_tracks_ab_199k.py`](scripts/run_tracks_ab_199k.py) |
| **Track C (Virosphere Translation Machinery)** | `15,263` NCBI RefSeq viruses (`722,823` proteins × `291` translation HMMs) | [`scripts/run_track_c_refseq_viral.py`](scripts/run_track_c_refseq_viral.py) |
| **Track D (Full Ribosomal Proteins & rRNA MTases)** | `199,923` GTDB R232 proteomes × `71` RP, MTase & protease HMMs | [`scripts/run_track_d_full_ribo_199k.py`](scripts/run_track_d_full_ribo_199k.py) |
| **Track F1 (3-Domain + Organelle LSU rRNA)** | `95,278` SILVA 138.2 `LSURef_NR99` sequences (`87,311` full-coverage core) | [`scripts/run_track_f1_silva_lsu.py`](scripts/run_track_f1_silva_lsu.py) |
| **Track F2 (Prokaryotic 23S rRNA Atlas)** | `78,087` GTDB R232 23S rRNAs (`68,900` high-coverage core + 4-way protein joins) | [`scripts/run_track_f2_gtdb_23s.py`](scripts/run_track_f2_gtdb_23s.py) |
| **Track H-16S (Prokaryotic 16S Decoding Atlas)** | `93,770` GTDB R232 16S rRNAs (`88,481` Bacteria + `5,289` Archaea) | [`scripts/run_track_h_16s_94k.py`](scripts/run_track_h_16s_94k.py) |
| **Track G+H (tRNA-Mod & RQC/Hibernation)** | `199,923` GTDB R232 proteomes × `99` tRNA-modification & rescue HMMs | [`scripts/run_track_gh_199k.py`](scripts/run_track_gh_199k.py) |
| **Track E (All-Atom 3D Mutagenesis)** | `10` cryo-EM & X-ray structures (`8IP8`, `6D90`, `6XA1`, `5GAK`, `6OG7`, `7K00`, `1VQN`, `3PLA`, `2PTH`, `3VJR` + `3JAG`) | [`scripts/analyze_e1.py`](scripts/analyze_e1.py) – [`analyze_e6_full.py`](scripts/analyze_e6_full.py) |
| **Wave 1 De Novo 3D Co-Folding** | `39` target complexes × `5` seeds = `195` models (`31` `Boltz-2 v2.2.1` + `8` `Nucleo v1.0.4`) | [`tables/colab_3d_validation_summary.csv`](tables/colab_3d_validation_summary.csv) |
| **Track 3 Cryo-EM Explicit-Solvent MD** | `43.0 ns` across `25` trajectories (`OpenMM 8.5`, `Amber14 + TIP3P-FB + 0.15 M KCl`, whole-residue free pockets) | [`tables/colab_md_and_megacomplex_summary.csv`](tables/colab_md_and_megacomplex_summary.csv) |
| **Track 2B Mega-Complex Boltz-2** | `11` targets × `5` seeds = `55` models (up to `1,047` tokens, incl. `clean0cys` MSA controls) | [`tables/colab_md_and_megacomplex_summary.csv`](tables/colab_md_and_megacomplex_summary.csv) |
| **Track 2A Cryo-EM RNA-Templated Nucleo** | `5` targets × `5` samples = `25` models (`Nucleo v1.0.4` post-CASP RNA templates) | [`tables/colab_md_and_megacomplex_summary.csv`](tables/colab_md_and_megacomplex_summary.csv) |

---

## Repository Structure

```text
.
├── README.md          # Project overview, visual showcase, and transparency log
├── LICENSE            # MIT License
├── docs/              # Self-contained GitHub-Pages-ready static website (open docs/index.html)
├── editorial_v2/      # Unified 2-color editorial figures (PNG + SVG), explainers & calm threads
├── threads/           # Original 16:9 mobile-feed X / Bluesky threads (every post <=280 chars)
├── figures/           # Original 16:9 (1600x900, 300-DPI) plain-English MSAs, operons & 3D figures
├── tables/            # Lightweight, verified CSV tables exported directly from our atlases
└── scripts/           # Core Python screening, 3D modeling, figure & website generator scripts
```

*(Note: Multi-gigabyte intermediate SQLite databases, raw genome tarballs, and full PDB/mmCIF structure archives are intentionally excluded to keep this repository lightweight and fast to clone.)*

---

## Quick Start & Dependencies

### Core Requirements
- **Python `>= 3.10`**
- **Sequence & HMM screening:** [`pyhmmer`](https://github.com/althonos/pyhmmer), [`HMMER 3`](http://hmmer.org/), [`Infernal`](http://eddylab.org/infernal/) (for rRNA covariance models), [`Biopython`](https://biopython.org/)
- **Data analysis & plotting:** `numpy`, `scipy`, `matplotlib`, `pillow`
- **3D atomic modeling, MD & rendering:** [`UCSF ChimeraX`](https://www.cgl.ucsf.edu/chimerax/) (`--nogui --offscreen`), [`OpenMM 8.5`](https://openmm.org/) (`Amber14` + `TIP3P-FB`), `Boltz-2 v2.2.1`, `Nucleo v1.0.4`

```bash
# Example: install Python dependencies
pip install pyhmmer biopython numpy scipy matplotlib pillow

# Explore the verified CSV tables right away (no external downloads needed!)
head -n 20 tables/thread4_dsless_aif5a.csv
head -n 20 tables/colab_md_and_megacomplex_summary.csv
```

---

## What We Tested & Debunked (Scientific Transparency)

Large-scale genomic screens generate seductive artifacts unless every hit is attacked adversarially. We explicitly **retracted or debunked 21+ apparent discoveries** before publishing a single result — including:

1. **Conserved `16S–23S` "zombie" pseudo-operons (`f__DTJY01`, `f__UBA6077`, `g__Arsenophonus`, `g__Steffania`):** Looked like radical catalytic-core mutations (`G530A`, `G926A`, `C1054A`), until inspecting all rRNA copies revealed an intact canonical operon alongside a decaying minor-copy pseudogene that database pipelines had picked by accident.
2. **All 8 apparent bacterial `23S U2507–A2582` MAGs:** Auditing every hit against `12,666` SILVA references proved `3/8` were eukaryotic mitochondrial contigs, `2/8` were cross-phylum chimeras, and `1/8` was a pseudogene — establishing **zero** genuine bacterial clade flips across `65,216` bacterial genomes!
3. **`uL11 R65K` as a universal bacterial sarcin–ricin loop (`G:GAAA`) co-evolution law:** Looked significant in small screens, but collapsed completely at `65,216`-genome family-stratified power (and actually reversed direction in *Arenicellales*).
4. **Eukaryotic `28S` database traps in SILVA:** Apparent fungal and plant active-site mutations turned out to be Ascomycete RIP/CpG-deaminated pseudogenes and a *Trichinella* reverse-transcription artifact at `m3U2584`.
5. **Paralog traps (`aVLRF-1` vs canonical `aRF1`, and `VGTH` vs `aIF5A`):** We rigorously separated `496` `aVLRF-1` ribosome-rescue paralogs (Burroughs & Aravind 2019) from our `278+` sole-copy canonical `aRF1` breakers, and separated `95` *Woesearchaeales* `VGTH` paralogs from our `37` sole-copy `DS`-null `aIF5A` breakers.
6. **3D & MD structural catches:** `10/10` `Boltz-2 + Nucleo` models refuted direct `Pth His94` general-base migration (`180°` opposite β-face); retiring retracted `PDB 6D90` for accommodated WT `8IP8` MD refined Finding I's `+2 Gln186` mechanism to an intra-loop hairpin staple + water-cavity rescue; diagnosing a `96%` `8-Cys` MSA conflict resolved `0-Cys ABCE1` via `clean0cys` re-runs; `5GAK` MD exposed `2.5 ns` `Arg51` rotamer trapping while confirming invariant `G50S` clamping; and `10/10` de novo `Boltz-2` runs documented excised `116`-nt PTC collapse (`33.7 Å`), proving full-ribosome MD is required.
7. **Cleanly credited prior work & independent controls:** We explicitly credit **Sorokin, Makarova & Koonin (2017)** (*Nat. Microbiol.*) for first noting `DYS1` absence in *Methanonatronarchaeia*, **Nissley et al. (2023 *NAR*; 2025 *Nat. Microbiol.*)** for archaeal `U2555C` thermostability and *Pyrobaculum* active-site plasticity, **Beck, Davis & Laub (Nov 2026 *bioRxiv*)** for bacterial Retron-Eco9 targeting `bL12` and `RF1`/`RF2`, **Randau (2012)** for *Nanoarchaeum equitans* retaining box C/D sRNAs, and **Mukherjee et al. (Aug 2026 *bioRxiv*)** for the backup `bL27` protease `Rrp` (which we directly ruled out in *Omnitrophota*).

---

## License

Released under the [MIT License](LICENSE). All CSV tables, scripts, and plain-English figures are free to reuse with attribution.
