"""Exploratory stress tests suggested after seeing the y cases."""
import sys
from fractions import Fraction
from pathlib import Path
from collections import defaultdict

import numpy as np

from audit import FILES, SEED, DRAWS, paragraphs, inventory, known, wrap, dump


def moves(query):
    a, b = query
    if a.endswith("y") and len(a) >= 3:
        yield (a[:-1], "y" + b)
    if b.startswith("y") and len(b) >= 3:
        yield (a + "y", b[1:])


def run(name, paras, groups):
    rng = np.random.default_rng(SEED)
    summary = defaultdict(lambda: np.zeros(DRAWS + 1, dtype=int))
    eligible = defaultdict(int)
    exact = defaultdict(lambda: Fraction(1))
    for para in paras:
        if len(para) < 2 or not known(para[0].group):
            continue
        index = groups[para[0].group].by_phrase
        strata = defaultdict(list)
        for a, b in zip(para, para[1:]):
            q = wrap(a, b, 2, 1)
            if q and min(map(len, q)) >= 2:
                strata[q[0].endswith("y"), q[1].startswith("y")].append(q)
        label = "short" if len(para) < 4 else "long"
        for raw in strata.values():
            for exclude in (False, True):
                qs = [q for q in raw if not exclude or all("daiin" not in t for t in q)]
                if not qs:
                    continue
                # Shuffle second tokens within paragraph and y configuration.
                # This keeps both marginal lists and all eligible y positions.
                size = len(qs)
                choices = np.tile(np.arange(size), (DRAWS + 1, 1))
                if size > 1:
                    choices[1:] = np.argsort(rng.random((DRAWS, size)), axis=1)
                v = np.zeros(DRAWS + 1, dtype=int)
                successful = 0
                for i, (a, _) in enumerate(qs):
                    tests = [any(row.leaf != para[0].leaf for alt in moves((a, b))
                                 for row, slot in index.get(alt, ())) for _, b in qs]
                    successful += sum(tests)
                    if any(tests):
                        v += np.asarray(tests)[choices[:, i]]
                # In these inputs at most one possible pairing hits in each
                # stratum, and all such pairings occur. The exact upper tail is
                # then a product of independent 1/size factors.
                if successful > 1 or successful != v[0]:
                    raise ValueError("Recompute exact tail for changed strata")
                for key in ([label + "_no_daiin"] if exclude else
                            [label, label + "_" + para[0].group[-1]]):
                    eligible[key] += size
                    if successful:
                        exact[key] /= size
                    summary[key] += v
    for label, null in sorted(summary.items()):
        yield dict(reading=name, condition=label, actual=null[0], observed_eligible=eligible[label],
                   exact_p_ge=str(exact[label]),
                   mean_count=round(np.mean(null[1:]), 4), minimum=np.min(null[1:]),
                   maximum=np.max(null[1:]), p_ge=round((1+(null[1:] >= null[0]).sum()) / len(null), 6))


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("phrase-results")
    results = []
    for name, (filename, _) in FILES.items():
        path = root / filename
        paras = list(paragraphs(path.read_text(encoding="utf-8-sig").splitlines()))
        _, groups = inventory(paras)
        results.extend(run(name, paras, groups))
    dump(out, "challenge.csv", results)
