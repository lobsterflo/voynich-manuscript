"""Reproduce the two physical-sheet comparisons. Flo's Lobster."""
import argparse
import csv
import hashlib
import itertools
import json
import platform
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research/signature"))
import battery as B

SEED = 6140832
BIO_LIKE = {"bT1", "bT5", "bT6"}
SHEETS = tuple(f"bT{i}" for i in range(1, 7))
INPUTS = [
    "research/bifolio_vocabulary/PROTOCOL.md", "research/bifolio_vocabulary/run.py",
    "research/results/H_records.jsonl", "research/metadata_audit/faces.csv",
    "research/old_french/analysis/resume_state/voynich_segments.pkl.gz",
    "research/signature/battery.py", "research/old_french/edge_calibration/run.py",
    "research/edge_language_controls/run.py", "research/word_order_test.py",
    "research/analyze_structure.py",
]


def contrasts(scores):
    """Integer totals for vocabulary (and floats for edge scores)."""
    def difference(group):
        return mean(scores[s] for s in SHEETS if s in group) - mean(
            scores[s] for s in SHEETS if s not in group)
    observed = difference(BIO_LIKE)
    all_values = [difference(group) for group in itertools.combinations(SHEETS, 3)]
    high = [scores[s] for s in SHEETS if s in BIO_LIKE]
    low = [scores[s] for s in SHEETS if s not in BIO_LIKE]
    return dict(difference=observed, assignments=len(all_values),
                at_least=sum(v >= observed for v in all_values),
                at_most=sum(v <= observed for v in all_values),
                separated_positive=min(high) > max(low), separated_negative=max(high) < min(low))


def matches(left, right):
    return sum(min(n, right[k]) for k, n in left.items())


def vocabulary(stars, bio, omit):
    pools = {s: [t for t in stars[s] if t != omit] for s in SHEETS}
    reference = [t for t in bio if t != omit]
    size = min(len(reference), *(len(p) for p in pools.values()))
    assert size > 0
    totals = Counter()
    rng = random.Random(SEED)
    for _ in range(200):
        ref = Counter(rng.sample(reference, size))
        for s in SHEETS:
            totals[s] += matches(Counter(rng.sample(pools[s], size)), ref)
    scores = {s: totals[s] / (size * 200) for s in SHEETS}
    return dict(sample_size=size, overlaps=scores, contrast=contrasts(scores),
                removed={s: len(stars[s]) - len(pools[s]) for s in SHEETS},
                reference_removed=len(bio) - len(reference))


def score_tables(tables, external, k):
    total = sum(tables.values())
    common_model = B.R.model(external, k)
    out = {}
    for s, table in tables.items():
        n = int(table.sum())
        held_out_model = B.R.model(total - table, k)
        out[s] = dict(tokens=n, adjacencies=int(table[:k].sum()),
                      leave_one_out=float((held_out_model * table).sum() / n),
                      external=float((common_model * table).sum() / n))
    return out


def edge(stars, outside):
    rows = []
    for key, text in [*stars.items(), ("external", outside)]:
        rows.extend(dict(r, id=key) for r in B.segment_rows(text))
    prepared, k = B.R.prepare(rows)
    tables = {s: v["table"] for s, v in B.R.tables(prepared, k).items()}
    external = tables.pop("external")
    observed = score_tables(tables, external, k)
    null = defaultdict(list)
    star_rows = [r for r in rows if r["id"] != "external"]
    for i in range(19):
        rng = random.Random(SEED + i)
        shuffled = []
        for r in star_rows:
            tokens = [t for t in r["words"] if t is not None]
            rng.shuffle(tokens)
            it = iter(tokens)
            shuffled.append(dict(r, words=[None if t is None else next(it) for t in r["words"]]))
        # Keep the original encoding of all glyphs, including external-only glyphs.
        full, kk = B.R.prepare(shuffled + [r for r in rows if r["id"] == "external"])
        assert kk == k
        ts = {s: v["table"] for s, v in B.R.tables(full, k).items() if s != "external"}
        for s, z in score_tables(ts, external, k).items():
            null[s].append(z["leave_one_out"])
    for s, z in observed.items():
        z["shuffle_mean"] = mean(null[s])
        z["adjusted"] = z["leave_one_out"] - z["shuffle_mean"]
    return dict(sheets=observed, external_tokens=int(external.sum()),
                contrasts={arm: contrasts({s: z[arm] for s, z in observed.items()})
                           for arm in ("leave_one_out", "external", "adjusted")})


