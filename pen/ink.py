"""Sensitivity check on the original Yale JPEGs. No automated restoration."""
import argparse
from collections import defaultdict
from pathlib import Path
import hashlib
import io
import numpy as np
from PIL import Image
from measure import HERE, dataset, tsv, load, write

NAMES = {"f90v-part":"90v_part__1006237.jpg", "f94v+f95r":"94v_and_95r__1006241.jpg",
         "f95v-part":"95v_part__1006242.jpg"}


def bridge(gray, labels, t):
    """Does an 8-connected dark component contain 20% of each letter's dark seeds?"""
    mask = gray < t
    minimum = [int(np.ceil(.2 * np.sum(mask & (labels == i)))) for i in [1,2]]
    if min(minimum)<3:
        return ""
    todo = set(zip(*np.nonzero(mask)))
    while todo:
        stack = [todo.pop()]
        tally = [0,0,0]
        while stack:
            y,x = stack.pop()
            tally[labels[y,x]] += 1
            if tally[1]>=minimum[0] and tally[2]>=minimum[1]:
                return 1
            for j in (y-1,y,y+1):
                for i in (x-1,x,x+1):
                    if (j,i) in todo:
                        todo.remove((j,i))
                        stack.append((j,i))
    return 0


def check(z, folder, letters):
    grouped = defaultdict(list)
    metadata = {p["image"]:p for p in tsv(z, "pages.tsv")}
    for r in letters:
        if r["category"] == "y_tall":
            grouped[r["image"], r["page"]].append(r)
    for (image, page), rows in sorted(grouped.items()):
        src = folder / NAMES.get(image, image+".jpg")
        if hashlib.sha256(src.read_bytes()).hexdigest()!=metadata[image]["sha256"]:
            raise ValueError(f"Different scan {image}")
        with Image.open(src) as photo:
            gray = np.asarray(photo.convert("L"))
        with np.load(io.BytesIO(z.read("glyph-map/masks/"+page+".npz")),allow_pickle=False) as m:
            names = list(m["words"])
            word, letter, xx, yy = [m[t] for t in ("word", "letter", "x", "y")]
        for r in rows:
            x0,x1,x2,x3 = [int(r["x"+str(i)]) for i in range(4)]
            y0,y1,y2,y3 = [int(r["y"+str(i)]) for i in range(4)]
            left, top = min(x0,x2), min(y0,y2)
            patch = gray[top:max(y1,y3), left:max(x1,x3)]
            labels = np.zeros_like(patch)
            for i in [0,1]:
                take = (word == names.index(r["word_id"])) & (letter == i)
                ys, xs = yy[take].astype(int)-top, xx[take].astype(int)-left
                assert min(ys)>=0 and min(xs)>=0 and max(ys)<patch.shape[0] and max(xs)<patch.shape[1]
                labels[ys,xs] = i+1
            yield dict(word_id=r["word_id"], kind=r["kind"], touch=r["touch"],
                       **{f"dark{t}":bridge(patch, labels, t) for t in (110,130,150)})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("images", type=Path)
    p.add_argument("--letters", type=Path, default=HERE / "letters.csv")
    p.add_argument("--out", type=Path, default=Path("ink.csv"))
    args = p.parse_args()
    with dataset(args.archive) as source:
        write(args.out, list(check(source, args.images, load(args.letters))))
