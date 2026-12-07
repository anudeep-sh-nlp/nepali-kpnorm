# Decision log

| Date | Who | Decision |
|---|---|---|
| 3 Dec | Anudip | Linear conjunct form is the target (D3). |
| 3 Dec | Anudip | Every ambiguous word is judged from the sentence and its neighbours; if undecided, unchanged. |
| 3 Dec | Anudip | Plan changes approved: web pre-stage, two-person checked set, baselines, lemma lexicon, learned model only ranks licensed changes, open release once rights allow. |
| 5 Dec | Anudip | Do the work end to end; other models may support judgment; no claims of being first; aim at something that works and serves. |
| 5 Dec | Claude, default | Later stages built before earlier ones were approved; everything marked unverified. |
| 5 Dec | Claude, default | D1 follow the book on honorific verbs (हुनु हुन्छ apart). D2 keep writers' abbreviations. D4 treat the p.58 "long इ" heading as a misprint. D5 accept both spellings of अन्ताराष्ट्रिय. D6 leave digits. पूरा, आबाज suggestions. |
| 5 Dec | Claude, after review | Numerals: only ऊ is changed; तिन, बिस, तिस are suggestions (p.45). Context cues stay, but only to report. |
| 5 Dec | Claude | In the newer rule batches, a "wrong" form that is also a dictionary headword is suggestion only (17 rows). |
| 5 Dec | Anudip | Asked for the work to be carried through without repeated asking, after the fixes and a Sanskrit candidate list were proposed. |
| 5 Dec | Claude, default | Sanskrit matches are unconfirmed candidates in a separate file (non-commercial licence); the engine does not read it. |

| 7 Dec | Anudip | **D7, halant on `-वान्`/`-मान्`/tatsama words (p.59).** Name-ambiguous forms (धनवान, श्रीमान, भगवान, बुद्धिमान, जगत, शरद, विराट, आशावान, आस्थावान, आयुष्मान, महान, बलवान, गुणवान) stay `suggest`, since p.59 says they take no halant as personal names; `apply` only if `kp_context.yaml` ever gives a reliable not-a-name cue. Unambiguous tatsama words (भगवत्, उपनिषद्, पार्षद्, संवत्, परिषद्, संसद्, विद्वान्, सम्राट्, अर्थात्, यथावत्) are `apply`. |
| 7 Dec | Anudip | **D7a.** भगवान → भगवान् is `apply` (pure tatsama, rarely a personal name); भाग्यवान stays `apply`; महान, बलवान, गुणवान, धनवान, श्रीमान, बुद्धिमान stay `suggest`. Licence: Apache-2.0 for the code, with NOTICE for CC0 Common Voice, Bhashini data and the book (permission for book examples pending). |
| 7 Dec | Claude, default, from the gold-sheet audit (docs/EVALUATION.md) | **D8.** (1) R17 `-नु` + हुन्छ/हुन्थ्यो is `suggest` (honorific homograph; reader 6/6 solid; book p.52 only the non-honorific example). Other p.52 splits unchanged: the book wins over this reader. (2) R12 `-छौं/-थ्यौं` and भन्छौं/गर्छौं/सुन्छौं only suggest when a 2nd-person pronoun is in the sentence. (3) Rows added: चाहीं/चाहीँ → चाहिँ (p.47), तपाई → तपाईँ (p.56), श्रोत → स्रोत (p.33). Pending Anudip: all three are reversible. |
| 7 Dec | Professor, final ruling | **D9 (supersedes D8 part 1).** R17 `-नु` + हुन्छ/हुन्थ्यो is `apply` again, uniformly with p.52, including the honorific (सक्नुहुन्छ → सक्नु हुन्छ, हुनुहुन्छ → हुनु हुन्छ, भन्नुहुन्छ → भन्नु हुन्छ). `-नु + पर्-` and stacked `-ने + छ` stay `apply`; short -इ + vector compounds stay joined (pp.30, 51). KP-RA also covers -यौ/-यौँ. Rights: kpnorm implements the book's rules with attribution and page citations and reproduces no prose, sentences or artwork; the "permission pending" wording is withdrawn (NOTICE, README). |
| 7 Dec | Claude, default | With a case ending (संसदमा, परिषदका) G20 only suggests: p.59 lists bare forms and the book does not say whether the halant carries into suffixed forms. Engine field `suffix_policy: suggest`. भाग्यवान stays `apply` (not in D7; also name-capable, see AMBIGUITIES). |

## Waiting for Anudip

1. **Linear conjuncts.** pp.48-49 encourage the linear form and call both shapes alternatives; p.48 warns against insisting where stacking causes no trouble. D3 is kept. Applying it adds an invisible character that can break search; `--no-linear` switches it off. Keep it on by default?
2. **Numerals.** Confirm suggestion-only for तिन, बिस, तिस.
3. Words long by polite usage (p.28); chandrabindu in surnames such as प्रसाईं.
4. Rights for the book, the dictionary and the dissertation before public release. (Code licence decided: Apache-2.0, D7a. Book attribution wording settled in D9.)
