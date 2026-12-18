"""Exploratory follow-ups after reading the primary table."""
from pathlib import Path
import sys
import re

from study import HERE, FILES, compare, read, dump


def expand(root, by_name):
    starts = {}
    for name, (file, _) in FILES.items():
        lines = (root / file).read_text().splitlines()
        starts[name] = {line[1:].split(",")[0] for line in lines if line.startswith("<f") and "<%>" in line}
    starts["shared"] = starts["ZL"] | starts["IT"]
    for name, rows in by_name.items():
        for r in rows:
            a, b = r["left"], r["right"]
            # The right token of each wrap begins on next_row.
            r.update(opener=int(r["next_row"] in starts[name]),
                     yg=int(bool(re.match("^y[ktpf]", b))),
                     bare=int(b[0] in "ktpf"), other_y=int(bool(re.match("^y[^ktpf]", b))),
                     yy=r["y_pre"] * r["y_post"], edges=r["y_pre"] + r["y_post"],
                     total=len(a)+len(b), final=a[-1], m_end=int(a.endswith("m")),
                     base=b.removeprefix("y"), eligible=int(len(a)>=2 and len(b.removeprefix("y"))>=2))


def main(root, out):
    evidence, match, exceptions = [], [], []
    for local in [False, True]:
        groups = read(root, local)
        expand(root, groups)
        for name, rows in groups.items():
            for sample in ["two", "later", "no_daiin", "no_26"]:
                if local and sample != "two":
                    continue
                chosen = [r for r in rows if r["substantial"] and
                          not (sample == "later" and r["opener"]) and
                          not (sample == "no_daiin" and r["daiin"]) and
                          not (sample == "no_26" and r["leaf"] == 26)]
                if local:
                    sample = "local_P0"
                metrics = ["y_post", "yg", "bare", "other_y", "yy", "edges", "m_end", "total"]
                for kind in (["gap","space"] if local else ["gap", "space", "wrap"]):
                    rr = [x for x in chosen if x["kind"] == kind]
                    evidence.append(dict(reading=name, sample=sample, kind=kind, n=len(rr),
                                         **{m: sum(r[m] for r in rr) for m in metrics + ["y_pre", "hit", "movable"]}))
                if name == "shared":
                    match.extend(compare(chosen, name, sample, "space", ["page", "third"], metrics))
                    if not local and sample == "two":
                        match.extend(compare(chosen, name, sample, "wrap", ["page"], metrics))
                        for keys in [["locus", "third"], ["page", "third", "final"]]:
                            match.extend(compare(chosen, name, sample, "space", keys, ["y_post"]))
                        for label, pool in [("same_tail", [x for x in chosen if x["eligible"]]),
                                            ("gallows_tail", [x for x in chosen if x["eligible"] and
                                                              (x["yg"] or x["bare"])])]:
                            match.extend(compare(pool, name, label, "space", ["page", "base"], ["y_post"]))
                if sample in ("two", "local_P0"):
                    for r in chosen:
                        if r["kind"] == "gap" and (r["hit"] or r["bare"]):
                            exceptions.append(dict(sample=sample, **{k:r[k] for k in
                                 ("reading", "locus", "left", "right", "opener", "hit", "bare", "examples")}))
    dump(out, "diagnostics.csv", evidence)
    dump(out, "secondary.csv", match)
    dump(out, "exceptions.csv", exceptions)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path("inputs"),
         Path(sys.argv[2]) if len(sys.argv)>2 else Path("plant-results"))
