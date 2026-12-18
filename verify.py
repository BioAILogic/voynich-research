"""Verify the extracted edition from its own files. No downloads."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are active")
    for line in (ROOT/"SHA256SUMS").read_text().splitlines():
        h,name=line.split("  ",1)
        file=ROOT/name
        assert ROOT in file.resolve().parents
        assert hashlib.sha256(file.read_bytes()).hexdigest()==h,name
    topics=json.loads((ROOT/"topics.json").read_text(encoding="utf-8"))
    for t in topics:
        assert all((ROOT/f).is_file() for f in [t["start"],*t["evidence"]])
    print("File digests and topic paths verified.",flush=True)
    for script in ("phrases/test_audit.py","plants/test_plants.py","pen/check.py","spacing/check.py","corpus/pairing.py"):
        subprocess.run([sys.executable,"-B",script],cwd=ROOT,check=True)
    visible={v["locus"]+".w"+str(1+int(v["first_box"])):v for v in read("plants/visual.csv")
             if v["visible"]=="1" and min(len(v["left"]),len(v["right"]))>=2}
    sites={r["word_id"]:r for r in read("pen/sample.csv") if r["kind"]=="gap"}
    assert len(visible)==253 and set(sites)==set(visible)
    for key,v in visible.items():
        assert int(v["x1"])-int(v["x0"])==int(sites[key]["width"])
        assert (v["right"][:2] in ("yk","yt","yp","yf"))==(sites[key]["y_tall"]=="1")
    assert len({r["image"] for r in read("pen/scans.csv")})==55
    assert {r["image"] for r in read("pen/scans.csv")}=={
        r["image"] for r in read("pen/letters.csv") if r["category"]=="y_tall"}
    assert sum(v["right"].startswith("y") for v in visible.values())==45
    a=next(x for x in read("plants/counts.csv") if
           (x["reading"],x["sample"],x["kind"])==("shared","two","gap"))
    assert (a["sites"],a["y_post"])==("330","59")
    shared={(r["n"],r["kind"]):r["wraps"] for r in read("phrases/counts.csv") if r["reading"]=="both"}
    assert shared["3","any"]=="1" and shared["3","exact"]=="0"
    units=read("botany/units.csv")
    ids={u["unit_id"] for u in units}
    assert len(ids)==len(units)==363 and len({u["yale_image"] for u in units})==137
    organs=read("botany/organs.csv")
    parts={(r["unit_id"],r["organ"]):int(r["matches"]) for r in organs}
    assert len(parts)==len(organs)==1089
    assert set(parts)=={(k,o) for k in ids for o in ("root_base","leaves","reproductive")}
    assert Counter(o["visibility"] for o in organs)==dict(assessable=792,absent=270,unclear=27)
    labels={r["candidate"] for r in read("botany/candidates.csv")}
    matches=read("botany/comparisons.csv")
    assert len(labels)==70 and len(matches)==208
    assert len({m["candidate"] for m in matches})==49
    assert all(m["candidate"] in labels and 1<=int(m["rating"])<=100 for m in matches)
    counts=Counter((m["unit_id"],m["organ"]) for m in matches)
    assert len(counts)==198 and counts==Counter(parts)
    print("Verified 253 interruption records, 55 scan references, 363 botanical units and 1,089 organ records.")


if __name__=="__main__":
    verify()
