"""Gold-sheet audit: map a completed reader sheet to system_key.jsonl by `original`, re-run the current
engine, and write (a) an id-mapped sheet for eval/score.py, (b) a key refreshed with today's output,
(c) a per-sentence diff report that separates orthographic edits from out-of-scope ones.
usage: python3 eval/audit_gold.py READER.csv OUT_DIR"""
import csv, difflib, json, os, re, sys, unicodedata
from typing import Dict, List, Tuple
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from kpnorm import Rules, normalize  # noqa: E402

nfc = lambda s: unicodedata.normalize('NFC', s)
norm = lambda s: ' '.join(nfc(s).replace('ऱ्', 'र्\u200d').replace('\u200c', '').split())   # ऱ् and र्+ZWJ are one glyph
PUNCT = re.compile(r'[।?!,.;:\'"’‘“”\-–—()]')

def edit_class(a: str, b: str) -> str:
    """Classify one reader replacement a -> b: punct, lexical (a different word), or orthographic (same word, other spelling)."""
    if PUNCT.sub('', a) == PUNCT.sub('', b): return 'punct'
    if not a or not b: return 'lexical'
    skel = lambda w: re.sub('[ािीुूृेैोौंँः्ॉ‌‍]', '', PUNCT.sub('', w))   # skeleton without signs
    r = difflib.SequenceMatcher(None, skel(a), skel(b)).ratio()
    return 'orthographic' if r >= 0.7 else 'lexical'

def diffs(src: str, tgt: str) -> List[Tuple[str, str, str]]:
    a, b = norm(src).split(), norm(tgt).split()
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': continue
        if op == 'replace' and i2 - i1 == j2 - j1:                       # one edit per word when the counts match
            out += [(a[i1 + n], b[j1 + n], edit_class(a[i1 + n], b[j1 + n])) for n in range(i2 - i1)]
            continue
        x, y = ' '.join(a[i1:i2]), ' '.join(b[j1:j2])
        out.append((x, y, edit_class(x, y) if x and y else ('punct' if PUNCT.sub('', x + y) == '' else 'lexical')))
    return out

def main() -> None:
    reader, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    key = [json.loads(l) for l in open(os.path.join(HERE, 'system_key.jsonl'), encoding='utf-8')]
    by_orig: Dict[str, dict] = {nfc(k['original']).strip(): k for k in key}
    rules = Rules(os.path.join(HERE, '..', 'rules'))
    rows = list(csv.DictReader(open(reader, encoding='utf-8-sig')))
    miss = [r['original'] for r in rows if nfc(r['original']).strip() not in by_orig]
    assert not miss, f'{len(miss)} sheet rows not in system_key: {miss[:3]}'
    with open(os.path.join(out, 'reader_sheet_completed.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['id', 'original', 'corrected_by_reader', 'unsure_or_notes'])
        for r in rows: w.writerow([by_orig[nfc(r['original']).strip()]['id'], r['original'], r['corrected_by_reader'], r['unsure_or_notes']])
    now, report = [], []
    for k in key:
        o, recs = normalize(rules, k['original'])
        now.append(dict(k, system=o.rstrip('\n'), events=[e for r in recs for e in r['events']]))
    with open(os.path.join(out, 'system_key_now.jsonl'), 'w', encoding='utf-8') as f:
        for k in now: f.write(json.dumps(k, ensure_ascii=False) + '\n')
    nowmap = {k['id']: k for k in now}
    for r in rows:
        k = by_orig[nfc(r['original']).strip()]; g = r['corrected_by_reader'].strip()
        if not g: continue
        gold = r['original'] if g == '=' else g
        sysnow = nowmap[k['id']]['system']
        report.append({'id': k['id'], 'stratum': k['stratum'], 'original': r['original'], 'system': sysnow, 'reader': gold,
                       'note': r['unsure_or_notes'].strip(),
                       'reader_edits': diffs(r['original'], gold), 'system_edits': diffs(r['original'], sysnow),
                       'events': [(e['rule'], e['action'], e['before'], e['after']) for e in nowmap[k['id']]['events']],
                       'system_changed_since_key': norm(k['system']) != norm(sysnow)})
    json.dump(report, open(os.path.join(out, 'gold_diff.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'rows {len(rows)}, read {len(report)}, system output changed since the key was made: {sum(x["system_changed_since_key"] for x in report)}')

if __name__ == '__main__': main()
