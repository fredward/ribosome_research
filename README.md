# Breaking "Universal" Rules of the Ribosome Across 200,000 Genomes

**A global, open-data comparative genomics and 3D structural atlas of natural exceptions to textbook translation biology — across `199,923` GTDB R232 bacterial & archaeal genomes, `93,770` 16S rRNAs, `78,087` 23S rRNAs, `95,278` SILVA LSU rRNAs, and `15,263` RefSeq viruses.**

Every discovery below survived hostile validation: raw sequencing read checks, 6-frame genomic DNA searches, synonymous codon-wobble verification, contamination purging, and all-atom 3D modeling on experimental cryo-EM and crystal structures.

---

## Visual Showcase — Six Editorial Findings (`editorial_v2/`)

Each finding below includes a single calm, unified editorial Figure 1 (pairing a `seen` vs `proposed` mechanism schematic with real sequence alignments, 3D atomic models, and controls), a structured explainer with explicit **Limitations**, a copy-paste X/Bluesky thread (`≤280` chars/post), and verified CSV data tables. All six findings were cross-checked against Anthropic's *Claude Conjectures* (*Catalog I: Genome Gazing*, Dec 17, 2026; 270 conjectures) with **0 of 270** direct overlaps.

| # | Finding | Unified Editorial Figure | Explainer, Thread & Verified Data |
| :-: | :--- | :---: | :--- |
| **1** | **Breaking the Universal `GGQ` Stop Motif in Archaea** — `278` sole-copy archaeal release factors (`aRF1`) across 8 phyla (including cultured 82 °C *Zestosphaera tikiterensis*, verified on `5/5` Q38 Illumina reads) replace `GGQ` with `GGW`/`GGM`/`GGF`/`GGY` + a relocated `+2'` glutamine (`SQ`), alongside the first `402` inteins inside a release factor. | ![Finding 1](editorial_v2/finding1_non_ggq_arf1_fig1.png) | [Explainer](editorial_v2/finding1_non_ggq_arf1.md) • [Thread](editorial_v2/finding1_thread.md) • [`CSV`](tables/thread1_non_ggq_arf1.csv) |
| **2** | **Phage `bL12` Decoys Mirroring Retron-Eco9 & Anti-100S Rescue Kits** — `0/31` viral `bL12` proteins retain the ribosome-anchoring tail yet conserve all 6 docking residues, including `14/15` *Pseudomonas* *Vandenendeviridae* fusing dead `RF-1(GGM)` to `bL12` — directly mirroring bacterial Retron-Eco9 (Beck, Davis & Laub, Nov 2026). Plus a 4-gene anti-100S guild across 42 jumbo phages (`13` lineages). | ![Finding 2](editorial_v2/finding2_phage_counterdefense_fig1.png) | [Explainer](editorial_v2/finding2_phage_counterdefense.md) • [Thread](editorial_v2/finding2_thread.md) • [`CSV`](tables/thread2_viral_bl12_chimeras.csv) |
| **3** | **Hyperacidophile `Fibrillarin` Escapes the pH 4.6 Histidine Trap** — Extreme acidophiles (*Picrophilus*, *Ferroplasma*, cytoplasm pH 4.6) replace Fibrillarin's catalytic `His223` (`K–D–K–H → K–D–K–N/T`, `58/59` archaeal breakers) to avoid `+1/+1` electrostatic clashing with `Lys60`, while `66/66` ANME-1c archaea delete the entire box C/D machinery. | ![Finding 3](editorial_v2/finding3_acidophile_fibrillarin_fig1.png) | [Explainer](editorial_v2/finding3_acidophile_fibrillarin.md) • [Thread](editorial_v2/finding3_thread.md) • [`CSV`](tables/thread3_acidophile_fibrillarin.csv) |
| **4** | **Hypusine-Free Archaeal `aIF5A` via Unmodified Arginine** — `24` archaea across 3 DPANN phyla surgically delete the hypusine enzyme (`DS`) and replace `Lys51` with unmodified `Arg51` (`21` clash-free bridging poses vs `0/3,448` for unmodified `Lys51`), purging triple-prolines (`PPP`) `2.8×` across their proteomes (and solving the 2017 *Methanonatronarchaeia* mystery). | ![Finding 4](editorial_v2/finding4_hypusine_free_aif5a_fig1.png) | [Explainer](editorial_v2/finding4_hypusine_free_aif5a.md) • [Thread](editorial_v2/finding4_thread.md) • [`CSV`](tables/thread4_dsless_aif5a.csv) |
| **5** | **Cross-Subunit rRNA ↔ Release-Factor Co-Evolution (`23S` & `16S`)** — Bacterial `23S U2555→C` across 8 phyla drives BOTH `RF1` and `RF2` to swap `Tyr244→Met` (`3.3 Å` sulfur H-bond), while archaeal *Iainarchaeales* `16S C1054→U` (`82/83`) locks in `aRF1 NIKS-K→P` (`92%` of all archaeal `NIKS-P`) and `YRCD→YWCD`. Plus the 3-domain `C2507–G2582` minor-groove rule. | ![Finding 5](editorial_v2/finding5_rrna_rf_coevolution_fig1.png) | [Explainer](editorial_v2/finding5_rrna_rf_coevolution.md) • [Thread](editorial_v2/finding5_thread.md) • [`23S CSV`](tables/thread5_u2555c_rf_coev.csv) • [`16S CSV`](tables/thread5_iainarchaeota_c1054u_arf1.csv) • [`PTC CSV`](tables/thread5_ptc_2507_2582.csv) |
| **6** | **Four-Stage Dismantling of Archaeal `ABCE1` & Histidine Migration in Bacterial `Pth`** — Across complete RefSeq chromosomes, archaeal `ABCE1` steps from `8-Cys` → `4-Cys` (Cluster II deleted in `32/32` *Woesearchaeales*) → `0-Cys` iron-sulfur-free (`4/4` complete RefSeq *Nanosalinaceae*) → complete deletion (`86/86` *Micrarchaeales*). In bacteria, sole-copy `Pth` in `28/28` *Chloroflexota* `f__JACRBR01` migrates its catalytic base from `His20→Arg` to `Glu94→His`. | ![Finding 6](editorial_v2/finding6_abce1_and_pth_fig1.png) | [Explainer](editorial_v2/finding6_abce1_and_pth.md) • [Thread](editorial_v2/finding6_thread.md) • [`ABCE1 CSV`](tables/thread6_abce1_dismantling.csv) • [`Pth CSV`](tables/thread6_pth_his_migration.csv) |

