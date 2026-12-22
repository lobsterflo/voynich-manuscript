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
    """make_cipher: clean ciphers are exactly invertible; noise rates are as PROTOCOL.md states."""
    W = words(30000, 1)
    A = sorted(set(''.join(W)))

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
        eps, freq = 0.02, Counter(''.join(self.W))
        clean, _ = S.make_cipher(2, self.W, 9, self.A, freq=freq)
        noisy, _ = S.make_cipher(2, self.W, 9, self.A, freq=freq, eps=eps)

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
        sub = sum(a != b for a, b in zip(lc, ln)) / len(lc)
        drop = sum(1 for a, b in zip(gc, gn) if a == 1 and b == 0) / sum(gc)
        spur = sum(1 for a, b in zip(gc, gn) if a == 0 and b == 1) / gc.count(0)
        self.assertAlmostEqual(sub, eps, delta=0.005)
        self.assertAlmostEqual(drop, eps, delta=0.008)
        self.assertAlmostEqual(spur, eps / 5, delta=0.002)

    def test_rung3_clean_inverts(self):
        units = S.bigram_units(self.W, 30)
        tk, tr = S.make_cipher(3, self.W, 5, self.A, units=units)
        dec = {}
        for a, b in zip(tk, tr):
            self.assertEqual(dec.setdefault(a, b), b)
            self.assertTrue(3 <= len(a) <= 6)
        self.assertEqual(''.join(tr), ''.join(self.W))
        per_unit = Counter(dec.values())
        self.assertLessEqual(max(per_unit.values()), 6)

    def test_rung3_merge_split_rates(self):
        eps, units = 0.02, S.bigram_units(self.W, 30)
        clean, _ = S.make_cipher(3, self.W, 11, self.A, units=units)
        noisy, tr = S.make_cipher(3, self.W, 11, self.A, units=units, eps=eps)
        splits = tr.count('')
        merges = len(clean) - (len(noisy) - splits)
        self.assertAlmostEqual(splits / len(clean), eps / 2, delta=0.003)
        self.assertAlmostEqual(merges / len(clean), eps / 2, delta=0.003)
        self.assertEqual(''.join(tr), ''.join(self.W))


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

    def test_lengths_and_groups(self):
        for lang in E.LANGS:
            gs = E.groups(lang)
            for rep in range(E.REPS):
                for size, need in E.SIZES.items():
                    g, s, e = E.passage(lang, size, rep, 'eval')
                    self.assertEqual(g, gs[rep % len(gs)])
                    cum = E.cum_letters(lang, g)
                    self.assertGreaterEqual(cum[e] - cum[s], need)
                    self.assertLess(cum[e - 1] - cum[s], need)   # no word beyond the one that reaches the size

    def test_small_group_is_evaluation_only(self):
        dev, slots = E.layout('italian')['ricette_cucina']
        self.assertIsNone(dev)
        self.assertNotIn('ricette_cucina', E.dev_groups('italian'))

    def test_no_reused_development_text(self):
        with self.assertRaises(ValueError):
            E.passage('italian', 'B', len(E.dev_groups('italian')), 'dev')

    def test_planted_overlap_is_caught(self):
        real = E.passage
        try:
            E.passage = lambda lang, size, rep, ns: ('g', 0, 10)
            with self.assertRaises(AssertionError):
                E.check_passages()
        finally:
            E.passage = real


class TrainingText(unittest.TestCase):
    """The model never sees its challenge's group, including translations in other languages."""

    def test_excludes_challenge_group(self):
        for lang, g in (('french', 'albucasis_surgery'), ('latin', 'albucasis_surgery')):
            m = E.model(lang, g)
            outside = [x for w in E.panels()[lang] if w['group'] != g for x in w['words']]
            self.assertEqual(m.words, outside)


class Thresholds(unittest.TestCase):
    """Calibration fails closed."""

    def runs(self, clean=(-6.0, 0.98), noise=(-6.5, 0.93), shuffle=-9.0, markov=-8.5):
        base = dict(lang='french', model_lang='french', rung=3, size='B', rep=0)
        return {'c': dict(base, kind='genuine', arm='clean', joint_bits_per_token=clean[0], stream_accuracy=clean[1]),
                'n': dict(base, kind='genuine', arm='noise', joint_bits_per_token=noise[0], stream_accuracy=noise[1]),
                's': dict(base, kind='shuffle', arm='clean', joint_bits_per_token=shuffle),
                'm': dict(base, kind='markov', arm='clean', joint_bits_per_token=markov)}

    def test_good_calibration(self):
        tau = T.thresholds(self.runs())['french']['tau']
        self.assertAlmostEqual(tau, (-6.5 + -8.5) / 2)

    def test_failed_solve_refused(self):
        with self.assertRaises(T.CalibrationError):
            T.thresholds(self.runs(noise=(-7.0, 0.21)))

    def test_overlap_refused(self):
        with self.assertRaises(T.CalibrationError):
            T.thresholds(self.runs(noise=(-8.7, 0.95)))

    def test_missing_run_refused(self):
        r = self.runs(); del r['m']
        with self.assertRaises(T.CalibrationError):
            T.thresholds(r)

    def test_nothing_written_on_failure(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / 'runs.json', Path(d) / 'thr.json'
            src.write_text(json.dumps(self.runs(noise=(-7.0, 0.21))))
            with self.assertRaises(SystemExit):
                T.main(src, dst)
            self.assertFalse(dst.exists())

    def test_loader_refuses_committed_v2(self):
        """The v2 development thresholds were set by failed solves; the run must refuse them."""
        with self.assertRaises(AssertionError):
            E.load_thresholds(HERE / 'dev/results/thresholds.json')


if __name__ == '__main__':
    unittest.main(verbosity=1)
