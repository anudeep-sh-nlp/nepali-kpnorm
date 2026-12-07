# Rule-traceable orthographic normalization of Nepali following the Kalebung Prastavana

*Draft. Results section is incomplete until human evaluation.*

## Abstract
Nepali text collected from the web mixes spelling conventions, which fragments word forms in corpora. We describe a normalizer
that follows one published convention, the Kalebung Prastavana (adopted at Kalimpong, 21 August 2016; Bista, ed., 2017).
Rules are stored as data with page citations and words that must and must not change. Each edit is traceable, and the
system reports rather than edits where the rules do not decide. Accuracy has not yet been measured.

## 1. Problem and scope
Input: a monolingual Nepali sentence, possibly web-scraped. Output: the same sentence with spelling and word joining brought to
the convention. Style, word order and Hindi-influenced constructions are out of scope. The convention is one proposal among
competing practices; the system claims conformity to it, not correctness of Nepali in general.

## 2. Method
Seventeen resolutions and the supplementary rules (pp.52-59) were transcribed from page images into rule files. Rules that
depend on word origin are applied only to listed words. Patterns are few and narrow. Ambiguous words are judged from
neighbours. A language guard and a web clean-up stage precede the rules. The design is deliberately rule-first, because there is
no corrected corpus for this convention to learn from.

## 3. Resources
The book; the Nepali Brihat Shabdakosh as word attestation only; Prasain's doctoral dissertation (Tribhuvan University) as a
guide to morphology; Mozilla Common Voice Nepali sentences for stress testing.

## 4. Results so far
Internal consistency checks and a run on 1,157 sentences (250 edits, 115 suggestions). Running real sentences exposed errors
that tests built from the book had not. Precision, recall and F0.5 against two independent readers, with agreement between
them and an unchanged-text baseline: **to be measured**.

## 5. Limitations
Listed-word coverage; inferred error forms; no part-of-speech or origin tagging; project-made context cues; review so far only
by AI models of one family.

## 6. Next work
Human evaluation; origin and word-class tags with sources; finite-state expansion of lemmas; web corpus test; release once rights allow.
