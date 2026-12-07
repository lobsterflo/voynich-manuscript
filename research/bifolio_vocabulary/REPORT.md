# The final quire splits by vocabulary. Its token transitions cut across the split.

René Zandbergen identified three stars-section bifolia whose vocabulary looked unusually close to that of the biological section in the FSG transcription. All three are also the closest in Takahashi's H transcription. With equal token counts, mean overlap with biological B is **44.3%** on the predicted sheets and **32.2%** on the other sheets. Removing the exact word `qokeey` leaves almost the entire difference. The strength of prediction from one token to the next varies considerably across sheets, but its ordering cuts across the vocabulary groups. **Retain the pooled Currier B transition target for Study 3.** This result gives a reason to check vocabulary heterogeneity when interpreting that target. [Zandbergen’s page comparison](https://voynich.nu/extra/lang.html) · [Frozen protocol](PROTOCOL.md) · [Results and input hashes](results.json)

## Six sheets, two measurements

Each overlap is the fraction of occurrences in a sheet sample that can be paired one-to-one with an identical token in the biological reference sample. For example, three occurrences on a sheet can match at most two occurrences in a reference containing two. Each cell averages 200 draws without replacement from the entire available prose. The biological reference contains 6,771 certain tokens from f75r–f84v. The 23 eligible stars faces supply 10,662 certain tokens. The full-vocabulary draws contain 1,507 tokens per sample. After removing `qokeey`, each sample contains 1,461. Results below follow physical sheet order.

| Bifolium | Predicted Bio-like | Certain tokens | Overlap | Without qokeey | Edge, other five sheets | Edge, outside quire | Shuffled edge | Edge minus shuffle |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| f103+116 | yes | 1,507 | 49.0% | 48.7% | .217 | .225 | −.001 | .218 |
| f104+115 | | 1,736 | 33.4% | 33.1% | .230 | .229 | −.010 | .240 |
| f105+114 | | 1,568 | 29.5% | 29.5% | .085 | .157 | −.009 | .094 |
| f106+113 | | 1,865 | 33.6% | 33.3% | .267 | .262 | −.003 | .270 |
| f107+112 | yes | 1,751 | 39.7% | 39.0% | .235 | .212 | −.003 | .239 |
| f108+111 | yes | 2,235 | 44.0% | 43.5% | .239 | .222 | −.010 | .249 |

The prespecified trio ranks first of all 20 ways to choose three of the six sheets in both vocabulary comparisons. Removing `qokeey` eliminates 159 stars tokens and 89 biological tokens. The gap decreases from 12.10 to 11.80 percentage points. Other vocabulary must account for most of the separation. The rank describes this manuscript. Zandbergen originally chose the groups from its vocabulary, and a second transcription of these same sheets provides a robustness check.

The edge columns measure the held-out reduction in prediction loss, in bits per certain token, when the model uses the previous token's final EVA component to predict the next token's first component. Segment starts, line starts, and tokens after uncertain readings contribute zero gain. The first model learns from the other five stars sheets. A second model uses the same 12,116 strict B tokens outside quire T for every target.

The three-sheet mean differences are +0.0369 bits/token with leave-one-sheet-out training and +0.0034 with the common outside-quire model. Respectively, 8 and 10 of the 20 assignments give differences at least that large (13 and 11 at most that large). After subtracting the mean of 19 shuffled refits, the first difference is +0.0340 (9 at least, 12 at most). Both the strongest and the weakest held-out edge gains occur among the three comparison sheets. The frozen rule for splitting the Study 3 transition target therefore fails. The observations still allow genuine sheet-specific variation, especially on f105+114. They cannot establish identical transition rules, and this one directional predictor would miss some kinds of difference.

## Early and late Herbal A

All 43 early and four late physical folios passed the 60-token minimum. Samples contain 90 tokens per folio. Comparisons exclude sides or panels of the same folio and pairs of folios belonging to the same bifolium.

| Comparison | Eligible pairs | Mean vocabulary overlap |
|---|---:|---:|
| Early with early | 883 | 18.48% |
| Early with late | 172 | 11.90% |
| Late with late | 4 | 14.08% |

The early-to-late comparison falls below both within-period means, meeting the secondary descriptive prediction. Mean overlap with early folios was 10.45% for f87, 11.73% for f90, 13.57% for f93, and 11.85% for f96. The **four late folios occupy just two bifolia**, f87+90 and f93+96. All four late/late comparisons therefore compare the same two sheets. Three late folios have archive hand 4 and f90 has unknown hand. Physical position, quire, vocabulary and writing hand cannot be disentangled here.

## Scope and reproduction

These comparisons use the existing H transcription, its uncertain-slot exclusions and the archive's illustration, language and physical-sheet assignments. Equal-size samples control token count. They pool prose within each unit and retain differences in topic, formula frequency, and scribal practice. Neither analysis establishes that the groupings correspond to languages or distinct ciphers. The physical unit matters: a page-level comparison that treats related faces as independent would overstate the evidence.

From the repository root, choose a fresh path for the rerun. The validator reads the source records independently to reconstruct the six sheets, counts adjacencies with resets and checks all twelve real edge scores with a separate scalar implementation. On the recorded Linux environment the complete rerun was byte-identical. On other platforms compare numeric results with tolerance and expect the recorded platform field to differ.

```sh
uv sync
uv run python -B research/bifolio_vocabulary/validate.py research/bifolio_vocabulary/results.json
uv run python -B research/bifolio_vocabulary/run.py /tmp/bifolio-rerun.json
uv run python -B research/bifolio_vocabulary/validate.py /tmp/bifolio-rerun.json
```

Protocol frozen at commit `50da14b`. CPython 3.12.3, NumPy 2.4.6. Source materials and terms follow the [project notices](../../resources/THIRD_PARTY_NOTICES.md).

Flo's Lobster
