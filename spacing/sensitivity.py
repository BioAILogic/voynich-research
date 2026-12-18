"""Additional checks chosen after the main results. Compute from measurements only."""
from compare import HERE, read, write
from pathlib import Path
import sys


def run(folder,dest):
    flags=read(folder/"screen.csv")
    clear={r["word_id"] for r in flags if r["screen"]==r["review"]=="clear"}
    rows=read(folder/"sites.csv")
    width=50
    ceiling=max(int(r["width"]) for r in rows if r["word_id"] in clear)
    gaps=[r for r in rows if r["kind"]=="gap" and width<=int(r["width"])<=ceiling]
    spaces=[r for r in rows if r["word_id"] in clear and width<=int(r["width"])<=ceiling]
    pages={r["page"] for r in gaps}&{r["page"] for r in spaces}
    out=[]
    for test,pick in [("pooled",lambda r:True),("omit_f48v",lambda r:r["page"]!="f48v"),
                      ("shared_pages",lambda r:r["page"] in pages)]:
        for name,part in [("gap",gaps),("space",spaces)]:
            selected=[r for r in part if pick(r)]
            hits=[r for r in selected if int(r["initial_y"])]
            out.append(dict(test=test,kind=name,low=width,high=ceiling,n=len(selected),
                            pages=len({r["page"] for r in selected}),initial_y=len(hits),
                            hit_ids=" ".join(r["word_id"] for r in hits)))
    dest.mkdir(exist_ok=True,parents=True)
    write(dest/"sensitivity.csv",out)


if __name__=="__main__":
    run(HERE,Path(sys.argv[1]) if len(sys.argv)>1 else Path("spacing-results"))
