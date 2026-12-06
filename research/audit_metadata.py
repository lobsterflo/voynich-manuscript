#!/usr/bin/env python3
"""Metadata-only archive audit; stdlib. Run from any directory. No text bodies retained.
Writes only research/metadata_audit; never imports/re-runs phase1/phase2 analyses.
"""
from pathlib import Path
import collections as C
import csv
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research/metadata_audit'
SOURCE = ROOT / 'resources/LSI_ivtff_0d.txt'
UNKNOWN = 'UNKNOWN'
FIELDS = {'I': 'illustration', 'H': 'hand', 'Q': 'quire', 'P': 'panel_in_quire', 'L': 'currier_language'}
COMMENT_KEYS = {'Page', 'Folio', 'Panels', 'Bifolio', 'Quire', 'Language', 'Hand', 'Subsets'}

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def parse(lines):
    pages = {}
    current = None
    seen = set()
    all_records = C.Counter()
    for number, line in enumerate(lines, 1):
        # Partition first: the transcription body is neither inspected nor saved.
        prefix, sep, remainder = line.partition('>')
        head = re.fullmatch(r'(?:##\s*)?<(f[^.,;<>]+)', prefix)
        if sep and head:
            current = head[1]
            p = pages.setdefault(current, {'page': current, 'headers': [], 'attributes': {}, 'comments': {},
                                          'kinds': C.Counter(), 'markers': C.Counter(), 'h_source_lines': []})
            p['headers'].append(number)
            for k, v in re.findall(r'\$([A-Z])=([^\s>}]+)', remainder):
                p['attributes'].setdefault(k, []).append({'value': v, 'source_line': number})
            continue
        loc = re.fullmatch(r'<(f[^.,;<>]+)\.(\d+[a-z]?),([@+*=&~]?)([^;<>]+);([A-Z])', prefix)
        if sep and loc:
            page, row, marker, kind, transcriber = loc.groups()
            all_records[transcriber] += 1
            if transcriber == 'H':
                assert page in pages, ('H record without page header', number)
                key = (page, row, kind)
                assert key not in seen, ('duplicate H locus', key)
                seen.add(key)
                p = pages[page]
                p['kinds'][kind] += 1
                p['markers'][marker] += 1
                p['h_source_lines'].append(number)
            continue
        # Any H-coded data row must have matched; fail rather than silently omit.
        assert not (line.startswith('<') and prefix.endswith(';H')), ('unparsed H locator', number)
        comment = re.fullmatch(r'#\s+([A-Za-z]+):\s*(.*)', line)
        if current and comment and comment[1] in COMMENT_KEYS:
            pages[current]['comments'].setdefault(comment[1], []).append({'value': comment[2], 'source_line': number})
    return pages, all_records

def values(items):
    return sorted({x['value'] for x in items})

def resolve(items):
    vals = values(items)
    if not vals or vals == ['?']:
        return UNKNOWN
    if len(vals) != 1:
        return 'CONFLICT[' + '|'.join(vals) + ']'
    return vals[0]

def table(rows, a, b):
    counts = C.Counter((r[a], r[b]) for r in rows)
    return [{'row': x, 'column': y, 'faces': n} for (x, y), n in sorted(counts.items())]

