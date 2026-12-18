"""Recompute the letter geometry using Ryan Allen's 22 November 2026 glyph map."""
import argparse
from collections import defaultdict
import csv
import hashlib
import io
from pathlib import Path
import zipfile

import numpy as np

HERE = Path(__file__).resolve().parent
MAP_SHA = "d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e"
TALL = set("ktpf")


def dataset(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != MAP_SHA:
        raise ValueError("This release requires the 2026-11-22 glyph map")
    return zipfile.ZipFile(path)


def tsv(z, filename):
    with z.open("glyph-map/" + filename) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"), delimiter="\t")


def load(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def distances(a, b):
    """Minimum squared Euclidean distance between pixel centres, including diagonals."""
    # Keep memory bounded for large glyphs.
    best = None
    for i in range(0, len(a), 128):
        delta = a[i:i+128, None, :].astype(np.int32) - b[None, :, :].astype(np.int32)
        d = int(np.min(delta[:, :, 0]**2 + delta[:, :, 1]**2))
        best = min(d, best) if best is not None else d
        if best == 1:
            break
    return best


def measurements(z, sample):
    words = {r["word_id"]:r for r in tsv(z, "words.tsv")}
    letters = defaultdict(dict)
    for r in tsv(z, "letters.tsv"):
        if r["letter"] in ("1", "2"):
            letters[r["word_id"]][int(r["letter"])] = r
    batches = defaultdict(list)
    for r in sample:
        k = r["word_id"]
        if not k:
            continue
        w = words[k]
        chars = w["reading"].split()
        if len(chars)<2 or any(len(c)!=1 for c in chars[:2]):
            continue
        a, b = chars[:2]
        if a not in TALL and not (a=="y" or a=="o" and b in TALL):
            continue
        if len(letters[k]) == 2:
            batches[w["page"]].append((r, w))
    rows = []
    for page, pairs in sorted(batches.items()):
        member = "glyph-map/masks/" + page + ".npz"
        if member not in z.namelist():
            continue
        with np.load(io.BytesIO(z.read(member)), allow_pickle=False) as m:
            index = {str(w):i for i, w in enumerate(m["words"])}
            word, letter, xx, yy, im = [m[t] for t in ("word", "letter", "x", "y", "image")]
            for r, w in pairs:
                k = w["word_id"]
                if k not in index:
                    continue
                chosen = (word == index[k]) & (letter >= 0) & (letter < 2)
                if len(np.unique(im[chosen])) != 1:
                    continue
                x, y = [letters[k][i] for i in (1, 2)]
                if x["image"] != y["image"]:
                    continue
                a, b = x["eva"], y["eva"]
                category = "bare" if a in TALL else ("y_other" if b not in TALL else a+"_tall")
                ink = [np.column_stack((xx[chosen & (letter == i)], yy[chosen & (letter == i)]))
                       for i in (0, 1)]
                if any(len(part) == 0 for part in ink):
                    continue
                assert [len(p) for p in ink] == [int(x["pixels"]), int(y["pixels"])]
                gap2 = distances(*ink)
                h1, h2 = [int(g["y1"]) - int(g["y0"]) for g in (x, y)]
                rows.append(dict(site=r["site"], leaf=r["leaf"], page=r["page"], group=r["group"],
                    kind=r["kind"], word_id=k, text=w["reading"].replace(" ", ""),
                    category=category, trust=w["trust"], image=x["image"],
                    x0=x["x0"], y0=x["y0"], x1=x["x1"], y1=x["y1"],
                    x2=y["x0"], y2=y["y0"], x3=y["x1"], y3=y["y1"],
                    first_height=h1, second_height=h2, tall_height=h1 if a in TALL else h2 if b in TALL else "",
                    signed_gap=int(y["x0"])-int(x["x1"]), nearest_px=round(gap2**.5, 4), touch=int(gap2<=2)))
    assert len({r["word_id"] for r in rows}) == len(rows)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--out", type=Path, default=Path("letters.csv"))
    args = p.parse_args()
    with dataset(args.archive) as source:
        write(args.out, measurements(source, load(HERE / "sample.csv")))
