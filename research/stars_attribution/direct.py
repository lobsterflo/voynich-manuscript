"""Exploratory reference-free comparison of the six stars sheets."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import random
from statistics import mean
import sys

from run import HIGH, SHEETS, inventories


def main():
    sheets = inventories()
    rng = random.Random(6140832)
    pairs = list(combinations(SHEETS, 2))
    hits = Counter()
    for _ in range(200):
        samples = {s: Counter(rng.sample(sheets[s], 1507)) for s in SHEETS}
        for a,b in pairs:
            hits[a,b] += (samples[a] & samples[b]).total()
    scores = {p: n/(200*1507) for p,n in hits.items()}
    parts = []
    for trio in combinations(SHEETS, 3):
        if SHEETS[0] not in trio:
            continue
        within = [scores[a,b] for a,b in pairs if a in trio and b in trio]
        other = [scores[a,b] for a,b in pairs if a not in trio and b not in trio]
        between = [scores[a,b] for a,b in pairs if (a in trio) != (b in trio)]
        parts.append(dict(trio=trio, within=mean(within), other=mean(other), between=mean(between),
                          difference=mean(within+other)-mean(between)))
    parts.sort(key=lambda r: -r["difference"])
    observed = next(r for r in parts if r["trio"] == HIGH)
    print(observed, "rank", parts.index(observed)+1)
    with Path(sys.argv[1]).open("x") as stream:
        json.dump(dict(pairs={"/".join(p): v for p,v in scores.items()}, partitions=parts), stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
