"""Telemetry for kpnorm: change rate per 1,000 words, rule-coverage distribution, idempotency
and zero-no-op-event checks over a text file.
usage: python3 eval/metrics.py [text_file] [--rules DIR] [--json] [--top N]
Exit code 1 if any sentence is not idempotent, any apply/suggest event is a no-op, a trace offset is wrong,
or a second pass over the output emits an apply event."""
import argparse, collections, json, os, sys
from typing import Any, Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'engine'))
from kpnorm import Rules, normalize, clean, WORD  # noqa: E402


def measure(rules: Rules, text: str) -> Dict[str, Any]:
    out, recs = normalize(rules, text)
    out2, recs2 = normalize(rules, out)
    words = sum(len(WORD.findall(r['input'])) for r in recs if r['language'] != 'other')
    events = [e for r in recs for e in r['events']]
    by_action = collections.Counter(e['action'] for e in events)
    by_rule = collections.Counter((e['rule'], e['action']) for e in events if e['action'] in ('apply', 'suggest'))
    bad_offsets = sum(1 for r in recs for e in r['events'] if r['input'][e['start']:e['end']] != e['original'])
    noop = sum(1 for e in events if e['action'] in ('apply', 'suggest') and e['before'] == e['after'])
    second_apply = sum(1 for r in recs2 for e in r['events'] if e['action'] == 'apply')
    applied = by_action['apply']
    return {
        'sentences': len(recs), 'nepali_sentences': sum(r['language'] != 'other' for r in recs),
        'words': words, 'events': dict(by_action),
        'changes_per_1000_words': round(1000 * applied / words, 2) if words else 0.0,
        'suggestions_per_1000_words': round(1000 * by_action['suggest'] / words, 2) if words else 0.0,
        'sentences_changed': sum(r['input'] != r['output'] for r in recs),
        'rule_coverage': [{'rule': k[0], 'action': k[1], 'count': v} for k, v in by_rule.most_common()],
        'rules_firing': len({k[0] for k in by_rule}),
        'idempotent': out2 == out, 'second_pass_apply_events': second_apply,
        'noop_events': noop, 'bad_offsets': bad_offsets,
    }


def main(argv: List[str] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('text', nargs='?', default=os.path.join(HERE, '..', 'tests', 'cv_ne.txt'))
    ap.add_argument('--rules', default=os.path.join(HERE, '..', 'rules'))
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--top', type=int, default=15)
    a = ap.parse_args(argv)
    m = measure(Rules(a.rules), open(a.text, encoding='utf-8').read())
    if a.json:
        print(json.dumps(m, ensure_ascii=False, indent=1))
    else:
        for k in ('sentences', 'nepali_sentences', 'words', 'events', 'changes_per_1000_words', 'suggestions_per_1000_words',
                  'sentences_changed', 'rules_firing', 'idempotent', 'second_pass_apply_events', 'noop_events', 'bad_offsets'):
            print(f'{k}: {m[k]}')
        print('rule coverage (top):')
        for r in m['rule_coverage'][:a.top]: print(f"  {r['rule']:10} {r['action']:8} {r['count']}")
    ok = m['idempotent'] and not m['second_pass_apply_events'] and not m['noop_events'] and not m['bad_offsets']
    print('METRICS GATE:', 'pass' if ok else 'FAIL', file=sys.stderr)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
