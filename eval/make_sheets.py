"""Draw a reader sample. Half from sentences the engine changed, half from the rest (to find misses).
usage: python3 make_sheets.py trace.jsonl outdir [n_per_half] [seed]"""
import csv, json, random, sys
trace, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 100
rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 20261205)
R = [json.loads(l) for l in open(trace, encoding='utf-8')]
R = [r for r in R if r['language'] == 'ne']
changed = [r for r in R if any(e['action'] == 'apply' for e in r['events'])]
rest = [r for r in R if r not in changed]
pick = rng.sample(changed, min(n, len(changed))) + rng.sample(rest, min(n, len(rest)))
rng.shuffle(pick)
def sheet(path, head, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)
# Readers get only the original: seeing the system's answer would bias them.
sheet(f'{out}/reader_sheet.csv', ['id', 'original', 'corrected_by_reader', 'unsure_or_notes'],
      [[i, r['input'].strip(), '', ''] for i, r in enumerate(pick, 1)])
with open(f'{out}/system_key.jsonl', 'w', encoding='utf-8') as f:
    for i, r in enumerate(pick, 1):
        f.write(json.dumps({'id': i, 'stratum': 'changed' if r in changed else 'unchanged', 'original': r['input'].strip(),
                            'system': r['output'].strip(), 'events': r['events']}, ensure_ascii=False) + '\n')
print(f'{len(pick)} sentences; changed pool {len(changed)}, unchanged pool {len(rest)}')
