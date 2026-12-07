"""Audit the saved contrasts using archive records and an independent scalar scorer."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import run


def transitions(segments):
    for segment in segments:
        previous = None
        for word in segment:
            if word is not None:
                yield previous, word[0]
            previous = word[-1] if word is not None else None


def scalar_gain(train, test):
    starts = Counter()
    pairs = Counter()
    endings = Counter()
    for previous, first in train:
        starts[first] += 1
        if previous is not None:
            pairs[previous, first] += 1
            endings[previous] += 1
    denom = starts.total() + .1 * (len(starts) + 1)
    def gain(previous, first):
        if previous is None:
            return 0.
        p = (starts[first] + .1) / denom
        q = (pairs[previous, first] + 20 * p) / (endings[previous] + 20)
        return math.log2(q / p)
    return mean(gain(*event) for event in test)


def check(result):
    assert run.matches(Counter("aabccc"), Counter("aaabc")) == 4
    assert list(transitions([["ab", None, "cd", "xy"], ["pq"]])) == [
        (None, "a"), (None, "c"), ("d", "x"), (None, "p")]
    for path, digest in result["sha256"].items():
        assert hashlib.sha256((run.ROOT / path).read_bytes()).hexdigest() == digest
    with (run.ROOT / "research/metadata_audit/faces.csv").open() as source:
        faces = {r["page"]: r for r in csv.DictReader(source)}
    groups = defaultdict(list)
    counts = defaultdict(Counter)
    herbs = Counter()
    for line in (run.ROOT / "research/results/H_records.jsonl").read_text().splitlines():
        r = json.loads(line)
        if not r["kind"].startswith("P"):
            continue
        face = faces[r["page"]]
        words = [w for s in r["segments"] for w in s if w is not None]
        if face["currier_language_strict"] == "A" and face["illustration"] == "H":
            herbs[face["physical_folios"]] += len(words)
        if face["currier_language_strict"] != "B":
            continue
        if face["illustration"] == "B":
            counts["bio"].update(words)
        if face["quire_strict"] == "T" and face["illustration"] == "S":
            key = face["bifolio"].split()[0]
            counts[key].update(words)
        elif face["quire_strict"] != "T":
            key = "external"
        else:
            continue
        groups[key].extend(transitions(r["segments"]))
    assert counts["bio"].total() == result["bio_tokens"]
    expected = [(103, 116), (104, 115), (105, 114), (106, 113), (107, 112), (108, 111)]
    assert set(result["sheets"]) == set(run.SHEETS)
    for s, pair in zip(run.SHEETS, expected):
        pages = result["sheets"][s]["faces"]
        assert {int(re.search(r'\d+', p)[0]) for p in pages} == set(pair)
        assert "f116v" not in pages
        events = groups[s]
        scores = result["edge"]["sheets"][s]
        assert len(events) == scores["tokens"] == counts[s].total() == result["sheets"][s]["tokens"]
        assert sum(x is not None for x, _ in events) == scores["adjacencies"]
        train = [e for other in run.SHEETS if other != s for e in groups[other]]
        for name, fit in [("leave_one_out", train), ("external", groups["external"])]:
            assert math.isclose(scalar_gain(fit, events), scores[name], abs_tol=1e-12)
    for name, v in result["vocabulary"].items():
        omit = name == "without_qokeey"
        assert v["reference_removed"] == (counts["bio"]["qokeey"] if omit else 0)
        for s in run.SHEETS:
            assert v["removed"][s] == (counts[s]["qokeey"] if omit else 0)
        assert v["sample_size"] == min(c.total() - (c["qokeey"] if omit else 0) for c in counts.values())
        assert all(0 <= v0 <= 1 for v0 in v["overlaps"].values())
    for item in [v["contrast"] for v in result["vocabulary"].values()] + list(result["edge"]["contrasts"].values()):
        assert item["assignments"] == 20
        assert item["at_least"] + item["at_most"] >= 21
    folios = result["herbal"]["folios"]
    assert {f: row["tokens"] for f, row in folios.items()} == dict(herbs)
    assert all(v["included"] == (v["tokens"] >= 60) for v in folios.values())
    pairs = Counter()
    for a, va in folios.items():
        for b, vb in folios.items():
            if a < b and va["included"] and vb["included"] and va["sheet"] != vb["sheet"]:
                pairs["/".join(sorted([va["period"], vb["period"]]))] += 1
    assert dict(pairs) == {k: v["pairs"] for k, v in result["herbal"]["groups"].items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    check(json.loads(parser.parse_args().result.read_text()))
    print("PASS: input hashes, overlap and reset fixtures, physical units, counts, ranks and 12 independent edge scores")
