"""Planted bugs: each is a one-line change to the ladder code that a fixture test should catch. Flo's Lobster.

Copies research/ladder into a temporary directory (the rest of research/ is linked, read-only), applies
one change at a time, and runs tests.py on the copy. Every planted bug must make the suite fail; the
unchanged copy must pass. Backlog standard K: a test that cannot fail proves nothing.

  .venv/bin/python -I -B research/ladder/dev/planted_bugs.py      # about 3 minutes
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# (file under research/ladder, exact text, replacement, description)
MUTS = [
 ('solver.py', 'if rng.random() < eps:        # space lost', 'if rng.random() < 1.3 * eps:        # space lost', 'rung 2: space dropped 1.3 times too often'),
 ('solver.py', 'rng.random() < eps / 5:  # spurious space', 'rng.random() < eps / 4:  # spurious space', 'rung 2: spurious spaces 25% too often'),
 ('solver.py', 'rng.random() < eps / 5:  # spurious space', 'rng.random() < eps / 6:  # spurious space', 'rung 2: spurious spaces 17% too rare'),
 ('solver.py', '                if rng.random() < eps:\n                    t = (rng.randrange(n_sym),)',
  '                if rng.random() < 1.2 * eps:\n                    t = (rng.randrange(n_sym),)', 'rung 2: symbol substitution 1.2 times too often'),
 ('solver.py', 'g if rng.random() >= eps else', 'g if rng.random() >= 1.2 * eps else', 'rung 3: glyph substitution 1.2 times too often'),
 ('solver.py', 'g if rng.random() >= eps else', 'g if True else', 'rung 3: no glyph substitution'),
 ('solver.py', 'if r < eps / 2 and i + 1 < len(noisy):', 'if r < 1.25 * eps / 2 and i + 1 < len(noisy):', 'rung 3: merges 1.25 times too often'),
 ('solver.py', 'elif r < eps and len(noisy[i]) > 1:', 'elif r < 0.9 * eps and len(noisy[i]) > 1:', 'rung 3: splits 10% too rare'),
 ('solver.py', "hit = next((u for u in bylen.get(len(t), []) if lev(t, u) == 1), None)", "hit = None", 'merge_rare: no same-length preference'),
 ('solver.py', "hit = min(near, key=lambda u: (-cnt[u], u)) if near else None", "hit = min(near, key=lambda u: (cnt[u], u)) if near else None", 'merge_rare: least frequent candidate'),
]

MUTS += [
 ('evaluate.py', "part = lay[g][1 if ns == 'eval' else 2]", "part = lay[g][1]", 'fresh reuses evaluation slots'),
 ('evaluate.py', "mid = int(np.searchsorted(src, mid_src)) if mid_src is not None else n", "mid = int(np.searchsorted(cum, (cum[lo] + cum[-1]) / 2)) if mid_src is not None else n", 'per-language fresh split'),
 ('evaluate.py', "    require(PRIMARY_LANG in tau, f'no threshold for the primary language {PRIMARY_LANG}')\n", "", 'summary without French tau'),
 ('evaluate.py', "    require(PRIMARY_LANG in L, f'the primary language {PRIMARY_LANG} is uncalibrated')\n", "", 'loader accepts French uncalibrated'),
 ('evaluate.py', "    require(not set(L) & set(U), 'a language is both calibrated and uncalibrated')\n", "", 'loader accepts both'),
 ('evaluate.py', "if name.startswith('R3') and lang not in tau:", "if False:", 'uncalibrated R3 judged'),
 ('evaluate.py', "false_acc = sum(d['accepted'] for d in decoys.values() if d['accepted'] is not None)", "false_acc = sum(d['solves'] if d['accepted'] is None else d['accepted'] for d in decoys.values())", 'uncalibrated decoys counted'),
 ('dev/thresholds.py', "    if primary in uncalibrated:\n", "    if False:\n", 'French failure tolerated'),
 ('dev/thresholds.py', "    if problems:                       # the file is unsafe as a whole\n        raise CalibrationError('; '.join(problems))\n", "", 'unsafe file tolerated'),
 ('dev/thresholds.py', "            rec.pop('tau')\n            uncalibrated[lang] = dict(rec, reasons=[str(e)])\n            continue\n", "            uncalibrated[lang] = dict(rec, reasons=[str(e)])\n", 'failed comparator keeps tau'),
]

MUTS += [
 ('evaluate.py', "if r['model_lang'] in tau else None", "if r['model_lang'] in tau else False", 'acc False instead of None'),
 ('evaluate.py', "        if r['kind'] not in DECOY_KINDS:\n            continue\n        d = decoys", "        if r['kind'] not in DECOY_KINDS or r['lang'] not in tau:\n            continue\n        d = decoys", 'skip decoys of uncalibrated cipher language'),
 ('evaluate.py', "and acc(r) and r['stream_accuracy'] >= bar)", "and r['stream_accuracy'] >= bar)", 'true_acc ignores tau'),
 ('evaluate.py', "_letters(m, g, F, n_src) >= need * uses", "_letters(m, g, F, n_src) >= need", 'fresh half needs one passage only'),
 ('evaluate.py', "if all(_letters(m, g, lo_src, F) >= need * uses and _letters(m, g, F, n_src) >= need * uses", "if all(_letters(m, g, F, n_src) >= need * uses", 'evaluation-half condition dropped'),
 ('evaluate.py', "            if all(_letters(m, g, D, n_src) >= need * uses for m in fam):", "            if _letters(root, g, D, n_src) >= need * uses:", 'development check on root only'),
 ('evaluate.py', "    require(same('languages') and same('uncalibrated'), 'thresholds file differs from its recomputation from the runs file')\n", "", 'loader skips recomputation'),
 ('evaluate.py', "    require(src.is_file() and hashlib.sha256(src.read_bytes()).hexdigest() == doc.get('runs_sha256'),", "    require(src.is_file(),", 'loader skips runs hash'),
 ('evaluate.py', "and all(isinstance(x, str) and x.strip() for x in v['reasons'])", "", 'loader: any reasons'),
 ('evaluate.py', "    require(ns == 'eval', f'no frozen task list for namespace {ns!r}')\n", "", 'plan accepts fresh'),
 ('dev/thresholds.py', "    if primary not in langs:\n", "    if False:\n", 'calibration without primary language'),
]


def run(f, a, b):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / 'research').mkdir()
        for sub in (ROOT / 'research').iterdir():
            if sub.name != 'ladder':
                (d / 'research' / sub.name).symlink_to(sub)
        shutil.copytree(ROOT / 'research/ladder', d / 'research/ladder',
                        ignore=shutil.ignore_patterns('results', '__pycache__'))
        p = d / 'research/ladder' / f
        s = p.read_text()
        if s.count(a) != 1:
            return None, f'pattern found {s.count(a)} times'
        p.write_text(s.replace(a, b))
        r = subprocess.run([sys.executable, '-I', '-B', str(d / 'research/ladder/tests.py')],
                           capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1'))
        return r.returncode != 0, ' '.join(l for l in r.stderr.splitlines() if l.startswith(('FAILED', 'OK', 'Ran')))


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit('run without -O')
    failed, out = run('evaluate.py', 'BAR = 0.90', 'BAR = 0.90')
    print(f'unchanged copy: {out}')
    bad = [] if failed is False else ['unchanged copy']
    for f, a, b, name in MUTS:
        caught, out = run(f, a, b)
        print(f"{'caught' if caught else 'MISSED'}: {name} ({out})", flush=True)
        if not caught:
            bad.append(name)
    print(f'{len(MUTS) - len([n for n in bad if n != "unchanged copy"])} of {len(MUTS)} planted bugs caught')
    if bad:
        raise SystemExit(f'not caught or broken: {bad}')
