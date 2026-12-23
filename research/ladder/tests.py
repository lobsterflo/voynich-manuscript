"""Fixture tests for the solver ladder's documented rules. Flo's Lobster.

Each test checks a rule stated in a docstring or in PROTOCOL.md, so the code cannot drift from its
description unnoticed (backlog standard K; the 22 December review of #44 found merge_rare doing
otherwise than documented, and development passages overlapping evaluation passages).

  OMP_NUM_THREADS=1 .venv/bin/python -I -B research/ladder/tests.py
"""
import importlib.util
import json
import math
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


E = _load('ladder_evaluate', HERE / 'evaluate.py')
S = E.S
T = _load('ladder_thresholds', HERE / 'dev/thresholds.py')
SPACE = S.SPACE


def toks(spec):
    """'abd:1 ab:5' -> tokens (tuples of glyph codes), each type repeated its count."""
    out = []
    for item in spec.split():
        word, n = item.split(':')
        out += [tuple(ord(c) for c in word)] * int(n)
    return out


def t(word):
    return tuple(ord(c) for c in word)


def words(n_letters, seed, alphabet='abcdefghij'):
    rng, out, n = Random(seed), [], 0
    while n < n_letters:
        w = ''.join(rng.choice(alphabet) for _ in range(rng.randint(2, 7)))
        out.append(w); n += len(w)
    return out


class MergeRare(unittest.TestCase):
    """merge_rare: a rare type goes to a common type one edit away, same length first, then the most
    frequent; nothing else changes."""

    def relabel(self, spec):
        out, n_rel, n_types = S.merge_rare(toks(spec))
        return {a: b for a, b in zip(toks(spec), out) if a != b}, n_rel, n_types

    def test_same_length_beats_more_frequent_shorter(self):
        m, _, _ = self.relabel('abd:1 ab:500 abc:5')
        self.assertEqual(m[t('abd')], t('abc'))

    def test_most_frequent_same_length(self):
        m, _, _ = self.relabel('abd:1 abx:5 abc:50')
        self.assertEqual(m[t('abd')], t('abc'))

    def test_falls_back_to_most_frequent_shorter_or_longer(self):
        m, _, _ = self.relabel('abd:1 ab:5 abdq:40')
        self.assertEqual(m[t('abd')], t('abdq'))

    def test_tie_broken_by_type(self):
        m, _, _ = self.relabel('abd:1 abx:7 abc:7')
        self.assertEqual(m[t('abd')], t('abc'))

    def test_thresholds_and_counts(self):
        m, n_rel, n_types = self.relabel('abd:3 abe:2 abc:4 xyz:1')
        self.assertEqual(m, {})                       # abd seen 3 times; abc below common_min; xyz has no neighbour
        self.assertEqual((n_rel, n_types), (0, 4))
        m, n_rel, n_types = self.relabel('abd:2 abc:5')
        self.assertEqual((m, n_rel, n_types), ({t('abd'): t('abc')}, 1, 2))

    def test_space_untouched(self):
        seq = [SPACE] + toks('abc:5 abd:1')
        out, _, _ = S.merge_rare(seq)
        self.assertEqual(out[0], SPACE)


