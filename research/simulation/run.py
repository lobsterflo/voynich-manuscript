#!/usr/bin/env python3
"""Study 3 driver: enumerate the frozen grid, generate and score every replicate in parallel,
append results to a JSONL checkpoint (resumable). Aggregate numbers only; no text is saved.

  uv run python -B research/simulation/run.py --work DIR [--workers 10]

DIR (outside the repository) holds plaintext samples and runs.jsonl. Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, itertools, json, multiprocessing as mp, platform, time
import numpy as np

SEED = 32061408
LANGS = ['French', 'Latin', 'German', 'Occitan', 'Italian']
REPLICATES = 10


def grid():
    """(family, settings, needs_language) in a fixed order."""
    out = []
    for fam in ['C1', 'C2a', 'C2c', 'C2b', 'C3']:
        for p, h, K, eps in itertools.product([0, 0.3], [2, 6], ['K1', 'K2'], [0, 0.02]):
            out.append((fam, dict(p=p, h=h, K=K, eps=eps)))
    for h, eps in itertools.product([1, 4], [0, 0.02]):
        out.append(('C4', dict(h=h, eps=eps)))
    for eps in [0, 0.02]:
        out.append(('C5', dict(eps=eps)))
    for ov in [False, True]:
        for c, k in itertools.product([0.3, 0.6, 0.9], [2, 4]):
            out.append(('N1', dict(c=c, k=k, overlay=ov)))
        for lam in [0.2, 0.5, 0.8]:
            out.append(('N2', dict(lam=lam, overlay=ov)))
        for s, H in itertools.product([1, 3], [20, 40]):
            out.append(('N3', dict(s=s, H=H, overlay=ov)))
    return out


def config_id(fam, st):
    return fam + ':' + ','.join(f'{k}={st[k]}' for k in sorted(st))


def jobs():
    out = []
    for fam, st in grid():
        langs = [None] if fam.startswith('N') else LANGS
        for lang in langs:
            for stratum in 'AB':
                for r in range(REPLICATES):
                    out.append((fam, st, lang, stratum, r))
    # calibration 2: French C2a, stratum B, replicate 10 for every C2a grid point
    for fam, st in grid():
        if fam == 'C2a':
            out.append((fam, st, 'French', 'B', 10))
    return out


def key(job):
    fam, st, lang, stratum, r = job
    return f'{config_id(fam, st)}|{lang}|{stratum}|{r}'


_STATE = {}


def init(work):
    import battery as B
    import generators as G
    sk = B.skeletons('eva')
    _STATE.update(work=Path(work), sk=sk, fit={s: G.Fit(sk[s]) for s in 'AB'}, words={})


def words_for(lang, r):
    k = (lang, r)
    if k not in _STATE['words']:
        if len(_STATE['words']) > 4:
            _STATE['words'].clear()
        _STATE['words'][k] = json.loads((_STATE['work'] / 'plaintext' / f'{lang}_{r}.json').read_text())
    return _STATE['words'][k]


def run_job(job):
    import generators as G
    import score as SC
    fam, st, lang, stratum, r = job
    seed = G.seed_of(SEED, config_id(fam, st), lang, stratum, r)
    t = time.time()
    lines, _ = G.generate(fam, st, _STATE['sk'][stratum], _STATE['fit'][stratum], words_for(lang, r) if lang else None, seed)
    rec = dict(key=key(job), family=fam, settings=st, language=lang, stratum=stratum, replicate=r, seed=seed,
               fit=SC.fit(lines), heldout=SC.heldout(lines, seed % (2 ** 31)), lines=SC.line_lengths(lines))
    rec['seconds'] = round(time.time() - t, 2)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', type=Path, required=True)
    ap.add_argument('--workers', type=int, default=10)
    ap.add_argument('--limit', type=int, help='only the first N pending jobs (testing)')
    args = ap.parse_args()
    work = args.work.resolve()
    assert ROOT not in work.parents, 'work directory must be outside the repository'
    (work / 'plaintext').mkdir(parents=True, exist_ok=True)
    import generators as G
    for lang in LANGS:
        for r in range(REPLICATES + 1):
            p = work / 'plaintext' / f'{lang}_{r}.json'
            if not p.exists():
                p.write_text(json.dumps(G.plaintext(lang, r, 40000)))
    import battery as B
    import score as SC
    targets_p = work / 'targets.json'
    if not targets_p.exists():
        sk = B.skeletons('eva')
        targets_p.write_text(json.dumps({s: dict(fit=SC.fit(sk[s]), heldout=SC.heldout(sk[s], SEED), lines=SC.line_lengths(sk[s]))
                                         for s in 'AB'}, indent=1))
    out = work / 'runs.jsonl'
    done = {json.loads(l)['key'] for l in out.open()} if out.exists() else set()
    todo = [j for j in jobs() if key(j) not in done]
    # order by language/replicate so worker plaintext caches stay warm
    todo.sort(key=lambda j: (str(j[2]), j[4], j[3], key(j)))
    if args.limit:
        todo = todo[:args.limit]
    print(f'{len(done)} done, {len(todo)} to run', flush=True)
    t0 = time.time()
    with mp.get_context('spawn').Pool(args.workers, initializer=init, initargs=(str(work),)) as pool, out.open('a') as f:
        for i, rec in enumerate(pool.imap_unordered(run_job, todo, chunksize=4), 1):
            f.write(json.dumps(rec, sort_keys=True) + '\n'); f.flush()
            if i % 200 == 0:
                print(f'{i}/{len(todo)} in {time.time() - t0:.0f}s', flush=True)
    (work / 'environment.json').write_text(json.dumps(dict(python=platform.python_version(), numpy=np.__version__,
                                                          platform=platform.platform())))
    print('complete', flush=True)


if __name__ == '__main__':
    main()
