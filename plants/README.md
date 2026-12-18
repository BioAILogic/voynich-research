# Does y move when a plant gets in the way?

18 December 2026 · [Research topics](../README.md) · [Earlier line-break comparison](../phrases/README.md) · [Design before scoring](design.md) · [Methods and reproduction](methods.md)

**One blue flower gives a possible example. A much stronger result is that y often begins the text after a plant, even when the text before the plant already ends in y.** These are two different observations. EVA y is a transcription label. Its sound, if any, is unknown.

## Follow the letters through a flower

| Location | Reading | What separates the tokens |
|---|---|---|
| [f23r.9](https://collections.library.yale.edu/iiif/2/1006118/full/full/0/default.jpg) | ol**y** ⟨flower⟩ daiin | A five-petalled blue flower, second interruption on this row |
| [f18r.10](https://collections.library.yale.edu/iiif/2/1006108/full/full/0/default.jpg) | ol **y**daiin | An ordinary space, the last two tokens on the row |

The sequence `olydaiin` is identical. Both transcriptions agree locally on both pages. The placement on f18r is less clear in the image than it looks in print. The pale intervals before and after y span 17 and 13 pixels at our middle threshold. On f23r only 3 pixels separate the l and y. These selected gaps support keeping the example, with uncertainty over the intended spacing. [Pixel measurements](pixels.csv)

The [earlier criterion](../phrases/README.md) requires complete P0 paragraphs in each reading. In ZL the paragraph containing f18r.10 ends on a row of another class, +Pc at f18r.14. In IT the preceding row closes the P0 paragraph. That is why the strict result differs between readings.

| Herbal interruptions | Eligible pairs | Could move y by one place | Exact counterpart elsewhere |
|---|---:|---:|---:|
| ZL, complete paragraphs | 415 | 196 | 0 |
| IT, complete paragraphs | 552 | 254 | 1 |
| Both readings, complete paragraphs | 330 | 157 | 0 |
| Both readings, accepting individual P0 rows | 372 | 175 | 1 |

The final row is a sensitivity check added after investigating f18r. It restores exactly this example. The example disappears on removing forms containing `daiin`. The two shared line-break examples on pages with tagged interruptions are f6r and f14r. The wider [line-break study](../phrases/README.md) also included f35v. With so few parallels there is little basis for estimating how often a fixed letter string changes its spacing at either kind of break. [Counts](counts.csv) · [Witnesses](examples.csv) · [Exceptions](exceptions.csv)

## Where does the writing resume with y?

The comparison below uses 330 interruptions from 50 numbered leaves. Both readings agree on each pair of tokens and both tokens contain at least two EVA characters. Ordinary spaces are matched by page and relative token position in the row. The line-change controls are matched by page. Control rates are weighted to the distribution of interruptions.

| Observation | Plant interruption | Ordinary space | New line |
|---|---:|---:|---:|
| Following token begins with y | 59/330 · 17.9% | 4.2% | 13.3% |
| Preceding token ends in y | 156/330 · 47.3% | 36.5% | 42.0% |
| Both at once | 30/330 · 9.1% | 1.4% | 5.8% |
| Following token begins with y then k, t, p or f | 48/330 · 14.5% | 3.3% | 7.5% |
| Following token begins directly with k, t, p or f | 0/330 | 6.7% | 9.5% |

The excess of y initials over comparable spaces is **13.7 percentage points** (95% leaf bootstrap interval 9.7 to 17.9). Against line starts the difference is 4.6 points (−1.9 to 11.2). The data do not establish equal rates at the two kinds of break. The initial-y contrast persists without `daiin` (18.5% versus 3.9%), within the same row and third (17.8% versus 3.9%), and in the visually screened subset matched on horizontal image position (18.0% versus 3.8%). Initial s also increases versus ordinary spaces by 6.4 points, while initial d differs by only 1.0 point. [Planned contrasts](matched.csv) · [Follow-up contrasts](secondary.csv) · [Image positions](position.csv)

**One row shows why movement alone falls short.** On [f48v.10](https://collections.library.yale.edu/iiif/2/1006169/full/full/0/default.jpg) the writing crosses two stems. Both have an adjacent y on each side.

```text
ytedy ⟨stem⟩ ykeol  chdy  chdor  chtol  chdy ⟨stem⟩ ytchedal
```

Among all 330 gaps the right token begins with y after 30 of 156 y endings (19.2%) and 29 of 174 other endings (16.7%). A single y moving from one side to the other cannot explain those 30 double marks. Both edges show more y than at ordinary spaces. Combined token length barely differs, so this also gives little support for simply adding characters to otherwise identical pairs.

## The tall signs make the comparison more specific

[MarcoP, 25 September 2019](https://www.voynich.ninja/archive/index.php/thread-2945.html), already reported frequent y and s initials and very few initial gallows after drawings. The [28 September follow-up](https://www.voynich.ninja/archive/index.php/thread-2945-2.html) also identifies frequent `yk` and `yt` initials. We recover that pattern in a narrower sample. Our breakdown by double y, following gallows and identical spellings is exploratory.

On [f9v](https://collections.library.yale.edu/iiif/2/1006093/full/full/0/default.jpg), compare `dary ⟨flower⟩ ytoldy` on row 9 with `oty toldy` on row 4. On [f8v](https://collections.library.yale.edu/iiif/2/1006091/full/full/0/default.jpg), compare `cthan ⟨plant⟩ ytchy` on row 6 with `cthey tchy` on row 14. These are the only two of the five same-page y-plus-gallows comparisons with a bare counterpart at a shared ordinary space. The left words differ. Choosing a different word after a drawing and changing the spelling of a fixed word remain competing explanations.

The strict zero for bare gallows needs care. Reading the literal initial after every Herbal P0 interruption, even with unclear neighbours, gives **two exceptions in each transcription**. They are the same [f28v.7](https://collections.library.yale.edu/iiif/2/1006129/full/full/0/default.jpg) and [f40r.8](https://collections.library.yale.edu/iiif/2/1006152/full/full/0/default.jpg), both on paragraph-opening rows. Some ZL initials are unresolved. [Raw audit](raw.csv) · [Diagnostics](diagnostics.csv)

**Interpretation.** The scribe often resumes after a plant in a way that resembles a fresh line. The scarcity of bare gallows also distinguishes the two positions. A physical obstruction can coincide with a change in writing habits inside a row. Inferring a phonetic alternation would require repeated strings with comparable context and much stronger evidence for their intended divisions. The [next study](../pen/README.md) tests contact and spacing. A further test could ask whether y before a tall sign varies with space above the writing, holding the remaining spelling fixed.

Codex ran the comparison and inspected the images. Gemini 4 Neon High proposed controls for independent token availability, ordinary positions, alternative initials and y on both sides. A separate Codex reviewer independently checked the primary counts, diagnosed the paragraph issue and suggested the gallows comparison.

These are selected results. See [sources, credits and original inputs](../SOURCES.md). Geometry derived from Ryan Allen, Voynich glyph map, ryanallen.com/voynich ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) is used in the interruption and pen studies.