def csv_write(name, rows, fields):
    with (OUT / name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def write_report(summary, rows):
    def pivot(field):
        entries = summary['crosstabs'][field]
        cols = sorted({x['column'] for x in entries})
        cells = {(x['row'], x['column']): x['faces'] for x in entries}
        classes = sorted({r['illustration'] for r in rows})
        return '\n'.join(['| Class | ' + ' | '.join(cols) + ' |',
                          '|---|' + '---:|' * len(cols)] +
                         ['| ' + c + ' | ' + ' | '.join(str(cells.get((c, col), 0)) for col in cols) + ' |' for c in classes])
    text = """# Archive metadata audit

2026-12-06. Authorship/provenance: Flo's Lobster.

**Decision:** this archive supports a few narrow descriptive matches, not a fully adjusted eight-class comparison. All-class leave-one-quire-out evaluation fails class support. Proceed with a stratified scan reliability pilot, explicitly separating coverage from matched attribution; obtain independent hand/layout evidence before claiming section effects.

## Units and verified fields

Metadata-only scan: **225 H-bearing logical face/page locators, 5,216 H records, 102 physical folio numbers** in Panels comments. There are 227 page headers; f116v and fRos have no H records. fRos is a separate rosette locator, not an ordinary numbered face. No record bodies are retained or scored.

Source schema: archive lines 230–242 and 506–549 define `$I` illustration, `$Q` quire letter, `$P` panel/page within quire, `$L` Currier language, `$H` **Currier hand**, and miscellaneous `$X`. Observed header keys: I/Q/P (227 each), L (197), H (160), X (24); no independent layout or foldout flag. These historical hand labels are not a modern independent palaeographic attribution. H as transcriber code is distinct from `$H` hand and illustration H (herbal).

| H-face field | Present/usable | Unknown or qualified |
|---|---:|---:|
| Illustration I | 225 | 0 |
| Quire Q | 225 (18 codes) | 0 |
| Panel-in-quire P | 225 | 0 |
| Hand H in header | 159 | 66 omitted |
| Currier language L | 196 | 29 omitted |
| Locator kind(s) | 225 | 0; proxy for layout |
| Panels / Folio / Bifolio comments | 225 each | 0; inherited descriptions |

Header absence stays UNKNOWN. Commentary supplies hand 2 and language B on **f57v**, where headers omit both; **f100r/v** say hand **4?**, also omitted in headers. These four field discrepancies remain explicit; they are omission/qualification differences, not two incompatible asserted hand values. Strict hand strata leave 64 unknown and 2 qualified, retaining 159 usable header labels. No conflicting repeated header assignments were found; the parser preserves all values and emits CONFLICT if found.

`Subsets` also preserves Rene versus Stolfi section descriptions: f1r/f66r/f85r1 have T versus unk; f86v5 has C versus unk. Archive lines 522–527 warn of section assignments by adjacency and astronomical/cosmological classification differences. Thus full I coverage is not full independent illustration certainty. No external UNITS file exists in local resources; its documented fields must not be mistaken for an available table.

## Cross-tabs (counts of H logical faces)

Illustration codes: A astronomical, B biological, C cosmological, H herbal, P pharmaceutical, S stars, T text, Z zodiac. UNKNOWN is a retained category.

### Illustration × header hand

""" + pivot('hand') + """

### Illustration × quire

""" + pivot('quire') + """

### Illustration × locator layout family

""" + pivot('layout_family') + """

Layout families are the first character of observed kind codes (P/L/C/R); full signatures retain P0, Pt, Pc, Pr, Pb, etc. They are operational archive strata, not independently checked visual layouts. A shared P0 does not guarantee similar spacing, drawings, paragraph boundaries or label attachment. Detailed language, exact-kind-signature and panel-scope cross-tabs are companion CSVs.

## What can be matched?

Requiring known header hand, same quire and same whole-face family signature yields just two cross-class strata: hand1/quireA/P has H15:T1, and hand3/quireN/P has C3:T1. Requiring identical full kind signatures leaves **f1r vs f8r only** (T1:H1, P0|Pt). Adding panel scope cannot increase that overlap. Both small comparisons involve inherited T classifications, and f1r is already familiar.

Restricting to shared **P0 records** rather than identical whole-face layouts adds hand4/quireO, **H2:P2**: f87r/v versus f88r/v, only two physical folios. It also permits hand3/quireN C4:T1, and hand1/quireA H15:T1. Other shared kinds and exact member lists are in summary.json. These are exploratory local comparisons, not replicated eight-class attribution; restricting kind discards other content and does not control whole-face layout. The N group occupies only folios85–86. No fully hand/quire/layout-matched class contrast repeats across multiple quires here.

Hand-only overlap (e.g. H/B in hand2 or H/P in hand4) is insufficient: B is entirely quireM, and P's known-hand subset is quireO. All A8 and Z12 faces lack header hands; all S faces are confined to quireT, with 15 unknown, X6, Y2. Missing hands cannot be treated as a shared scribe.

## Leave-one-quire-out feasibility

A occurs only in quireI, B only M, S only T: holding out those quires removes the corresponding class entirely from training. No holdout quire contains all eight classes. Other support: C in H/I/J/N, H in A–H/O/Q, P in O/S, T in A/H/N, Z in J/K/L. summary.json lists each fold's test counts and absent classes.

A pooled all-eight-class LOQO score would mix unlearnable classes with folds lacking most classes. For a narrower **H/P comparison**, P occurs in O/S but H is absent from S. Holding out O therefore leaves no two-class test contrast in S; S also has no known P hands. A C/T comparison has both classes in H/N, but available hand labels and layouts differ. Such restricted folds may describe transfer with explicit support restrictions, not separate illustration from hand/layout. Per-class presence in multiple quires is necessary, not sufficient, for a defensible controlled design. With strict matching, there is no replicated cross-quire contrast to hold out.

## Unit caveats and next experiment

**214 single-panel and 11 multi-panel logical faces** refer to 236 panel identifiers in total; 42 locators have numeric side suffixes. A suffix is not a complete foldout flag: f101r/v have no suffix yet each spans two panels. Panels comments expose grouping (including the no-H fRos spanning parts of folios85/86), not crop coordinates or a verified PDF/image mapping. `$P` is an identifier within a quire, not a layout class or a panel count. Source lines 656–660 explicitly allow logical pages spanning panels. Do not equate 225 locators, physical sides, PDF pages or independent documents. Opposite sides, shared folios, bifolios and multi-panel groups are dependent; a repeated row or alternate transcription is not another face.

The checkpoint12 target of 24 fresh faces across ≥6 quires and all8 classes is possible as broad coverage (freshness and scan mapping still require checking), **not as a balanced hand/quire/layout-controlled study**. Keep the four-face calibration separate; explicitly label unmatched A/Z and uncertain hands. Select and verify continuous prose windows and separately mapped labels using independent visual layout annotation. The O H/P pair is a possible local pilot stratum after checking prior exposure, not a held-out quire validation set. Do not promise eight-class attribution, infer missing hands from language/section, or use labels assigned by adjacency as semantic ground truth.

Reproduce: `python3 research/audit_metadata.py`; validate with `python3 research/validate_metadata.py` (counts, parser edge cases, cross-tab totals, deterministic rerun and source hashes; results in validation.json). `faces.csv` is the metadata inventory; `metadata_evidence.json` retains raw metadata alternatives and source-line references only; `summary.json` includes all cross-tabs, strict matches, shared-kind matches, missingness and fold support. All five saved source-manifest hashes are checked before parsing. No model fitting, semantic inference, web access or phase1/phase2 outcome recomputation.
"""
    (OUT / 'REPORT.md').write_text(text)

def main():
    OUT.mkdir(exist_ok=True)
    manifest = json.loads((ROOT / 'research/results/source_manifest.json').read_text())
    integrity = {p: {'expected': v['sha256'], 'actual': sha(ROOT / p),
                     'bytes': (ROOT / p).stat().st_size} for p, v in manifest.items()}
    assert all(v['actual'] == v['expected'] and v['bytes'] == manifest[p]['bytes'] for p, v in integrity.items())
    pages, records = parse(SOURCE.read_text().splitlines())
    rows = []
    discrepancies = []
    for page, p in pages.items():
        if not p['h_source_lines']:
            continue
        r = {'page': page}
        for k, name in FIELDS.items():
            r[name] = resolve(p['attributes'].get(k, []))
        # Commentary qualifies rather than silently replacing compact header values.
        for ck, field in [('Hand', 'hand'), ('Language', 'currier_language'), ('Quire', 'quire')]:
            observed = values(p['comments'].get(ck, []))
            codes = sorted({x.split()[0] for x in observed if x.split()})
            r[field + '_comment'] = '|'.join(codes) or UNKNOWN
            if codes and (len(codes) != 1 or (UNKNOWN if codes[0] == '?' else codes[0]) != r[field]):
                discrepancies.append({'page': page, 'field': field, 'header': r[field], 'comment': codes})
            if codes and (len(codes) != 1 or '?' in codes[0] or (codes[0] != r[field] and r[field] != UNKNOWN)):
                r[field + '_strict'] = UNKNOWN if codes == ['?'] else 'QUALIFIED[' + r[field] + ';' + '|'.join(codes) + ']'
            else:
                r[field + '_strict'] = r[field]
        for ck, name in [('Panels', 'panels'), ('Folio', 'folio_comment'), ('Bifolio', 'bifolio'), ('Subsets', 'subsets')]:
            r[name] = resolve(p['comments'].get(ck, []))
        panel_ids = re.findall(r'f\d+[rv]\d*', r['panels'])
        r['panel_count'] = len(set(panel_ids))
        r['physical_folios'] = '|'.join(sorted(set(re.findall(r'f\d+', r['panels'])))) or UNKNOWN
        # These are operational layout strata, NOT independent visual annotations.
        r['layout_signature'] = '|'.join(sorted(p['kinds'])) or UNKNOWN
        r['layout_family'] = '|'.join(sorted({k[0] for k in p['kinds']})) or UNKNOWN
        r['panel_scope'] = 'multi_panel' if r['panel_count'] > 1 else 'single_panel' if r['panel_count'] == 1 else UNKNOWN
        r['suffix'] = re.search(r'[rv](\d+)$', page)[1] if re.search(r'[rv](\d+)$', page) else ''
        r['h_records'] = sum(p['kinds'].values())
        rows.append(r)
    assert sum(r['h_records'] for r in rows) == records['H'] == 5216
    assert len(rows) == 225
    fields = list(rows[0])
    csv_write('faces.csv', rows, fields)
    tables = {}
    for field in ['hand', 'hand_strict', 'quire', 'currier_language', 'layout_family', 'layout_signature', 'panel_scope']:
        tables[field] = table(rows, 'illustration', field)
        csv_write('class_by_' + field + '.csv', tables[field], ['row', 'column', 'faces'])
        assert sum(x['faces'] for x in tables[field]) == len(rows)
    # Exact stratum overlap: exclude unknown/qualified/conflicting controls, never match missing hands.
    strata = []
    for layout in ['layout_family', 'layout_signature']:
        groups = C.defaultdict(list)
        for r in rows:
            if r['hand_strict'] not in {'1','2','3','4','5','X','Y'} or r['quire'] == UNKNOWN:
                continue
            groups[(r['hand_strict'], r['quire'], r[layout])].append(r)
        for (hand, quire, lay), group in sorted(groups.items()):
            counts = dict(sorted(C.Counter(x['illustration'] for x in group).items()))
            if len(counts) > 1:
                strata.append({'layout_definition': layout, 'hand': hand, 'quire': quire, 'layout': lay,
                               'class_counts': counts, 'pages': [x['page'] for x in group],
                               'physical_folios': sorted({f for x in group for f in x['physical_folios'].split('|')})})
    # A weaker but useful alternative: compare only a shared locator kind inside faces.
    kind_strata = []
    groups = C.defaultdict(list)
    for r in rows:
        if r['hand_strict'] not in {'1','2','3','4','5','X','Y'}:
            continue
        for kind in pages[r['page']]['kinds']:
            groups[(r['hand_strict'], r['quire'], kind)].append(r)
    for (hand, quire, kind), group in sorted(groups.items()):
        counts = dict(sorted(C.Counter(x['illustration'] for x in group).items()))
        if len(counts) > 1:
            kind_strata.append({'hand': hand, 'quire': quire, 'kind': kind,
                                'class_counts': counts, 'pages': [x['page'] for x in group]})
    classes = sorted({r['illustration'] for r in rows})
    support = {c: sorted({r['quire'] for r in rows if r['illustration'] == c}) for c in classes}
    loqo = []
    for q in sorted({r['quire'] for r in rows}):
        test = C.Counter(r['illustration'] for r in rows if r['quire'] == q)
        train = C.Counter(r['illustration'] for r in rows if r['quire'] != q)
        loqo.append({'held_out_quire': q, 'test_faces': dict(sorted(test.items())),
                     'test_classes_absent_from_training': sorted(set(test)-set(train)),
                     'classes_absent_from_test': sorted(set(classes)-set(test))})
    missing = {f: {'unknown': sum(r[f] == UNKNOWN for r in rows),
                   'qualified_or_conflicting': sum(r[f].startswith(('QUALIFIED[', 'CONFLICT[')) for r in rows),
                   'counts': dict(sorted(C.Counter(r[f] for r in rows).items()))}
               for f in ['illustration','hand','hand_strict','quire','panel_in_quire','currier_language','layout_family','panel_scope']}
    summary = {'unit': 'H-bearing archive logical page/face locator; not an independent physical panel',
               'h_records': records['H'], 'h_faces': len(rows), 'all_page_headers': len(pages),
               'no_H_pages': sorted(set(pages)-{r['page'] for r in rows}),
               'physical_folios_in_panel_comments': len({f for r in rows for f in r['physical_folios'].split('|')}),
               'header_fields': dict(C.Counter(k for p in pages.values() for k in p['attributes'])),
               'missingness': missing, 'header_comment_discrepancies': discrepancies,
               'class_quire_support': support, 'matched_strata': strata, 'shared_kind_strata': kind_strata, 'leave_one_quire_out': loqo,
               'crosstabs': tables, 'source_integrity': integrity}
    write_report(summary, rows)
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    # Metadata-only evidence includes exact raw field alternatives and their source locations.
    (OUT / 'metadata_evidence.json').write_text(json.dumps(pages, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'h_faces': len(rows), 'h_records': records['H'], 'known_header_hand': len(rows)-missing['hand']['unknown'], 'matched_face_strata': len(strata), 'shared_kind_strata': kind_strata, 'source_hashes_match': True}, indent=2))

if __name__ == '__main__':
    main()
