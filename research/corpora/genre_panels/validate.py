"""Read-only check: rebuilding the panels reproduces audit.json. Flo's Lobster."""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    spec = importlib.util.spec_from_file_location('genre_panels', HERE / 'panels.py')
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    want = json.loads((HERE / 'audit.json').read_text())
    got = json.loads(json.dumps(P.audit(), ensure_ascii=False, sort_keys=True))
    assert got == want, 'rebuild differs from audit.json'
    for lang, p in want['panels'].items():
        assert len({w['id'] for w in p['works']}) == len(p['works'])
    print('genre_panels: rebuild matches audit.json')


if __name__ == '__main__':
    if sys.version_info[:3] != (3, 12, 3):
        raise SystemExit('Locked interpreter required')
    main()
