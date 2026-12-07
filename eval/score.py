"""Score the engine against readers' corrections, at word-edit level.
usage: python3 score.py [--blocks] system_key.jsonl reader1.csv [reader2.csv]
An empty 'corrected_by_reader' cell counts as NOT READ. Write = in the cell for 'already correct'."""
import csv, difflib, json, sys, unicodedata
clean = lambda s: ' '.join(unicodedata.normalize('NFC', s).replace('ऱ्', 'र्‍').replace('‌', '').split())  # ZWNJ scored separately; ऱ् (U+0931) and र्+ZWJ are one glyph

BLOCKS = False   # --blocks restores the first method: adjacent edits merged into one block (understates both precision and recall)

def edits(src, tgt):
    a, b = clean(src).split(), clean(tgt).split()
    out = set()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': continue
        if op == 'replace' and i2 - i1 == j2 - j1 and not BLOCKS:      # one edit per word when the counts match
            out |= {(i1 + n, i1 + n + 1, b[j1 + n]) for n in range(i2 - i1)}
        else: out.add((i1, i2, ' '.join(b[j1:j2])))
    return out

def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else float('nan')
    r = tp / (tp + fn) if tp + fn else float('nan')
    f = 1.25 * p * r / (0.25 * p + r) if p == p and r == r and p + r else float('nan')
    return f'precision {p:.3f}  recall {r:.3f}  F0.5 {f:.3f}  (right {tp}, wrong {fp}, missed {fn})'

def read(path):
    out = {}
    for row in csv.DictReader(open(path, encoding='utf-8-sig')):
        c = row['corrected_by_reader'].strip()
        if c: out[int(row['id'])] = row['original'] if c == '=' else c
    return out

def main():
    global BLOCKS
    if '--blocks' in sys.argv: BLOCKS = True; sys.argv.remove('--blocks')
    key = {r['id']: r for r in map(json.loads, open(sys.argv[1], encoding='utf-8'))}
    readers = [read(p) for p in sys.argv[2:]]
    if not readers: sys.exit(__doc__)
    for n, ref in enumerate(readers, 1):
        print(f'\nReader {n}: {len(ref)}/{len(key)} sentences read')
        for stratum in ('changed', 'unchanged', None):
            tp = fp = fn = same = tot = 0
            for i, g in ref.items():
                k = key[i]
                if stratum and k['stratum'] != stratum: continue
                s, r = edits(k['original'], k['system']), edits(k['original'], g)
                tp += len(s & r); fp += len(s - r); fn += len(r - s)
                tot += 1; same += clean(k['original']) == clean(g)
            print(f"  {stratum or 'all (stratified sample, not corpus rate)':42s} {prf(tp, fp, fn)}")
        print(f'  baseline "change nothing": {same}/{tot} sentences already right; its recall is 0')
        by_rule = {}
        for i, g in ref.items():
            words = set(clean(g).split())
            for e in key[i]['events']:
                if e['action'] != 'apply' or e['rule'] == 'KP-R13': continue
                ok = all(w in words for w in clean(e['after']).split())
                c = by_rule.setdefault(e['rule'], [0, 0]); c[0] += ok; c[1] += 1
        print('  by rule, share of applied changes the reader also made (approximate):')
        for rule, (ok, t) in sorted(by_rule.items()): print(f'    {rule:9s} {ok}/{t}')
    if len(readers) == 2:
        a, b = readers; both = set(a) & set(b)
        sent = sum(clean(a[i]) == clean(b[i]) for i in both)
        inter = union = 0
        for i in both:
            x, y = edits(key[i]['original'], a[i]), edits(key[i]['original'], b[i])
            inter += len(x & y); union += len(x | y)
        print(f'\nAgreement on {len(both)} sentences: identical {sent}; shared edits {inter}/{union}')

if __name__ == '__main__': main()
