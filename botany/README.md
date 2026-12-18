# A guide to the drawings, organ by organ

[Topics](../README.md) · [Viewing units](units.csv) · [Organs](organs.csv) · [Candidate list](candidates.csv) · [Comparisons](comparisons.csv)

**What is visible?** Start with a folio in the unit table. Open the linked [Yale image](https://collections.library.yale.edu/catalog/2002046). Check the base, leaves and reproductive structures separately. A strongly similar leaf can coexist with a very different root. Look for an anatomical contradiction before accepting a resemblance.

This is a numerical extract from a single Codex visual survey on 1 October 2026. The observer knew the hypotheses and folios. The first pass used reduced views. From a 213-scan census, it marked 132 large figures and 231 provisional assemblies of smaller parts on 137 distinct images. Multiple parts may share one view. The unit counts do not estimate the number of plants or taxa.

* Join the tables on `unit_id`. `yale_label` is the scan label. The normalized corners `x0,y0,x1,y1` run from top left to bottom right on the full image. For arrays they indicate a **panel**, often shared by many units. Use `position` to locate the item. Faint or overlapping boundaries may be wrong.
* Each unit has three organ records. Of 1,089, 792 are assessable, 270 absent and 27 unclear. Preserve the difference between absent and unclear. Assume no shared plant identity for adjacent fragments.
* A preselected list of 70 names supplied 208 possible comparisons across 198 organ records. Only 49 candidate labels occur. Some names span several taxa. `rating` is an ordinal judgement on a 1–100 scale. It has no probability interpretation. An empty set can mean an inadequate list, poor visibility or insufficient agreement.
* Use the candidate number to look up names. For an independent check, record an alternative outside this list before viewing the ratings. Do not infer medicinal use, geography or manuscript readings from the ranking.

This edition omits working notes and detailed narratives. The judgments cannot be reproduced by rerunning code. The underlying survey record has SHA-256 `64b23093baa49c85c315c94a9abf871102c7866313c9b16574077c1a9885cb5b`. The distributed table checks verify joins, coverage and arithmetic only.