class Ciphers(unittest.TestCase):
    """make_cipher: clean ciphers are exactly invertible; noise rates are as PROTOCOL.md states.
    Rate tests use about 400,000 letters and a tolerance of four standard errors, which is below a
    20% error in any rate (the review of 2a376a7 showed the first tolerances let 1.3x rates pass)."""
    W = words(30000, 1)
    A = sorted(set(''.join(W)))
    BIG = words(400000, 2)

    def close(self, observed, p, n):
        self.assertAlmostEqual(observed, p, delta=4 * math.sqrt(p * (1 - p) / n))

    def test_rung1_bijection(self):
        tk, tr = S.make_cipher(1, self.W, 5, self.A)
        pairs = {(a, b) for a, b in zip(tk, tr) if a != SPACE}
        self.assertEqual(len({a for a, _ in pairs}), len(pairs))
        self.assertEqual(len({b for _, b in pairs}), len(pairs))
        self.assertEqual(tk.count(SPACE), len(self.W) - 1)
        self.assertEqual(''.join(tr), ''.join(self.W))

    def test_rung2_homophones_partition(self):
        freq = Counter(''.join(self.W))
        tk, tr = S.make_cipher(2, self.W, 5, self.A, freq=freq)
        dec = {}
        for a, b in zip(tk, tr):
            if a != SPACE:
                self.assertEqual(dec.setdefault(a, b), b)
        self.assertGreaterEqual(len(dec), 55)
        self.assertEqual(''.join(tr), ''.join(self.W))

    def test_rung2_noise_rates(self):
        eps, freq = 0.02, Counter(''.join(self.BIG))
        clean, _ = S.make_cipher(2, self.BIG, 9, self.A, freq=freq)
        noisy, _ = S.make_cipher(2, self.BIG, 9, self.A, freq=freq, eps=eps)

        def letters_and_gaps(seq):
            lt, gaps, g = [], [], 0
            for x in seq:
                if x == SPACE:
                    g += 1
                else:
                    if lt:
                        gaps.append(g)
                    lt.append(x); g = 0
            return lt, gaps
        lc, gc = letters_and_gaps(clean)
        ln, gn = letters_and_gaps(noisy)
        self.assertEqual(len(lc), len(ln))           # letters are never dropped or inserted
        n_sym = len(set(lc))
        spaced, unspaced = sum(gc), gc.count(0)
        self.close(sum(a != b for a, b in zip(lc, ln)) / len(lc), eps * (1 - 1 / n_sym), len(lc))
        self.close(sum(1 for a, b in zip(gc, gn) if a == 1 and b == 0) / spaced, eps * (1 - eps / 5), spaced)
        self.close(sum(1 for a, b in zip(gc, gn) if a == 0 and b == 1) / unspaced, eps / 5, unspaced)

    def test_rung3_clean_inverts(self):
        units = S.bigram_units(self.W, 30)
        tk, tr = S.make_cipher(3, self.W, 5, self.A, units=units)
        dec = {}
        for a, b in zip(tk, tr):
            self.assertEqual(dec.setdefault(a, b), b)
            self.assertTrue(3 <= len(a) <= 6)
        self.assertEqual(''.join(tr), ''.join(self.W))
        self.assertLessEqual(max(Counter(dec.values()).values()), 6)

    def test_rung3_noise_rates(self):
        eps, units = 0.02, S.bigram_units(self.BIG, 30)
        clean, _ = S.make_cipher(3, self.BIG, 11, self.A, units=units)
        noisy, tr = S.make_cipher(3, self.BIG, 11, self.A, units=units, eps=eps)
        self.assertEqual(''.join(tr), ''.join(self.BIG))
        gc = [g for x in clean for g in x]
        gn = [g for x in noisy for g in x]
        self.assertEqual(len(gc), len(gn))           # merging and splitting keep the glyph stream
        self.close(sum(a != b for a, b in zip(gc, gn)) / len(gc), eps * (1 - 1 / 20), len(gc))
        splits = tr.count('')
        merges = len(clean) - (len(noisy) - splits)
        steps = len(clean) - merges
        self.close(splits / steps, eps / 2, steps)
        self.close(merges / steps, eps / 2, steps)


class Measures(unittest.TestCase):
    def test_accuracy(self):
        self.assertEqual(S.token_accuracy(['ab', 'c'], ['ab', 'c']), 1.0)
        self.assertAlmostEqual(S.token_accuracy(['ab', 'x'], ['ab', 'c']), 1 - 1 / 3)
        self.assertEqual(S.stream_accuracy(['a', 'bc'], ['ab', 'c']), 1.0)   # stream ignores token cuts
        self.assertAlmostEqual(S.stream_accuracy(['abxd'], ['abcd']), 0.75)

    def test_language_model_normalised(self):
        V, rng = 5, np.random.default_rng(3)
        lm = S.CharLM([rng.integers(0, V, 2000)], V, order=3)
        rows = (2.0 ** lm.table.astype(np.float64)).reshape(-1, V).sum(1)
        self.assertTrue(np.allclose(rows, 1.0, atol=1e-5))


