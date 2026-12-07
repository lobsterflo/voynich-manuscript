#!/usr/bin/env python3
"""Read-only validator for the comparison corpora (checkpoint 26). Writes nothing tracked.

  uv run python -I -B research/corpora/validate.py                                  # saved outputs
  uv run python -I -B research/corpora/validate.py --raw-dir RAW --rebuild-dir DIR  # + rebuild from raw

Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import argparse, gzip, json, re, subprocess, zipfile
import unicodedata as U
import normalize as N

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAMES = ['german_ref', 'german_rem', 'latin_alc', 'occitan_cometa']   # rebuilt from fetch.py sources
CONSISTENCY = NAMES + ['italian_wikisource']                           # Italian rebuilds via its own scripts


def bfm_normal(w):  # verbatim rule from research/old_french/edge_calibration/run_punct_reset.py
    s = ''.join(c for c in U.normalize('NFD', w.lower().replace('œ', 'oe').replace('æ', 'ae').replace('ſ', 's'))
                if U.category(c) != 'Mn')
    return s if re.fullmatch('[a-z]+', s) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path)
    ap.add_argument('--rebuild-dir', type=Path)
    args = ap.parse_args()
    checks = []

    # 1. normal() equals the BFM rule on every BFM run without the added characters.
    n = 0
    with zipfile.ZipFile(ROOT / 'research/old_french/bfm2026/texts.zip') as z:
        for info in sorted(z.infolist(), key=lambda i: i.filename)[:40]:
            if info.filename.endswith('.txt'):
                for r in N.RUN.findall(U.normalize('NFC', z.read(info).decode('utf-8-sig'))):
                    if not any(c in N.EXTRA for c in r.lower()):
                        assert N.normal(r) == bfm_normal(r), r
                        n += 1
    assert n > 100000
    checks.append(f'normal() equals the BFM rule on {n:,} BFM word runs')
    t = N.Text()
    t.add_runs('gegēwn̄tign̄ heiſt‍ers æther ß')
    assert t.words == ['gegewntign', 'heisters', 'aether', 'ss'] and t.excluded == 0
    checks.append('fixture: combining marks and joiners do not split words; ligatures and EXTRA map')

    # 2. Saved outputs are internally consistent.
    for name in CONSISTENCY:
        a = json.loads((HERE / name / 'audit.json').read_text())
        w = json.loads(gzip.decompress((HERE / name / 'words.json.gz').read_bytes()))
        assert set(w) == {f['id'] for f in a['files']}
        assert all(len(w[f['id']]) == f['tokens'] and f['fold'] == N.fold(f['group']) for f in a['files'])
        assert a['tokens'] == sum(len(v) for v in w.values())
        assert all(re.fullmatch('[a-z]+', x) for v in w.values() for x in v)
    checks.append('audit totals, folds and word lists consistent; every word is a-z')

    # 3. Optional rebuild from verified raw files.
    if args.raw_dir and args.rebuild_dir:
        out = args.rebuild_dir.resolve()
        assert ROOT not in out.parents, 'rebuild directory must be outside the repository'
        subprocess.run([sys.executable, '-I', '-B', str(HERE / 'fetch.py'), '--raw-dir', str(args.raw_dir)], check=True,
                       stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable, '-I', '-B', str(HERE / 'prepare.py'), '--raw-dir', str(args.raw_dir),
                        '--out-dir', str(out)], check=True, stdout=subprocess.DEVNULL)
        for name in NAMES:
            for fn in ['words.json.gz', 'audit.json']:
                assert (out / name / fn).read_bytes() == (HERE / name / fn).read_bytes(), (name, fn)
        checks.append('raw MD5s verified; rebuild from raw is byte-identical to the committed outputs')
    print(json.dumps(dict(passed=True, checks=checks), indent=2))


if __name__ == '__main__':
    main()
