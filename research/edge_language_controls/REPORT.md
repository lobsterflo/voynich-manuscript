# Local ordinary-language boundary calibration

2026-12-06. Flo's Lobster.

Four of five ordinary-language samples have positive previous-final → current-initial point gains, but every baseline-gain interval crosses zero. English, German and Turkish have positive order advantages over shuffled refits with intervals above zero. Thus order-sensitive edge prediction is suggestive in these references; a robust positive baseline gain is not established as common by this small calibration. This is a nonspecificity calibration, not an identification test: a similar ordinary-language effect would not disprove overlap, and these inconclusive baseline intervals do not establish overlap specificity. The measure does not test first-versus-interior concentration or reproduce checkpoint17's richer predictor.

## Frozen estimator and corpus

The saved corpus schema contains message key, split, rank and per-language native text, plus provenance/romanisation metadata. All 219 common-key messages are used: 174 training, 45 held out. Message source keys are disjoint across the existing split. Each language uses the same keys, so results across languages are correlated. NFC lowercase Unicode alphabetic runs retain native Latin spelling and accents (including Turkish dotless i); no accent stripping or mechanical romanisation. Hebrew, Arabic and Russian are omitted to avoid mechanically romanised comparisons; Chinese is omitted because words are not comparably delimited. Sanitisation already occurred in the saved corpus; no system MO files are read again.

Baseline predicts the target initial with additive 0.1 smoothing, training initials plus UNK. The context predictor adds only previous final, interpolated with strength 20. Vocabulary is fit on training only. Every word contributes one event; message starts and words after unknown slots have zero gain. No transitions cross boundaries. Gain is baseline loss minus context loss, in bits/token; per-adjacency values exclude zero-gain resets in the denominator. Full protocol was hashed before scoring.

99 independent train/test within-message word-order shuffles are refit; frozen observed-training scores on shuffled tests are also retained. Endpoints may move. Baseline losses and message inventories remain invariant. Intervals use 2,000 paired token-weighted message cluster bootstrap draws (folio clusters for Voynich). Delta is observed minus mean refit gain, bootstrapped jointly by cluster. Intervals are descriptive, marginal and unadjusted; null-training and control Monte Carlo uncertainty are not separately bootstrapped.

## Results

| Language / representation | Train tokens | Test tokens / adjacencies | Initial gain [95%] | Shuffled refit mean | Real − refit [95%] | Gain / adjacency |
|---|---:|---:|---:|---:|---:|---:|
| de | 1464 | 306 / 261 | +0.061000 [-0.005642, +0.133610] | -0.089327 | +0.150326 [+0.086633, +0.222398] | +0.071517 |
| en | 1417 | 302 / 257 | +0.035030 [-0.031182, +0.097048] | -0.083308 | +0.118338 [+0.046003, +0.188373] | +0.041163 |
| es | 1650 | 355 / 310 | +0.020894 [-0.062565, +0.091165] | -0.048022 | +0.068916 [-0.014324, +0.138241] | +0.023927 |
| fi | 1073 | 240 / 195 | -0.002105 [-0.078461, +0.081835] | -0.068248 | +0.066143 [-0.003012, +0.139837] | -0.002591 |
| tr | 1256 | 282 / 237 | +0.067324 [-0.060869, +0.195370] | -0.095244 | +0.162568 [+0.045405, +0.273832] | +0.080107 |
| voynich_coalesced | 7085 | 1510 / 1270 | +0.107932 [+0.044173, +0.160462] | -0.044758 | +0.152691 [+0.100614, +0.198541] | +0.128329 |
| voynich_eva | 7085 | 1510 / 1270 | +0.126242 [+0.084855, +0.163005] | -0.026295 | +0.152537 [+0.114572, +0.186800] | +0.150099 |

Both observed-gain and real-minus-refit lower interval bounds exceed zero in **0/5** direct-Latin reference languages. This operational criterion was frozen before scoring; all results are retained. Positive point gains occur in 4/5 languages, and real-minus-refit intervals exclude zero in 3/5. These are distinct from the frozen two-part criterion. The robust edge effect is not established as common; low power and estimation costs prevent interpreting non-detection as absence. No population-wide language frequency is estimated.

| Dataset | Train/test segments per fold | Train/test groups per fold | Frozen shuffle mean gain | Test initial OOV |
|---|---|---|---:|---:|
| de | 174/45 | 174/45 | -0.103029 | 0 |
| en | 174/45 | 174/45 | -0.146571 | 3 |
| es | 174/45 | 174/45 | -0.123739 | 0 |
| fi | 174/45 | 174/45 | -0.094394 | 0 |
| tr | 174/45 | 174/45 | -0.145506 | 0 |
| voynich_coalesced | 212/43; 224/38; 209/47; 201/49; 205/62 | 74/14; 74/14; 65/21; 64/23; 76/11 | -0.143155 | 0 |
| voynich_eva | 212/43; 224/38; 209/47; 201/49; 205/62 | 74/14; 74/14; 65/21; 64/23; 76/11 | -0.119013 | 0 |

