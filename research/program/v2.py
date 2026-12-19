"""Repository-tracked V2 holdout filter and legacy-path installer. Flo's Lobster.

New studies import `v2.sealed_groups()` and `v2.is_sealed()` directly (reading
`sealed_v2.json` from this directory without inspecting group IDs in prompts).
Completed studies from 17–19 December 2026 hash-pin `seal_v2.py`, which reads
`~/.local/share/voynich-sealed/v2/sealed.json` with mode 0600; run
`python -I -B research/program/v2.py --install` on a fresh machine so those
frozen runners work unchanged. See SEALED_V2.md.
"""
from pathlib import Path
import hashlib
import json
import os
import sys

REPO_SEAL = Path(__file__).resolve().with_name('sealed_v2.json')
SHA256 = 'c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508'


def _verify_bytes(raw: bytes) -> frozenset[str]:
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError('wrong V2 fingerprint')
    data = json.loads(raw)
    groups = frozenset(str(g) for g in data['sealed_folio_groups'])
    if data.get('version') != 2 or len(groups) != 21:
        raise ValueError('invalid V2 payload')
    return groups


def sealed_groups(path: Path = REPO_SEAL) -> frozenset[str]:
    if path.is_symlink():
        raise ValueError('refusing symlinked V2 file')
    return _verify_bytes(path.read_bytes())


def is_sealed(group: object, sealed: frozenset[str]) -> bool:
    return str(group) in sealed


def install_legacy_primary(home: Path | None = None) -> Path:
    raw = REPO_SEAL.read_bytes()
    _verify_bytes(raw)
    root = (Path.home() if home is None else home) / '.local/share/voynich-sealed/v2'
    target = root / 'sealed.json'
    if root.exists() and root.is_symlink():
        raise ValueError('unsafe symlinked V2 directory')
    root.mkdir(parents=True, exist_ok=True)
    os.chmod(root, 0o700)
    if target.exists():
        if target.is_symlink():
            raise ValueError('unsafe symlinked V2 target')
        if hashlib.sha256(target.read_bytes()).hexdigest() != SHA256:
            raise ValueError('existing V2 target has unexpected hash; refusing overwrite')
        os.chmod(target, 0o600)
        return target
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, raw)
    finally:
        os.close(fd)
    return target


if __name__ == '__main__':
    if not __debug__ or sys.version_info[:3] != (3, 12, 3):
        raise SystemExit('Locked CPython 3.12.3 environment required')
    args = sys.argv[1:]
    if args == []:
        g = sealed_groups()
        print(f'V2 tracked split verified: {len(g)} held-out folio groups, SHA-256 {SHA256}')
    elif args == ['--install']:
        dst = install_legacy_primary()
        g = sealed_groups(dst)
        print(f'V2 legacy primary verified at {dst} ({len(g)} groups, mode 0600)')
    else:
        raise SystemExit('Usage: python -I -B research/program/v2.py [--install]')
