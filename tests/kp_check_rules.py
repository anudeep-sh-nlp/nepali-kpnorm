"""Check rule files and score the old normalizer against them.
usage: python3 kp_check_rules.py old_code_dir dictionary.json rules.yaml [rules.yaml ...]"""
import sys, json, re, unicodedata, yaml
code_dir, dict_path, *rule_paths = sys.argv[1:]
ZWNJ = '‌'
nfc = lambda s: unicodedata.normalize('NFC', s)
strip = lambda s: s.replace(ZWNJ, '')
d = json.load(open(dict_path, encoding='utf-8'))
if isinstance(d, dict): d = next((v for v in d.values() if isinstance(v, list)), list(d.values()))
heads = {strip(nfc(e['word'])) for e in d if isinstance(e, dict) and 'word' in e}
sys.path.insert(0, code_dir)
from orthography.kalebung import KalebungNormalizer
normalizer = KalebungNormalizer()
def run(w):
    out = normalizer.normalize_sentence(w)
    return nfc((out[0] if isinstance(out, tuple) else out).strip())

all_keep, all_wrong = set(), set()
all_patterns = [p for path in rule_paths for r in yaml.safe_load(open(path, encoding='utf-8'))['rules'] for p in r.get('patterns', [])]
every_protected = set()
for path in rule_paths:
    def collect(r):
        for q in r.get('parts', []): collect(q)
        for g in r.get('must_not_change', []): every_protected.update(nfc(w) for w in g['words'])
        for c in r.get('corrections', []):
            for x in (c['right'] if isinstance(c['right'], list) else [c['right']]): every_protected.add(strip(nfc(x)))
    for r in yaml.safe_load(open(path, encoding='utf-8'))['rules']: collect(r)
for path in rule_paths:
    spec = yaml.safe_load(open(path, encoding='utf-8'))
    keep, fixes, lex = {}, [], []
    def walk(r):
        for p in r.get('parts', []): walk(p)
        for g in r.get('must_not_change', []):
            for w in g['words']: keep.setdefault(nfc(w), r['id'])
        for c in r.get('corrections', []):
            right = c['right'] if isinstance(c['right'], list) else [c['right']]
            fixes.append((r['id'], nfc(c['wrong']), [nfc(x) for x in right], c['evidence'], c.get('action', r.get('action'))))
        for g in r.get('book_lexicon', []): lex.extend(nfc(w) for w in g['words'])
    for r in spec['rules']: walk(r)
    problems = []
    for rid, w, right, ev, act in fixes:
        if w in right: problems.append(f'{rid}: wrong equals right {w}')
        if act not in ('apply', 'suggest', 'abstain', 'context'): problems.append(f'{rid}: bad action {w}')
        for x in right:
            if rid in ('KP-R05', 'KP-R06.3') and re.search('[ञणशष]|ज्ञ', x): problems.append(f'{rid}: forbidden letter {x}')
            if rid == 'KP-R08' and re.search('[ऊू]', x): problems.append(f'{rid}: long u {x}')
            if rid == 'KP-R13' and (ZWNJ not in x or strip(x) != w): problems.append(f'{rid}: not a pure joiner change {w}')
    for rid, w, *_ in fixes:
        if w in keep or w in lex: problems.append(f'listed both wrong and correct: {w}')
    for w, rid in keep.items():
        if rid in ('KP-R05', 'KP-R06.3') and re.search('[ञणशषं]|ज्ञ', w): problems.append(f'{rid}: forbidden letter {w}')
        if rid == 'KP-R06.1' and 'ं' in w: problems.append(f'{rid}: anusvara {w}')
    for r in spec['rules']:
        pats = r.get('patterns', [])
        def pat(w, only=('apply', 'suggest')):
            for p in pats:
                if p['action'] in only and re.search(p['regex'], w): return re.sub(p['regex'], p['replace'], w)
            return w
        for t in r.get('pattern_tests', []):
            if pat(nfc(t['in'])) != nfc(t['out']) or pat(nfc(t['out'])) != nfc(t['out']):
                problems.append(f"pattern test failed {t}")
        if r.get('lexicon_rule'):
            cb = [w for w in heads if 'ँ' in w]
            both = sorted(w for w in cb if w.replace('ँ', 'ं') in heads)
            print(f"\n{r['lexicon_rule']['id']}: chandrabindu headwords {len(cb)}, of which the anusvara form is also a headword {len(both)} {both}")
    all_keep |= set(keep); all_wrong |= {f[1] for f in fixes if f[0] != 'KP-R13'}
    applied = [f for f in fixes if f[4] == 'apply']
    targets = {strip(x) for f in fixes for x in f[2]}
    broken = [(w, run(w)) for w in keep if strip(run(w)) != w]
    print(f'\n== {path.split("/")[-1]}')
    print('corrections', len(fixes), '| stated', sum(f[3]=='stated' for f in fixes), '| derived', sum(f[3]=='derived' for f in fixes))
    print('apply', len(applied), '| suggest', sum(f[4]=='suggest' for f in fixes), '| context', sum(f[4]=='context' for f in fixes), '| must-not-change', len(keep), '| book lexicon', len(set(lex)))
    print('problems:', problems or 'none')
    print('targets not dictionary headwords:', sorted(targets - heads))
    print('wrong forms that are headwords:', sorted({f[1] for f in fixes if f[0] != 'KP-R13'} & heads))
    print(f'old code, apply rows fixed: {sum(run(f[1]) in f[2] for f in applied)}/{len(applied)}')
    sug13 = [f for f in fixes if f[0]=='KP-R13']
    if sug13: print(f'old code, linear-conjunct rows produced: {sum(run(f[1]) in f[2] for f in sug13)}/{len(sug13)}')
    rest13 = [f for f in applied if f[0] != 'KP-R13']
    if sug13: print(f'old code, other apply rows fixed: {sum(run(f[1]) in f[2] for f in rest13)}/{len(rest13)}')
    print(f'old code, protected words changed (joiner ignored): {len(broken)}/{len(keep)}', broken)
hit = sorted(w for w in every_protected for p in all_patterns if re.search(p['regex'], w))
print(f"\npatterns ({len(all_patterns)}) against {len(every_protected)} protected and target words, would change:", hit or 'none')
print('\ncross-file conflicts (protected in one file, wrong in another):', sorted(all_keep & all_wrong) or 'none')