## Voynich finite-data comparison

Existing five physical-folio grouped folds and P-prose parsing are inherited unchanged. Whole segments are hash-ranked and greedily packed within 1,417 training / 302 held-out certain-token budgets per fold. Identical segments are selected for basic and coalesced encodings. Uncertain slots reset context and split shuffle runs. Training data may recur across folds; the table sums training usages, not unique training tokens. Held-out rows are distinct across folds. No prior fitted parameters or outcome-based sample selection are used. This is a descriptive reduced-size estimate with a different baseline and predecessor feature from checkpoint17, not a scaled version of its gain.

| Representation / fold | Train tokens | Test tokens | Test segments | Test folios | Unknown slots train/test | Gain |
|---|---:|---:|---:|---:|---:|---:|
| voynich_eva / 0 | 1417 | 302 | 43 | 14 | 4/2 | +0.171560 |
| voynich_eva / 1 | 1417 | 302 | 38 | 14 | 5/0 | +0.145321 |
| voynich_eva / 2 | 1417 | 302 | 47 | 21 | 5/1 | +0.134144 |
| voynich_eva / 3 | 1417 | 302 | 49 | 23 | 4/1 | +0.116420 |
| voynich_eva / 4 | 1417 | 302 | 62 | 11 | 6/0 | +0.063764 |
| voynich_coalesced / 0 | 1417 | 302 | 43 | 14 | 4/2 | +0.165559 |
| voynich_coalesced / 1 | 1417 | 302 | 38 | 14 | 5/0 | +0.154228 |
| voynich_coalesced / 2 | 1417 | 302 | 47 | 21 | 5/1 | +0.131566 |
| voynich_coalesced / 3 | 1417 | 302 | 49 | 23 | 4/1 | +0.130710 |
| voynich_coalesced / 4 | 1417 | 302 | 62 | 11 | 6/0 | -0.042402 |

Exact unique selected rows (shared by both encodings): training {'segments': 297, 'groups': 92, 'tokens': 2009, 'adjacencies': 1709, 'unknown_slots': 6}; held out {'segments': 239, 'groups': 83, 'tokens': 1510, 'adjacencies': 1270, 'unknown_slots': 4}. Training and held-out unions can overlap because the five folds rotate; each individual fit is group-disjoint. The pooled Voynich test has five times the English held-out token count, so its pooled interval has different power; only each fold uses a comparable finite-data budget. It is not a matched-power comparison.

## Limits and interpretation

These are short modern software messages with technical vocabulary, UI formulae, fragments, placeholders/markup already removed, and correlated translations. Source-key separation prevents direct key leakage, but related templates or repeated translations can recur across keys. Alphabetic-run tokenisation can split contractions, hyphens and code identifiers and does not establish linguistic word boundaries. Lowercasing and alphabetic-run extraction operate on Unicode codepoints, not grapheme clusters; combining marks (including the dot introduced by lowercasing Turkish capital dotted I) can split runs. This frozen preprocessing limitation is not repaired after scoring. Native final/initial dependencies can reflect syntax, morphology, lexical collocations, repeated phrases or genre. The baseline does not condition on position, word length or topic; shuffles can expose those dependencies too. Bootstrap messages are not independent domains or speakers.

Voynich EVA/components are provisional transcription units, not known phonemes or letters. Coalescence changes units. Whole-segment samples retain different lengths, resets and folio/section composition than reference messages; training/test sizes are only approximately comparable to English and vary across reference languages. Folio intervals do not remove quire/bifolio dependence, and prior exposure precludes freshness. No language-distance ranking, plaintext inference, LLM retraining or mapping search is attempted. A positive final-to-initial effect alone cannot specifically identify overlap; this calibration leaves the stronger first-versus-interior signature and other encoders unresolved.

## Reproduce and integrity

Run `python3 -B research/edge_language_controls/run.py`, `python3 -B research/edge_language_controls/report.py`, and `python3 -B research/edge_language_controls/validate.py --rerun`. Results retain exact fold counts, selection digests, per-message/folio-index scores and all 99 frozen/refit controls, without sample text or raw transcription. Validation independently checks synthetic event arithmetic, normalization/OOV, resets, inventories, split/group separation, aggregation, all protected prior research hashes/byte counts, five original source files and append-only log prefix, plus a byte-identical complete rerun. See validation.json for completed checks. No downloads, source/prior-output edits, commit or push.

Protocol SHA256: `b87a382d896c0bbe48ad90765798bb298ed9a1e58e20627f0e1c65904575220f`.
Results SHA256: `df0c8ac49c33656ec7babc32fc0379055e893fe58c6f43edb8bc72e218350764`.

Flo's Lobster
