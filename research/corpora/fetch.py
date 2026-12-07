#!/usr/bin/env python3
"""Download the raw comparison corpora into a cache directory OUTSIDE the repository and
verify them against the publishers' MD5 checksums (Zenodo). Raw files are never committed;
prepare.py turns them into the committed words.json.gz/audit.json.

  uv run python -I -B research/corpora/fetch.py --raw-dir ~/.cache/voynich-corpora [names...]

Italian Wikisource has its own fetcher in italian_wikisource/. Flo's Lobster"""
import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

Z = 'https://zenodo.org/records/{}/files/{}?download=1'
COMETA = ['Additional_10323', 'Additional_21218', 'Arsenal_6355', 'BmC-34', 'BmT-2884', 'Français_1049',
          'Français_13503', 'Français_13504', 'Français_13509', 'Français_2232', 'Français_25425', 'Harley_3041',
          'Harley_7403', 'Latin_901', 'NAF_11151', 'NAF_11180', 'NAF_6195']
COMETA_MD5 = ['895a1a4dc52d01870e7e92e52ec2d57c', '99a11208048286468713969e59ca4b79', '593ad0c05a157a4ff7569baa6fb1cf7e',
              'e2b45e3da69371a647d6ac6a5764abe3', '7423b3d5f0705d75a1fbdce53bad6212', 'fb03fd17ac0481a585847bcb34c82915',
              '9bf4d6e3143a62bdaafee39456b70425', 'a89e4eed8a1afe92a0783f127bc652a6', '9ff592402285dedf687ff59905d63fe2',
              'dc6ee4f419d0438e52598fff59b1d252', '26b92d000ed70759d2aa46346c0a5f7d', '0aae6e248a32b0e39fc74a26603a2f21',
              'e6afeb5079a0118b730255bdc6ae3a0e', 'f3471f35da840944aa1f96b9b9642316', 'f08f2a22cd2c3e54293f91b55fbf2a08',
              '053715f7a86ae0183dbfa07929ce9669', '45e750170abcb5ba122a8b774d85a1dd']
SOURCES = {
    'latin_alc': [(Z.format(21065898, 'alcorpus_0.4.0.zip'), 'alcorpus_0.4.0.zip', '154dcdaa41d68fbe933699773bc50d91')],
    'german_ref': [(Z.format(5793616, 'ReF-v1.0.2.tar.gz'), 'ReF-v1.0.2.tar.gz', '65673554d1edd6ea1299d8a185cfd48e')],
    'german_rem': [(Z.format(13982324, 'ReM-v2.1_tei.zip'), 'ReM-v2.1_tei.zip', 'c57828a32f2634f3c5e72c3009e958a2')],
    'occitan_cometa': [(Z.format(15300719, f'{n}.txt'), f'{n}.txt', m) for n, m in zip(COMETA, COMETA_MD5)],
}


def md5(p):
    h = hashlib.md5()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    ap.add_argument('names', nargs='*', default=sorted(SOURCES))
    args = ap.parse_args()
    root = args.raw_dir.expanduser().resolve()
    repo = Path(__file__).resolve().parents[2]
    assert repo not in root.parents and root != repo, 'raw directory must be outside the repository'
    ok = True
    for name in args.names:
        d = root / name
        d.mkdir(parents=True, exist_ok=True)
        for url, fn, want in SOURCES[name]:
            p = d / fn
            if not (p.exists() and md5(p) == want):
                print('downloading', name, fn, flush=True)
                req = urllib.request.Request(url, headers={'User-Agent': 'corpus-fetch/0.1 (research script)'})
                with urllib.request.urlopen(req) as r, (d / (fn + '.part')).open('wb') as f:
                    for b in iter(lambda: r.read(1 << 20), b''):
                        f.write(b)
                (d / (fn + '.part')).replace(p)
            good = md5(p) == want
            ok &= good
            print(f"{name}/{fn}: {'OK' if good else 'MD5 MISMATCH'}")
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
