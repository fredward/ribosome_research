# Thread 4 — Hypusine-Free Archaeal aIF5A: How Unmodified Arginine Replaces an "Essential" Modification

> **Format:** 7 ready-to-post tweets/skeets (every post verified ≤280 characters).  
> **Figures:** `figures/t4_fig1_toc.png`, `figures/t4_fig2_alignment_and_operon.png`, `figures/t4_fig3_3d_reach_and_prolines.png`  
> **Data Table:** `tables/thread4_dsless_aif5a.csv`

---

### Post 1/7
`[Attach: figures/t4_fig1_toc.png]`

Every human, yeast, and archaeal cell modifies one lysine on eIF5A/aIF5A into hypusine—a 9.5 Å arm that unstalls ribosomes. Mutating that lysine to arginine is lethal in the lab.

Yet across 10,122 archaeal genomes, 3 phyla naturally switched it to unmodified arginine. 🧵

---

### Post 2/7
`[Attach: figures/t4_fig2_alignment_and_operon.png]`

Meet the first natural hypusine-lysine breakers in nature:

• 24 genomes across 3 independent DPANN phyla (Iainarchaeota, Aenigmatarchaeota, Nanobdellota) replaced Lys51 with Arginine (xGRHG)
• 13 Aenigmatarchaeota replaced the flanking glycine with Serine (TSKHG)

---

### Post 3/7

Every single one of those 37 genomes—24/24 Arg51 and 13/13 Ser50—has completely deleted the hypusine enzyme (DS).

Right next to aIF5A, where sister archaea keep the DS → aIF5A operon intact, DS is surgically excised—with ZERO replacement enzyme (no EarP) anywhere!

---

### Post 4/7

How do we know these aren't sequencing errors?

• Raw Illumina reads from a single-cell genome confirm TSKHG on 34/34 paired-end reads across both strands (0 canonical reads)
• Both Arg51 (AGG↔AGA) and Ser50 (AGC↔AGT) show synonymous codon wobble inside the same families

---

### Post 5/7
`[Attach: figures/t4_fig3_3d_reach_and_prolines.png]`

All-atom 3D modeling inside the ribosome (PDB 5GAK) explains why evolution specifically picks arginine:

• Unmodified Arg51 (6.9–7.1 Å) has 21 clash-free poses bridging BOTH the tRNA and ribosome
• Unmodified Lys51 is 0.7 Å too short: 0 / 3,448 poses reach!

---

### Post 6/7

There is a catch: unmodified Arg51 is still 2.4 Å shorter than full hypusine, so rescue on triple-prolines (PPP) is only partial.

Result? These microbes purged PPP stretches 2.8× across their entire proteomes—and Ser50 adds a new 2.7 Å H-bond straight onto 25S rRNA!

---

### Post 7/7

Bonus: this solves a 2017 puzzle! Sorokin, Makarova & Koonin (2017) noticed salt-loving Methanonatronarchaeia lost the hypusine enzyme while keeping Lys51. We find they purged 59% of all PPP motifs (leaving just 9–10 per genome)!

Code, alignments & tables: [GitHub link]
