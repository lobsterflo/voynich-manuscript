"""Reconcile against the two published studies and check additive accounting."""
import argparse
import hashlib
import json
from math import isclose
from pathlib import Path
from statistics import mean

from run import RESEARCH, TARGET


def check(results, prior1, prior2):
    for p, h in results["hashes"].items():
        assert hashlib.sha256((RESEARCH / p).read_bytes()).hexdigest() == h
    for new, old in [("bio", "all"), ("omit", "without_qokeey")]:
        assert results["arms"][new]["overlap"] == prior1["vocabulary"][old]["overlaps"]
    for arm in results["arms"].values():
        rows = arm["ranked"]
        assert rows == sorted(rows, key=lambda r: (-r["points"], r["word"]))
        denom = 200 * arm["sample"]
        for i, s in enumerate(results["sheets"]):
            assert sum(r["matched"][i] for r in rows)/denom == arm["overlap"][s]
        for r in rows:
            a,b,c,d,e,f = r["matched"]
            assert isclose(r["points"], 100*(a+e+f-b-c-d)/(3*denom), abs_tol=1e-12)
        for k, item in arm["top_k"].items():
            assert isclose(sum(r["points"] for r in rows[:int(k)]),item["points"],abs_tol=1e-12)
        assert isclose(sum(r["points"] for r in rows), arm["gap_points"], abs_tol=1e-10)
    for name, result in results["calibration"].items():
        works = prior2["corpora"][name]["works"]
        assert {k:v[0] for k,v in result["scores"]["within"].items()} == {k:v["best"] for k,v in works.items()}
        for arm, scores in result["scores"].items():
            assert set(scores) == set(works) and all(len(v)==20 for v in scores.values())
            assert isclose(mean(x>=TARGET for v in scores.values() for x in v), result["summary"][arm]["fraction"])
    print("PASS: all input hashes, 12 historical sheet overlaps, 118 historical contrasts and additive accounting")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs=3, type=Path, metavar="JSON")
    check(*(json.loads(p.read_bytes()) for p in parser.parse_args().paths))
