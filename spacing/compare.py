"""Matched estimates from the supplied geometric measurements and central-strip review."""
from pathlib import Path
import csv
from collections import defaultdict
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path,rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def neighbours(r,spaces,field,tol,scope="page"):
    if r[field]=="":
        return []
    def dist(s):
        return abs(int(r[field])-int(s[field]))
    matches=[s for s in spaces if r[scope]==s[scope] and s[field]!="" and dist(s)<=tol]
    if scope=="group":
        matches.sort(key=lambda s:(dist(s),s["third"]!=r["third"],s["word_id"]))
        return matches[:5]
    return matches


def candidates(rows):
    control=[r for r in rows if r["kind"]=="space"]
    screen={r["word_id"] for r in control if int(r["width"])>=50}
    for r in rows:
        if r["kind"]!="gap":
            continue
        for kind,tol,scope in [("width",5,"page"),("band",5,"page"),("width",2,"group")]:
            screen.update(s["word_id"] for s in neighbours(r,control,kind,tol,scope))
    return sorted(screen)


def rounded(n):
    return round(float(n),7)


def contrasts(rows,screen):
    plants=[r for r in rows if r["kind"]=="gap"]
    controls=[r for r in rows if r["kind"]=="space"]
    groups=[("main","width",5),("exact","width",0),("close","width",2),
            ("third","width",5),("body","band",5),("group","width",2)]
    checks=[]
    pairs=[]
    for label,field,limit in groups:
        for mode in ("both","first","all"):
            chosen=[]
            for g in plants:
                pool=neighbours(g,controls,field,limit,"group" if label=="group" else "page")
                if label=="third":
                    pool=[s for s in pool if s["third"]==g["third"]]
                if mode!="all":
                    pool=[s for s in pool if screen[s["word_id"]]["screen"]=="clear" and
                          (mode=="first" or screen[s["word_id"]]["review"]=="clear")]
                if not pool:
                    continue
                chosen.append((g,pool))
                if mode=="both":
                    for s in pool:
                        pairs.append(dict(test=label,plant=g["word_id"],blank=s["word_id"],
                            plant_px=g[field],blank_px=s[field],plant_y=g["initial_y"],blank_y=s["initial_y"],
                            plant_yg=g["yg"],blank_yg=s["yg"],n_blanks=len(pool)))
            if not chosen:
                continue
            used={s["word_id"] for _,pool in chosen for s in pool}
            leaves=sorted({g["leaf"] for g,pool in chosen})
            for outcome in ("initial_y","yg"):
                a=[int(g[outcome]) for g,p in chosen]
                b=[np.mean([int(s[outcome]) for s in p]) for g,p in chosen]
                delta=np.array(a)-np.array(b)
                loo=[np.mean([d for d,(g,p) in zip(delta,chosen) if g["leaf"]!=leaf])
                     for leaf in leaves] if len(leaves)>1 and label!="group" else []
                checks.append(dict(test=label,screen=mode,outcome=outcome,plants=len(a),
                    pages=len({g["page"] for g,p in chosen}),leaves=len(leaves),
                    links=sum(len(p) for g,p in chosen),unique_blanks=len(used),
                    plant_hits=sum(a),plant_rate=rounded(np.mean(a)),blank_rate=rounded(np.mean(b)),
                    difference=rounded(np.mean(delta)),omit_leaf_min=rounded(min(loo)) if loo else "",
                    omit_leaf_max=rounded(max(loo)) if loo else ""))
    return checks,pairs


def slopes(spaces,screen):
    for sample in ("mapped","nonnegative","drop_flagged"):
        by=defaultdict(list)
        for r in spaces:
            if sample=="nonnegative" and int(r["width"])<0:
                continue
            if sample=="drop_flagged" and r["word_id"] in screen:
                v=screen[r["word_id"]]
                if v["screen"]!="clear" or v["review"]!="clear":
                    continue
            by[r["page"]].append(r)
        mats=defaultdict(list)
        n=0
        for page,g in sorted(by.items()):
            if len(g)<2:
                continue
            ar=np.array([[int(r["width"])/10,r["third"]=="1",r["third"]=="2",
                          int(r["initial_y"]),int(r["yg"])] for r in g])
            ar-=ar.mean(axis=0)
            mats[g[0]["leaf"]].append(ar.T @ ar)
            n+=len(g)
        m=np.array([sum(v) for v in mats.values()])
        weights=np.random.default_rng(18122026).multinomial(len(m),np.ones(len(m))/len(m),size=9999)
        allm=np.concatenate([m.sum(axis=0,keepdims=True),np.einsum("ij,jkl->ikl",weights,m)])
        results=(np.linalg.pinv(allm[:,:3,:3]) @ allm[:,:3,3:])[:,0,:]
        for j,outcome in enumerate(("initial_y","yg")):
            lo,hi=np.quantile(results[1:,j],[.025,.975])
            yield dict(sample=sample,outcome=outcome,n=n,leaves=len(m),per_10px=rounded(results[0,j]),
                       low=rounded(lo),high=rounded(hi))


def ranges(rows,screen):
    for name in ("space","clear_50_plus","gap"):
        selected=[r for r in rows if r["kind"]==name]
        if name=="clear_50_plus":
            selected=[r for r in rows if r["kind"]=="space" and int(r["width"])>=50 and
                      screen[r["word_id"]]["screen"]==screen[r["word_id"]]["review"]=="clear"]
        for a,b in [(-100,0),(0,20),(20,30),(30,40),(40,50),(50,60),(60,94),(94,800)]:
            group=[r for r in selected if a<=int(r["width"])<b]
            if group:
                yield dict(sample=name,low=min(int(r["width"]) for r in group),
                           high=max(int(r["width"]) for r in group),n=len(group),
                           pages=len({r["page"] for r in group}),
                           initial_y=sum(int(r["initial_y"]) for r in group),
                           yg=sum(int(r["yg"]) for r in group))


def run(folder,dest):
    rows=read(folder/"sites.csv")
    flags={s["word_id"]:s for s in read(folder/"screen.csv")}
    assert sorted(flags)==candidates(rows)
    assert all(f["review"] in ("flag","clear") for f in flags.values())
    assert all(int(r["width"])<=int(r["band"]) for r in rows)
    checks,pairs=contrasts(rows,flags)
    dest.mkdir(exist_ok=True,parents=True)
    write(dest/"matched.csv",checks)
    write(dest/"pairs.csv",pairs)
    write(dest/"slopes.csv",list(slopes([r for r in rows if r["kind"]=="space"],flags)))
    write(dest/"widths.csv",list(ranges(rows,flags)))


if __name__=="__main__":
    run(HERE,Path(sys.argv[1]) if len(sys.argv)>1 else Path("spacing-results"))