---

## What Was Screened

| Atlas Track | Dataset & Scale | Core Script |
| :--- | :--- | :--- |
| **Tracks A + B (Translation Factors & Inteins)** | `199,923` GTDB R232 proteomes (`2.1M` factor hits, `1.1M` GTPases, `354k` intein candidates) | [`scripts/run_tracks_ab_199k.py`](scripts/run_tracks_ab_199k.py) |
| **Track C (Virosphere Translation Machinery)** | `15,263` NCBI RefSeq viruses (`722,823` proteins × `291` translation HMMs) | [`scripts/run_track_c_refseq_viral.py`](scripts/run_track_c_refseq_viral.py) |
| **Track D (Full Ribosomal Proteins & rRNA MTases)** | `199,923` GTDB R232 proteomes × `71` RP, MTase & protease HMMs | [`scripts/run_track_d_full_ribo_199k.py`](scripts/run_track_d_full_ribo_199k.py) |
| **Track F1 (3-Domain + Organelle LSU rRNA)** | `95,278` SILVA 138.2 `LSURef_NR99` sequences (`87,311` full-coverage core) | [`scripts/run_track_f1_silva_lsu.py`](scripts/run_track_f1_silva_lsu.py) |
| **Track F2 (Prokaryotic 23S rRNA Atlas)** | `78,087` GTDB R232 23S rRNAs (`68,900` high-coverage core + 4-way protein joins) | [`scripts/run_track_f2_gtdb_23s.py`](scripts/run_track_f2_gtdb_23s.py) |
| **Track H-16S (Prokaryotic 16S Decoding Atlas)** | `93,770` GTDB R232 16S rRNAs (`88,481` Bacteria + `5,289` Archaea) | [`scripts/run_track_h_16s_94k.py`](scripts/run_track_h_16s_94k.py) |
| **Track G+H (tRNA-Mod & RQC/Hibernation)** | `199,923` GTDB R232 proteomes × `99` tRNA-modification & rescue HMMs | [`scripts/run_track_gh_199k.py`](scripts/run_track_gh_199k.py) |
| **Track E (All-Atom 3D Mutagenesis)** | Experimental cryo-EM & X-ray structures (`6D90`, `6XA1`, `5GAK`, `6OG7`, `7K00`, `1VQN`, `3PLA`, `1CTF`, `4V5F`) | [`scripts/analyze_e1.py`](scripts/analyze_e1.py) – [`analyze_e6_full.py`](scripts/analyze_e6_full.py) |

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
- **3D atomic modeling & rendering:** [`UCSF ChimeraX`](https://www.cgl.ucsf.edu/chimerax/) (`--nogui --offscreen`)

```bash
# Example: install Python dependencies
pip install pyhmmer biopython numpy scipy matplotlib pillow

# Explore the verified CSV tables right away (no external downloads needed!)
head -n 20 tables/thread4_dsless_aif5a.csv
head -n 20 tables/thread5_u2555c_rf_coev.csv
```

---

## What We Tested & Debunked (Scientific Transparency)

Large-scale genomic screens generate seductive artifacts unless every hit is attacked adversarially. We explicitly **retracted or debunked 21+ apparent discoveries** before publishing a single result — including:

1. **Conserved `16S–23S` "zombie" pseudo-operons (`f__DTJY01`, `f__UBA6077`, `g__Arsenophonus`, `g__Steffania`):** Looked like radical catalytic-core mutations (`G530A`, `G926A`, `C1054A`), until inspecting all rRNA copies revealed an intact canonical operon alongside a decaying minor-copy pseudogene that database pipelines had picked by accident.
2. **All 8 apparent bacterial `23S U2507–A2582` MAGs:** Auditing every hit against `12,666` SILVA references proved `3/8` were eukaryotic mitochondrial contigs, `2/8` were cross-phylum chimeras, and `1/8` was a pseudogene — establishing **zero** genuine bacterial clade flips across `65,216` bacterial genomes!
3. **`uL11 R65K` as a universal bacterial sarcin–ricin loop (`G:GAAA`) co-evolution law:** Looked significant in small screens, but collapsed completely at `65,216`-genome family-stratified power (and actually reversed direction in *Arenicellales*).
4. **Eukaryotic `28S` database traps in SILVA:** Apparent fungal and plant active-site mutations turned out to be Ascomycete RIP/CpG-deaminated pseudogenes and a *Trichinella* reverse-transcription artifact at `m3U2584`.
5. **Paralog traps (`aVLRF-1` vs canonical `aRF1`, and `VGTH` vs `aIF5A`):** We rigorously separated `496` `aVLRF-1` ribosome-rescue paralogs (Burroughs & Aravind 2019) from our `278+` sole-copy canonical `aRF1` breakers, and separated `95` *Woesearchaeales* `VGTH` paralogs from our `37` sole-copy `DS`-null `aIF5A` breakers.
6. **Cleanly credited prior work & independent controls:** We explicitly credit **Sorokin, Makarova & Koonin (2017)** (*Nat. Microbiol.*) for first noting `DYS1` absence in *Methanonatronarchaeia*, **Nissley et al. (2023 *NAR*; 2025 *Nat. Microbiol.*)** for archaeal `U2555C` thermostability and *Pyrobaculum* active-site plasticity, **Beck, Davis & Laub (Nov 2026 *bioRxiv*)** for bacterial Retron-Eco9 targeting `bL12` and `RF1`/`RF2`, **Randau (2012)** for *Nanoarchaeum equitans* retaining box C/D sRNAs, and **Mukherjee et al. (Aug 2026 *bioRxiv*)** for the backup `bL27` protease `Rrp` (which we directly ruled out in *Omnitrophota*).

---

## License

Released under the [MIT License](LICENSE). All CSV tables, scripts, and plain-English figures are free to reuse with attribution.
