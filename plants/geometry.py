"""Link shared locations to Allen's word boxes and summarize the scan check."""
from collections import defaultdict
import gzip
import json
import hashlib
from pathlib import Path
import sys
import re

import numpy as np
from PIL import Image

from study import HERE, FILES, compare, read, dump
from extra import expand
from gaps import width

REGISTER = "980d16c02621b6073cd7f2883f3933c3734bfb936d95650a97873fe6cebf1968"
# Numbers of uncertain tiles from a single visual inspection. These include
# tips near the writing, ambiguous outlines and possible mismatches of rows.
UNCLEAR = {10, 31, 40, 45, 164, 213, 227, 250, 251, 261, 264, 266, 280}


def boxes(path):
    raw = gzip.decompress(path.read_bytes())
    if hashlib.sha256(raw).hexdigest() != REGISTER:
        raise ValueError("Check register revision")
    pictures, words = json.loads(raw)
    by_pair = defaultdict(list)
    for k, a in words.items():
        loc, i = k.rsplit(".w", 1)
        b = words.get(loc + ".w" + str(int(i)+1))
        if b and a["image"] == b["image"]:
            by_pair[loc, a["eva"], b["eva"]].append((int(i), a, b))
    return pictures, by_pair


def scan_index(folder, pictures):
    files = {"f89v+f90r-part":"89v_part_and_90r__1006235.jpg",
             "f90v-part":"90v_part__1006237.jpg", "f94v+f95r":"94v_and_95r__1006241.jpg",
             "f95v-part":"95v_part__1006242.jpg"}
    for page, data in pictures.items():
        path = folder / files.get(page, page + ".jpg")
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == data["sha256"]:
            yield page, path


def locate(rows, pictures, pairs, scanned):
    tab, chosen = [], []
    for r in rows:
        if r["kind"] == "wrap":
            continue
        hits = [(i, a, b) for i, a, b in pairs[r["locus"], r["left"], r["right"]]
                if a["image"] in scanned]
        if len(hits) != 1:
            continue
        i, a, b = hits[0]
        x0, x1 = a["ink"][2], b["ink"][0]
        mid = (x0 + x1) / 2
        y = (sum(a["ink"][1::2])+sum(b["ink"][1::2]))/4
        data = pictures[a["image"]]
        r["x_fifth"] = int(5*mid/data["width"])
        if r["kind"] == "gap":
            tile = len(tab) + 1
            r["visible"] = int(tile not in UNCLEAR)
            tab.append(dict(tile=tile, image=a["image"], locus=r["locus"], ordinal=r["ordinal"], left=r["left"],
                            right=r["right"], visible=r["visible"], first_box=i, x0=x0, x1=x1,
                            center_y=y, left_trust=a["trust"], right_trust=b["trust"]))
        if r["substantial"] and r.get("visible", True):
            chosen.append(r)
    if len(tab) != 283 or tab[106]["locus"] != "f23r.9":
        raise ValueError("Different contact sheet layout. Check scans and mapping before applying ratings.")
    return tab, chosen


def measures(scanned):
    cases = [("f18r.10", "l to y", 925, 967, 1110, 1153),
             ("f18r.10", "y to d", 970, 1003, 1110, 1153),
             ("f23r.9", "l to y", 1547, 1575, 1014, 1058)]
    for loc, pair, x0, x1, y0, y1 in cases:
        with Image.open(scanned[loc.split(".")[0]]) as im:
            area = np.asarray(im.convert("L"))[y0:y1, x0:x1]
        yield dict(locus=loc, letters=pair, x0=x0, x1=x1, y0=y0, y1=y1,
                   **{f"t{t}":width(area, t) for t in (120,130,140)})


def raw_initials(root):
    for name, (file, _) in FILES.items():
        results = defaultdict(list)
        for line in (root / file).read_text().splitlines():
            if not line.startswith("<f"):
                continue
            label, body = line[1:].split(">", 1)
            if "," not in label:
                herbal = "$I=H" in body
            elif herbal and label.endswith("P0"):
                for segment in body.split("<->")[1:]:
                    results["opener" if "<%>" in body else "other"].append(
                        (segment[:1], label.split(",")[0]))
        for role, cases in results.items():
            raw = [(ch, loc) for ch, loc in cases if ch in set("ktpf")]
            yield dict(reading=name, role=role, gaps=len(cases), bare=len(raw),
                       examples=" ".join(f"{loc}={ch}" for ch, loc in raw),
                       ambiguous=sum(not re.fullmatch("[a-z]", c) for c, loc in cases))


def main(root, folder, archive, out):
    by_name = read(root)
    expand(root, by_name)
    pictures, pairs = boxes(archive)
    scanned = dict(scan_index(folder, pictures))
    table, selected = locate(by_name["shared"], pictures, pairs, scanned)
    dump(out, "visual.csv", table)
    dump(out, "pixels.csv", list(measures(scanned)))
    dump(out, "raw.csv", list(raw_initials(root)))
    dump(out, "position.csv", [row for key in ["third", "x_fifth"]
                               for row in compare(selected, "shared", "visible", "space",
                                                  ["page", key], ["y_post", "y_pre", "yy", "yg", "bare"])])
    pages = sorted({r["image"] for r in table} | {"f18r","f40r","f28v","f8v","f9v","f48v"})
    dump(out, "scans.csv", [dict(page=p, filename=scanned[p].name, sha256=pictures[p]["sha256"], url=pictures[p]["url"]) for p in pages])


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path("inputs")
    main(root, Path(sys.argv[2]) if len(sys.argv)>2 else Path("scans"),
         Path(sys.argv[3]) if len(sys.argv)>3 else Path("register.json.gz"),
         Path(sys.argv[4]) if len(sys.argv)>4 else Path("plant-results"))
