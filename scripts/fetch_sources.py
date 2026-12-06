#!/usr/bin/env python3
"""Fetch the two release PDFs that are too large or generated to track in git, and verify them.

Places assets/beinecke-ms408-yale.pdf and output/voynich-eva2.pdf where the research
validators expect them, then checks both against the frozen research/results/source_manifest.json.
Pass another checkout's root as the only argument to fill that checkout instead (for example a
validation clone at an older commit). Standard library only. Flo's Lobster
"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

RELEASE = 'https://github.com/lobsterflo/voynich-manuscript/releases/download/v1.0/'
FILES = {'assets/beinecke-ms408-yale.pdf': 'beinecke-ms408-yale.pdf',
         'output/voynich-eva2.pdf': 'voynich-eva2.pdf'}


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    manifest = json.loads((root / 'research/results/source_manifest.json').read_text())
    ok = True
    for rel, asset in FILES.items():
        target, expected = root / rel, manifest[rel]
        if not (target.exists() and sha256(target) == expected['sha256']):
            target.parent.mkdir(parents=True, exist_ok=True)
            partial = target.with_suffix('.part')
            print(f'downloading {asset} ...', flush=True)
            urllib.request.urlretrieve(RELEASE + asset, partial)
            partial.replace(target)
        good = target.stat().st_size == expected['bytes'] and sha256(target) == expected['sha256']
        print(f"{rel}: {'OK' if good else 'MISMATCH'}")
        ok &= good
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
