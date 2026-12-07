#!/usr/bin/env python3
"""Download the Zandbergen-Landini transliteration (version 3b, 13 May 2025) to a directory outside
the repository and check its SHA-256. The file itself is never committed. Flo's Lobster

  uv run python -I -B research/transliteration/fetch.py --raw-dir ~/.cache/voynich-transliterations"""
import argparse, hashlib, sys, urllib.request
from pathlib import Path

URL = 'https://www.voynich.nu/data/ZL3b-n.txt'
NAME = 'ZL3b-n.txt'
SHA256 = 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    root = ap.parse_args().raw_dir.expanduser().resolve()
    repo = Path(__file__).resolve().parents[2]
    assert repo not in root.parents and root != repo, 'raw directory must be outside the repository'
    root.mkdir(parents=True, exist_ok=True)
    path = root / NAME
    if not path.exists():
        req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 (research script)'})
        path.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != SHA256:
        sys.exit(f'{path}: SHA-256 {got} does not match the frozen {SHA256}')
    print(f'{path}: OK')


if __name__ == '__main__':
    main()
