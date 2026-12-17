"""Prospective exclusion V2 only. Flo's Lobster. See SEALED_V2.md."""
from pathlib import Path
import hashlib, json

PRIMARY = Path.home()/'.local/share/voynich-sealed/v2/sealed.json'
BACKUP = Path.home()/'backups/voynich-sealed/v2/sealed.json'
SHA256 = 'c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508'  # pinned once before scoring


def sealed_groups(path=PRIMARY):
    if path not in (PRIMARY, BACKUP) or path.is_symlink() or path.stat().st_mode & 0o077:
        raise ValueError('unsafe seal location')
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError('wrong V2 fingerprint')
    data = json.loads(raw)
    groups = frozenset(data['sealed_folio_groups'])
    if data['version'] != 2 or len(groups) != 21:
        raise ValueError('invalid V2')
    return groups


def is_sealed(group, sealed):
    return str(group) in sealed
