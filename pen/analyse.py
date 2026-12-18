"""Run from the distributed measurement tables. No network or original scans needed."""
from collections import defaultdict
import sys
from pathlib import Path
import numpy as np
from measure import HERE, load, write

B = 9999
SEED = 18122026


def rnd(x):
    return round(float(x), 5)


def width_table(rows):
    # Residualize on page, then include the second and third positional categories.
    by_page = defaultdict(list)
    for r in rows:
        by_page[r["page"]].append(r)
    outputs = []
    for field in ("y_tall", "y_other"):
        for subset in ("all", "trim"):
            ceiling = np.quantile([float(r["width"]) for r in rows], .95) if subset=="trim" else np.inf
            contributions = defaultdict(list)
            for name, g in sorted(by_page.items()):
                selected = [r for r in g if float(r["width"]) <= ceiling]
                if len(selected)<2:
                    continue
                a = np.array([[float(r["width"])/100, r["third"]=="1", r["third"]=="2",
                               float(r[field])] for r in selected])
                a -= a.mean(axis=0)
                contributions[selected[0]["leaf"]].append(a.T @ a)
            mat = np.array([sum(m) for m in contributions.values()])
            weights = np.random.default_rng(SEED).multinomial(len(mat), np.full(len(mat),1/len(mat)),size=B)
            allmat = np.vstack([mat.sum(axis=0)[None, :, :], np.einsum("ij,jkl->ikl", weights, mat)])
            slopes = (np.linalg.pinv(allmat[:, :3,:3]) @ allmat[:, :3,3:])[:,0,0]
            lo,hi = np.quantile(slopes[1:], [.025,.975])
            outputs.append(dict(outcome=field, sample=subset, leaves=len(mat),
                                contributing_pages=sum(len(v) for v in contributions.values()),
                                per100=rnd(slopes[0]), low=rnd(lo), high=rnd(hi)))
    return outputs


def groups(rows, ink):
    for category in ("y_tall","y_other","o_tall","bare"):
        for kind in ("gap","space","wrap"):
            group = [r for r in rows if r["category"]==category and r["kind"]==kind]
            if not group:
                continue
            stat = dict(form=category, kind=kind, n=len(group),
                        human=sum(r["trust"].startswith("owner") for r in group),
                        touch=sum(int(r["touch"]) for r in group))
            for metric in ("nearest_px","signed_gap","first_height","second_height"):
                stat[metric] = rnd(np.median([float(r[metric]) for r in group]))
            for t in (110,130,150):
                values = [ink[r["word_id"]]["dark"+str(t)] for r in group if r["word_id"] in ink]
                stat["dark"+str(t)] = f"{values.count('1')}/{len(values)-values.count('')}" if values else ""
            yield stat


def contrasts(rows):
    # An observation is a distinct page (or metadata group) and spelling, not all pairs.
    for design in ("gap-space","gap-wrap","y-bare","y-o"):
        for match in ("page","group"):
            data = defaultdict(lambda: [[],[]])
            for r in rows:
                word, cat = r["text"], r["category"]
                if design.startswith("gap"):
                    ref = design.split("-")[1]
                    if cat!="y_tall" or r["kind"] not in ("gap",ref):
                        continue
                    side = int(r["kind"]==ref)
                else:
                    ref = "bare" if design=="y-bare" else "o_tall"
                    if cat not in ("y_tall",ref):
                        continue
                    side = int(cat==ref)
                    if cat!="bare":
                        word = word[1:]
                data[r[match],word][side].append(r)
            for (unit, word), (x,y) in sorted(data.items()):
                if not x or not y:
                    continue
                obj = dict(design=design, match=match, unit=unit, form=word,
                           target=" ".join(r["word_id"] for r in x), reference=" ".join(r["word_id"] for r in y))
                for m in ("nearest_px","signed_gap","first_height","tall_height"):
                    def mean(group):
                        return np.mean([float(r[m]) for r in group])
                    obj[m] = "" if design=="y-bare" and m!="tall_height" else rnd(mean(x)-mean(y))
                yield obj


def run(folder, dest):
    dest.mkdir(parents=True,exist_ok=True)
    sites = [r for r in load(folder/"sample.csv") if r["kind"]=="gap"]
    assert len({r["site"] for r in sites})==len(sites)
    letters = load(folder/"letters.csv")
    ink = {r["word_id"]:r for r in load(folder/"ink.csv")}
    assert {r["word_id"] for r in letters if r["category"]=="y_tall"}==set(ink)
    width = np.array([float(r["width"]) for r in sites])
    bins = []
    for name, keep in [("lower", width <= np.median(width)), ("upper", width > np.median(width))]:
        part = [r for r, k in zip(sites,keep) if k]
        bins.append(dict(bin=name, low=int(min(width[keep])), high=int(max(width[keep])),
                         n=len(part), pages=len(set(r["page"] for r in part)),
                         y_tall=sum(int(r["y_tall"]) for r in part),
                         y_other=sum(int(r["y_other"]) for r in part)))
    write(dest/"bins.csv", bins)
    write(dest/"width.csv", width_table(sites))
    write(dest/"summary.csv", list(groups(letters, ink)))
    pairs = list(contrasts(letters))
    write(dest/"matches.csv", pairs)
    for d in ("gap-space","gap-wrap","y-bare","y-o"):
        for key in ("page","group"):
            subset = [r for r in pairs if r["design"]==d and r["match"]==key]
            if subset:
                print(d, key, len(subset), "matches. Mean differences in px",
                      {m:rnd(np.mean([r[m] for r in subset])) for m in ("nearest_px","signed_gap","first_height","tall_height") if subset[0][m]!=""})


if __name__=="__main__":
    run(HERE, Path(sys.argv[1]) if len(sys.argv)>1 else Path("pen-results"))
