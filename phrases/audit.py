"""Find wrap/inline concordances. Usage: python audit.py [input_dir] [output_dir]."""
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np

FILES = {"ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
         "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5")}
DRAWS = 4999
SEED = 18122026
METRICS = ("eligible", "exact", "one", "end", "start", "elsewhere", "respace")


class Row(NamedTuple):
    loc: str
    group: tuple
    leaf: int
    words: tuple


def paragraphs(lines):
    current = []
    for line in lines:
        if not line.startswith("<f"):
            continue
        label, text = line[1:].split(">", 1)
        if "," not in label:
            current = []
            meta = dict(re.findall(r"\$(\w)=([^ >]+)", text))
            continue
        loc, kind = label.split(",")
        page, number = loc.split(".")
        hand = re.search(r"<@H=(\d+)>", text)
        if hand:
            meta["H"] = hand[1]
        if kind[1:] != "P0" or not number.isdigit():
            current = []
            continue
        group = tuple(meta.get(x, "?") for x in "IHL")
        raw = re.sub(r"<![^>]*>|<@[^>]+>|<%>|<\$>", "", text.strip())
        slots = re.sub(r"<[-~]>", "..", raw).split(".")
        words = tuple(s if re.fullmatch("[a-z]+", s) else "" for s in slots)
        row = Row(loc, group, int(re.match(r"f(\d+)", page)[1]), words)
        if "<%>" in text:
            current = [row]
        elif (current and kind == "+P0" and current[-1].group == group and
              current[-1].loc.split(".")[0] == page and
              int(current[-1].loc.split(".")[1]) + 1 == int(number)):
            current.append(row)
        else:
            current = []
        if "<$>" in text:
            if current:
                yield current
            current = []


def known(group):
    section, hand, language = group
    return section != "?" and hand.isdigit() and language in {"A", "B"}


def inline(row, n):
    for i in range(len(row.words) + 1 - n):
        phrase = row.words[i:i+n]
        if all(phrase):
            yield phrase, i + 1


def wrap(a, b, n, k):
    phrase = a.words[-k:] + b.words[:n-k]
    if len(phrase) == n and all(phrase):
        return phrase


def deletions(s):
    return {s[:i] + s[i+1:] for i, c in enumerate(s) if c != " "}


class Inventory:
    """Exact, collapsed-space and one-deletion indices for one metadata group."""
    def __init__(self):
        self.by_phrase = defaultdict(list)
        self.flat = defaultdict(set)
        self.deletion = defaultdict(set)

    def index(self):
        for phrase in self.by_phrase:
            self.flat["".join(phrase)].add(phrase)
            if len(phrase) in (2, 3):
                for key in deletions(" ".join(phrase)):
                    self.deletion[key].add(phrase)

    def near(self, phrase):
        raw = " ".join(phrase)
        choices = set(self.deletion.get(raw, ()))
        for key in deletions(raw):
            choices.update(self.deletion.get(key, ()))
            shorter = tuple(key.split(" "))
            if shorter in self.by_phrase:
                choices.add(shorter)
        choices.discard(phrase)
        return sorted(choices)


def edit(x, y, k):
    """Describe the inline -> wrap edit. Enumerate tied alignments of repeats."""
    diffs = [i for i in range(len(x)) if x[i] != y[i]]
    if len(diffs) != 1:
        return
    i, = diffs
    a, b = x[i], y[i]
    if len(a) == len(b):
        pos = [j for j in range(len(a)) if a[j] != b[j]]
        if len(pos) != 1:
            return
        change = a[pos[0]] + ">" + b[pos[0]]
        last = len(a) - 1
    else:
        big, small = sorted((a, b), key=len, reverse=True)
        pos = [j for j in range(len(big)) if big[:j] + big[j+1:] == small]
        if not pos:
            return
        change = ("add " if b == big else "drop ") + big[pos[0]]
        last = len(big) - 1
    where = "elsewhere"
    if i == k - 1 and last in pos:
        where = "end"
    if i == k and 0 in pos:
        where = "start"
    return where, change, len(pos)


def matches(index, query, k, leaf):
    pairs = [(query, ("exact", "", 0))]
    if len(query) <= 3:
        for alt in index.near(query):
            step = edit(alt, query, k)
            if step:
                pairs.append((alt, step))
        for alt in sorted(index.flat.get("".join(query), ())):
            if alt != query:
                pairs.append((alt, ("respace", "", 0)))
    for alt, step in pairs:
        for row, slot in index.by_phrase.get(alt, ()):
            if row.leaf != leaf:
                yield alt, step, row, slot


def score(index, phrase, k, leaf):
    flags = {s[0] for _, s, _, _ in matches(index, phrase, k, leaf)}
    if flags & {"start", "end", "elsewhere"}:
        flags.add("one")
    flags.add("eligible")
    return np.array([int(m in flags) for m in METRICS])


