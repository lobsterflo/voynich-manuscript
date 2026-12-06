#!/usr/bin/env python3
"""Flo's Lobster — render frozen ablation outcomes without transcription text."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
NAMES={'FLN':'Full F+L+N','LN':'Drop first (L+N)','FN':'Drop last (F+N)','FL':'Drop length (F+L)','F':'First only','L':'Last only','N':'Length only','position':'Position only'}

def ci(z):return f"[{z['p025']:.5f}, {z['p975']:.5f}]"
def main():
    out=json.loads((HERE/'results.json').read_text())
    lines=['# Previous-word context ablation', '', "2026-12-06. Flo's Lobster.", '',
           'Public H is the working best available transcription. This is a frozen exploratory follow-up to checkpoint15, with no tuning and no claim of independent freshness. The original implementation was verified before scoring.', '',
           'F = previous first EVA component; L = previous last component; N = previous component count capped at 4. EVA components here are single lowercase characters; the sensitivity encoding coalesces ckh/cth/cph/cfh/ch/sh. Context is a joint tuple, conditioned further on exact kind, marker, segment position and current within-word trigram history. Ablation pools training counts across removed fields; fixed strength 20 and additive .1 smoothing are unchanged. Removing all fields uses the position baseline directly, without a predecessor-presence layer. Record/segment boundaries and unknown slots reset context.', '',
           '## Prose', '',
           '34,355 certain tokens, 99 physical-folio groups, the same five grouped folds as checkpoint15. Loss is bits/token including END; all eligible tokens are scored, including those with no predecessor. Positive position gain favours the listed model; positive full advantage favours full context over the listed model. Intervals are paired 2,000-folio-bootstrap marginal 95% intervals, with pooled token weighting. Bits/predicted symbol and complete folio totals are in results.json.']
    for mode,v in out['representations'].items():
        z=v['prose'];s=z['summary']
        lines += ['',f'### {mode}', '', '| Model | Loss | Position gain [95%] | Full advantage [95%] |', '|---|---:|---|---|']
        for name in NAMES:
            x=s[name]
            lines.append(f"| {NAMES[name]} | {x['loss_bits_per_token']:.5f} | {x['position_gain']:.5f} {ci(x['position_gain_bootstrap'])} | {x['full_advantage']:.5f} {ci(x['full_advantage_bootstrap'])} |")
        lines += ['', 'Fold entries below are position gain / full advantage, in bits/token; signs follow these same definitions. Fold token counts: '+', '.join(str(f['models']['FLN']['tokens']) for f in z['folds'])+'.', '', '| Model | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 |', '|---|---:|---:|---:|---:|---:|']
        for name in NAMES:
            entries=[f"{f['models'][name]['position_gain']:+.5f} / {f['models'][name]['full_advantage']:+.5f}" for f in z['folds']]
            lines.append('| '+NAMES[name]+' | '+' | '.join(entries)+' |')
    lines += ['', '## Matched order-destroying control', '',
              'Nineteen line-stratum refits per encoding: interior certain tokens are shuffled within segment and position-third, with independent training/test shuffles and the original seeds. All subsets use the identical shuffled rows per replicate. Endpoints, uncertain-slot masks, segment inventories, exact kind/marker/position inventories and position baseline are preserved and checked. All replicates are retained; control results are conditional perturbations with only 19 replicates, and no p-values are claimed.', '']
    for mode,v in out['representations'].items():
        z=v['prose']
        changes=[c for c in z['changes'] if c['replicate']==0]
        lines += [f'### {mode}', '',f"First replicate changes {sum(c['test']['changed_slots'] for c in changes):,} / {sum(c['test']['movable_slots'] for c in changes):,} movable held-out slots. Short/constant strata may remain unchanged.", '',
                  '| Model | Mean refit position gain | Actual minus mean refit gain | Mean refit full advantage | Actual minus mean refit full advantage |', '|---|---:|---:|---:|---:|']
        for name in NAMES:
            x=z['control_summary'][name]
            lines.append(f"| {NAMES[name]} | {x['position_gain']['mean']:.5f} | {x['actual_minus_control_position_gain']:.5f} | {x['full_advantage']['mean']:.5f} | {x['actual_minus_control_full_advantage']:.5f} |")
        lines += ['']
    lines += ['## Labels, separate and descriptive', '', '1,021 certain label tokens. Archive label order is not verified spatial order. No labels are pooled into prose training or scoring. No new label control inference is made; their real-data intervals and all fold signs are retained.', '']
    for mode,v in out['representations'].items():
        z=v['labels']
        lines += [f'### {mode}', '', '| Model | Loss | Position gain [95%] | Full advantage [95%] | Position gain signs, folds 0–4 | Full advantage signs, folds 0–4 |', '|---|---:|---|---|---|---|']
        sign=lambda x:'+' if x>0 else '-' if x<0 else '0'
        for name in NAMES:
            x=z['summary'][name]
            signs=lambda key:''.join(sign(f['models'][name][key]) for f in z['folds'])
            lines.append(f"| {NAMES[name]} | {x['loss_bits_per_token']:.5f} | {x['position_gain']:.5f} {ci(x['position_gain_bootstrap'])} | {x['full_advantage']:.5f} {ci(x['full_advantage_bootstrap'])} | {signs('position_gain')} | {signs('full_advantage')} |")
        lines += ['']
    lines += ['## Interpretation and limitations', '',
              'Feature removal changes the partition of training evidence and its effective shrinkage. Effects are conditional on the retained fields and this fixed model, not additive or causal contributions. Redundancy, sparse joint contexts, repetition, local copying and nonsemantic construction rules remain possible explanations. Do not equate any contribution with syntax, semantics, a named language or translation. Coalescence changes first/last units and capped lengths as defined above; it is a sensitivity analysis, not an independent replication.', '',
              'All contrasts are exploratory and unadjusted. Six partial subsets versus two baselines, two correlated encodings, controls and labels create multiplicity; marginal intervals do not provide simultaneous coverage, and selecting a best observed subset would be selection on these outcomes. Dropping first while retaining last+length measures a conditional change; first-only versus position tests the field on its own. Those contrasts need not agree. No hyperparameters or contrasts were changed after scoring. Existing exposure also rules out a fresh blind-sample claim.', '',
              'Folio grouping prevents same-physical-folio leakage but retains shared section/hand/quire effects. Folio bootstrap does not remove bifolio/quire dependence or establish cross-manuscript generality. Finer absolute position within thirds remains uncontrolled. Inventory controls preserve endpoints and can leave short/constant strata unchanged. H/parsing and editorial boundaries remain provisional; C/R records stay excluded. Previous unknown counts remain prose 137 and labels 25. No assertion that this exhausts order information.', '',
              '## Reproduction and integrity', '',
              '`python3 -B research/word_order_ablation/run.py`', '',
              '`python3 -B research/word_order_ablation/validate.py --rerun`', '',
              '`python3 -B research/word_order_ablation/report.py`', '',
              'The validator checks independent projected counts, event probabilities, normalisation, finite OOV scores, uncertainty resets, exact original per-folio full/position scores and folds, parser provenance, control invariants, aggregate reconciliation, all five original source SHA256/byte counts, protected old artifacts and the append-only log prefix. A complete independent scoring rerun must produce byte-identical result JSON. See validation.json for completed checks and hashes. All new scripts/results/report are in this directory; only checkpoint16 is appended elsewhere. No raw transcription bodies are printed or saved in these new artifacts.', '',
              f"Frozen protocol SHA256: `{out['protocol_sha256']}`.", '', "Flo's Lobster", '']
    findings = [
        '## Findings', '',
        'The previous last component is the most consequential retained field in this fixed model. Removing it (F+N) changes the EVA position gain from 0.04871 to -0.08849 bits/token; the full-model advantage is 0.13720 [0.12296, 0.15059]. Coalesced gain changes from 0.04172 to -0.09472; full advantage 0.13644 [0.12222, 0.14933]. F+N is worse than position on all five folds in both encodings. First-only and length-only are also worse than position on every fold. This is a conditional prediction result, not a unique or additive information allocation.', '',
        'Removing capped length (F+L) leaves gains 0.03317 EVA / 0.02242 coalesced, costing 0.01554 [0.01087, 0.02049] / 0.01930 [0.01473, 0.02429] relative to full. Removing first (L+N) leaves 0.04529 / 0.02026, costing 0.00341 [-0.00879, 0.01618] / 0.02146 [0.00838, 0.03575]. The first-field increment is therefore weak in basic EVA and encoding-sensitive. Last-only has gains 0.02897 [0.00203, 0.05464] / 0.00983 [-0.01793, 0.03608]. Full is the lowest-loss observed member of the frozen set under both encodings, a descriptive ranking subject to multiplicity.', '',
        'The matched controls clarify the qualification: every context subset has negative mean position gain after shuffled refitting. Full gains are -0.08746 EVA / -0.08957 coalesced. The real-minus-control gain is 0.13617 / 0.13128 for full and 0.15468 / 0.14892 for L+N. Thus the raw full-model ranking does not establish a larger order-specific advantage than L+N. Full versus F+L already favours full by 0.01251 / 0.01673 in shuffled controls, close to the actual 0.01554 / 0.01930 advantage; full versus L+N favours full by 0.02193 / 0.03910 in controls, greater than its actual 0.00341 / 0.02146 advantage. In contrast, the actual full versus F+N advantage (0.13720 / 0.13644) is substantially larger than its control mean (0.04764 / 0.05552). These are descriptive point comparisons across 19 refits, not clustered confidence intervals for control-adjusted effects. The controls show ablation differences even without the preserved order; partition sparsity and fixed shrinkage are plausible contributors; the pattern is consistent with useful preceding-last-component conditioning offset by costs of fitting context. This experiment does not isolate a causal generator.', '',
        'Labels remain separate: full gains 0.00338 EVA / 0.00448 coalesced with intervals crossing zero. Their tiny, mixed subset differences do not supply a replicated label-order conclusion.', ''
    ]
    at=lines.index('## Prose')
    lines[at:at]=findings
    (HERE/'REPORT.md').write_text('\n'.join(lines))
    print('Wrote aggregate REPORT.md')

if __name__=='__main__':main()
