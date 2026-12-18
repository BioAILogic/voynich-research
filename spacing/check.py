"""Verify the comparison from frozen input measurements. No scans or API calls."""
import tempfile
from pathlib import Path
from compare import HERE, read, run
import sensitivity


def verify():
    rows=read(HERE/"sites.csv")
    ids={r["word_id"]:r for r in rows}
    assert len(rows)==len(ids)==2858
    plants={k:v for k,v in ids.items() if v["kind"]=="gap"}
    reference={r["word_id"]:r for r in read(HERE.parent/"pen/sample.csv") if r["kind"]=="gap"}
    assert plants.keys()==reference.keys() and len(plants)==253
    for k,r in plants.items():
        ref=reference[k]
        assert r["width"]==ref["width"] and r["yg"]==ref["y_tall"]
        assert int(r["initial_y"])==int(ref["y_tall"])+int(ref["y_other"])
    screen=read(HERE/"screen.csv")
    clear={r["word_id"] for r in screen if r["screen"]==r["review"]=="clear"}
    assert len(screen)==281 and len(clear)==223
    assert {r["image"] for r in read(HERE/"scans.csv")}=={r["image"] for r in rows}
    assert all(r["kind"]=="gap" or int(r["width"])<50 or r["word_id"] in
               {f["word_id"] for f in screen} for r in rows)
    with tempfile.TemporaryDirectory() as name:
        dest=Path(name)
        run(HERE,dest)
        sensitivity.run(HERE,dest)
        for f in ("pairs","matched","slopes","widths","sensitivity"):
            assert read(dest/(f+".csv"))==read(HERE/(f+".csv")),f
    main=[r for r in read(HERE/"pairs.csv") if r["test"]=="main"]
    assert len({r["plant"] for r in main})==10
    assert len({r["blank"] for r in main})==70
    for r in main:
        assert r["blank"] in clear and ids[r["plant"]]["page"]==ids[r["blank"]]["page"]
        assert abs(int(r["plant_px"])-int(r["blank_px"]))<=5
    assert [(r["plant"],r["blank"],int(r["blank_y"])) for r in main
            if int(r["plant_y"])]==[("f48v.10.w4","f48v.1.w6",1)]
    print("Verified 2,858 widths, 281 masked interiors and all matching and sensitivity tables.")


if __name__=="__main__":
    verify()
