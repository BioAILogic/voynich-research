# Does y respond to distance or to a plant in the way?

[Topic map](../README.md) · [Design](design.md) · [Every matched pair](pairs.csv) · [Reproduce the study](../SOURCES.md)

**The longest confirmed empty space is 78 pixels. Of 253 plant gaps, 233 are wider than that.** We can compare short jumps, but the ordinary spaces tell us very little about the distances across most drawings.

On [f48v](https://collections.library.yale.edu/iiif/2/1006169/full/full/0/default.jpg), compare `ytedy ⟨stem⟩ ykeol` in row 10 with `aiin ykeeedy` in row 1. The plant interval is 50 px, the space 47 px. The writing resumes with `yk` both times. This is the **only** plant site with an initial y among the ten that have a visually clear same-page comparison within five pixels. Its single matched blank also has y. The blank falls on a paragraph-opening row, which introduces another difference.

## Two exact matches on the same line

* On [f47v.3](https://collections.library.yale.edu/iiif/2/1006167/full/full/0/default.jpg), the empty space before word 5 and the stem before word 7 both span **40 px**. The first is followed by an o initial, the second by a d.
* On [f48v.7](https://collections.library.yale.edu/iiif/2/1006169/full/full/0/default.jpg), the stem before word 7 and the blank before word 8 both span **42 px**. The next words are shedy and otedy. Neither starts with y.

These are two of five plant sites with exact matches anywhere on their own page. They illustrate equal widths in different contexts, without holding the next word fixed.

## Keeping the page and distance close

| Rule | Plant gaps starting with y | Matched blank rate |
|---|---:|---:|
| Same page, identical width | 0/5 | 0% |
| Same page, within 2 px | 0/9 | 5.8% |
| Same page, within 5 px, primary comparison | 1/10 | 18.2% |
| Also require the same third of the token sequence | 0/6 | 22.8% |
| Within 5 px at the body of the writing | 1/10 | 18.7% |
| Same hand and Currier group, page unrestricted, within 2 px | 3/19 | 10.9% |

The rates use one vote per plant gap. We average all of its matched controls first. For the main comparison this gives 76 links to 70 distinct blanks on six pages. Six of those 70 blanks start with y. The **18.2%** is the average of ten site-specific rates. A sole y-initial blank on f48v contributes ten percentage points on its own. Removing all of f48v leaves 0/7 plant sites and a 4.6% matched blank rate. The tiny samples and reuse of controls make a reversal claim unwarranted.

The central-band measurement reduces the effect of overhanging strokes. Its matches can differ from the main comparison. The page-unrestricted test allows up to five controls per plant, including four same-page links among 61. The sign of the difference changes when we relax the page restriction. In the main sample every initial y on either side precedes `k`, `t`, `p` or `f`, so the gallows outcome provides no additional evidence there.

[All estimates and screening variants](matched.csv). The `both` rows require both visual passes to accept a space. The `first` rows use the first pass only. The `all` rows ignore flags. Leave-one-leaf extremes are sensitivity checks, not confidence limits.

## A tempting result on one page

The following check was chosen **after seeing the results**. Compare ordinary spaces from 50 px up to the largest accepted blank, 78 px, with all plant interruptions in that interval.

| Pages included | Plant | Blank |
|---|---:|---:|
| All, pooled | 3/12 | 4/117 |
| Omit f48v | 0/7 | 4/117 |
| Only pages with both conditions in this interval | 0/4 | 0/13 |

All three plant hits come from **f48v.10 (twice) and f48v.11**. That page has no accepted blank of 50–78 px. Only f30r, f47v, f51r and f87v contribute to both sides in this interval. [Case IDs and counts](sensitivity.csv). This is why the pooled comparison cannot settle the question.

## Does y increase with ordinary space width?

Across 2,605 mapped ordinary spaces, 98 are followed by y. Adjusting for page and position third, the estimated change is **+0.38 percentage points per extra 10 px**, with a 95% leaf bootstrap interval from −0.30 to +1.06. The curve has no clear upward trend over this range. [Width bins](widths.csv) · [Slopes](slopes.csv). The fit is a linear probability model with page means removed. We resampled the 54 numbered leaves, 9,999 draws with seed 18122026. We repeated it without nine horizontally overlapping boxes and, separately, dropping flagged controls. The CSV slopes are in proportions.

The broad comparison [without tight width matching](../plants/README.md) found a strong tendency for y to recur after drawings. We still see that association. Neither a simple increase with distance nor a specific obstacle trigger has been established. A wide blank may itself mark a chosen pause. The writing determines where measured ink stops and starts. Static images cannot establish hand speed, lighting, pen travel or the sound of a sign.

## What was measured

1. Reuse shared Herbal P0 neighbours with at least two EVA characters on both sides, the earlier [visual plant check](../plants/visual.csv) and a unique pair of mapped words. Of 3,181 ordinary sites, 2,607 had one box match. Two occurrences of the same pair on f33v.6 would both point to one location, so we excluded both. The resulting [site table](sites.csv) contains 2,605 ordinary spaces and 253 plant interruptions. `word_id` identifies the word on the right, and `third` indexes the position of the left word from zero.
2. `width` runs from the right ink edge of the first word to the left ink edge of the next. Negative widths indicate overlapping horizontal projections. `band` uses only assigned pixels within ten pixels above or below the median vertical ink coordinate of each word separately. This approximates the body of the writing. Neither computation measures an actual baseline. We checked every full-width mask edge against the register.
3. Two Codex passes independently screened [281 masked interiors](screen.csv) without seeing the corresponding right-word labels. These include all 162 mapped ordinary spaces of 50 px or more, every possible same-page match and the ranked group controls. The stricter joint rule retained 223 overall and 117 of the 162 wider spaces. Rejected strips include ambiguous edge strokes, stains, drawing tips and strips too narrow to judge. We inspected the 45 wider rejections again in context after scoring. Several marks belong to neighbouring rows. There is no dependable set of parchment defects for a separate experiment. The single-observer plant inspection was earlier and unmasked. These are AI visual judgments.
4. The central-strip [review tool](screen.py) displays the open horizontal interval, centred vertically between the word medians. A clean window cannot exclude an obstacle just outside it. The two reviews used the same scans. For page-unrestricted matching we rank by width difference, same position third, then word ID, choosing at most five before screening. No replacements after screening.

## Data and checks

Run `python3 spacing/check.py` from the edition root. For a raw rebuild use [sources and commands](../SOURCES.md). The [79-image manifest](scans.csv) names every scan. The table `sites.csv` here is a compact derivative and differs from the earlier study’s raw output under `reproduced/plants/`.

Ryan Allen, Voynich glyph map, ryanallen.com/voynich · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Converted mapped word bounds and assigned pixels into horizontal intervals and vertical centres. [Full credits and upstream register](../SOURCES.md). The two transcriptions describe one manuscript. Codex conducted the comparison, Gemini 4 Neon High challenged the design and interpretation, and a separate Codex review checked selection, measurements and calculations.
