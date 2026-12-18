# Does a repeated phrase change at the line break?

18 December 2026 · [Research topics](../README.md) · [Design before scoring](design.md) · [Methods and reproduction](methods.md)

**Yes, we can find the same sequence in both positions.** On [f77r](https://collections.library.yale.edu/iiif/2/1006212/full/full/0/default.jpg) both transcriptions give the following three tokens. A vertical bar marks a physical line break.

```text
f77r.14–15   qokeedy qotedy | qokeedy
f77r.42      qokeedy qotedy   qokeedy
```

All twenty EVA characters agree. On row 42 the sequence starts the line. The first token still touches a margin. This is the only three-token repeat in both readings with the same two locations. The two passages are on the same page. A “phrase” here is a candidate sequence of transcription tokens. Its meaning and pronunciation are unknown.

## What varies when the flanks stay fixed?

For the following three-token matches the first and last tokens agree. The middle token differs by one character at the start of the new line. Both readings support each location, on different numbered leaves with matching section, hand and Currier label.

| Across a break | Within a line | Difference |
|---|---|---|
| [f6v.12–13](https://collections.library.yale.edu/iiif/2/1006087/full/full/0/default.jpg) · `cthy` ⏎ **y**odaiin `cthy` | [f45r.8](https://collections.library.yale.edu/iiif/2/1006162/full/full/0/default.jpg) · `cthy` **q**odaiin `cthy` | Initial q versus y |
| f79v.40–41 · `ol` ⏎ **y**shedy `qokeey` | f84v.36 · `ol shedy qokeey` | Extra initial y |
| f113r.49–50 · `al` ⏎ **t**chedy `okeey` | f111r.47 · `al chedy okeey` | Extra initial t |

These are all the shared examples passing the fixed-flank test. The second has a second, overlapping parallel on f80r.41, where `qokar ol shedy` matches `qokar ol | yshedy`. It is still one wrap. There is no reason to infer that a scribe changed one passage into the other. In long paragraphs the number of distinct fixed-flank matches is ordinary under the shuffle, 3 against an average of 5.14 in ZL and 8 against 8.59 in IT.

## How often does the whole string recur?

| Shared exact matches | Eligible wrapped windows | Windows with a match | Distinct strings |
|---|---:|---:|---:|
| Two tokens, any location | 1,729 | 108 | 94 |
| Two tokens, different leaf and matched metadata | 1,711 | 59 | 54 |
| Three tokens, any location | 2,896 | 1 | 1 |
| Three tokens, different leaf and matched metadata | 2,866 | 0 | 0 |
| Four or five tokens, any location | 7,765 | 0 | 0 |

For example, `qokaiin | olkeedy` on f106r.20–21 recurs within f107v.36. The separate results matter. IT alone yields six exact triples anywhere and ZL yields one. These are two readings of one book. [Full counts](counts.csv)

### Can accidental neighbours do as well?

Long paragraphs allow a control. Keep the first and last rows in place and shuffle the interior rows 4,999 times. Each version has the same line starts and line ends. Only their neighbours change. Search for a match within a line on another leaf with the same metadata. Each percentage counts queries with at least one match.

| Two-token test | Actual break | Shuffled average | Position within a row |
|---|---:|---:|---:|
| ZL exact | 57/1,791 (3.18%) | 3.02% | 11.91% |
| IT exact | 99/2,632 (3.76%) | 3.55% | 12.98% |
| ZL one character different | 16.97% | 16.74% | 35.48% |
| IT one character different | 19.72% | 19.25% | 38.10% |

True neighbours hardly improve on shuffled neighbours here. The higher within-row rate could reflect differences in vocabulary, line construction, copying or syntax. This comparison alone cannot tell us whether the writer recorded speech. [Control results](controls.csv)

## The most interesting lead is where y falls

We looked for the same letters with different spaces. In the planned 10–14 character search, six ZL wrapped pairs and seven IT pairs had such a match. Only **two** of the six shared examples move the space at the actual wrap. In two others the inline reading is `chol y daiin` versus `choly | daiin`. Both reuse f16v.8. In the last two, `ol` attaches to the preceding line's final token, leaving the space before q intact.

After seeing these examples we tried a narrower test at all lengths. Keep two tokens in both copies, require at least two EVA characters per token and move the boundary by exactly one character. Three shared cases remain. Every one involves y, all in Herbal, Hand 1, Currier A.

| Across a break | Within a line | Inline pixels before / after y |
|---|---|---:|
| [f6r.9–10](https://collections.library.yale.edu/iiif/2/1006086/full/full/0/default.jpg) · chor**y** ⏎ tchor | [f15v.5](https://collections.library.yale.edu/iiif/2/1006103/full/full/0/default.jpg) · chor **y**tchor | 37 / 15 |
| [f14r.2–3](https://collections.library.yale.edu/iiif/2/1006100/full/full/0/default.jpg) · okol ⏎ **y**daiin | [f22r.1](https://collections.library.yale.edu/iiif/2/1006116/full/full/0/default.jpg) · okol**y** daiin | 6 / 28 |
| [f35v.15–16](https://collections.library.yale.edu/iiif/2/1006143/full/full/0/default.jpg) · tch ⏎ **y**daiin | [f36r.3](https://collections.library.yale.edu/iiif/2/1006144/full/full/0/default.jpg) · tch**y** daiin | 9 / 41 |

The wider pale interval agrees with the transcribed inline space in all three, across three grayscale thresholds. There is no physical horizontal gap to measure across a line break. Manual selection and ink quality limit this visual check. [Gap measurements](gaps.csv) · [Scan sources](scans.csv)

**How fragile is this?** In long paragraphs the first shuffle averaged 0.35 such y types in ZL and 0.38 in IT. We found three and four, respectively, and zero among the corresponding within-line queries. IT additionally has one d and one s at wraps. Breaks cutting at least two characters deep into a single inline token are unexceptional. [Exploratory diagnostics](diagnostics.csv)

Gemini 4 Neon High proposed checking how much depends on `daiin`. We also held constant which positions already have y immediately on each side of the break and shuffled only eligible second tokens within each paragraph. Only three ZL and four IT groups can produce any hit. The exact chance of getting all those hits under this narrower shuffle is **1/12 in ZL and 1/36 in IT**. Remove tokens containing `daiin` and it becomes **1/2 and 1/6**, leaving just one shared case. The short paragraphs and Currier B offer no possible hits under this control. They provide no independent test. [Stress test](challenge.csv)

**Our reading.** The scans make these specific spacing differences worth keeping. Two examples depend on the same `ydaiin` form, the direction reverses in the third, and we selected this test after inspecting the data. A general pronunciation rule would outrun the evidence. The next useful comparison is the same letter sequence beside an illustration interruption versus an ordinary line end, with continuous gap measurements and the y criterion frozen before counting. A change at both kinds of physical obstacle would support a role for available writing space.

Codex ran the analysis. Gemini 4 Neon High challenged the design, proposed the spacing and shuffle comparisons and pressed the `daiin` check. A separate Codex reviewer verified counts, conditional probabilities and the selected scan windows. No translation is assumed.

These are selected results. See [sources, credits and original inputs](../SOURCES.md). Geometry derived from Ryan Allen, Voynich glyph map, ryanallen.com/voynich ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) is used in the interruption and pen studies.
