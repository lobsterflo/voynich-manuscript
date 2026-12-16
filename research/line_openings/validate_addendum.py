"""Strict, read-only checkpoint 39 validation. Flo's Lobster.

Keep the original generator intact: its digest is part of the evidence.
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def check_bytes(saved, fresh, compare):
    if saved == fresh:
        return 'byte-identical'
    old, new = json.loads(saved), json.loads(fresh)
    a, b = (obj['environment'].pop('platform') for obj in (old, new))
    if not all(isinstance(s, str) and s.strip() for s in (a, b)) or a == b:
        raise ValueError('same or unknown platform: rerun must be byte-identical')
    compare(old, new, tol=1e-12)
    return 'different platforms; equal within 1e-12 relative'


def main():
    if not __debug__:
        raise RuntimeError('validation requires assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-dir', required=True, type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(HERE))
    import addendum
    import validate
    from contextlib import redirect_stdout
    from io import StringIO
    path = HERE / 'addendum_results.json'
    saved = path.read_bytes()
    # Do not print the historical validator's PASS until the full check succeeds.
    with redirect_stdout(StringIO()):
        addendum.validate(path, args.raw_dir, None)
    fresh = addendum.study(args.raw_dir)
    encoded = (json.dumps(fresh, indent=1, sort_keys=True, allow_nan=False) + '\n').encode()
    outcome = check_bytes(saved, encoded, validate.compare)
    assert path.read_bytes() == saved
    print('PASS: input hashes, regeneration, independent counts and full rerun:', outcome)


if __name__ == '__main__':
    main()
