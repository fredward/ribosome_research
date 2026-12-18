# Finding 1 Thread — Non-GGQ Sole-Copy Archaeal aRF1 (`[C02]`)

> **Format:** 7 calm, plain-English posts, each strictly `<= 280` characters, zero exclamation marks.
> **Figure:** `finding1_non_ggq_arf1_fig1.png`
> **Editorial Explainer:** `finding1_non_ggq_arf1.md`
> **Data Table:** `../tables/thread1_non_ggq_arf1.csv`

---

### Post 1/7
For thirty years, the GGQ motif of translation release factors was considered invariant across all domains of life. Scanning 10,122 archaeal genomes, we found 278 sole-copy archaea across eight phyla that replace GGQ completely, with no canonical backup copy.

[Attach: finding1_non_ggq_arf1_fig1.png]

---

### Post 2/7
Prior credit matters: Burroughs and Aravind (2019) noted GGxSQ motifs in aVLRF-1 ribosome-rescue paralogs. After filtering out all 496 paralogs and checking six-frame DNA translations, these 278 archaea each retain a single canonical aRF1 gene lacking GGQ.

---

### Post 3/7
Instead of slot-0 glutamine, they carry bulky Trp, Met, Phe, or Tyr (GGW, GGM, GGF, GGY). Across bulky lineages, 92% pair the swap with a new glutamine two positions downstream (+2' SQ), versus 16% normally. Basal Zestosphaeraceae evolve GGQ–SQ first as a stepping stone.

---

### Post 4/7
This is not restricted to uncultured metagenomes. The cultured 82 °C hot-spring archaeon Zestosphaera tikiterensis NZ3 (St. John et al., 2019) carries GGW–SQ as its sole aRF1. In raw Illumina reads (SRR17771679), 5 of 5 Q38 reads confirm GGT-GGT-TGG and 0 reads show GGQ.

---

### Post 5/7
Modeling GGW–SQ inside the ribosomal termination pocket (PDB 6D90) suggests a plausible rescue: bulky Trp185 fills the old pocket with zero clashes, while +2' Gln187 swings to form a direct 3.0 Å hydrogen bond to catalytic ribosomal RNA nucleotide A2602.

---

### Post 6/7
Two additional observations stand out: Micrarchaeota order CABMEP01 (9 of 9 genomes) fixes polar GGS–SA without +2' Gln, and we identified the first 402 self-splicing inteins inserted directly inside an archaeal release-factor catalytic loop.

---

### Post 7/7
Important caveat: genomic sequences and static models cannot rule out RNA editing or confirm catalytic kinetics without wet-lab assays on Z. tikiterensis aRF1. Every accession, alignment window, and taxonomy is open to inspect in thread1_non_ggq_arf1.csv.
