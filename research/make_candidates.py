"""Build an UNCONFIRMED tatsama candidate list: Shabdakosh single-word headwords that are exact Monier-Williams headwords.
usage: python3 -I make_candidates.py mw.txt sabdakosh.json rules_dir out.tsv"""
import sys, glob, yaml, collections, runpy, io, contextlib
mw_path, dic, rules, out = sys.argv[1:5]
sys.argv = ['mw_match.py', mw_path, dic, rules]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(__file__.rsplit('/', 1)[0] + '/mw_match.py')
fold = g['fold']; R = g['R']
book_t = {fold(w) for w in g['tat']}
book_n, book_wrong = set(), set()
for r in R.values():
    for u in [r] + r.get('parts', []):
        for grp in u.get('book_lexicon', []): book_n |= {fold(str(w)) for w in grp['words']}
        if r['id'] == 'KP-R02':
            for grp in u.get('must_not_change', []): book_n |= {fold(str(w)) for w in grp['words']}
book_n |= {fold(w) for w in g['nonr']}
book_wrong = {fold(w) for w in g['nonw']}
count = collections.Counter()
with open(out, 'w', encoding='utf-8') as f:
    f.write('# UNCONFIRMED tatsama candidates. An exact match is not proof of origin; a person must confirm each word.\n'
            '# Sanskrit headwords: Monier-Williams, A Sanskrit-English Dictionary (1899), XML edition (c) 2014 The Sanskrit Library and Thomas Malten,\n'
            '# via Cologne Digital Sanskrit Dictionaries (github.com/sanskrit-lexicon/csl-orig, commit 3286b9e). Licence CC BY-NC-SA 3.0: non-commercial, share alike.\n'
            '# Nepali words: headwords of the Nepali Brihat Shabdakosh file (rights not cleared: do not redistribute).\n'
            'word\tstatus\n')
    for w in g['hit']:
        k = fold(w)
        s = ('book_says_not_tatsama' if k in book_n else 'book_lists_as_wrong_spelling' if k in book_wrong
             else 'book_says_tatsama' if k in book_t else 'candidate_unconfirmed')
        count[s] += 1; f.write(f'{w}\t{s}\n')
print(sum(count.values()), dict(count))
for s in ('book_says_not_tatsama', 'book_lists_as_wrong_spelling'):
    print(s, ' '.join(w for w in g['hit'] if (fold(w) in (book_n if s == 'book_says_not_tatsama' else book_wrong - book_n))))
