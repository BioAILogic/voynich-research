"""Reproduce the within-page y and q diagnostic. Optional raw build from IVTFF."""
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
GROUPS = ('H1','H2','B2','S3')
FILES = {"ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
         "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5")}


def parse(path):
    groups = defaultdict(list)
    meta = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("<f"):
            continue
        h, t = line[1:].split(">",1)
        t = t.strip()
        if "," not in h:
            meta = dict(re.findall(r"\$(\w)=([^ >]+)",t))
            continue
        loc, kind = h.split(",")
        page = loc.split(".")[0]
        meta.update(re.findall(r"<@(\w)=([^>]+)>",t))
        g = meta.get("I","")+meta.get("H","")
        if g not in GROUPS or kind[1:] != "P0":
            continue
        leaf = int(re.match(r"f([0-9]+)",page)[1])
        if leaf == 26:
            continue
        text = re.sub(r"<@[^>]+>|<%>|<\$>","",t)
        words = [w if re.fullmatch("[a-z]+",w) else None
                 for w in re.sub("<[-~]>","..",text).split(".")]
        groups[g].append((leaf,page,words))
    return groups


def strata(folder):
    for reading, (name,h) in FILES.items():
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != h:
            raise ValueError(f"Different file {name}")
        groups = parse(path)
        seen = set()
        for g in GROUPS:
            counts = defaultdict(lambda: [0]*4)
            for leaf,page,words in groups[g]:
                if leaf in seen:
                    continue
                for left,right in zip(words,words[1:]):
                    if not left or not right or not right.startswith(("qo","o")):
                        continue
                    cell = 2*int(not left.endswith("y")) + int(not right.startswith("q"))
                    counts[page,right.removeprefix("q")][cell] += 1
            seen.update(leaf for leaf,_,_ in groups[g])
            for (page,tail), (a,b,c,d) in sorted(counts.items()):
                if a*d+b*c:
                    yield reading,g,page,tail,a,b,c,d


def ratios(rows):
    by_group = defaultdict(list)
    for reading,g,page,tail,a,b,c,d in rows:
        by_group[reading,g].append(tuple(map(int,(a,b,c,d))))
    for (reading,g),cells in by_group.items():
        top = sum(a*d/(a+b+c+d) for a,b,c,d in cells)
        bottom = sum(b*c/(a+b+c+d) for a,b,c,d in cells)
        yield reading,g,len(cells),sum(map(sum,cells)),round(top/bottom,3)


def save(path,header,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        inp, out = map(Path,sys.argv[1:])
        out.mkdir(exist_ok=True,parents=True)
        save(out/"strata.csv","reading group page tail y_q y_no_q other_q other_no_q",strata(inp))
        save(out/"odds.csv","reading group strata pairs odds_ratio",ratios(strata(inp)))
    elif len(sys.argv) == 1:
        with (HERE/"strata.csv").open() as f:
            table = list(ratios(list(csv.reader(f))[1:]))
        with (HERE/"odds.csv").open() as f:
            assert [list(map(str,r)) for r in table] == list(csv.reader(f))[1:]
        for row in table:
            print(*row)
    else:
        sys.exit("Run pairing.py alone or with input and output folders.")
