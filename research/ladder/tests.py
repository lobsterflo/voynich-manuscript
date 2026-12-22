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
    """Development and evaluation passages share no text (fails closed)."""

    def test_disjoint(self):
        self.assertGreater(E.check_passages(), 0)

    def test_lengths_and_ranges(self):
        for lang, ns, rep, size, g, s, e in E.all_passages():
            dev, slots = E.layout(lang)[g]
            lo, hi = dev if ns == 'dev' else slots[rep // len(E.groups(lang))]
            cum = E.cum_letters(lang, g)
            self.assertTrue(lo <= s < e <= hi)
            self.assertGreaterEqual(cum[e] - cum[s], E.SIZES[size])
            self.assertLess(cum[e - 1] - cum[s], E.SIZES[size])   # no word beyond the one that reaches the size
            if ns == 'eval':
                self.assertEqual(g, E.groups(lang)[rep % len(E.groups(lang))])

    def test_development_block_counts(self):
        for lang in E.LANGS:
            self.assertEqual(len(E.dev_groups(lang)), 3 if lang == 'italian' else 5, lang)
        self.assertIsNone(E.layout('italian')['ricette_cucina'][0])

    def test_no_reused_development_text(self):
        with self.assertRaises(ValueError):
            E.passage('italian', 'B', len(E.dev_groups('italian')), 'dev')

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
        return T.thresholds(runs, list(langs), self.CODE, E.BAR)

    def refused(self, runs, langs=('french',)):
        with self.assertRaises(T.CalibrationError):
            self.calib(runs, langs)

    def test_good_calibration(self):
        self.assertAlmostEqual(self.calib(self.runs())['french']['tau'], (-6.5 + -8.5) / 2)

    def test_refusals(self):
        self.refused(self.runs(noise=(-7.0, 0.21)))                  # collapsed calibrating solve
        self.refused(self.runs(noise=(-8.7, 0.95)))                  # genuine below a decoy
        self.refused(self.runs(noise=(-6.5, float('nan'))))          # NaN accuracy
        self.refused(self.runs(markov=float('nan')))                 # NaN decoy score
        self.refused(self.runs(code='other'))                        # runs made with other code
        self.refused(self.runs(), langs=('french', 'latin'))         # a language without runs
        r = self.runs(); del r['french/m']
        self.refused(r)                                              # a missing run
        r = self.runs(); r.update({k + '/eval': v for k, v in self.runs(ns='eval').items()})
        self.refused(r)                                              # evaluation runs in the file
        r = self.runs(noise=(-7.0, 0.30)); r['french/n2'] = dict(r['french/n'], stream_accuracy=0.93)
        self.refused(r)                                              # a duplicate run cannot mask a failure

    def test_nothing_written_on_failure(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / 'runs.json', Path(d) / 'thr.json'
            src.write_text(json.dumps(self.runs(noise=(-7.0, 0.21))))
            with self.assertRaises(SystemExit):
                T.main(src, dst)
            self.assertFalse(dst.exists())

    def valid_doc(self):
        rec = dict(genuine_clean=-6.0, genuine_noise=-6.5, genuine_clean_stream=0.98, genuine_noise_stream=0.93,
                   shuffle=-9.0, markov=-8.5, tau=-7.5, margin_bits=2.0)
        return dict(code=E.code_fingerprint(), bar=E.BAR, languages={lang: dict(rec) for lang in E.LANGS})

    def load(self, doc):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'thr.json'
            p.write_text(json.dumps(doc))
            return E.load_thresholds(p)

    def test_loader_accepts_valid(self):
        self.assertEqual(set(self.load(self.valid_doc()).values()), {-7.5})

    def test_loader_refusals(self):
        def bad(change):
            doc = self.valid_doc(); change(doc)
            with self.assertRaises(E.FailClosed):
                self.load(doc)
        bad(lambda d: d.update(code=None))                                                       # no or other fingerprint
        bad(lambda d: d['languages'].pop('hebrew'))                                              # missing language
        bad(lambda d: d.update(bar=0.2) or d['languages']['french'].update(genuine_noise_stream=0.21))  # the file's bar is ignored
        bad(lambda d: d['languages']['french'].update(genuine_noise=-9.5, separated=True, tau=-8.0))    # stored flag not trusted
        bad(lambda d: d['languages']['french'].update(markov=float('nan')))
        bad(lambda d: d['languages']['french'].update(tau=-7.0))                                 # not the midpoint


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit('run without -O')
    unittest.main(verbosity=1)
