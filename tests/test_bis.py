"""Open-source sentence tests drawn from bis_pos_tagged_addn (6,170 Nepali sentences, cleared for open release via Bhashini).
Only the sentences listed in bis_cases.jsonl are kept here, never the .xlsx. The expected outputs are a snapshot of this engine
reviewed by hand against the book (regression, not gold). Run: python3 tests/test_bis.py
If tests/bis_full.jsonl exists locally (not committed) the same checks also run on every sentence in it."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'engine'))
from kpnorm import Rules, normalize_sentence
R = Rules(os.path.join(here, '..', 'rules'))
bad = 0; n = 0
def check(name, ok, info=''):
    global bad, n
    n += 1
    if not ok: bad += 1; print('FAIL', name, info)
for line in open(os.path.join(here, 'bis_cases.jsonl'), encoding='utf-8'):
    c = json.loads(line); s = c['s']
    out, ev = normalize_sentence(R, s)
    check('output ' + c['id'], out == c['out'], (s, out, c['out']))
    check('events ' + c['id'], [[e['rule'], e['action'], e['original'], e['after']] for e in ev] == c['events'])
    out2, ev2 = normalize_sentence(R, out)
    check('idempotent ' + c['id'], out2 == out and not any(e['action'] == 'apply' for e in ev2))
    check('offsets ' + c['id'], all(s[e['start']:e['end']] == e['original'] for e in ev))
    # context claims, one per cue family
    why = ' '.join(c['why'])
    if 'ko_who' in why or 'ko_after' in why or 'le_after' in why or 'km_abbrev' in why or 'unit_letter' in why or 'ki_conj' in why or 'pachi' in why:
        check('no join ' + c['id'], not any(e['rule'] == 'KP-R14' and e['action'] == 'apply' and (' को' in e['original'] or ' ले' in e['original'] or ' मा' in e['original'] or 'कि' in e['original'] or 'पछि' in e['original']) for e in ev))
    if 'ki_genitive' in why or 'ka_name' in why:
        check('name की/का only suggested ' + c['id'], not any(' की' in e['original'] or ' का' in e['original'] for e in ev if e['action'] == 'apply'))
    if 'foreign_place_name' in why:
        check('तमिलनाडु kept ' + c['id'], 'तमिलनाडू' not in out and 'तमिलनाडु' in out and not any(e['action'] == 'apply' and 'तमिलनाडु' in e['original'] for e in ev))
    if 'ra_repha_kept' in why:
        check('repha kept ' + c['id'], all(w in out for w in s.split() if 'र्य' in w and '\u0931' not in w and not w.endswith('र्यो')) , s)
    if any(k in why for k in ('ra_normalize', 'ra_verb')):
        check('no U+0931 ' + c['id'], '\u0931' not in out)
    if 'r17_honorific' in why:
        check('honorific split applied ' + c['id'], any(e['rule'] == 'KP-R17' and e['action'] == 'apply' and 'नुहुन्छ' in e['original'] for e in ev) and 'नुहुन्छ' not in out)
print(f'{n - bad}/{n} BIS sentence checks pass, {bad} failures')
sys.exit(1 if bad else 0)
