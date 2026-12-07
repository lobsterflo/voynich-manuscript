#!/usr/bin/env python3
"""Draw the sealed folio set for the hypothesis program (research/PROGRAM.md, "Multiplicity and the
sealed holdout"). Run once. The salt and the list are written OUTSIDE the repository; only the
SHA-256 of that file and per-stratum counts are committed (research/program/SEALED.md).

Departure from the design note: the note says "published seed". A published seed would let anyone
regenerate the list, so the salt is secret instead; the committed hash proves the list was fixed on
the draw date. Flo's Lobster

  uv run python -B research/program/seal.py --out ~/.cache/voynich-sealed/sealed.json   # draw (once)
  uv run python -B research/program/seal.py --out ~/.cache/voynich-sealed/sealed.json --check SHA"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/signature'))
import argparse, collections as C, csv, hashlib, json, secrets
import battery as B


SHA256 = '94a51f9957e7ad0f50162e783187d16f6aa6a1c7587d6c1dfbdc03bf2d71ce60'
DEFAULT = Path('~/.cache/voynich-sealed/sealed.json')


def sealed_groups(path=DEFAULT):
    """The sealed folio-group ids as strings, after checking the committed hash. For filtering only:
    callers must not print, log or save the ids. Compare with str(group) from battery.page_groups()."""
    path = Path(path).expanduser()
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA256, 'sealed file does not match the committed hash'
    return frozenset(json.loads(raw)['sealed_folio_groups'])


def is_sealed(group, sealed):
    return str(group) in sealed


def strata():
    faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    groups = C.defaultdict(list)
    for page, (g, _) in B.page_groups().items():
        groups[g].append(page)
    out = {}
    for g, pages in groups.items():
        lang = C.Counter(faces[p]['currier_language_strict'] for p in pages if p in faces).most_common(1)
        quire = C.Counter(faces[p]['quire_strict'] for p in pages if p in faces).most_common(1)
        out[g] = (lang[0][0] if lang else '?', quire[0][0] if quire else '?')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--check')
    a = ap.parse_args()
    out = a.out.expanduser().resolve()
    assert ROOT not in out.parents, 'the sealed list must live outside the repository'
    if a.check:
        got = hashlib.sha256(out.read_bytes()).hexdigest()
        sys.exit(0 if got == a.check else f'hash mismatch: {got}')
    assert not out.exists(), 'already drawn; never redraw'
    st = strata()
    salt = secrets.token_hex(32)
    order = sorted(st, key=lambda g: (st[g], hashlib.sha256(f'{salt}:{g}'.encode()).hexdigest()))
    sealed = sorted(str(g) for i, g in enumerate(order) if i % 5 == 0)   # systematic 1-in-5 within strata
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(salt=salt, sealed_folio_groups=sealed), indent=1) + '\n')
    counts = C.Counter(st[g][0] for g in order[::5])
    print(json.dumps(dict(sha256=hashlib.sha256(out.read_bytes()).hexdigest(), sealed=len(sealed), of=len(st),
                          by_language=dict(sorted(counts.items()))), indent=1))


if __name__ == '__main__':
    main()
