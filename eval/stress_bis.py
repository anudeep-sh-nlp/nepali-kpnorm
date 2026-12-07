"""Stress run over the BIS POS-tagged Nepali sentences (cleared for open release via Bhashini; the .xlsx is not in this repo).
usage: python3 eval/stress_bis.py bis_pos_tagged_addn.xlsx     (needs openpyxl, a dev tool only)
Checks every sentence: no crash, second run identical, no apply event on the second run, every event offset points at its original text.
Exit code 1 on any failure. Prints the aggregate numbers recorded in LEARNINGS.md."""
import sys, os, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import openpyxl
from kpnorm import Rules, normalize_sentence
R = Rules(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rules'))
ws = openpyxl.load_workbook(sys.argv[1], read_only=True).active
S = [r[2] for r in ws.iter_rows(min_row=2, values_only=True) if r[2]]
m = collections.Counter(); rules = collections.Counter(); bad = []
for k, s in enumerate(S):
    try:
        out, ev = normalize_sentence(R, s); out2, ev2 = normalize_sentence(R, out)
    except Exception as e:
        m['crash'] += 1; bad.append((k, repr(e))); continue
    m['sentences'] += 1; m['words'] += len(s.split())
    if out2 != out: m['not_idempotent'] += 1; bad.append((k, 'idempotent'))
    m['second_pass_apply'] += sum(e['action'] == 'apply' for e in ev2)
    m['bad_offsets'] += sum(s[e['start']:e['end']] != e['original'] for e in ev)
    m['events'] += len(ev); m['changed'] += out != s
    for e in ev: rules[(e['rule'], e['action'])] += 1
    for name, ch in (('zwj', '‍'), ('zwnj', '‌')):
        if ch in s: m[name] += 1; m[name + '_changed'] += out != s
print(dict(m)); print(rules.most_common(12))
sys.exit(1 if bad or m['second_pass_apply'] or m['bad_offsets'] else 0)
