#!/usr/bin/env python3
"""Validate the bounded metadata audit without running prior experiments."""
import ast
import collections as C
import csv
import json
from pathlib import Path
import runpy
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research/metadata_audit'
SCRIPT = ROOT / 'research/audit_metadata.py'

def main():
    ast.parse(SCRIPT.read_text())
    m = runpy.run_path(str(SCRIPT))
    fixture = ['<f1r> <! $I=H $Q=A $H=1 $H=2>', '#   Hand: ? (Currier)',
               '<f1r.1,@P0;H> [not inspected]']
    pages, counts = m['parse'](fixture)
    assert m['resolve'](pages['f1r']['attributes']['H']) == 'CONFLICT[1|2]'
    assert m['resolve']([]) == 'UNKNOWN' and counts['H'] == 1
    assert '[not inspected]' not in json.dumps(pages)
    summary = json.loads((OUT / 'summary.json').read_text())
    rows = list(csv.DictReader((OUT / 'faces.csv').open()))
    # Independent prefix split rather than the audit's locator regex.
    locators = []
    for line in (ROOT / 'resources/LSI_ivtff_0d.txt').read_text().splitlines():
        prefix = line.partition('>')[0]
        if prefix.startswith('<') and prefix.endswith(';H'):
            locators.append(prefix[1:].split('.')[0])
    assert len(locators) == 5216 and len(set(locators)) == 225
    assert {r['page']: int(r['h_records']) for r in rows} == dict(C.Counter(locators))
    assert sum(r['hand'] != 'UNKNOWN' for r in rows) == 159
    for path in OUT.glob('class_by_*.csv'):
        assert sum(int(x['faces']) for x in csv.DictReader(path.open())) == 225
    for path in OUT.glob('*.json'):
        json.loads(path.read_text())
    evidence = json.loads((OUT / 'metadata_evidence.json').read_text())
    allowed = {'page', 'headers', 'attributes', 'comments', 'kinds', 'markers', 'h_source_lines'}
    assert all(set(p) == allowed for p in evidence.values())
    before = {str(p.relative_to(ROOT)): m['sha'](p) for p in OUT.iterdir()
              if p.is_file() and p.name != 'validation.json'}
    subprocess.run(['python3', str(SCRIPT)], check=True, stdout=subprocess.DEVNULL)
    after = {p: m['sha'](ROOT / p) for p in before}
    assert before == after
    validation = {'date': '2026-12-06', 'syntax': 'passed',
                  'independent_locator_counts': 'passed', 'parser_unknown_conflict_checks': 'passed',
                  'crosstab_totals': 'passed', 'metadata_only_evidence': 'passed',
                  'deterministic_rerun': 'passed',
                  'all_five_source_hashes_match': all(v['expected'] == m['sha'](ROOT / p)
                      for p, v in summary['source_integrity'].items()),
                  'artifact_sha256': after,
                  'script_sha256': m['sha'](SCRIPT)}
    assert validation['all_five_source_hashes_match']
    (OUT / 'validation.json').write_text(json.dumps(validation, indent=2, sort_keys=True) + '\n')
    print('Passed: counts, missing/conflicting values, crosstab totals, metadata-only evidence, deterministic rerun, five source hashes.')

if __name__ == '__main__':
    main()
