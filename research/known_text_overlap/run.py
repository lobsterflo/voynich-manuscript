"""Within-work calibration. Flo's Lobster."""
import argparse
from collections import Counter
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import platform
import random
from statistics import median, quantiles

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
N = 1507
TARGET = 0.12096438840964391
CORPORA = {
    "French": ("old_french/analysis/corpus_audit.json", "old_french/analysis/corpus_words.json.gz"),
    "Latin": ("corpora/latin_alc/audit.json", "corpora/latin_alc/words.json.gz"),
}


def measure(words, seed):
    rng = random.Random(seed)
    length = len(words)
    offsets = [rng.randint(i * length // 7, (i + 1) * length // 7 - N) for i in range(7)]
    rng.shuffle(offsets)
    bags = [Counter(words[o:o + N]) for o in offsets]
    counts = [(bag & bags[0]).total() for bag in bags[1:]]
    def gap(total):
        return (2 * total - sum(counts)) / (3 * N)
    return dict(tokens=length, offsets=offsets, matches=counts, fixed=gap(sum(counts[:3])),
                best=max(gap(sum(trio)) for trio in combinations(counts, 3)))


def analyse():
    assert platform.python_version() == "3.12.3"
    out = dict(python=platform.python_version(), platform=platform.platform(), benchmark=TARGET,
               hashes={}, corpora={})
    for name, paths in CORPORA.items():
        audit, archive = [RESEARCH / p for p in paths]
        records = json.loads(audit.read_text())["files"]
        lists = json.loads(gzip.decompress(archive.read_bytes()))
        works, excluded = {}, Counter()
        for row in records:
            key = row["id"]
            if name == "French" and row["metadata"]["siècle"] not in ("14", "15"):
                excluded["century"] += 1
            elif row.get("excluded_unsupported_words"):
                excluded["unsupported"] += 1
            elif row["tokens"] < 7 * N:
                excluded["short"] += 1
            else:
                assert len(lists[key]) == row["tokens"] and key not in works
                works[key] = measure(lists[key], f"{name}/{key}")
        summary = {}
        for arm in ("fixed", "best"):
            values = [w[arm] for w in works.values()]
            deciles = quantiles(values, n=10, method="inclusive")
            above = sum(v >= TARGET for v in values)
            summary[arm] = dict(n=len(values), median=median(values), p10=deciles[0],
                                p90=deciles[8], at_least=above, fraction=above/len(values))
        out["corpora"][name] = dict(works=works, summary=summary, excluded=excluded)
        for path in (audit, archive, HERE / "PROTOCOL.md", HERE / "run.py"):
            out["hashes"][str(path.relative_to(RESEARCH))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = analyse()
    with args.output.open("x") as handle:
        json.dump(result, handle, sort_keys=True, indent=2)
        handle.write("\n")
