# Archaea replace the universal three-letter motif (GGQ) that cuts finished proteins free

## SIGNIFICANCE IF TRUE

When a cell finishes assembling a protein, a specialized "release factor" reaches into the ribosome and uses a water molecule to snip the completed chain free. For thirty years, a specific three-amino-acid motif (`GGQ`) at the tip of that factor was thought to be chemically irreplaceable across all domains of life. Finding 278 archaeal genomes—including a cultured 82 °C hot-spring microbe—with no backup `GGQ` gene suggests that life's protein-release mechanism is not locked to a single chemical solution, and that moving the key glutamine just two positions down the chain can still get the job done.

## SUMMARY

Every ribosome needs a clean way to stop. When the protein-building machinery reaches a "stop" instruction on an mRNA transcript, a release factor inserts a narrow loop into the ribosome's active center. Across bacteria, archaea, and eukaryotes alike, that loop carries the exact three-letter motif `GGQ` (glycine–glycine–glutamine), whose glutamine positions a water molecule to sever the finished protein from its RNA tether. Surveying `10,122` archaeal genomes—and filtering out known rescue-factor lookalikes (`aVLRF-1`; Burroughs & Aravind, 2019)—we found `278` archaea across eight phyla (`281` sequences total) that carry only a single release factor (`aRF1`) and have replaced `GGQ` with bulky hydrophobic residues (`GGW`, `GGM`, `GGF`, `GGY`) or polar `GGS`, with no backup `GGQ` copy anywhere on the chromosome.

The genomes themselves point to how this works. In `92%` of lineages with a bulky replacement, a second glutamine appears two positions downstream (`GGx–SQ`, compared with `16%` of standard `GGQ` archaea), and close evolutionary relatives carry `GGQ–SQ` first as a stepping stone. Raw DNA sequencing reads (`SRR17771679`) from a cultured 82 °C New Zealand hot-spring isolate (*Zestosphaera tikiterensis* NZ3; St. John et al., 2019) confirm `GGW` on `5 of 5` high-quality reads, and 3D atomic modeling inside the ribosome (PDB `6D90`) shows the bulky tryptophan (`Trp185`) sitting cleanly in the old pocket while the relocated glutamine (`+2' Gln187`) swings within `3.0 Å` of catalytic ribosomal RNA (`A2602`). Independently, one *Micrarchaeota* order (`CABMEP01`, `9 of 9` genomes) fixes polar `GGS–SA` without the extra glutamine, and the same screen uncovers the first `402` self-splicing protein elements (inteins) inserted directly inside a release factor. An audit of Anthropic's *Claude Conjectures* Catalog I (`270` conjectures, Dec 2026) confirms `0 of 270` overlap.

![Fig. 1](finding1_non_ggq_arf1_fig1.png)

**Fig. 1** *Sole-copy archaeal release factors replace the universal GGQ motif with a bulky slot-0 residue and a relocated `+2'` glutamine. **a**, In canonical translation termination (left), the sole archaeal release factor (`aRF1`) inserts `GGQ` into the peptidyl-transferase center so glutamine positions a catalytic water molecule to release the finished protein. Across `278` sole-copy archaea spanning eight phyla (right), bulky `Trp`, `Met`, `Phe`, or `Tyr` replaces the slot-0 glutamine (`seen`), while a paired `+2'` glutamine (`GGx–SQ`, `seen`) is proposed to swing `3.0 Å` toward ribosomal RNA `A2602` to rescue hydrolysis (`proposed`, dashed outlines). **b**, Catalytic-loop sequence alignment across human `eRF1`, canonical *Pyrococcus furiosus*, basal stepping-stone *Zestosphaeraceae* (`GGQ–SQ`, `8 of 8` genomes), cultured 82 °C *Zestosphaera tikiterensis* (`GGW–SQ`), *Aenigmatarchaeota* (`108 GGW` and `72 GGM`), *Thermoplasmatota* (`GGF–SQ`), and *Micrarchaeota* order `CABMEP01` (`GGS–SA`, `9 of 9`). Only slot 0 and the `+2'` rescue position are colored. **c**, All-atom model of `GGW–SQ` inside the eukaryotic/archaeal termination pocket (PDB `6D90`), showing `Trp185` occupying the canonical pocket with zero steric clashes while `+2' Gln187` reaches `3.0 Å` to `A2602`, alongside raw-read confirmation (`5 of 5` Q38 reads in `SRR17771679`) and the `402` newly identified `aRF1` inteins.*

## SUPPORTING EVIDENCE

### 1. Sole-copy `aRF1` variants replace `GGQ` across eight archaeal phyla and pair strongly with `+2'` glutamine