def herbal(lines, faces):
    pools = defaultdict(list)
    sheets, hands, pages = {}, defaultdict(set), defaultdict(set)
    for line in lines:
        page = line["page"]
        face = faces[page]
        if face["illustration"] != "H":
            continue
        folio = face["physical_folios"]
        number = int(folio.removeprefix("f"))
        if 75 <= number <= 84:
            continue
        sheet = face["bifolio"].split()[0]
        assert sheets.setdefault(folio, sheet) == sheet
        pools[folio].extend(B.tokens([line]))
        hands[folio].add(face["hand_strict"])
        pages[folio].add(page)
    eligible = sorted(f for f in pools if len(pools[f]) >= 60)
    size = min(100, *(len(pools[f]) for f in eligible))
    period = {f: "early" if int(f[1:]) < 75 else "late" for f in pools}
    pairs = [(a, b) for a, b in itertools.combinations(eligible, 2) if sheets[a] != sheets[b]]
    rng = random.Random(SEED)
    sums = Counter()
    for _ in range(200):
        sample = {f: Counter(rng.sample(pools[f], size)) for f in eligible}
        for a, b in pairs:
            sums[a, b] += matches(sample[a], sample[b])
    classes, by_late = defaultdict(list), defaultdict(list)
    for a, b in pairs:
        score = sums[a, b] / (size * 200)
        group = sorted((period[a], period[b]))
        classes["/".join(group)].append(score)
        if group == ["early", "late"]:
            by_late[a if period[a] == "late" else b].append(score)
    return dict(sample_size=size, groups={k: dict(pairs=len(v), overlap=mean(v)) for k, v in classes.items()},
                late_vs_early={f: mean(v) for f, v in by_late.items()},
                folios={f: dict(tokens=len(pool), included=f in eligible, period=period[f],
                                sheet=sheets[f], hands=sorted(hands[f]), faces=sorted(pages[f]))
                        for f, pool in pools.items()})


def run():
    assert platform.python_version() == "3.12.3" and np.__version__ == "2.4.6"
    with (ROOT / "research/metadata_audit/faces.csv").open() as source:
        faces = {r["page"]: r for r in csv.DictReader(source)}
    text = B.skeletons("eva")
    stars = {s: [] for s in SHEETS}
    bio, outside = [], []
    for line in text["B"]:
        face = faces[line["page"]]
        if face["quire_strict"] != "T":
            outside.append(line)
        if face["illustration"] == "B":
            bio.append(line)
        if face["quire_strict"] == "T" and face["illustration"] == "S":
            stars[face["bifolio"].split()[0]].append(line)
    inventories = {s: B.tokens(lines) for s, lines in stars.items()}
    ref = B.tokens(bio)
    return dict(environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
                sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in INPUTS},
                sheets={s: dict(tokens=len(inventories[s]), faces=sorted({l["page"] for l in lines}))
                        for s, lines in stars.items()}, bio_tokens=len(ref),
                bio_faces=sorted({l["page"] for l in bio}), external_faces=sorted({l["page"] for l in outside}),
                vocabulary={arm: vocabulary(inventories, ref, omit)
                            for arm, omit in [("all", None), ("without_qokeey", tuple("qokeey"))]},
                edge=edge(stars, outside), herbal=herbal(text["A"], faces))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new JSON output path")
    path = parser.parse_args().output
    result = run()
    with path.open("x") as output:
        json.dump(result, output, indent=2, sort_keys=True, allow_nan=False)
        output.write("\n")
