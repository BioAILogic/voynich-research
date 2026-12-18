"""Audit denominators, cross-table keys, contacts and the flagged height comparison."""
import tempfile
from pathlib import Path
from statistics import mean

from analyse import HERE, load, run


def main():
    sites = load(HERE / "sample.csv")
    letters = load(HERE / "letters.csv")
    ink = load(HERE / "ink.csv")
    assert len({r["site"] for r in sites}) == len(sites)
    assert len({r["word_id"] for r in letters}) == len(letters)
    assert len({r["word_id"] for r in ink}) == len(ink) == 143
    gaps = [r for r in sites if r["kind"] == "gap"]
    assert len(gaps) == 253 and len({r["page"] for r in gaps}) == 63
    tall = {r["word_id"] for r in gaps if r["y_tall"] == "1"}
    assert len(tall) == 35
    assert {r["word_id"] for r in ink if r["kind"] == "gap"} == tall
    assert {r["word_id"] for r in ink if r["word_id"] in tall and r["touch"] == "1"} == {"f10r.10.w6"}
    assert all((float(r["nearest_px"]) <= 1.415) == bool(int(r["touch"])) for r in letters)
    with tempfile.TemporaryDirectory() as name:
        dest = Path(name)
        run(HERE, dest)
        for key in ("bins.csv", "matches.csv", "summary.csv", "width.csv"):
            assert load(HERE/key) == load(dest/key), key
    pairs = [r for r in load(HERE/"matches.csv") if r["match"] == "page"]
    gap = [r for r in pairs if r["design"] == "gap-space"]
    assert len(gap) == 3 and all(float(r["nearest_px"]) > 0 for r in gap)
    heights = [r for r in pairs if r["design"] == "y-bare"]
    assert len(heights) == 10 and sum(bool(set(r["target"].split()) & tall) for r in heights) == 2
    assert round(mean(float(r["tall_height"]) for r in heights), 2) == -7.55
    clean = [float(r["tall_height"]) for r in heights if r["reference"] != "f50r.4.w1"]
    assert len(clean) == 9 and round(mean(clean),2) == -4.61
    print("Pen study checks passed.")


if __name__ == "__main__":
    main()
