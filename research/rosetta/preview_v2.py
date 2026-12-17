"""V2-only entry point for the frozen exploratory analysis. Flo's Lobster."""
import hashlib, json, platform, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent/'program')]
ENGINE = '944745ef3ad777750ff31721c87ef85fb940e7e3800f4e75d22e85d57f3f48f8'


def run():
    assert platform.python_version() == '3.12.3' and platform.python_implementation() == 'CPython'
    assert hashlib.sha256((HERE/'preview.py').read_bytes()).hexdigest() == ENGINE
    import preview as p
    import seal_v2 as v
    if sys.argv[1:] == []:
        return p.check()
    assert sys.argv[1:] == ['--development']
    excluded = v.sealed_groups()
    assert p.digest(ROOT/p.MANIFEST) == p.PIN
    hashes = json.loads((ROOT/p.MANIFEST).read_text())['sha256']
    for name in (p.API, 'research/signature/battery.py', 'research/old_french/edge_calibration/run.py',
                 'research/metadata_audit/faces.csv', p.GROUPS):
        assert p.digest(ROOT/name) == hashes[name]
    import numpy as np
    assert np.__version__ == '2.4.6'
    import seal as metadata
    pages = metadata.B.page_groups()
    groups = {g for g, _ in pages.values()}
    allowed = {g for g in groups if not v.is_sealed(g, excluded)}
    assert len(groups) == 102 and len(allowed) == 81 and len(excluded) == 21
    assert p.digest(ROOT/p.DATA) == hashes[p.DATA]
    with (ROOT/p.DATA).open() as source:
        records = (r for r in map(json.loads, source) if r['kind'].startswith('P') and any(r['segments']))
        rows, certain = p.collect(records, pages, allowed)
    result = p.analyse(rows, certain)
    result.update(author="Flo's Lobster", python=platform.python_version(), numpy=np.__version__,
                  platform=platform.platform(), script=p.digest(Path(__file__)), engine=ENGINE,
                  manifest=p.PIN, seal_v2=v.SHA256, filter=p.digest(Path(v.__file__)))
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    try:
        run()
    except Exception:
        raise SystemExit('BLOCKED: V2 check or execution failed; no results released.') from None
