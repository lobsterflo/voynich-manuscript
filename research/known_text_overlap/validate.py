"""Independently verify allocations, intersection counts and group contrasts."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
from collections import Counter

import run


def check(path):
    result = json.loads(path.read_text())
    for name, digest in result["hashes"].items():
        assert hashlib.sha256((run.RESEARCH / name).read_bytes()).hexdigest() == digest
    for name, (audit, archive) in run.CORPORA.items():
        data = result["corpora"][name]
        rows = json.loads((run.RESEARCH / audit).read_text())["files"]
        lists = json.loads(gzip.decompress((run.RESEARCH / archive).read_bytes()))
        eligible = {r["id"] for r in rows if not r.get("excluded_unsupported_words")
                    and (name == "Latin" or r["metadata"]["siècle"] in {"14", "15"})
                    and len(lists[r["id"]]) >= 10549}
        assert eligible == data["works"].keys()
        for key, entry in data["works"].items():
            words = lists[key]
            length = len(words)
            offsets = entry["offsets"]
            assert len(offsets) == 7 and length == entry["tokens"]
            for i, start in enumerate(sorted(offsets)):
                assert i * length // 7 <= start <= (i + 1) * length // 7 - 1507
            ref = offsets[0]
            inventory = Counter(words[ref:ref+1507])
            counts = []
            for start in offsets[1:]:
                left = inventory.copy()
                count = 0
                for word in words[start:start+1507]:
                    if left[word]:
                        left[word] -= 1
                        count += 1
                counts.append(count)
            assert counts == entry["matches"]
            for arm, order in [("best", sorted(counts, reverse=True)), ("fixed", counts)]:
                assert entry[arm] == (sum(order[:3]) - sum(order[3:])) / 4521
        for arm, summary in data["summary"].items():
            assert summary["at_least"] == sum(w[arm] >= result["benchmark"] for w in data["works"].values())
    print("PASS: input hashes, eligibility, passage separation, matches, contrasts and exceedance counts")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
