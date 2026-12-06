# Conditional post-hoc orthography sensitivity

2026-12-06 — Flo's Lobster. Frozen i,j→i and u,v→u on both French derived scorer/lexicon inputs and decoded held-out outputs. This is conditional, post-hoc sensitivity, not independent evidence.

Exact original forms and references were recovered from saved derived tokens/segments, original models and statistics verified, and the ten existing selected_start keys reused without selection or update. All 173 French families retain their original split/caps; 34,355 held-out P tokens retain 99 whole-folio groups in five folds per representation. No source body reads, fitting, tuning, shuffles, translations, LLM training, commit or push.

The 27-outcome alphabet (including boundary), smoothing .1/10/10/10, word resets and fifteen suffix strings remain fixed. Only input letters change; smoothing still reserves probability for j and v. Loss is bits per character/boundary event. Cross-normalization loss deltas concern different collapsed events and do not establish an improved model or decipherment. Coverage means token membership in the discovery-French lexicon, not translation accuracy.

| Representation | Fold | Coverage original | Merged | Δ pp | 4-gram original | Merged | Δ bits/event |
|---|---:|---:|---:|---:|---:|---:|---:|
| ch_sh | 0 | 25.893% | 26.866% | +0.973 | 5.073773 | 4.923216 | -0.150557 |
| ch_sh | 1 | 25.077% | 32.000% | +6.923 | 5.026189 | 4.650772 | -0.375418 |
| ch_sh | 2 | 27.063% | 33.242% | +6.179 | 5.303956 | 4.962042 | -0.341914 |
| ch_sh | 3 | 31.153% | 31.402% | +0.249 | 5.018566 | 4.921694 | -0.096873 |
| ch_sh | 4 | 34.502% | 35.442% | +0.941 | 4.932551 | 4.775769 | -0.156783 |

ch_sh pooled: coverage 28.005% → 31.451%; Δ +3.446 pp. Loss Δ -0.236210 bits/event.

| eva | 0 | 24.317% | 24.484% | +0.168 | 4.781619 | 4.747911 | -0.033708 |
| eva | 1 | 27.441% | 27.850% | +0.409 | 4.865463 | 4.721884 | -0.143579 |
| eva | 2 | 31.615% | 31.680% | +0.066 | 5.007450 | 4.988355 | -0.019095 |
| eva | 3 | 26.814% | 28.735% | +1.920 | 4.909893 | 4.607758 | -0.302135 |
| eva | 4 | 27.063% | 27.533% | +0.470 | 4.612123 | 4.504132 | -0.107991 |

eva pooled: coverage 27.623% → 28.342%; Δ +0.719 pp. Loss Δ -0.139079 bits/event.

Fixed suffix/length proxies: every fold and reference text retains identical mean length and length histogram. The fifteen original suffix strings stay fixed, so j→i can create matches for suffixes containing i. Full paired suffix values/deltas per fold/folio/reference text, earlier/later scorer losses, lexical type coverage, and original/merged earlier/later reference ranges are in results.json. Type/hapax counts may change through collapsed word forms. Reference ranges remain descriptive; no new gate or significance test was introduced.

ch_sh, suffix ait: per-fold Δ range +0.0000 to +0.0114 pp.

ch_sh, earlier: all fixed reference proxy ranges satisfied False → False.

ch_sh, later: all fixed reference proxy ranges satisfied False → False.

eva, earlier: all fixed reference proxy ranges satisfied False → False.

eva, later: all fixed reference proxy ranges satisfied False → False.

The original mapping instability is unaffected by evaluating collapsed letters; this check does not validate a stable one-to-one substitution. Pooling folds remains conditional on their different locked discovery keys. No key is ranked or chosen here.

Reproduce: `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 python3 research/old_french/orthography_sensitivity/check.py --verify`. The script performs two exact evaluations and verifies saved JSON/report bytes; source and artifact hashes are checked as binary streams only. The manifest excludes .git, .venv and environment mount directories. The existing research log is verified as an unchanged prefix, permitting only the separately authorised checkpoint20 append.

Flo's Lobster
