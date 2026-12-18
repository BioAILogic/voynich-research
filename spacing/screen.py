"""Make a local review sheet of only the interiors of candidate blank spaces."""
from compare import candidates, read, HERE
from pathlib import Path
import hashlib
import sys
from PIL import Image


def render(folder,out):
    d=read(HERE/"sites.csv")
    candidate=candidates(d)
    places={r["word_id"]:r for r in d}
    meta={r["image"]:r for r in read(HERE/"scans.csv")}
    paths={}
    for image,r in meta.items():
        path=(folder/r["filename"]).resolve()
        if hashlib.sha256(path.read_bytes()).hexdigest()!=r["sha256"]:
            raise ValueError(f"Different scan {image}")
        with Image.open(path) as im:
            paths[image]=(path.as_uri(),im.width)
    for i in range(0,len(candidate),100):
        body=['<!doctype html><meta charset="utf-8"><body style="margin:0;display:grid;grid-template-columns:repeat(10,114px);grid-auto-rows:105px;background:#242527;color:#fff;font:13px monospace;text-align:center">']
        for j,k in enumerate(candidate[i:i+100],i+1):
            r=places[k]
            src,size=paths[r["image"]]
            x,y,width=map(int,(r["x0"],r["centre_y"],r["width"]))
            scale=min(1.7,108/width)
            body.append(f'<div>{j}<div style="width:{width*scale}px;height:83px;margin:auto;background:url({src}) no-repeat {-x*scale}px {42-y*scale}px / {size*scale}px auto"></div></div>')
        (out/f"strip{i//100}.html").write_text("".join(body)+"</body>")


if __name__=="__main__":
    render(Path(sys.argv[1]),Path(sys.argv[2]))
