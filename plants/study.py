"""Herbal obstacle audit. Run from the repository with python3 study.py [root] [out]."""
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phrases"))
from audit import FILES, dump, inline, known, paragraphs

SEED = 18122026
N = 9999


def split_rows(lines):
    pieces = {}
    for raw in lines:
        if not raw.startswith("<f"):
            continue
        label, content = raw[1:].split(">", 1)
        if not label.endswith("P0"):
            continue
        loc = label.split(",")[0]
        clean = re.sub(r"<![^>]*>|<@[^>]+>|<%>|<\$>", "", content.strip())
        slots = re.split(r"(\.|<->|<~>)", clean)
        words = tuple(s if re.fullmatch("[a-z]+", s) else "" for s in slots[::2])
        pieces[loc] = words, slots[1::2]
    return pieces


def switches(a, b):
    """Move exactly one character. All four segments must remain substantial."""
    if min(len(a), len(b)) < 2:
        return
    if len(a) >= 3:
        yield a[-1], "left", (a[:-1], a[-1] + b)
    if len(b) >= 3:
        yield b[0], "right", (a + b[0], b[1:])


def item(reading, row, kind, a, b, slot, frac, index, repeats, next_row):
    return dict(reading=reading, page=row.loc.split(".")[0], leaf=row.leaf,
                group="".join(row.group), kind=kind, locus=row.loc, next_row=next_row,
                slot=slot, third=min(2, int(3*frac)), ordinal=index, copies=repeats,
                left=a, right=b)


def extract(reading, paras, parts):
    pages = {r.loc.split(".")[0] for p in paras for r in p if "<->" in parts[r.loc][1]}
    for p in paras:
        if p[0].loc.split(".")[0] not in pages:
            continue
        for num, row in enumerate(p):
            words, breaks = parts[row.loc]
            pairs = list(zip(words, words[1:]))
            ordinary = Counter(pair for pair, mark in zip(pairs, breaks) if mark == ".")
            seen = Counter()
            for i, ((a, b), mark) in enumerate(zip(pairs, breaks), 1):
                if mark not in (".", "<->"):
                    continue
                tag = "gap" if mark == "<->" else "space"
                key = "gap" if tag == "gap" else (a, b)
                seen[key] += 1
                if a and b:
                    count = breaks.count("<->") if tag == "gap" else ordinary[a, b]
                    yield item(reading, row, tag, a, b, i, i / len(words), seen[key], count, row.loc)
            if num + 1 < len(p):
                nxt = p[num+1]
                a, b = words[-1], parts[nxt.loc][0][0]
                if a and b:
                    yield item(reading, row, "wrap", a, b, len(words), 1, 1, 1, nxt.loc)


def indexes(paras):
    pairs, vocab = defaultdict(list), defaultdict(set)
    for p in paras:
        for row in p:
            for pair, slot in inline(row, 2):
                pairs[row.group, pair].append((row.leaf, row.loc, slot))
            for w in row.words[1:-1]:
                if w:
                    vocab[row.group, w].add(row.leaf)
    return pairs, vocab


def score(site, pairs, vocab):
    a, b = site["left"], site["right"]
    group = tuple(site["group"])
    leaf = site["leaf"]
    def parallel(q):
        return [f"{loc}#{slot}" for f, loc, slot in pairs.get((group, q), ()) if f != leaf]
    def separate(word):
        return bool(vocab.get((group, word), set()) - {leaf})
    hits, candidates, available = [], [], []
    for c, side, alt in switches(a, b):
        refs = parallel(alt)
        if c == "y":
            candidates.append(side)
            if all(separate(w) for w in alt):
                available.append(side)
        if refs:
            hits.append((c, side, alt, refs))
    return dict(site, substantial=int(min(len(a), len(b)) >= 2),
                daiin=int("daiin" in a or "daiin" in b),
                y_pre=int(a.endswith("y")), y_post=int(b.startswith("y")),
                d_post=int(b.startswith("d")), s_post=int(b.startswith("s")),
                y_stem=int(b.startswith("y") and len(b) >= 3 and separate(b[1:])),
                movable=int(bool(candidates)), separate=int(bool(available)),
                distinct=" ".join(available), repeats=int(bool(parallel((a, b)))),
                hit=int(any(c == "y" for c, *_ in hits)),
                other=int(any(c != "y" for c, *_ in hits)),
                examples=" / ".join(f"{c} on {side} -> {' '.join(alt)} @ {','.join(refs)}"
                                     for c, side, alt, refs in hits))


def agreement(x):
    return tuple(x[f] for f in ("group", "kind", "locus", "next_row", "ordinal", "copies", "left", "right"))


