"""Audit rule YAML files for citation completeness (CLAUDE.md: 100% rule traceability).
usage: python3 eval/audit_rules.py rules/kp_rules_*.yaml
Prints findings per file; exit 1 if any rule lacks a rule id, page citation, or example."""
import sys, yaml, collections
from typing import Any, Dict, Iterator, List, Tuple

PAGE_RANGE = (25, 59)  # book pages the authority covers (CLAUDE.md hierarchy item 1)

def walk(rule: Dict[str, Any], path: str = '') -> Iterator[Tuple[str, Dict[str, Any]]]:
    rid = rule.get('id', '<NO-ID>')
    yield rid, rule
    for p in rule.get('parts', []) or []:
        yield from walk(p)

def pages_of(x: Any) -> List[int]:
    if x is None: return []
    return [x] if isinstance(x, int) else [p for p in x if isinstance(p, int)]

def audit(path: str) -> Tuple[List[str], collections.Counter]:
    spec = yaml.safe_load(open(path, encoding='utf-8'))
    probs: List[str] = []
    stats: collections.Counter = collections.Counter()
    for top in spec['rules']:
        for rid, r in walk(top):
            stats['rules'] += 1
            own = pages_of(r.get('resolution_pages')) + pages_of(r.get('basis_pages')) + pages_of(r.get('pages')) + pages_of(r.get('page'))
            has_children = bool(r.get('parts'))
            if rid == '<NO-ID>': probs.append(f'{path}: rule without id: {r.get("title")}')
            external = r.get('authority') == 'external' and r.get('source')      # not from the book: must name its source instead of a page
            if not own and not has_children and not external: probs.append(f'{rid}: no page citation on rule')
            for p in own:
                if not PAGE_RANGE[0] <= p <= PAGE_RANGE[1]: probs.append(f'{rid}: page {p} outside {PAGE_RANGE}')
            for c in r.get('corrections', []) or []:
                stats['corrections'] += 1
                act = c.get('action', r.get('default_action'))
                if c.get('page') is None and not own:
                    probs.append(f'{rid}: correction {c["wrong"]} has no page')
                if c.get('page') is None: stats['corr_no_own_page'] += 1
                if act == 'apply' and c.get('evidence') != 'stated':
                    stats['apply_derived'] += 1
                if act == 'apply' and c.get('page') is None:
                    probs.append(f'{rid}: APPLY without own page: {c["wrong"]}')
            if not (r.get('corrections') or r.get('patterns') or r.get('must_not_change') or has_children or r.get('lexicon_rule') or r.get('book_lexicon')):
                probs.append(f'{rid}: no examples/corrections/patterns')
            for pt in r.get('patterns', []) or []:
                stats['patterns'] += 1
                if not r.get('pattern_tests'): probs.append(f'{rid}: patterns without pattern_tests'); break
    return probs, stats

if __name__ == '__main__':
    bad = 0
    for p in sys.argv[1:]:
        probs, st = audit(p)
        print(f'== {p.split("/")[-1]}: {dict(st)}')
        for x in probs[:40]: print('  -', x)
        if len(probs) > 40: print(f'  ... {len(probs)-40} more')
        bad += len(probs)
    print('TOTAL PROBLEMS', bad)
    sys.exit(1 if bad else 0)
