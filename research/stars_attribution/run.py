"""Decompose matched tokens and stress-test the historical calibration. Flo's Lobster."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import platform
import random
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
SHEETS = tuple(f"bT{i}" for i in range(1, 7))
HIGH = ("bT1", "bT5", "bT6")
LOW = ("bT2", "bT3", "bT4")
TARGET = 0.12096438840964391
N = 1507
CORPORA = {
    "French": ("old_french/analysis/corpus_audit.json", "old_french/analysis/corpus_words.json.gz"),
    "Latin": ("corpora/latin_alc/audit.json", "corpora/latin_alc/words.json.gz"),
}


def inventories():
    with (RESEARCH / "metadata_audit/faces.csv").open() as stream:
        faces = {r["page"]: r for r in csv.DictReader(stream)}
    pools = defaultdict(list)
    for line in (RESEARCH / "results/H_records.jsonl").read_text().splitlines():
        r = json.loads(line)
        face = faces[r["page"]]
        if face["currier_language_strict"] != "B" or not r["kind"].startswith("P"):
            continue
        words = [w for segment in r["segments"] for w in segment if w is not None]
        if face["illustration"] == "B":
            pools["bio"].extend(words)
            parity = int(face["physical_folios"][1:]) % 2
            pools["odd" if parity else "even"].extend(words)
        if face["illustration"] == "H":
            pools["herbal"].extend(words)
        if face["illustration"] == "S" and face["quire_strict"] == "T":
            pools[face["bifolio"].split()[0]].extend(words)
    return pools


def attribution(pools, ref, omit=False):
    rng = random.Random(6140832)
    bags = {k: [w for w in pools[k] if not (omit and w == "qokeey")] for k in (ref, *SHEETS)}
    size = min(map(len, bags.values()))
    totals = {s: Counter() for s in SHEETS}
    for _ in range(200):
        reference = Counter(rng.sample(bags[ref], size))
        for s in SHEETS:
            sample = Counter(rng.sample(bags[s], size))
            totals[s].update(reference & sample)
    words = sorted(set().union(*totals.values()))
    denom = size * 200
    def differences(high, low):
        return {w: sum(totals[s][w] for s in high) - sum(totals[s][w] for s in low) for w in words}
    delta = differences(HIGH, LOW)
    order = sorted(words, key=lambda w: -delta[w])
    pos = sum(max(v, 0) for v in delta.values())
    net = sum(delta.values())
    scale = 100 / (3 * denom)
    k_stats = {}
    for k in (5, 10, 20):
        subtotal = sum(delta[w] for w in order[:k])
        k_stats[k] = dict(points=subtotal * scale, net_share=subtotal/net, positive_share=subtotal/pos)
    held = {}
    for h in HIGH:
        for l in LOW:
            train = differences(set(HIGH) - {h}, set(LOW) - {l})
            top = sorted(words, key=lambda w: -train[w])[:10]
            captured = sum(totals[h][w] - totals[l][w] for w in top)
            held[h + "/" + l] = dict(top10_points=100*captured/denom,
                                      gap_points=100*(totals[h].total()-totals[l].total())/denom)
    return dict(sample=size, overlap={s: c.total()/denom for s,c in totals.items()},
                gap_points=net*scale, positive_points=pos*scale, negative_points=(net-pos)*scale,
                top_k=k_stats, held=held, ranked=[
                    dict(word=w, points=delta[w]*scale, matched=[totals[s][w] for s in SHEETS],
                         above=sum(3*totals[h][w] > sum(totals[l][w] for l in LOW) for h in HIGH))
                    for w in order])


def passages(words, seed):
    rng = random.Random(seed)
    n = len(words)
    starts = [rng.randint(i*n//7, (i+1)*n//7-N) for i in range(7)]
    rng.shuffle(starts)
    return [Counter(words[o:o+N]) for o in starts]


def best_gap(targets, reference):
    hits = sorted((t & reference).total() for t in targets)
    return (sum(hits[3:]) - sum(hits[:3])) / (3*N)


def calibration(name, paths):
    audit = json.loads((RESEARCH / paths[0]).read_text())["files"]
    words = json.loads(gzip.decompress((RESEARCH / paths[1]).read_bytes()))
    ids = sorted(r["id"] for r in audit if r["tokens"] >= 7*N and not r.get("excluded_unsupported_words")
                 and (name != "French" or r["metadata"]["siècle"] in ("14", "15")))
    results = {arm: {i: [] for i in ids} for arm in ("within", "cross")}
    for rep in range(20):
        samples = [passages(words[i], f"{name}/{i}" + (f"/{rep}" if rep else "")) for i in ids]
        for j, (i, sample) in enumerate(zip(ids, samples)):
            for arm, ref in [("within", sample[0]), ("cross", samples[(j+1) % len(ids)][0])]:
                results[arm][i].append(best_gap(sample[1:], ref))
    summaries = {}
    for arm, runs in results.items():
        rates = [mean(v >= TARGET for v in values) for values in runs.values()]
        summaries[arm] = dict(works=len(ids), original=sum(v[0]>=TARGET for v in runs.values()),
                              fraction=mean(rates), ever=sum(r>0 for r in rates),
                              median=median(v for values in runs.values() for v in values))
    return dict(scores=results, summary=summaries)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    path = parser.parse_args().output
    assert platform.python_version() == "3.12.3"
    pools = inventories()
    arms = {label: attribution(pools, ref, omit) for label, ref, omit in [
        ("bio","bio",False), ("omit","bio",True), ("odd","odd",False),
        ("even","even",False), ("herbal","herbal",False)]}
    top = {r["word"] for r in arms["bio"]["ranked"][:10]}
    for arm in arms.values():
        arm["common_top10"] = sum(r["word"] in top for r in arm["ranked"][:10])
    inputs = ["results/H_records.jsonl", "metadata_audit/faces.csv", "stars_attribution/PROTOCOL.md",
              "stars_attribution/run.py", *(p for paths in CORPORA.values() for p in paths)]
    out = dict(python=sys.version, platform=platform.platform(), sheets=SHEETS, arms=arms,
               hashes={p:hashlib.sha256((RESEARCH/p).read_bytes()).hexdigest() for p in inputs},
               calibration={name:calibration(name, paths) for name,paths in CORPORA.items()})
    with path.open("x") as stream:
        json.dump(out, stream, sort_keys=True, separators=(",", ":"), allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
