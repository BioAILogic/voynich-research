"""Exploratory projection of manually selected spaces on Yale images."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from audit import dump

# Label, comparison, x0, x1, y0, y1. Half-open rectangles, native pixels.
# Each encloses a single candidate gap and the facing edges of its neighbours.
AREAS = [
    ("f15v.5", "before y", 1350, 1417, 988, 1035),
    ("f15v.5", "after y", 1432, 1463, 988, 1035),
    ("f22r.1", "before y", 1355, 1379, 461, 522),
    ("f22r.1", "after y", 1383, 1433, 461, 522),
    ("f36r.3", "before y", 721, 748, 648, 687),
    ("f36r.3", "after y", 756, 828, 648, 687),
    ("f75v.46", "ol+chedy final", 2314, 2344, 2440, 2474),
    ("f80r.16", "ol chedy inline", 859, 902, 796, 827),
    ("f82v.5", "ol+shedy final", 2360, 2390, 600, 632),
    ("f75v.47", "ol shedy inline", 1287, 1343, 2521, 2561),
    ("f75r.34", "ol+kedy final (IT)", 1680, 1714, 2450, 2497),
    ("f78r.13", "ol kedy inline (IT)", 657, 698, 1115, 1159),
]


def scans(folder):
    with Path(__file__).with_name("scans.csv").open() as manifest:
        for record in csv.DictReader(manifest):
            image = folder / record["filename"]
            if hashlib.sha256(image.read_bytes()).hexdigest() != record["sha256"]:
                raise ValueError(f"Different image for {image.name}")
            yield record["folios"], image


def width(patch, threshold):
    blank = np.sum(patch < threshold, axis=0) < 2
    edges = np.diff(np.r_[0, blank, 0])
    start, stop = np.where(edges == 1)[0], np.where(edges == -1)[0]
    return int(max(stop - start, default=0))


def main(folder, output):
    images = dict(scans(folder))
    result = []
    for locus, name, x0, x1, y0, y1 in AREAS:
        with Image.open(images[locus.split(".")[0]]) as im:
            patch = np.asarray(im.convert("L"))[y0:y1, x0:x1]
        entry = dict(locus=locus, junction=name, x0=x0, x1=x1, y0=y0, y1=y1)
        for t in (120, 130, 140):
            entry[f"px_{t}"] = width(patch, t)
        result.append(entry)
    dump(output, "gaps.csv", result)


if __name__ == "__main__":
    default = Path("scans")
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else default,
         Path(sys.argv[2]) if len(sys.argv) > 2 else Path("phrase-results"))