After removing `496` `aVLRF-1` rescue paralogs and verifying six-frame genomic translations to exclude unannotated canonical copies, `278` archaeal genomes retain a single full-length `aRF1` gene lacking `GGQ` (`168 GGW`, `75 GGM`, `18 GGF`, `16 GGS`, and `4 GGY` across `281` table entries). Among lineages carrying a bulky hydrophobic residue (`W`, `M`, `F`, or `Y`) at slot 0, `92%` of clades encode glutamine at the `+2'` position (`GGx–SQ`), versus `16%` of canonical `GGQ` archaea. In *Zestosphaeraceae*, all `8 of 8` basal genomes already carry `GGQ–SQ` prior to the `Q → W` transition in *Zestosphaera*, indicating a permissive stepping-stone state. Independently, all `9 of 9` genomes in *Micrarchaeota* order `CABMEP01` fix `GGS–SA` using diverse serine codons without recruiting `+2' Gln`.

> **LIMITATIONS:** Most of the `278` assemblies are metagenome-assembled genomes (MAGs) of varying completeness, so an unrecovered canonical `aRF1` copy cannot be ruled out in every individual incomplete MAG. In addition, sequence co-occurrence alone does not distinguish whether `+2' Gln` directly coordinates the nucleophilic water molecule or instead stabilizes the distorted catalytic loop while ribosomal RNA or an uncharacterized co-factor drives hydrolysis.

### 2. Raw sequencing reads from cultured *Zestosphaera tikiterensis* NZ3 rule out assembly or sequencing artifacts

The cultured hyperthermophilic crenarchaeon *Zestosphaera tikiterensis* NZ3 (`GB_GCA_003056265.1`, isolated from an 82 °C geothermal spring in New Zealand) encodes a sole-copy `aRF1` (`NBVN01000004.1_111`, `361` aa) with the motif `GGWSQ`. Inspecting the original paired-end Illumina sequencing reads (`SRR17771679`) directly across the catalytic-loop codon confirms `GGT-GGT-TGG` (`GGW`) in `5 of 5` bidirectional reads (`3` forward, `2` reverse) at Phred quality `Q37–Q38`, with `0` reads supporting `GGQ`.

> **LIMITATIONS:** Read depth over this exact locus in `SRR17771679` is `5` reads, and genomic DNA reads cannot rule out post-transcriptional RNA editing, programmed translational recoding, or post-translational modification of the expressed `aRF1` protein. Direct RNA-seq or peptide mass spectrometry of cultured *Z. tikiterensis* `aRF1` is required to confirm that the mature protein in cells retains `GGW–SQ`.

### 3. All-atom 3D modeling supports a clash-free `Trp185` plug and a `3.0 Å` `+2' Gln` contact to `A2602`

In-silico mutagenesis of the uninhibited ribosomal termination complex (PDB `6D90`, `3.20 Å`) places `Trp185` into the canonical slot-0 pocket without steric clashes against `U2506` or `C2452`, while rotamer modeling of `Ala187 → Gln` (`+2' Gln`) swings the amide carbonyl oxygen to within `3.0 Å` of the exocyclic amine (`N6`) of catalytic ribosomal RNA nucleotide `A2602`—a direct contact unavailable to canonical `Ala187` (`4.1 Å` away). The same screen also identified `402` self-splicing inteins (`132` mini-inteins and `270` full-length inteins) inserted directly inside the archaeal `aRF1` catalytic loop, demonstrating unexpected structural tolerance at this junction.

> **LIMITATIONS:** Static rotamer modeling on a mammalian `80S` ribosome structure (`6D90`) does not capture backbone flexibility, archaeal-specific rRNA nucleotide differences, or the transition-state energetics of ester hydrolysis. Reconstituted in-vitro peptide-release assays and cryo-EM of *Z. tikiterensis* `aRF1` bound to an archaeal `70S` ribosome are needed to test catalytic rate and mechanism directly.

## DATA & REPRODUCIBILITY

- **Verified non-`GGQ` sole-copy archaeal `aRF1` table (`281` entries across `8` phyla):** [`../tables/thread1_non_ggq_arf1.csv`](../tables/thread1_non_ggq_arf1.csv)
- **Cultured isolate reference:** *Zestosphaera tikiterensis* NZ3 (`GB_GCA_003056265.1`, gene `NBVN01000004.1_111`), raw Illumina reads `SRR17771679`
- **Basal stepping-stone reference:** *Zestosphaeraceae* `GB_GCA_038844925.1` (`JAWBQY010000001.1_23`, `GGQ–SQ`)
- **Polar `GGS–SA` reference:** *Micrarchaeota* order `CABMEP01` (`GB_GCA_038880755.1`, `JAVZRC010000012.1_17`)
- **Experimental structural template:** PDB `6D90` (mammalian `80S`–`eRF1`–P-tRNA complex, `3.20 Å`); modeling script [`../scripts/analyze_e1.py`](../scripts/analyze_e1.py)
- **Figure source files:** [`finding1_non_ggq_arf1_fig1.png`](finding1_non_ggq_arf1_fig1.png) and [`finding1_non_ggq_arf1_fig1.svg`](finding1_non_ggq_arf1_fig1.svg)
