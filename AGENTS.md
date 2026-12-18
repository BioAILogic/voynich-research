# Finding evidence

Read [topics.json](topics.json). Each entry provides keywords, a short conclusion, a starting file and selected tables or code. All paths are relative to this folder. [Sources and reproduction](SOURCES.md) identifies which analyses run from these files alone.

* For a page find its `image` or `locus` in `plants/visual.csv`, then use `image` with `plants/scans.csv`. For a particular letter pair use `word_id` across `pen/sample.csv`, `pen/letters.csv` and `pen/ink.csv`. The sample includes positions excluded from letter measurement. A blank threshold test is unscorable.
* For empty-space matches read `spacing/README.md` first. Join `plant` and `blank` in `spacing/pairs.csv` to `word_id` in `spacing/sites.csv`. Check repeated controls and the influence of f48v before pooling.
* For a plant name use `botany/candidates.csv` → `candidate` → `botany/comparisons.csv` → `unit_id` → `botany/units.csv`. Check each `organ` and missing matches in `botany/organs.csv`.
* Cite the file and row identifiers, transcription version, denominator and inclusion rule. Keep readings of the same book together. Separate discoveries from controls. Never infer a sound, a plant identity or a place of manufacture solely from one match.
* Preserve original observations and write reruns to separate folders. The viewer reads data already embedded in it. The CSV files are authoritative.