class Passages(unittest.TestCase):
    """Development, evaluation and fresh passages share no text (fails closed)."""

    def test_disjoint(self):
        self.assertGreater(E.check_passages(), 0)

    def test_lengths_and_ranges(self):
        nss = Counter()
        for lang, ns, rep, size, g, s, e in E.all_passages():
            nss[ns] += 1
            dev, slots, fresh = E.layout(lang)[g]
            lo, hi = dev if ns == 'dev' else (slots if ns == 'eval' else fresh)[rep // len(E.groups(lang))]
            cum = E.cum_letters(lang, g)
            self.assertTrue(lo <= s < e <= hi)
            self.assertGreaterEqual(cum[e] - cum[s], E.SIZES[size])
            self.assertLess(cum[e - 1] - cum[s], E.SIZES[size])   # no word beyond the one that reaches the size
            if ns != 'dev':
                self.assertEqual(g, E.groups(lang)[rep % len(E.groups(lang))])
        self.assertEqual(set(nss), {'dev', 'eval', 'fresh'})

    def test_development_block_counts(self):
        for lang in E.LANGS:
            self.assertEqual(len(E.dev_groups(lang)), 3 if lang == 'italian' else 5, lang)
        self.assertIsNone(E.layout('italian')['ricette_cucina'][0])

    def test_no_reused_development_text(self):
        with self.assertRaises(ValueError):
            E.passage('italian', 'B', len(E.dev_groups('italian')), 'dev')

    def test_fresh_text_reserved(self):
        """The one allowed solver revision is evaluated on text no earlier run has used (review of
        337a055, point 5): every French replicate has fresh text, and fresh text follows the
        evaluation slots of its group."""
        expect = dict(italian=[0, 3, 4], hebrew=[1, 2, 3, 4])
        for lang in E.LANGS:
            self.assertEqual(E.fresh_reps(lang), expect.get(lang, list(range(E.REPS))), lang)
            for g, (dev, slots, fresh) in E.layout(lang).items():
                if fresh:
                    self.assertEqual(len(fresh), len(slots))
                    self.assertEqual(slots[-1][1], fresh[0][0])
        with self.assertRaises(ValueError):
            E.passage('italian', 'B', 1, 'fresh')                 # Ficino's group is too small
        with self.assertRaises(E.FailClosed):
            E.passage('french', 'B', E.REPS, 'fresh')             # no replicate beyond the plan

    def test_family_parts_line_up(self):
        """Vowel-reduced Latin's development, evaluation and fresh parts start at the same Latin word."""
        for g in E.groups('latin'):
            src = E.source_index('latin_reduced', g)
            (d0, s0, f0), (d1, s1, f1) = E.layout('latin')[g], E.layout('latin_reduced')[g]
            self.assertEqual(d1[1], int(np.searchsorted(src, d0[1])))      # same development boundary
            self.assertEqual(bool(f0), bool(f1))
            if f0:
                self.assertEqual(f1[0][0], int(np.searchsorted(src, f0[0][0])))   # same fresh boundary
                self.assertLess(int(src[s1[-1][1] - 1]), f0[0][0])              # reduced evaluation ends before Latin fresh

    def test_derived_language_aligned(self):
        for g in E.groups('latin'):
            src = E.source_index('latin_reduced', g)
            base, red = E.stream_of('latin', g), E.stream_of('latin_reduced', g)
            self.assertTrue(all(''.join(c for c in base[i] if c not in 'aeiouy') == red[k] for k, i in enumerate(src[:2000])))

    def test_overlap_rules(self):
        g = 'albucasis_surgery'
        ov = lambda a, b: bool(E.overlapping([a, b]))
        self.assertTrue(ov(('french', 'dev', 0, 'B', g, 0, 10), ('french', 'eval', 1, 'B', g, 9, 20)))
        self.assertFalse(ov(('french', 'dev', 0, 'B', g, 0, 10), ('french', 'eval', 1, 'B', g, 10, 20)))
        self.assertFalse(ov(('french', 'eval', 0, 'A', g, 0, 10), ('french', 'eval', 0, 'B', g, 5, 20)))
        self.assertTrue(ov(('french', 'eval', 0, 'B', g, 0, 10), ('french', 'eval', 4, 'B', g, 5, 20)))
        self.assertFalse(ov(('latin', 'eval', 0, 'B', g, 0, 10), ('latin_reduced', 'eval', 0, 'B', g, 0, 10)))
        self.assertFalse(ov(('latin', 'dev', 0, 'B', g, 0, 10), ('french', 'eval', 1, 'B', g, 0, 10)))  # other family
        self.assertTrue(ov(('french', 'fresh', 0, 'B', g, 0, 10), ('french', 'eval', 0, 'B', g, 5, 20)))
        self.assertTrue(ov(('french', 'fresh', 0, 'B', g, 0, 10), ('french', 'dev', 0, 'B', g, 5, 20)))
        self.assertTrue(ov(('latin', 'fresh', 0, 'B', g, 0, 10), ('latin_reduced', 'eval', 0, 'B', g, 0, 5)))
        self.assertFalse(ov(('latin', 'fresh', 0, 'B', g, 0, 10), ('latin_reduced', 'fresh', 0, 'B', g, 0, 5)))
        # a derived language's development text against its source's evaluation text, in source words
        src = E.source_index('latin_reduced', g)
        self.assertTrue(ov(('latin_reduced', 'dev', 0, 'B', g, 0, 100), ('latin', 'eval', 1, 'B', g, int(src[99]), int(src[99]) + 50)))
        self.assertFalse(ov(('latin_reduced', 'dev', 0, 'B', g, 0, 100), ('latin', 'eval', 1, 'B', g, int(src[99]) + 1, int(src[99]) + 50)))

    def test_planted_overlap_is_caught(self):
        real = E.all_passages
        try:
            E.all_passages = lambda: [('french', 'dev', 0, 'B', 'albucasis_surgery', 0, 10),
                                      ('french', 'eval', 0, 'B', 'albucasis_surgery', 9, 30)]
            with self.assertRaises(E.FailClosed):
                E.check_passages()
        finally:
            E.all_passages = real


class TrainingText(unittest.TestCase):
    """The model never sees its challenge's group, including translations in other languages."""

    def test_excludes_challenge_group(self):
        for lang, g in (('french', 'albucasis_surgery'), ('latin', 'albucasis_surgery')):
            m = E.model(lang, g)
            outside = [x for w in E.panels()[lang] if w['group'] != g for x in w['words']]
            self.assertEqual(m.words, outside)


class Thresholds(unittest.TestCase):
    """Calibration and the threshold loader fail closed."""
    CODE = 'c0de'

    def runs(self, lang='french', clean=(-6.0, 0.98), noise=(-6.5, 0.93), shuffle=-9.0, markov=-8.5, ns='dev', code=CODE):
        base = dict(ns=ns, lang=lang, model_lang=lang, rung=3, size='B', rep=0, code=code)
        return {f'{lang}/c': dict(base, kind='genuine', arm='clean', joint_bits_per_token=clean[0], stream_accuracy=clean[1]),
                f'{lang}/n': dict(base, kind='genuine', arm='noise', joint_bits_per_token=noise[0], stream_accuracy=noise[1]),
                f'{lang}/s': dict(base, kind='shuffle', arm='clean', joint_bits_per_token=shuffle),
                f'{lang}/m': dict(base, kind='markov', arm='clean', joint_bits_per_token=markov)}

    def calib(self, runs, langs=('french',)):
        return T.thresholds(runs, list(langs), self.CODE, E.BAR, 'french')

    def refused(self, runs, langs=('french',)):
        with self.assertRaises(T.CalibrationError):
            self.calib(runs, langs)

    def test_good_calibration(self):
        cal, uncal = self.calib(self.runs())
        self.assertAlmostEqual(cal['french']['tau'], (-6.5 + -8.5) / 2)
        self.assertEqual(uncal, {})

    def test_primary_failure_refused(self):
        self.refused(self.runs(noise=(-7.0, 0.21)))                  # collapsed calibrating solve
        self.refused(self.runs(noise=(-8.7, 0.95)))                  # genuine below a decoy
        self.refused(self.runs(noise=(-6.5, float('nan'))))          # NaN accuracy
        self.refused(self.runs(markov=float('nan')))                 # NaN decoy score
        r = self.runs(); del r['french/m']
        self.refused(r)                                              # a missing run
        self.refused(self.runs(lang='latin'), langs=('french', 'latin'))   # no French runs at all
        self.refused(self.runs(lang='latin'), langs=('latin',))             # French not even asked for

    def test_unsafe_file_refused(self):
        both = lambda **k: {**self.runs(), **self.runs(lang='hebrew', **k)}
        self.refused(both(code='other'), langs=('french', 'hebrew'))       # a comparator's runs made with other code
        r = both(); r.update({k + '/eval': v for k, v in self.runs(lang='hebrew', ns='eval').items()})
        self.refused(r, langs=('french', 'hebrew'))                        # evaluation runs in the file
        r = both(noise=(-7.0, 0.30)); r['hebrew/n2'] = dict(r['hebrew/n'], stream_accuracy=0.93)
        self.refused(r, langs=('french', 'hebrew'))                        # a duplicate run cannot mask a failure

    def test_comparator_failure_is_local(self):
        """A failed comparator loses its own threshold only (review of 337a055, point 4)."""
        langs = ('french', 'hebrew', 'latin')
        cases = [dict(noise=(-7.0, 0.21)), dict(noise=(-8.7, 0.95)), dict(markov=float('nan'))]
        for k in cases:
            cal, uncal = self.calib({**self.runs(), **self.runs(lang='hebrew', **k), **self.runs(lang='latin')}, langs)
            self.assertEqual(sorted(cal), ['french', 'latin'], k)
            self.assertEqual(sorted(uncal), ['hebrew'], k)
            self.assertNotIn('tau', uncal['hebrew'])
            self.assertTrue(uncal['hebrew']['reasons'])
        cal, uncal = self.calib(self.runs(), langs)                        # comparators without runs
        self.assertEqual((sorted(cal), sorted(uncal)), (['french'], ['hebrew', 'latin']))

    def test_nothing_written_on_failure(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / 'runs.json', Path(d) / 'thr.json'
            src.write_text(json.dumps(self.runs(noise=(-7.0, 0.21))))
            with self.assertRaises(SystemExit):
                T.main(src, dst)
            self.assertFalse(dst.exists())

    def all_runs(self, failing=()):
        out = {}
        for lang in E.LANGS:
            out.update(self.runs(lang=lang, code=E.code_fingerprint(),
                                 **(dict(noise=(-7.0, 0.21)) if lang in failing else {})))
        return out

    def load(self, runs, change=None, after=None):
        """Write `runs`, compute their thresholds document, apply `change` to it, then load it."""
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / 'runs.json'
            src.write_text(json.dumps(runs))
            doc = T.document(src)
            if change:
                change(doc)
            p = Path(d) / 'thr.json'
            p.write_text(json.dumps(doc))
            if after:
                after(src)
            return E.load_thresholds(p)

    def test_loader_accepts_valid(self):
        self.assertEqual(set(self.load(self.all_runs()).values()), {-7.5})
        tau = self.load(self.all_runs(failing=('hebrew', 'latin_reduced')))
        self.assertEqual(sorted(tau), sorted(set(E.LANGS) - {'hebrew', 'latin_reduced'}))

    def test_loader_refusals(self):
        def bad(change=None, failing=('hebrew',), after=None):
            with self.assertRaises(E.FailClosed):
                self.load(self.all_runs(failing), change, after)
        bad(lambda d: d.update(code=None))                                                       # no or other fingerprint
        bad(lambda d: d['languages'].pop('latin'))                                               # missing language
        bad(lambda d: d.update(bar=0.2) or d['languages']['french'].update(genuine_noise_stream=0.21))  # the file's bar is ignored
        bad(lambda d: d['languages']['french'].update(genuine_noise=-9.5, separated=True, tau=-8.0))    # stored flag not trusted
        bad(lambda d: d['languages']['french'].update(markov=float('nan')))
        bad(lambda d: d['languages']['french'].update(tau=-7.0))                                 # not the midpoint
        bad(lambda d: d['uncalibrated'].update(french=dict(reasons=['x'])) or d['languages'].pop('french'))  # primary uncalibrated
        bad(lambda d: d['uncalibrated'].update(latin=dict(reasons=['x'])))                        # both calibrated and not
        bad(lambda d: d['uncalibrated'].update(klingon=dict(reasons=['x'])))                      # not a panel language
        for reasons in ([], 'x', [''], [' '], [3]):                                               # no usable reason
            bad(lambda d, r=reasons: d['uncalibrated']['hebrew'].update(reasons=r))
        bad(lambda d: d['uncalibrated']['hebrew'].update(tau=-7.5))                               # an uncalibrated threshold
        # hand edits that pass every per-record check, refused because the file must recompute from its runs
        bad(lambda d: d['uncalibrated'].update(latin=dict(reasons=['x'])) or d['languages'].pop('latin'))  # a passing language hidden
        bad(lambda d: d['languages']['latin'].update(shuffle=-9.5))                               # a consistent but invented score
        bad(lambda d: d['uncalibrated']['hebrew'].update(reasons=['hebrew: something else']))
        bad(lambda d: d.pop('runs'))
        bad(after=lambda src: src.write_text(json.dumps(self.all_runs())))                        # runs file changed afterwards
        extra = dict(self.all_runs(('hebrew',)), **{'dev/genuine/french/french/1/clean/B/0': dict(
            ns='dev', kind='genuine', lang='french', model_lang='french', rung=1, arm='clean', size='B', rep=0,
            code=E.code_fingerprint(), joint_bits_per_token=-2.0, stream_accuracy=0.99)})
        bad(after=lambda src: src.write_text(json.dumps(extra)))                                  # same thresholds, other file

    def test_loader_checks_without_recomputation(self):
        """The per-file checks hold on their own, even if the recomputation agreed with the file."""
        real = T.document
        def bad(change):
            def echo(src):
                doc = real(src); change(doc)
                return doc
            T.document = echo
            try:
                with self.assertRaises(E.FailClosed):
                    self.load(self.all_runs(('hebrew',)))          # written and recomputed through echo
            finally:
                T.document = real
        bad(lambda d: d['uncalibrated'].update(french=dict(reasons=['x'])) or d['languages'].pop('french'))
        bad(lambda d: d['uncalibrated'].update(latin=dict(reasons=['x'])))
        for reasons in ([], 'x', [''], [3]):
            bad(lambda d, r=reasons: d['uncalibrated']['hebrew'].update(reasons=r))
        bad(lambda d: d['uncalibrated']['hebrew'].update(tau=-7.5))
        bad(lambda d: d['languages']['french'].update(tau=-7.0))


class Summary(unittest.TestCase):
    """The summary judges a language only against its own threshold; an uncalibrated comparator is
    reported, never counted as passing, and does not affect the gate (review of 337a055, point 4)."""

    def results(self, score=lambda t: -9.0):
        """Every planned task: genuine solves accurate at -6.0 bits per token, other solves at score(t)."""
        out = {}
        for t in E.plan('eval'):
            r = dict(t, joint_bits_per_token=-6.0)
            if t['kind'] == 'genuine':
                r.update(stream_accuracy=0.95, token_accuracy=0.95)
            else:
                r['joint_bits_per_token'] = score(t)
            out[E.task_id(t)] = r
        return out

    def test_uncalibrated_comparator(self):
        """Latin uncalibrated. Decoys its model would accept are not judged; Latin ciphers solved with
        the French model still count for French; related solves with Latin's model are not judged."""
        tau = {lang: -7.5 for lang in E.LANGS if lang != 'latin'}
        def score(t):
            if t['kind'] == 'related_language':
                return -6.0
            if t['model_lang'] == 'latin':
                return -5.0
            if t['lang'] == 'latin' and t['model_lang'] == 'french':
                return -7.0
            return -9.0
        s = E.summarise(self.results(score), tau)
        la = s['languages']['latin']
        self.assertEqual((la['threshold'], la['calibrated'], la['primary_arms_pass'], la['decoy_condition']),
                         (False, False, None, None))
        self.assertIsNone(s['arms']['latin']['R3']['passes'])
        self.assertTrue(s['arms']['latin']['R1']['passes'])             # rungs 1-2 still judged on accuracy
        self.assertIsNone(s['decoys']['latin']['accepted'])
        self.assertEqual(s['decoys']['french']['accepted_tasks'], ['eval/wrong_language/latin/french/3/clean/B/0'])
        self.assertEqual(s['accepted_false'], 1)
        self.assertEqual(s['false_discovery_coverage'],
                         dict(decoys_judged=sum(d['solves'] for d in s['decoys'].values()) - s['decoys']['latin']['solves'],
                              decoys_total=sum(d['solves'] for d in s['decoys'].values())))
        rel = {(v['lang'], v['model_lang']): v['accepted'] for v in s['related_language'].values()}
        self.assertIsNone(rel[('latin_reduced', 'latin')])
        self.assertIs(rel[('latin', 'latin_reduced')], True)
        genuine_r3 = sum(1 for t in E.plan('eval') if t['kind'] == 'genuine' and t['rung'] == 3 and t['lang'] != 'latin')
        self.assertEqual(s['accepted_true_rung3'], genuine_r3)
        self.assertEqual(s['uncalibrated'], ['latin'])
        self.assertTrue(s['languages']['latin_reduced']['calibrated'])
        self.assertFalse(s['languages']['french']['decoy_condition'])    # the accepted Latin cipher counts against French
        self.assertFalse(s['step2_gate'])
        quiet = E.summarise(self.results(lambda t: -5.0 if t['model_lang'] == 'latin' else -9.0), tau)
        self.assertTrue(quiet['step2_gate'])                             # an uncalibrated Latin alone leaves the gate open

    def test_acceptance_needs_the_threshold(self):
        tau = {lang: -7.5 for lang in E.LANGS}
        res = self.results()
        base = E.summarise(res, tau)
        res['eval/genuine/french/french/3/clean/B/0']['joint_bits_per_token'] = -8.0
        s = E.summarise(res, tau)
        self.assertEqual(s['accepted_true_rung3'], base['accepted_true_rung3'] - 1)
        self.assertEqual(s['arms']['french']['R3']['at_bar_and_accepted'], 4)
        self.assertTrue(s['step2_gate'])
        res['eval/genuine/french/french/3/noise/B/1']['joint_bits_per_token'] = -8.0
        res['eval/genuine/french/french/3/noise/B/2']['joint_bits_per_token'] = -8.0
        self.assertFalse(E.summarise(res, tau)['step2_gate'])

    def test_decoy_acceptance_counts(self):
        tau = {lang: -7.5 for lang in E.LANGS}
        s = E.summarise(self.results(lambda t: -7.0), tau)
        self.assertFalse(s['step2_gate'])
        self.assertEqual(s['decoys']['french']['accepted'], s['decoys']['french']['solves'])

    def test_primary_threshold_required(self):
        with self.assertRaises(E.FailClosed):
            E.summarise(self.results(), {lang: -7.5 for lang in E.LANGS if lang != 'french'})

    def test_no_frozen_fresh_plan(self):
        with self.assertRaises(E.FailClosed):
            E.plan('fresh')


class LayoutEdges(unittest.TestCase):
    """layout() on small synthetic panels (B = 10 letters), so each boundary condition is exercised."""

    def use(self, panel):
        E.panels()                                         # loads genre_panels.REDUCED
        saved = E._PANELS, dict(E.SIZES)
        caches = (E.stream_of, E.cum_letters, E.source_index, E.layout)
        def restore():
            E._PANELS = saved[0]; E.SIZES.clear(); E.SIZES.update(saved[1])
            for c in caches:
                c.cache_clear()
        self.addCleanup(restore)
        for c in caches:
            c.cache_clear()
        E._PANELS = panel
        E.SIZES.update(A=5, B=10)

    @staticmethod
    def panel(lang, groups):
        out = {lang: [dict(group=g, words=list(w)) for g, w in groups]}
        if lang == 'latin':
            E.panels()
            red = sys.modules['genre_panels'].REDUCED
            out['latin_reduced'] = [dict(group=g, words=[r for r in (''.join(c for c in x if c not in red) for x in w) if r])
                                    for g, w in groups]
        return out

    def test_single_uses(self):
        sizes = dict(g0=30, g1=29, g2=19, g3=20, g4=40, g5=15)   # five replicates over six groups: g5 has none
        self.use(self.panel('french', [(g, ['x'] * n) for g, n in sizes.items()]))
        lay = E.layout('french')
        self.assertEqual(lay['g0'], ((0, 10), ((10, 20),), ((20, 30),)))   # exactly room for both halves
        self.assertEqual(lay['g1'], ((0, 10), ((10, 29),), ()))            # one letter short of a fresh half
        self.assertEqual(lay['g2'], (None, ((0, 19),), ()))                # no room for a development block
        self.assertEqual(lay['g3'], ((0, 10), ((10, 20),), ()))
        self.assertEqual(lay['g4'], ((0, 10), ((10, 25),), ((25, 40),)))
        self.assertEqual(lay['g5'], ((0, 10), (), ()))                     # no evaluation use
        self.assertEqual(E.fresh_reps('french'), [0, 4])

    def test_two_uses(self):
        self.use(self.panel('french', [('g0', ['x'] * 50), ('g1', ['x'] * 49), ('g2', ['x'] * 12)]))
        lay = E.layout('french')                                            # replicates 0 and 3 use g0, 1 and 4 g1
        self.assertEqual(lay['g0'], ((0, 10), ((10, 20), (20, 30)), ((30, 40), (40, 50))))
        self.assertEqual(lay['g1'], ((0, 10), ((10, 29), (29, 49)), ()))   # fresh half of 19 < 2 x 10
        self.assertEqual(lay['g2'], (None, ((0, 12),), ()))

    def test_too_small_fails_closed(self):
        self.use(self.panel('french', [(f'g{i}', ['x'] * (9 if i == 4 else 40)) for i in range(5)]))
        with self.assertRaises(E.FailClosed):
            E.layout('french')

    def test_family_conditions(self):
        """Every member of a family must have room: a vowel-heavy stretch leaves vowel-reduced Latin
        short where Latin is not."""
        groups = [('g0', ['b'] * 10 + ['aaaaaaaaab'] * 8 + ['bbbb'] * 20),   # reduced evaluation half: 8 letters
                  ('g1', ['b'] * 10 + ['aaaaaaab'] * 3),                     # reduced rest after a block: 3 letters
                  ('g2', ['b'] * 10 + ['bbbb', 'ae'] * 40)]                  # vowel-only words vanish when reduced
        groups += [(f'g{i}', ['bbbb'] * 40) for i in (3, 4)]
        self.use(self.panel('latin', groups))
        lat, red = E.layout('latin'), E.layout('latin_reduced')
        self.assertEqual(lat['g0'], ((0, 10), ((10, 38),), ()))
        self.assertEqual(red['g0'], ((0, 10), ((10, 38),), ()))
        self.assertEqual(lat['g1'], (None, ((0, 13),), ()))
        self.assertEqual(red['g1'], (None, ((0, 13),), ()))
        src = E.source_index('latin_reduced', 'g2')
        self.assertEqual(len(src), 50)
        (d0, s0, f0), (d1, s1, f1) = lat['g2'], red['g2']
        self.assertTrue(f0 and f1)
        self.assertEqual(d1[1], int(np.searchsorted(src, d0[1])))
        self.assertEqual(f1[0][0], int(np.searchsorted(src, f0[0][0])))


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit('run without -O')
    unittest.main(verbosity=1)