def read(root, local=False):
    by_name = {}
    for name, (filename, digest) in FILES.items():
        path = root / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Different source {filename}")
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        paras = [p for p in paragraphs(lines) if p[0].group[0] == "H" and known(p[0].group)]
        parts = split_rows(lines)
        if local:
            # Sensitivity only. Treat each numbered P0 line as a separate unit,
            # independent of markers on other lines. This never generates wraps.
            rows = []
            for line in lines:
                if line.startswith("<f") and "," in line.split(">", 1)[0]:
                    head, raw = line.split(">", 1)
                    line = head + "><%>" + raw.strip().replace("<%>", "").replace("<$>", "") + "<$>"
                rows.append(line)
            paras = [p for p in paragraphs(rows) if p[0].group[0] == "H" and known(p[0].group)]
        pairs, vocab = indexes(paras)
        rows = [score(x, pairs, vocab) for x in extract(name, paras, parts)]
        assert len({agreement(x) for x in rows}) == len(rows)
        by_name[name] = rows
    it = {agreement(x): x for x in by_name["IT"]}
    by_name["shared"] = []
    for x in by_name["ZL"]:
        if agreement(x) not in it:
            continue
        y = it[agreement(x)]
        z = dict(x, reading="shared")
        # A shared hit must have the same alternative and reference row, ignoring slot.
        def witnesses(s):
            for example in s.split(" / ") if s else []:
                alt, refs = example.split(" @ ")
                for target in refs.split(","):
                    yield alt, target.split("#")[0]
        common = sorted(set(witnesses(x["examples"])) & set(witnesses(y["examples"])))
        z["examples"] = " / ".join(f"{a} @ {r}" for a, r in common)
        z["hit"] = int(any(a.startswith("y ") for a, r in common))
        z["other"] = int(any(not a.startswith("y ") for a, r in common))
        z["distinct"] = " ".join(sorted(set(x["distinct"].split()) & set(y["distinct"].split())))
        z["separate"] = int(bool(z["distinct"]))
        for key in ("repeats", "y_stem"):
            z[key] = min(x[key], y[key])
        by_name["shared"].append(z)
    return by_name


def compare(rows, name, sample, contrast, keys, measures):
    pool = defaultdict(list)
    for x in rows:
        pool[tuple(x[k] for k in keys), x["kind"]].append(x)
    data = defaultdict(list)
    for (group, kind), gaps in pool.items():
        if kind != "gap" or (group, contrast) not in pool:
            continue
        peers = pool[group, contrast]
        def means(v):
            return np.mean([[x[m] for m in measures] for x in v], axis=0)
        data[gaps[0]["leaf"]].append(np.r_[len(gaps), len(gaps)*means(gaps), len(gaps)*means(peers)])
    if not data:
        return
    sums = np.array([np.sum(data[f], axis=0) for f in sorted(data)])
    rng = np.random.default_rng(SEED)
    draws = rng.multinomial(len(sums), np.full(len(sums), 1/len(sums)), size=N) @ sums
    actual = sums.sum(axis=0)
    for i, field in enumerate(measures, 1):
        j = i + len(measures)
        lo, hi = np.quantile((draws[:, i]-draws[:, j])/draws[:, 0], (.025, .975))
        yield dict(reading=name, sample=sample, against=contrast, match="+".join(keys),
                   measure=field, leaves=len(data), gaps=int(actual[0]), hits=int(actual[i]),
                   gap_rate=round(actual[i]/actual[0], 6), control_rate=round(actual[j]/actual[0], 6),
                   difference=round((actual[i]-actual[j])/actual[0], 6),
                   low=round(lo, 6), high=round(hi, 6))


def summarize(by_name, out):
    counts, matched, positive = [], [], []
    measures = ["y_post", "d_post", "s_post", "y_pre", "y_stem", "movable", "separate", "hit"]
    for name, rows in by_name.items():
        positive.extend(x for x in rows if x["examples"])
        for sample in ["all", "two", "no_daiin"]:
            selected = [x for x in rows if sample == "all" or
                        (x["substantial"] and (sample == "two" or not x["daiin"]))]
            for kind in ("gap", "space", "wrap"):
                sub = [x for x in selected if x["kind"] == kind]
                counts.append(dict(reading=name, sample=sample, kind=kind, sites=len(sub),
                                   pages=len({x["page"] for x in sub}),
                                   **{m: sum(x[m] for x in sub) for m in measures+["other", "repeats"]}))
            for contrast, keys in [("space", ["page", "third"]), ("wrap", ["page"]),
                                   ("space", ["locus"])]:
                matched.extend(compare(selected, name, sample, contrast, keys, measures))
    dump(out, "counts.csv", counts)
    dump(out, "matched.csv", matched)
    dump(out, "examples.csv", positive)


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path("inputs")
    out = Path(sys.argv[2]) if len(sys.argv)>2 else Path("plant-results")
    out.mkdir(parents=True, exist_ok=True)
    by_name = read(root)
    dump(out, "sites.csv", [x for group in by_name.values() for x in group])
    summarize(by_name, out)
