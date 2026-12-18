# Sources, credits and reproduction

[Research topics](README.md) · 18 December 2026

## What runs offline

Unpack the complete folder. Run `python3 verify.py` from its root with Python, NumPy and Pillow. This checks file digests, counts, links between tables, the pen model, spacing analysis, conditional odds and parser tests. No network, API key, model or account is required. The reference environment used Python 3.15.2, NumPy 2.5.5 and Pillow 12.3.0. Small numerical differences are possible with other versions. Run without Python optimization so that assertions remain enabled.

`python3 pen/analyse.py reproduced/pen` writes the four result tables from the supplied `sample.csv`, `letters.csv` and `ink.csv`. `python3 corpus/pairing.py` computes odds from `strata.csv`. The earlier text searches need the original readings for a full rerun. The visual judgments are fixed observations. Separate human inspection or tracing would be an independent test.

## Original inputs for an optional full rerun

Use your own local copies. The following links leave this folder. Changing versions can change the sample.

1. Put [Zandbergen–Landini 3b](https://www.voynich.nu/data/ZL3b-n.txt) and [Takahashi 2a](https://www.voynich.nu/data/IT2a-n.txt) in `inputs/` as `ZL3b-n.txt` and `IT2a-n.txt`. Retain original bytes. Both downloads were checked against the exact SHA-256 values in [audit.py](phrases/audit.py). [Transliteration background](https://www.voynich.nu/transcr.html). The IT file is an extraction from LSI. The two sets of markup are related. Agreement between readings is a robustness check on one manuscript.
2. Use original [Yale Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046) JPEGs in `scans/` with the filenames and SHA-256 values in the [phrase manifest](phrases/scans.csv), [interruption manifest](plants/scans.csv), [pen manifest](pen/scans.csv) and [spacing manifest](spacing/scans.csv). For the pen measurements the scan bytes must also match the map’s `pages.tsv`. No images are embedded here. The botany table uses [Yale’s IIIF manifest](https://collections.library.yale.edu/manifests/2002046).
3. Use the [Bouchard word register](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz) as `register.json.gz`. The expected **decompressed** digest is in [geometry.py](plants/geometry.py). For related work, see [obstacle clearances](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/research/2026-12-14-place-du-mot/RAPPORT.md) and [writing around stems](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/research/2026-12-14-autour-des-tiges/RAPPORT.md).
4. Use the [Ryan Allen map](https://ryanallen.com/voynich/glyph-map.html), [archive](https://ryanallen.com/voynich/glyph-map/glyph-map.zip), release of 22 November 2026, named `glyph-map.zip`. The expected SHA-256 is `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`. A later archive at the same address may differ. The register and map share a source. They supply no independent replication of the letter assignments.

**Ryan Allen, Voynich glyph map, ryanallen.com/voynich** · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credited tracers include nablator, christopear, Shlomo1, EMZS and powder9. The source credits ZL 3b (CC0), word boxes from the Voynichese project (Apache 2.0) and Yale. Here word and letter positions have been selected, paired with text, converted into bounds, gaps and distances, and tested against scan intensity. Derived measurements include `plants/visual.csv` and tables under `pen/`. Source credits and terms remain applicable. No blanket licence is assigned in this edition.

## Running from raw material

From this folder, run the following commands in order. Substitute `python` for `python3` if needed. The `cmp` checks are ordinary byte comparisons. The measurement and analysis steps use the frozen supplied tables, so check that the corresponding rebuilt inputs match before proceeding.

```sh
set -e
python3 corpus/pairing.py inputs reproduced/corpus
python3 phrases/audit.py inputs reproduced/phrases
python3 phrases/detail.py inputs reproduced/phrases
python3 phrases/challenge.py inputs reproduced/phrases
python3 phrases/gaps.py scans reproduced/phrases
python3 plants/study.py inputs reproduced/plants
python3 plants/extra.py inputs reproduced/plants
python3 plants/geometry.py inputs scans register.json.gz reproduced/plants
mkdir -p reproduced/pen
python3 pen/select_sites.py glyph-map.zip reproduced/plants reproduced/pen/sample.csv
cmp pen/sample.csv reproduced/pen/sample.csv
python3 pen/measure.py glyph-map.zip --out reproduced/pen/letters.csv
cmp pen/letters.csv reproduced/pen/letters.csv
python3 pen/ink.py glyph-map.zip scans --letters reproduced/pen/letters.csv --out reproduced/pen/ink.csv
cmp pen/ink.csv reproduced/pen/ink.csv
python3 pen/analyse.py reproduced/pen
python3 spacing/select_sites.py reproduced/plants/sites.csv scans register.json.gz glyph-map.zip reproduced/spacing
cmp spacing/sites.csv reproduced/spacing/sites.csv
cmp spacing/scans.csv reproduced/spacing/scans.csv
python3 spacing/compare.py reproduced/spacing
python3 spacing/sensitivity.py reproduced/spacing
python3 spacing/screen.py scans reproduced/spacing
```

Compare the output CSVs with the corresponding delivered tables. The phrase and pen scan manifests are supplied inputs for locating the originals. The full text concordances and candidate-site lists are local outputs only. Some scripts check the sample with assertions. Keep those enabled.

The two spacing estimates use the frozen ratings in [screen.csv](spacing/screen.csv). The optional final step renders local review sheets with your own scan paths. Open the numbered HTML sheets to inspect the strips before consulting the supplied judgments. Keep locally regenerated data separate from the edition. For complete results from the supplied measurements, run `python3 spacing/check.py`.

## What was observed before

[Smith and Ponzi, 2018, pp. 5–7](https://agnosticvoynich.wordpress.com/wp-content/uploads/2019/06/glyph-combinations-across-word-breaks-in-the-voynich-manuscript-preprint.pdf) examined the preference for y before q across words. [MarcoP, 25 September 2019](https://www.voynich.ninja/archive/index.php/thread-2945.html) and the [28 September follow-up](https://www.voynich.ninja/archive/index.php/thread-2945-2.html) examined how writing resumes after drawings, including `yt`, `yk` and the scarcity of bare gallows. [Allen’s stroke study](https://ryanallen.com/voynich/strokes.html) addresses letter construction. Our contribution here is a set of linked and checkable comparisons. We make no priority claim.
