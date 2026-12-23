"""Read-only checks of the ladder evaluation's results.json. Flo's Lobster. See PROTOCOL.md.

Checks the input hashes, that the task set is exactly the frozen plan, that the thresholds are the
committed ones and pass their fail-closed checks (per language; French must be calibrated), that
development, evaluation and fresh passages share no text, and that every summary figure recomputes
from the task results.

  .venv/bin/python -I -B research/ladder/validate.py [research/ladder/results.json]
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def main(path):
    spec = importlib.util.spec_from_file_location('ladder_evaluate', HERE / 'evaluate.py')
    E = importlib.util.module_from_spec(spec)
    sys.modules['ladder_evaluate'] = E
    spec.loader.exec_module(E)
    doc = json.loads(Path(path).read_text())
    for rel, h in doc['sha256'].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == h, f'hash changed: {rel}'
    assert doc['environment']['python'] == '3.12.3' and doc['environment']['numpy'] == '2.4.6'
    plan_ids = sorted(E.task_id(t) for t in E.plan('eval'))
    assert sorted(doc['tasks']) == plan_ids, 'task set differs from the frozen plan'
    tau = E.load_thresholds()          # fails closed on unsafe thresholds
    assert doc['thresholds'] == tau, 'thresholds differ from thresholds.json'
    E.check_passages()                 # development, evaluation and fresh passages share no text
    code = E.code_fingerprint()
    for tid, r in doc['tasks'].items():
        assert E.task_id(r) == tid
        assert r['code'] == code, f'{tid}: made with other code'
        if r['kind'] == 'genuine':
            assert 0 <= r['token_accuracy'] <= 1 and r['stream_accuracy'] <= 1
        else:
            assert 'stream_accuracy' not in r
    again = json.loads(json.dumps(E.summarise(doc['tasks'], tau), sort_keys=True))
    assert again == doc['summary'], 'summary does not recompute from the task results'
    print(f"ladder: hashes, {len(plan_ids)} tasks, thresholds, passages and summary verified; "
          f"Step 2 gate {'passes' if doc['summary']['step2_gate'] else 'fails'}")


if __name__ == '__main__':
    if sys.version_info[:3] != (3, 12, 3) or sys.flags.optimize:
        raise SystemExit('Locked interpreter required, without -O')
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / 'results.json')
