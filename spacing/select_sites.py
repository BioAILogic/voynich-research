"""Link shared Herbal spaces to mapped ink. Accepts the interruption study's sites and scan folder."""
from pathlib import Path
from collections import defaultdict
import io
import sys
import numpy as np
from compare import candidates, write, read, HERE

sys.path.insert(0,str(HERE.parent/"plants"))
sys.path.insert(0,str(HERE.parent/"pen"))
from geometry import boxes, scan_index
from measure import dataset


def strip_bounds(archive, wanted):
    out = {}
    for page, keys in sorted(wanted.items()):
        with np.load(io.BytesIO(archive.read("glyph-map/masks/"+page+".npz")),allow_pickle=False) as m:
            index = {str(w):i for i,w in enumerate(m["words"])}
            word,x,y,im,sign = [m[t] for t in ("word","x","y","image","letter")]
            for k in keys:
                if k not in index:
                    continue
                chosen = (word==index[k]) & (sign>=0)
                if not chosen.any() or len(np.unique(im[chosen]))!=1:
                    continue
                xs, ys = x[chosen].astype(int), y[chosen].astype(int)
                median = int(np.median(ys))
                band = xs[np.abs(ys-median)<=10]
                if len(band):
                    out[k] = (int(band.min()), int(band.max())+1, median, int(xs.min()), int(xs.max())+1)
    return out


def select(sites,folder,register,archive,dest):
    pictures,lookup = boxes(register)
    scanned = dict(scan_index(folder,pictures))
    old = {(r["locus"],r["ordinal"]) for r in read(HERE.parent/"plants/visual.csv") if r["visible"]=="1"}
    raw = []
    wanted = defaultdict(set)
    for r in read(sites):
        if r["reading"]!="shared" or r["kind"]=="wrap" or r["substantial"]!="1":
            continue
        if r["kind"]=="gap":
            if (r["locus"],r["ordinal"]) not in old:
                continue
        elif r["copies"]!="1":
            continue
        hits = [(i,a,b) for i,a,b in lookup[r["locus"],r["left"],r["right"]] if a["image"] in scanned]
        if len(hits)!=1:
            continue
        i,a,b = hits[0]
        left,right = [r["locus"]+".w"+str(j) for j in (i,i+1)]
        wanted[r["page"]].update((left,right))
        raw.append((r,left,right,a,b))
    with dataset(archive) as z:
        coords = strip_bounds(z,wanted)
    rows = []
    for r,left,right,a,b in raw:
        x0,x1 = a["ink"][2],b["ink"][0]
        form = r["right"]
        cx = round((sum(a["ink"][1::2])+sum(b["ink"][1::2]))/4)
        band = ""
        if left in coords and right in coords:
            _,hi,yl,_,edge_l = coords[left]
            lo,_,yr,edge_r,_ = coords[right]
            assert (x0,x1)==(edge_l,edge_r),right
            band = lo-hi
            cx = round((yl+yr)/2)
        rows.append(dict(word_id=right,page=r["page"],leaf=r["leaf"],group=r["group"],
                         third=r["third"],kind=r["kind"],image=a["image"],x0=x0,x1=x1,
                         centre_y=cx,width=x1-x0,band=band,
                         initial_y=int(form[0]=="y"),yg=int(form[:2] in ("yk","yt","yp","yf"))))
    assert len({r["word_id"] for r in rows})==len(rows)
    assert sum(r["kind"]=="gap" for r in rows)==253
    dest.mkdir(exist_ok=True,parents=True)
    write(dest/"sites.csv",rows)
    names = sorted({r["image"] for r in rows})
    write(dest/"scans.csv",[dict(image=n,filename=scanned[n].name,sha256=pictures[n]["sha256"],url=pictures[n]["url"]) for n in names])
    print("Selected", len(rows), "pairs on",len(names),"images. Missing band:",sum(r["band"]=="" for r in rows))
    print("Screen",len(candidates(read(dest/"sites.csv"))),"ordinary spaces.")


if __name__=="__main__":
    if len(sys.argv)!=6:
        sys.exit("select_sites.py sites.csv scans register.json.gz glyph-map.zip output_directory")
    select(*map(Path,sys.argv[1:]))
