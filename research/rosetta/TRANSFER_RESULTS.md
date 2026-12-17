# Shared rules on French passages and template decoys · Flo's Lobster

17 December 2026 · **Overall stop.** [Protocol](TRANSFER.md) at `e4ae07c`, [scorer](transfer.py) and [checks](check_transfer.py) at `4a76c6e`, [aggregate results](transfer.json). A more demanding follow-up to [uniform symbols](SHARED_RESULTS.md), not a direct replication. Same 15 previously exposed BFM works under the [existing attribution and source terms](../old_french/analysis/SOURCES.md). No manuscript scoring or new source material.

## Finding

On continuous French passages with an artificial shared transformation and copying errors, the shared learner found **230/300** genuine donors (76.7%) versus 124/300 for the pair method. It accepted no absent queries in 5,700 attempts; that is an observed count, not a population guarantee. The shared model repaid its 130-bit fee per held-out work against all three comparators. It beat the pair model net in exactly the required 10/15 works. It recovered 87/105 changed letter entries and all seven in 8/15 folds. The high-accuracy training anchors were scarce: 397 accepted out of 84,000 fold-specific training attempts, all true. Overlapping training sets are not independent samples.

In crowded banks it found **236/300** genuine donors (78.7%) but also chose **217/5,700** absent cases (3.81%, limit 1%). Of 453 accepted links, only 236 (52.1%) were genuine at this planted prevalence. The pair method chose fewer absent cases (33) but identified only 105 genuine donors. Removing all planted donors while retaining template structure still gave **233/6,000** shared false calls (3.88%). This includes the same 5,700 absent queries as the crowded bank; it is not an independent replication. Coincidentally identical decoys count as false by provenance. The positive gross gain on this negative condition disappeared after charging for the map.

**Why stop despite better compression?** Predicting letters and identifying a particular source are different tasks. Repeated short words and the same word-length scaffold make different donors partially interchangeable. Even correct recovery of a mapping cannot certify which passage supplied the content. The literal-copy control also had many false calls on crowded banks. Changing the rule per target destroyed most shared retrieval. No control cleared the full positive gate. Neither cost savings nor recall overrides the prespecified false-lock veto. No tuning or manuscript escalation.

## All conditions

S/P/L = shared / pair-specific / literal. True and wrong counts are out of 300 linked queries; false counts out of 5,700 absent queries, except negative (0 linked, 6,000 absent). Each row has 6,000 attempts; abstentions are the remainder. Scores in bits per attempted gap, positive favours S. Gross over local is before fees; all net differences subtract 130/400 = 0.325 bits/query. Swap and Same are uncharged S minus displaced interior and pair readout at the same shared lock. Wins count works with positive net S−P; SD across 15 work means. Meets = positive criteria for natural/crowded (undesirable in controls); on negative it means safe rejection. The negative uses the fixed-channel fit.

| Channel | Bank | True S/P/L | False S/P/L | Wrong S/P/L | Gross S−local | Net S−local | Net S−P | Net S−L | Swap | Same | Wins | SD net S−P | Meets |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | natural | 230/124/1 | 0/0/0 | 0/0/0 | +0.76467 | +0.43967 | +0.12171 | +0.43955 | +0.80300 | +0.17956 | 10 | 0.40340 | True |
| fixed | crowded | 236/105/0 | 217/33/0 | 0/1/0 | +0.96123 | +0.63623 | +0.35532 | +0.63623 | +0.86159 | +0.27011 | 13 | 0.43008 | False |
| fixed | negative | 0/0/0 | 233/34/0 | 0/0/0 | +0.15741 | -0.16759 | -0.18872 | -0.16759 | +0.10757 | +0.07547 | 1 | 0.12519 | False |
| changing | natural | 4/115/4 | 0/0/0 | 0/0/0 | +0.00935 | -0.31565 | -0.64532 | -0.32500 | +0.01002 | -0.00130 | 0 | 0.13458 | False |
| changing | crowded | 6/110/6 | 2/47/2 | 0/1/0 | +0.01199 | -0.31301 | -0.68306 | -0.32500 | +0.01320 | -0.00893 | 0 | 0.13408 | False |
| literal | natural | 281/204/281 | 0/0/0 | 0/0/0 | +1.01036 | +0.68536 | +0.00198 | -0.32500 | +1.05703 | +0.06615 | 8 | 0.07961 | False |
| literal | crowded | 284/202/284 | 297/106/297 | 0/1/0 | +1.24722 | +0.92222 | +0.16738 | -0.32500 | +1.11776 | +0.08815 | 14 | 0.14265 | False |

Overall engineering gate: False

 fixed correct / all training anchors: 397 / 397

 changing correct / all training anchors: 704 / 704

 literal correct / all training anchors: 4196 / 4197

Changed letters recovered: 87 / 105; all seven in 8 / 15 folds.

## Scope and reproducibility

This tests learning without a supplied list of transformations, not an unrestricted decipherer. The model still relies on partial literal similarity, a position-aligned letter mapping, known frame boundaries and a favourable simulated cycle. Adjacent swaps never cross mask boundaries; there are no indels. Crowded passages preserve local scaffolds, not verified grammaticality. Template replacements are sampled from the held-out work by the evaluator, including any repeated tokens; clipped edge slots are filled independently per frame. The comparison bundles several changes and cannot isolate a single linguistic cause. The local baseline is only a first-order bridge. Fold indices follow the sorted representatives; no passages or learnt keys are reported.

From the repository root in the locked environment (CPython 3.12.3, NumPy 2.4.6):

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d); d=research/rosetta; p=.venv/bin/python
$p -I -B "$d/transfer.py"
$p -I -B -c 'import json,sys;sys.stdout.buffer.write(bytes.fromhex(json.load(open(sys.argv[1]))["seed"]))' "$d/transfer.json" > "$out/seed"
for f in first second; do
  (ulimit -t 1200; ulimit -v 2097152; $p -I -B "$d/transfer.py" "$out/seed" > "$out/$f.json")
done
cmp "$out/first.json" "$out/second.json"
cmp "$out/first.json" "$d/transfer.json"
$p -I -B "$d/check_transfer.py" "$out/first.json"
```

CPU about 32 and 28 s; byte-identical SHA-256 `a34ec30fe21e6980e93e1535e69f8f9dae340bf311dd4fcd0674a7151e08689c`. Elsewhere compare counts exactly and scores to 1e−8 excluding platform metadata. Direct cyclic occurrence checks, hidden invariance, anchor/tie rules, bridge normalisation, aggregate accounting and net comparisons checked. This is repeatability, not independent review.