def dump(out, filename, data):
    with (out / filename).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def inventory(paras):
    all_inline = defaultdict(list)
    groups = defaultdict(Inventory)
    for para in paras:
        for row in para:
            for n in range(1, 6):
                for phrase, slot in inline(row, n):
                    all_inline[phrase].append((row, slot))
                    if known(row.group):
                        groups[row.group].by_phrase[phrase].append((row, slot))
    for group in groups.values():
        group.index()
    return all_inline, groups


def concordance(reading, paras, all_inline, groups):
    for para in paras:
        for a, b in zip(para, para[1:]):
            for n in range(2, 6):
                for k in range(1, n):
                    phrase = wrap(a, b, n, k)
                    if not phrase:
                        continue
                    item = dict(reading=reading, n=n, left=k, letters=len("".join(phrase)),
                                group="".join(a.group), end=a.loc, start=b.loc,
                                wrapped=" ".join(phrase), known=int(known(a.group)))
                    for row, slot in all_inline.get(phrase, ()):
                        yield dict(item, kind="any", change="", alignments=0,
                                   inline=" ".join(phrase), line=row.loc, slot=slot)
                    if known(a.group):
                        for alt, (kind, change, ties), row, slot in matches(
                                groups[a.group], phrase, k, a.leaf):
                            yield dict(item, kind=kind, change=change, alignments=ties,
                                       inline=" ".join(alt), line=row.loc, slot=slot)
                    yield dict(item, kind="query", change="", alignments=0, inline="", line="", slot="")


def controls(reading, paras, groups):
    """One row order per paragraph and draw, shared over all n, cuts and outcomes."""
    rng = np.random.default_rng(SEED)
    shape = (2, 4, len(METRICS))
    totals = np.zeros((DRAWS + 1,) + shape, dtype=np.int64)
    inside = np.zeros(shape, dtype=np.int64)
    for para in paras:
        size = len(para)
        if size < 4 or not known(para[0].group):
            continue
        index = groups[para[0].group]
        leaf = para[0].leaf
        edges = np.zeros((size, size) + shape, dtype=np.int32)
        order = np.tile(np.arange(size), (DRAWS + 1, 1))
        order[1:, 1:-1] = 1 + np.argsort(rng.random((DRAWS, size - 2)), axis=1)
        for i, a in enumerate(para):
            for n in range(2, 6):
                for k in range(1, n):
                    for j in range(1, size):
                        if j == i or i == size - 1 or (i == 0 and j == size - 1):
                            continue
                        query = wrap(a, para[j], n, k)
                        if query:
                            v = score(index, query, k, leaf)
                            edges[i, j, 0, n-2] += v
                            if 10 <= len("".join(query)) <= 14:
                                edges[i, j, 1, n-2] += v
                    for query, _ in inline(a, n):
                        v = score(index, query, k, leaf)
                        inside[0, n-2] += v
                        if 10 <= len("".join(query)) <= 14:
                            inside[1, n-2] += v
        for i in range(size - 1):
            totals += edges[order[:, i], order[:, i+1]]
    for bucket, length in enumerate(("all", "10-14")):
        for n in range(2, 6):
            w = totals[:, bucket, n-2]
            m = inside[bucket, n-2]
            for i, kind in enumerate(METRICS[1:] if n <= 3 else ("exact",), 1):
                rates = w[:, i] / w[:, 0]
                null = rates[1:]
                lo, hi = np.quantile(null, [.025, .975])
                yield dict(reading=reading, letters=length, n=n, kind=kind,
                           actual=w[0, i], eligible=w[0, 0], rate=round(rates[0], 7),
                           shuffled=round(null.mean(), 7), low=round(lo, 7), high=round(hi, 7),
                           p_ge=round((1 + (null >= rates[0]).sum()) / len(rates), 6),
                           inside=m[i], inside_total=m[0], inside_rate=round(m[i] / m[0], 7))


def run(root, out):
    out.mkdir(exist_ok=True, parents=True)
    tables, control = [], []
    for name, (filename, digest) in FILES.items():
        path = root / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input changed: {filename}")
        paras = list(paragraphs(path.read_text(encoding="utf-8-sig").splitlines()))
        print(name, len(paras), "paragraphs,", sum(map(len, paras)), "rows,",
              sum(len(p) >= 4 and known(p[0].group) for p in paras), "control paragraphs", flush=True)
        all_inline, groups = inventory(paras)
        data = list(concordance(name, paras, all_inline, groups))
        print(Counter(x["kind"] for x in data), flush=True)
        tables.extend(data)
        control.extend(controls(name, paras, groups))
    dump(out, "pairs.csv", tables)
    dump(out, "controls.csv", control)


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs"),
        Path(sys.argv[2]) if len(sys.argv) > 2 else Path("phrase-results"))
