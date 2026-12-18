"""Witness intersections and post-hoc diagnostics. Run next to audit.py."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from audit import FILES, SEED, DRAWS, paragraphs, inventory, known, matches, dump, wrap, inline


def key(x):
    return x["end"], x["start"], x["left"], x["wrapped"]


def witness(x):
    # Slot counts can change with uncertain spaces elsewhere on the same row.
    return key(x) + (x["group"], x["kind"], x["line"], x["inline"])


def classify(phrase, k, alt):
    point = sum(map(len, phrase[:k]))
    offset = 0
    for word in alt:
        if point == offset:
            return "kept"
        if offset < point < offset + len(word):
            j = point - offset
            if min(j, len(word) - j) >= 2:
                return "deep"
            if word[:j] == "y" or word[j:] == "y":
                return "edge_y"
            return "edge_other"
        offset += len(word)
    raise ValueError((phrase, k, alt))


def tabulate(out):
    rows = list(csv.DictReader((out / "pairs.csv").open()))
    zl, it = [[x for x in rows if x["reading"] == r] for r in FILES]
    by_zl = {witness(x) for x in zl}
    by_it = {witness(x): x for x in it}
    common = [x for x in zl if witness(x) in by_it]
    tables = []
    for name, dataset in [("ZL", zl), ("IT", it), ("both", common)]:
        for n in range(2, 6):
            sub = [x for x in dataset if int(x["n"]) == n]
            queries = [x for x in sub if x["kind"] == "query"]
            kinds = ["any", "exact"]
            if n <= 3:
                kinds += ["start", "end", "elsewhere", "respace"]
            for kind in kinds:
                selected = [x for x in sub if x["kind"] == kind]
                tables.append(dict(reading=name, n=n, kind=kind,
                                   eligible=sum(1 if kind == "any" else int(x["known"]) for x in queries),
                                   wraps=len({key(x) for x in selected}),
                                   strings=len({x["wrapped"] for x in selected})))
    dump(out, "counts.csv", tables)
    chosen = []
    for x in common:
        if x["kind"] == "query":
            continue
        if x["kind"] == "any" and witness(dict(x, kind="exact")) in by_it:
            if x["known"] == "1" and witness(dict(x, kind="exact")) in by_zl:
                continue
        rec = dict(x)
        rec.pop("reading")
        rec["ZL_slot"] = rec.pop("slot")
        rec["IT_slot"] = by_it[witness(x)]["slot"]
        rec["cut"] = ""
        if x["kind"] == "respace":
            rec["cut"] = classify(x["wrapped"].split(), int(x["left"]), x["inline"].split())
        chosen.append(rec)
    dump(out, "shared.csv", chosen)


def signs(index, q, k, leaf):
    flags = set()
    for alt, step, row, slot in matches(index, q, k, leaf):
        kind = step[0]
        if len(q) == 2:
            if kind == "respace":
                flags.add("respace")
                cut = classify(q, k, alt)
                flags.add(cut)
                if (len(alt) == 2 and min(map(len, q + alt)) >= 2 and
                        abs(len(q[0]) - len(alt[0])) == 1):
                    moved = "".join(q)[min(len(q[0]), len(alt[0]))]
                    flags.add("shift_" + moved)
            if kind == "exact" and slot > 1 and slot + len(q) - 1 < len(row.words):
                flags.add("interior_reference")
        if len(q) == 3 and ((k == 1 and kind == "start") or (k == 2 and kind == "end")):
            assert alt[0] == q[0] and alt[2] == q[2]
            flags.add("fixed_outer")
    return flags


def diagnostics(reading, paras, groups):
    """Count distinct ordered strings per draw. Duplicated query strings count once."""
    rng = np.random.default_rng(SEED)
    occurrences = defaultdict(lambda: defaultdict(list))
    inside = defaultdict(set)
    totals = defaultdict(set)
    for para in paras:
        size = len(para)
        if size < 4 or not known(para[0].group):
            continue
        index = groups[para[0].group]
        leaf = para[0].leaf
        order = np.tile(np.arange(size), (DRAWS + 1, 1))
        order[1:, 1:-1] = 1 + np.argsort(rng.random((DRAWS, size - 2)), axis=1)
        pos = np.argsort(order, axis=1)
        for i, a in enumerate(para):
            for n, k in [(2, 1), (3, 1), (3, 2)]:
                for q, _ in inline(a, n):
                    for flag in signs(index, q, k, leaf):
                        inside[flag].add(q)
                if i == size - 1:
                    continue
                for j in range(1, size):
                    if i == j or (i == 0 and j == size - 1):
                        continue
                    q = wrap(a, para[j], n, k)
                    if not q:
                        continue
                    for flag in signs(index, q, k, leaf):
                        occurrences[flag][q].append(pos[:, j] == pos[:, i] + 1)
                        if j == i + 1:
                            totals[flag].add((a.loc, k))
    letters = sorted(f for f in set(occurrences) | set(inside) if f.startswith("shift_"))
    peak = np.zeros(DRAWS + 1, dtype=int)
    for flag in ["respace", "kept", "edge_y", "edge_other", "deep", "fixed_outer",
                 "interior_reference"] + letters + ["max_letter"]:
        v = np.zeros(DRAWS + 1, dtype=int)
        for vectors in occurrences[flag].values():
            v += np.logical_or.reduce(vectors)
        if flag in letters:
            peak = np.maximum(peak, v)
        if flag == "max_letter":
            v = peak
        yield dict(reading=reading, kind=flag, wrap_hits="" if flag == "max_letter" else len(totals[flag]), types=v[0],
                   mean_types=round(v[1:].mean(), 4),
                   p_ge=round((1+(v[1:] >= v[0]).sum()) / len(v), 6),
                   inline_types="" if flag == "max_letter" else len(inside[flag]))


def main(root, out):
    tabulate(out)
    results = []
    for name, (filename, _) in FILES.items():
        path = root / filename
        paras = list(paragraphs(path.read_text(encoding="utf-8-sig").splitlines()))
        _, groups = inventory(paras)
        results.extend(diagnostics(name, paras, groups))
    dump(out, "diagnostics.csv", results)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs"),
         Path(sys.argv[2]) if len(sys.argv) > 2 else Path("phrase-results"))
