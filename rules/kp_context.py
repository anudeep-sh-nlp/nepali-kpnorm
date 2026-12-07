"""Reference evaluator for kp_context.yaml.   usage: python3 kp_context.py kp_context.yaml"""
import sys, re, yaml

def load(path):
    return yaml.safe_load(open(path, encoding='utf-8'))

def is_form(token, cue, endings):
    """token is cue, or cue followed only by listed endings."""
    if not token.startswith(cue): return False
    rest = token[len(cue):]
    while rest:
        e = next((e for e in sorted(endings, key=len, reverse=True) if rest.startswith(e)), None)
        if e is None: return False
        rest = rest[len(e):]
    return True

def decide(spec, entry, nxt, after):
    ends, sets = spec['endings'], spec['cue_sets']
    if nxt in entry.get('keep_if_next', []): return 'keep'
    if any(nxt.startswith(p) for p in entry.get('keep_if_next_prefix', [])): return 'keep'
    u = entry.get('unsure_if')
    if u and nxt == u['next'] and any(after.startswith(p) for p in u['after_prefix']): return 'suggest'
    if any(is_form(nxt, c, ends) for c in sets.get(entry.get('change_if_next'), [])): return 'change'
    if any(nxt.startswith(p) for p in entry.get('change_if_next_prefix', [])): return 'change'
    return 'suggest'

def resolve(spec, sentence):
    parts = re.split(r'(\s+|[,;:।॥?!()"\'‘’“”]+)', sentence)
    words = [i for i, p in enumerate(parts) if p and not re.fullmatch(r'\s+|[,;:।॥?!()"\'‘’“”]+', p)]
    def neighbour(k, step):
        """k-th word's follower, empty if punctuation lies between."""
        if k + step >= len(words): return ''
        between = ''.join(parts[words[k] + 1:words[k + step]:2])
        return '' if between.strip() else parts[words[k + step]]
    report, out = [], list(parts)
    for k, i in enumerate(words):
        tok = parts[i]
        for e in spec['words']:
            w, t = e['word'], e['target']
            if tok == w:
                d = decide(spec, e, neighbour(k, 1), neighbour(k, 2))
            elif tok.startswith(w) and any(is_form(tok[len(w):], c, spec['endings']) for c in e.get('change_if_joined', [])):
                d = 'change'
            else:
                continue
            if d == 'change' and e.get('max_action') == 'suggest': d = 'suggest'
            if d == 'change': out[i] = t + tok[len(w):]
            report.append((e['rule'], tok, d))
    return ''.join(out), report

if __name__ == '__main__':
    spec = load(sys.argv[1]); bad = []
    for c in spec['tests']:
        out, rep = resolve(spec, c['s'])
        ok = out == c['out'] and ('status' not in c or any(r[2] == c['status'] for r in rep))
        ok = ok and resolve(spec, out)[0] == out            # running twice changes nothing
        if not ok: bad.append((c['s'], out, rep))
    print(f"context tests: {len(spec['tests']) - len(bad)}/{len(spec['tests'])} pass")
    for b in bad: print('  FAIL', b)
    sys.exit(1 if bad else 0)
