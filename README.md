# Voynich research · Writing around a drawing

Selected studies of Beinecke MS 408 · 18 December 2026 · Research edition 1

**What happens when the writer has to go around a stem?** On f1v.7 the spelling `ykol` occurs twice on the same line, after a plant and after a space. The first two signs are slightly farther apart after the plant. You can compare the [Yale scan](https://collections.library.yale.edu/iiif/2/1006077/full/full/0/default.jpg) with the coordinates in [letters.csv](pen/letters.csv).

**New comparison** · [Does y follow distance or an interruption?](spacing/README.md) The largest visually clear ordinary space is 78 pixels. Of 253 plant gaps, 233 are wider. Only ten have a same-page blank within five pixels. Three tempting cases in the 50–78 px interval come from just one page.

To browse by folio, spelling or plant name, download the repository as a ZIP, extract it and open `index.html` locally. You can rerun the pen and spacing comparisons offline from the supplied measurements. The full rebuild needs the [external inputs](SOURCES.md).

[Explorer file](index.html) · [Machine-readable topic map](topics.json) · [Sources, credits and reproduction](SOURCES.md)

| Start with a question | What we found |
|---|---|
| [Distance or interruption?](spacing/README.md) | Matched spaces are scarce. See why f48v changes the pooled comparison. |
| [Does y prepare the pen?](pen/README.md) | 35 post-plant pairs. One possible join. |
| [Writing around plants](plants/README.md) | 330 shared interruptions with at least two characters on each side. 253 passed the visual and mapping checks. |
| [Repeated phrases across lines](phrases/README.md) | One shared three-token repeat, on f77r itself. None on another matched leaf. |
| [Which letter follows y?](corpus/README.md) | Compare qo with o on the same page, holding the rest of the word fixed. |
| [Plant comparisons](botany/README.md) | 363 viewing units and 1,089 organ records. Candidate names remain provisional. |
| [Baden and Zurzach](baden/README.md) | A 1553 printed witness attributes a source to 1489. The manuscript link is open. |

## What the evidence can distinguish

Among the 253 visually screened interruptions, a word beginning with `y` and a gallows occurs at 13.8% of gaps, compared with 3.3% at spaces matched by page and position third. The difference is 10.5 percentage points (95% leaf bootstrap interval 6.5 to 14.8). But only 1 of the 35 post-plant pairs touches in the traced ink. The scan connection depends on the darkness threshold.

A writer can follow a spelling convention without joining two letters. The findings argue against a routine visible entry stroke. Whether a separate mark helped position the pen remains open. Speech, memorized text, written formulae and layout can coexist. EVA letters are transcription labels. The studies do not assign phonetic values or translate the manuscript.

## Reuse and review

Run `python3 verify.py` in the extracted folder with NumPy and Pillow installed. This is a selection of measurements, code and historical references. Original scans and full transcripts are available separately from their sources. The botany records are provisional single-observer judgments. The earlier studies overlap in pages and source materials.

The work was AI-assisted. Codex carried out the analyses. Gemini 4 Neon High contributed design criticism. The [source notes](SOURCES.md) distinguish prior observations from the questions tested here. Ryan Allen, Voynich glyph map, ryanallen.com/voynich · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
