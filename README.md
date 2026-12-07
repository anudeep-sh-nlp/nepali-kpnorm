# kpnorm 0.2 (release candidate, unverified)

A spelling and word-joining normalizer for Nepali, following the Kalebung Prastavana (Kalimpong Proposal, 2016).
Every change is listed with the rule and book page behind it. What the rules do not decide is left as written.

**Status:** no Nepali reader has checked its output yet, so it has no accuracy figure. See `docs/EVALUATION.md`.

## Run

Needs Python 3.9+ and PyYAML (`pip install pyyaml`). Run from this folder.

    python3 engine/kpnorm.py input.txt > output.txt --trace trace.jsonl
    python3 engine/kpnorm.py --html page.html > output.txt        # strip web markup first
    python3 engine/kpnorm.py --no-linear input.txt                # leave conjunct shapes alone
    python3 engine/kpnorm.py --lexicon dictionary.json input.txt  # optional word list: [{"word": ...}]
    python3 demo/demo.py                                          # local page at http://127.0.0.1:8765

The Shabdakosh file is not included (rights not cleared). Without it, one chandrabindu check and one verb-joining hint are switched off.

## Order of work inside the engine

1. Web clean-up: Unicode form, invisible debris, vowels typed in two pieces. Meaningful joiners are kept.
2. Language guard: a sentence not judged Nepali is returned untouched.
3. Links, e-mail addresses, hashtags and dotted abbreviations are frozen.
4. Ambiguous words, judged from neighbouring words.
5. Single words: listed corrections, listed words with case or plural endings, a few verb stems, narrow patterns. Protected words are never respelled.
6. Joining of postpositions and classifiers; splitting of verbs the book writes apart.
7. Linear form for nine conjunct clusters.

## Trace

Each event carries `word` (number of the first word it covers, in the sentence as given), `start` and `end`
(character positions in the record's `input`) and `original` (the text found there). Joins span both words.

Actions: `apply` changed; `suggest` reported only; `abstain` rules disagree; `keep` context says leave it.

## Folders

`engine/` code. `rules/` rules as data, with pages, words to change and words to keep. `tests/` tests, reports, real-sentence run.
`eval/` blind sheet for two readers, guide, scorer. `demo/` local page. `research/` scripts for the Sanskrit headword test (their data is not included). `docs/` evaluation, decisions, changes, review, paper draft.

## Reproduce

    python3 tests/test_engine.py
    python3 rules/kp_context.py rules/kp_context.yaml
    python3 engine/kpnorm.py tests/cv_ne.txt --trace tests/cv_trace.jsonl > tests/cv_out.txt

## Rights

kpnorm implements the orthographic rules of *Kalebung Prastavana ra yasaka adharaharu* (ed. Sanjay Bista, Upma Prakashan, 2017) with full academic attribution and page citations for every rule. It reproduces no prose, sentences or artwork from the book. The र्+य eyelash-ra rules cite Rai, Sharma & Sinha (2026) and Muller (2005). See NOTICE.
`tests/cv_ne.txt` is the Nepali sentence file of Mozilla Common Voice (`server/data/ne-NP/sentence-collector.txt`, commit dd43130),
whose contributed sentences the project releases as CC0.
