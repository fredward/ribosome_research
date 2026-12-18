# Thread 1 — Breaking the Universal `GGQ` Motif in Archaea (`[C02]`)

> **Platform:** X / Bluesky ready (7 posts, every post strictly ≤ 280 characters — copy-paste ready!)  
> **Figures:** `figures/t1_fig1_toc.png`, `figures/t1_fig2_alignment_and_reads.png`, `figures/t1_fig3_3d_plain_english.png`  
> **Verification Table:** `tables/thread1_non_ggq_arf1.csv`

---

### Post 1/7
For 30 years, biology textbooks taught one absolute rule of protein synthesis: every release factor ending translation MUST use a universal GGQ motif to cut the finished protein free.

Scanning 10,122 Archaea, we found 278 genomes that broke this rule completely. 🧵

[Attach: figures/t1_fig1_toc.png]

---

### Post 2/7
Important credit first: Burroughs & Aravind (2019) spotted GGxSQ motifs in backup ribosome-rescue paralogs (aVLRF-1).

We filtered out every paralog. All 278 archaea across 8 phyla carry a SINGLE canonical release factor—with ZERO GGQ backup anywhere in the genome!

---

### Post 3/7
Instead of GGQ, they swap "invariant" Glutamine (Q) for bulky Trp, Met, Phe, or Tyr (GGW/M/F/Y).

How do they survive? 92% evolve a new Glutamine two steps over (+2' SQ, vs 16% normally)! Basal relatives even evolve GGQ–SQ first as an evolutionary stepping stone.

[Attach: figures/t1_fig2_alignment_and_reads.png]

---

### Post 4/7
Not just metagenomes! This lives in a cultured 82°C hot-spring archaeon: Zestosphaera tikiterensis NZ3 (isolated by St. John et al. 2019).

Checking its raw Illumina reads (SRR17771679): 5/5 bidirectional reads show GGT-GGT-TGG (GGW) at Q38 quality—zero GGQ reads.

---

### Post 5/7
3D atomic modeling inside the ribosome active site (PDB 6D90) shows how the rescue works:

Bulky Trp plugs the old pocket, while the new +2' Gln swings over cleanly to form a fresh 3.0 Å H-bond directly to ribosome RNA (A2602)—with zero clashes!

[Attach: figures/t1_fig3_3d_plain_english.png]

---

### Post 6/7
Even wilder: a second archaeal order (Micrarchaeota CABMEP01) skips +2' Gln completely by fixing polar GGS–SA using all 6 Serine codons!

Bonus find: the first 402 self-splicing inteins ever seen in any release factor—parked right inside the catalytic loop!

---

### Post 7/7
Every accession, taxonomy, and sequence for our non-GGQ sole-copy archaea is open in a compact CSV (tables/thread1_non_ggq_arf1.csv) so any biologist can check our hits in 10 seconds.

Full data, alignments, and 3D models on GitHub: [GitHub link]
