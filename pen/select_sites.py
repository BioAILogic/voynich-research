"""Build the measurement sample from the previous interruption experiment's site table."""
import sys
from collections import defaultdict
from pathlib import Path
from measure import HERE, TALL, dataset, tsv, load, write


def select(z, sites, visual):
    words = {r["word_id"]:r for r in tsv(z, "words.tsv")}
    ref = defaultdict(list)
    for k, w in words.items():
        w["text"] = w["reading"].replace(" ", "").replace("+", "")
    for w in words.values():
        prev = words.get(w["locus"]+".w"+str(int(w["word"])-1))
        if prev:
            ref[w["locus"],prev["text"],w["text"]].append(w["word_id"])
    vis = {(x["locus"], x["ordinal"]):x for x in visual if x["visible"]=="1"}
    sample = []
    for x in sites:
        if x["reading"]!="shared" or x["substantial"]!="1":
            continue
        a, b, where = x["left"], x["right"], x["kind"]
        width = ""
        k = ""
        if where == "gap":
            v = vis.get((x["locus"],x["ordinal"]))
            if not v:
                continue
            assert (v["left"],v["right"]) == (a,b)
            k = f'{x["locus"]}.w{int(v["first_box"])+1}'
            width = int(v["x1"]) - int(v["x0"])
        elif where == "wrap":
            candidate = x["next_row"]+".w1"
            if candidate in words and words[candidate]["text"] == b:
                k = candidate
        else:
            ids = ref[x["locus"],a,b]
            if len(ids)==1 and x["copies"]=="1":
                k = ids[0]
        if k:
            assert words[k]["text"] == b
        if not k and where != "gap":
            continue
        if where != "gap" and not (b[0] in TALL or b[0]=="y" or b[0]=="o" and b[1] in TALL):
            continue
        sample.append(dict(site=f'{x["locus"]}/{x["kind"]}/{x["slot"]}', page=x["page"],
            leaf=x["leaf"], group=x["group"], kind=where, third=x["third"],
            word_id=k, width=width, y_tall=int(b[0]=="y" and b[1] in TALL),
            y_other=int(b[0]=="y" and b[1] not in TALL)))
    return sample


if __name__ == "__main__":
    with dataset(Path(sys.argv[1])) as z:
        write(Path(sys.argv[3]), select(z, load(Path(sys.argv[2])/"sites.csv"),
                                        load(Path(sys.argv[2])/"visual.csv")))
