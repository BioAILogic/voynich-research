# Does y prepare the pen for a gallows?

18 December 2026 · [Design before inspecting these outcomes](design.md) · [Site selection](sample.csv) · [Letter measurements](letters.csv) · [Scan checks](ink.csv)

**Only one of 35 post-plant y–gallows pairs touches in the traced ink.** That makes a routine, visibly joined entry stroke unlikely in this sample. A short separate mark could still help the writer position the hand. A static scan cannot reveal stroke order, motion, timing or the writer’s reason for choosing a spelling.

In the EVA transcription, `k t p f` are tall signs called gallows. We use `y` and these letters as labels with no assumed sound. [Emma May Smith and MarcoP, September 2019](https://www.voynich.ninja/archive/index.php/thread-2945-2.html), already discussed the frequency of `yk` and `yt` after drawings. We asked what the *ink* would look like if the first sign helped launch the second.

See the [empty-space comparison](../spacing/README.md) for what happens when the same width contains no visible drawing.

## Does a longer jump make y more likely?

Of 353 Herbal interruptions shared by two readings, 283 had an unambiguous consecutive word-box match on a verified scan. A single unblinded inspection kept 270 with a visible obstacle. Requiring at least two EVA characters on both sides leaves **253 sites on 63 pages**. The two readings describe the same book. The geometry is based on one map.

| Width between flanking word boxes | Begins with y + gallows | Begins with y + another sign |
|---|---:|---:|
| 29–170 px | 18/128 (14.1%) | 2/128 |
| 171–799 px | 17/125 (13.6%) | 8/125 |

These are distances across the drawing **and surrounding white space**. They do not measure stroke length. The median split is descriptive. Holding page and position third fixed, the estimated change per additional 100 px was **−0.19 percentage points** (95% interval −4.47 to +3.51). For other y initials it was +2.17 (−0.75 to +5.44). These ranges allow effects in either direction.

[Width model](width.csv) · [Bins](bins.csv). The linear probability fit removes page means and adjusts for the third of the token sequence occupied by the left token. Fifty pages on 43 numbered leaves have at least two usable gaps. We resample those leaves with replacement 9,999 times, seed 18122026. We report percentile limits and a sensitivity analysis excluding widths above the 95th percentile. The CSV uses proportions. The intervals omit systematic transcription and mapping errors.

## Does the pen leave a visible join?

| First two signs and position | Adjacent mask pixels | Median closest distance | Scan bridge at 130 |
|---|---:|---:|---:|
| y + gallows after a plant | 1/35 | 8.00 px | 1/35 |
| y + gallows after a space | 6/84 | 9.74 px | 2/80 |
| y + gallows at a new line | 2/24 | 8.62 px | 1/24 |
| o + gallows after a plant | 1/33 | 8.00 px | untested |
| y + other sign after a plant | 0/10 | 8.62 px | untested |

[Full comparison](summary.csv). Only [f10r.10.w6](https://collections.library.yale.edu/iiif/2/1006094/full/full/0/default.jpg), `ytoiin`, touches after a plant. Its scan bridge survives thresholds 130 and 150 but disappears at 110. At 110, 0 of 25 legible cases bridge, and ten others have too little dark ink. All 35 map assignments are automatic. We consulted the images for all 35 without independently tracing each sign.

* We measure the minimum Euclidean distance between pixel centres assigned to the two signs. Touch includes diagonal neighbours. Overlapping horizontal extents alone can mean that one stroke passes **above** another. The signed gap in the table is a box measurement.
* In the unmodified Yale scans we took the enclosing rectangle of both boxes and tested 8-connected components below each greyscale threshold. One component must include at least 20% of the dark seed pixels from each mask. We omit a test if either rounded-up minimum is below three pixels. A blank is unscorable. Other ink can create a bridge. Faint or worn strokes can lose one. The scan test uses the same masks for location and seeds.
* `sample.csv` retains every selected plant gap but restricts the comparison sites to relevant initial letters and resolvable word IDs. Use the interruption study for frequency denominators. `letters.csv` additionally requires the first two map signs to be single EVA letters with usable masks in the same image. Each pair of corners in `x0,y0,…,x3,y3` describes one sign. In `summary.csv`, `human` counts owner-labelled word records. This is separate from the visual screen for obstacles.

## Hold the spelling still

[All paired comparisons](matches.csv). Average repeated measurements within a condition before subtracting. Every page and spelling counts once. Positive differences mean more separation or greater height in the first condition.

| Same spelling after a plant and a space | Increase in closest distance after the plant |
|---|---:|
| f1v.7 `ykol`, both on this row | +2.96 px |
| f26r.4 `ytedy`, references on rows 2 and 4 | +8.94 px |
| f48v.7 `ypchedy`, reference on row 1 | +4.00 px |

These are the only three such matches. All three are farther apart after the plant, despite the slightly smaller pooled median. The signed box gaps are mixed. Mean gallows height differs by −1.5 px. Matching on section, hand and Currier class across pages gives eight spelling groups, with mean distance difference +1.72 px. No same-page spelling also matched a line change in this comparison.

**Height warning.** Pooling positions gives ten page-and-remainder comparisons of `y` plus gallows versus a bare gallows. Eight are shorter after y, one tied, one taller. Mean difference −7.55 px. The largest difference, −34 px on f50r, compares two line starts. The reference box at f50r.4.w1 includes ink from another row. Omitting that comparison gives −4.61 px. Both are retained for audit. Only f8v `ytchy/tchy` (−16 px) and f9v `ytoldy/toldy` (0 px) have a post-plant y in this test. There is no bare post-plant control here. Height cannot decide the restart question.

## Reproduction and credits

Run `python3 analyse.py reproduced` in this folder with NumPy. It reads the three supplied measurement tables and rebuilds the four result tables. Use `python3 check.py` for data checks. Optional raw checks require the interruption site table, the visual screen, original Yale scans, Pillow and the [22 November 2026 glyph map](https://ryanallen.com/voynich/glyph-map.html). The source digest is fixed in [measure.py](measure.py). The source archive is external.

Ryan Allen, Voynich glyph map, ryanallen.com/voynich · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tracers include nablator, christopear, Shlomo1, EMZS and powder9. We selected matched sites, converted word boxes and masks to coordinates, distances and contact indicators, and compared the images independently of the mask edges. Underlying Zandbergen–Landini 3b transcription (CC0), Voynichese project word boxes (Apache 2.0) and [Beinecke MS 408, Yale University](https://collections.library.yale.edu/catalog/2002046).

AI-assisted exploratory study. Codex performed the analysis. Gemini 4 Neon High challenged the design and interpretation. A separate Codex review checked masks, scans, widths and matches. All three work from one manuscript.
