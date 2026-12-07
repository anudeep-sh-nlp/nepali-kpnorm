"""Engine tests. These check that the engine does what the rule files say and does no harm
on constructed cases. They are NOT an accuracy measurement.
usage: python3 test_engine.py [dictionary.json]"""
import os, sys, glob, yaml
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'engine'))
from kpnorm import Rules, normalize, normalize_sentence, sentences, WORD, clean, language, nfc, strip, ZWNJ, ZWJ
RULES = os.path.join(here, '..', 'rules')
R = Rules(RULES, sys.argv[1] if len(sys.argv) > 1 else None)
run = lambda s: normalize(R, s)[0]
fails, counts = [], {}

def check(group, ok, info):
    c = counts.setdefault(group, [0, 0]); c[1] += 1; c[0] += bool(ok)
    if not ok: fails.append((group, info))

def walk(rule):
    for p in rule.get('parts', []): yield from walk(p)
    yield rule

rules = [r for f in sorted(glob.glob(os.path.join(RULES, 'kp_rules_*.yaml'))) for top in yaml.safe_load(open(f, encoding='utf-8'))['rules'] for r in walk(top)]
# 1. listed corrections, each inside a plain Nepali carrier sentence
frame = lambda w: f'यो {w} हो ।'
for r in rules:
    for c in r.get('corrections', []):
        if c.get('action', r.get('action')) != 'apply': continue
        right = c['right'] if isinstance(c['right'], list) else [c['right']]
        if len(right) > 1: continue
        out = run(frame(nfc(c['wrong'])))
        check('listed corrections applied', strip(out) == strip(frame(nfc(right[0]))), (r['id'], c['wrong'], right[0], out))
        check('second run changes nothing', run(out) == out, (r['id'], out, run(out)))
# 2. every protected word or phrase survives (joiners aside)
for r in rules:
    for g in r.get('must_not_change', []):
        for w in g['words']:
            s = frame(nfc(w))
            if w == 'बमोजिम': s = s.replace('यो बमोजिम', 'योबमोजिम')   # R14 joins a postposition
            out = run(frame(nfc(w)))
            check('protected words unchanged', strip(out) == strip(s), (r['id'], w, out))
# 3. context tests from the context file
for t in yaml.safe_load(open(os.path.join(RULES, 'kp_context.yaml'), encoding='utf-8'))['tests']:
    out = run(t['s']); want = t['out'].replace('तिन वटा', 'तिनवटा').replace('तिस जना', 'तिसजना')   # R14 also joins the classifier
    check('context cases', out == want, (t['s'], want, out))
    if 'status' in t:                                                  # the engine reports the same decision as the reference evaluator
        acts = {e['action'] for rec in normalize(R, t['s'])[1] for e in rec['events'] if e['rule'] in ('KP-R08', 'KP-R12')}
        check('context status', t['status'] in acts, (t['s'], t['status'], acts))
# 4. other-language and web text must pass through
for s in ['वह घर में नहीं है ।', 'हम आज बाजार जा रहे हैं ।', 'उन्होंने कहा कि यह अच्छा है ।', 'ती घरमा राहतात आणि ते चांगले आहे ।',
          'This is an English sentence.', 'https://example.com/शहर?q=1', 'बी. डी. ओ. आए ।']:
    check('left alone', run(s) == s, (s, run(s)))
# 5. unit behaviour: (input, expected)
cases = [
  # from the independent review
  ('तिन दिनहरूमा बिजुली थिएन ।', 'तिन दिनहरूमा बिजुली थिएन ।'),
  ('उसले बिस दिन थाल्यो ।', 'उसले बिस दिन थाल्यो ।'),
  ('हंसी उठेर उडी ।', 'हंसी उठेर उडी ।'),
  ('जून पाँचमा वर्षा भयो ।', 'जून पाँचमा वर्षा भयो ।'),
  ('ऊनासी रुपियाँ भयो ।', 'उनासी रुपियाँ भयो ।'),
  # found on real sentences, 5 Dec
  ('उसको समर्थन गर है ।', 'उसको समर्थन गर है ।'),
  ('अाजभोलि पानी पर्छ है ।', 'आजभोलि पानी पर्छ है ।'),
  ('त्यो बैंक हो ।', 'त्यो बैंक हो ।'),
  ('यहाँ लाञ्छन लाग्यो ।', 'यहाँ लाञ्छन लाग्यो ।'),
  ('उसले काम गर्नुपर्छ ।', 'उसले काम गर्नु पर्छ ।'),
  ('ऊ भोली आउनेछ ।', 'ऊ भोलि आउने छ ।'),
  ('म घर जानसक्छु ।', 'म घर जान सक्छु ।'),
  ('उनीहरु बजार बाट आए ।', 'उनीहरू बजारबाट आए ।'),
  ('साथी लाई भन ।', 'साथीलाई भन ।'),
  ('चार वटा आलू ल्याऊ ।', 'चारवटा आलु ल्याऊ ।'),
  ('उसले भनेकोछ ।', 'उसले भनेको छ ।'),
  ('त्यो पढ्दैथियो ।', 'त्यो पढ्दै थियो ।'),
  ('रामले भनेछ ।', 'रामले भनेछ ।'),
  ('उसले मानेछ ।', 'उसले मानेछ ।'),
  ('उसले सुनेछ ।', 'उसले सुनेछ ।'),
  ('त्यो गर्‍यो भने हुन्छ ।', 'त्यो गर्‍यो भने हुन्छ ।'),
  ('यो शङ्का हो ।', 'यो शङ्‌का हो ।'),
  ('दिल्लिमा पानी पर्‍यो ।', 'दिल्लीमा पानी पर्‍यो ।'),
  ('हामि स्कुल जान्छौं ।', 'हामी स्कुल जान्छौँ ।'),
  ('घर को ढोका खुला छ ।', 'घर को ढोका खुला छ ।'),
]
for s, want in cases:
    out = run(s)
    check('sentence cases', out == nfc(want), (s, want, out))
    check('second run changes nothing', run(out) == out, (s, out, run(out)))
# 6. web clean-up
check('web clean-up', clean('न​ेपाल﻿') == 'नेपाल', clean('न​ेपाल﻿'))
check('web clean-up', clean('<p>घर&nbsp;मा</p>', True).strip() == 'घर मा', clean('<p>घर&nbsp;मा</p>', True))
check('web clean-up', clean('गर्‍यो') == 'गर्‍यो', 'ZWJ kept')
check('web clean-up', clean('शङ्‌का') == 'शङ्‌का', 'linear ZWNJ kept')

# 7. verb splitting with vowel-final stems (p.52)
for s, want in [('उसले घर बनाउनुपर्छ ।', 'उसले घर बनाउनु पर्छ ।'),
                ('उसले घर बनाउनुपर्नेछ ।', 'उसले घर बनाउनु पर्ने छ ।'),
                ('पत्र पठाउनुपर्‍यो ।', 'पत्र पठाउनु पर्‍यो ।'),
                ('गीत गाउनेछ ।', 'गीत गाउने छ ।'),
                ('म यहाँ आउनसक्छु ।', 'म यहाँ आउन सक्छु ।'),
                ('उनीहरुले काम गर्नुपर्नेछ ।', 'उनीहरूले काम गर्नु पर्ने छ ।'),
                ('त्यो गाउँको बाटो हो ।', 'त्यो गाउँको बाटो हो ।')]:
    out = run(s)
    check('verb splitting', strip(out).replace(ZWJ, '') == nfc(want).replace(ZWJ, ''), (s, want, out))
# 8. one round is already stable, on rule words, protected words and real sentences
inputs = [frame(nfc(c['wrong'])) for r in rules for c in r.get('corrections', [])]
inputs += [frame(nfc(w)) for r in rules for g in r.get('must_not_change', []) for w in g['words']]
inputs += [s for s, _ in cases] + ['तपाईंहरुलाई कस्तो छ ?', 'शुभ प्रभात दाजु दिदिहरु']
inputs += open(os.path.join(here, 'cv_ne.txt'), encoding='utf-8').read().splitlines()
for s in inputs:
    s = clean(s)
    once = normalize_sentence(R, s, rounds=1)[0]
    check('one round is stable', normalize_sentence(R, once, rounds=1)[0] == once, (s, once, normalize_sentence(R, once, rounds=1)[0]))
    full = run(s)
    check('full repeat run changes nothing', run(full) == full, (s, full, run(full)))
    # 9. positions: every event points at whole words of the input
    for rec in normalize(R, s)[1]:
        text = rec['input']
        starts = {m.start() for m in WORD.finditer(text)}; ends = {m.end() for m in WORD.finditer(text)}
        for e in rec['events']:
            ok = e['start'] in starts and e['end'] in ends and text[e['start']:e['end']] == e['original']
            ok = ok and e['word'] == [m.start() for m in WORD.finditer(text)].index(e['start'])
            check('event positions', ok, (text, e))
rec = normalize(R, 'यो घर बाट चार वटा तिन किताब आयो ।')[1][0]
got = sorted((e['word'], e['original']) for e in rec['events'])
check('positions after joins', got == [(1, 'घर बाट'), (3, 'चार वटा'), (5, 'तिन')], got)
N = Rules(RULES, use_linear=False)
check('linear off', normalize(N, 'यो शङ्का हो ।')[0] == 'यो शङ्का हो ।', 'no-linear')
# 11. adversarial Unicode: split matras, joiners, nukta in NFD, debris, protected spans, other scripts, numerals, punctuation
import unicodedata, re as _re
Z, J = '\u200c', '\u200d'
UNI = [  # (input, expected output)
  ('अाज', 'आज'), ('आे', 'ओ'), ('एे', 'ऐ'), ('अो', 'ओ'), ('अौ', 'औ'),                        # split two-piece vowels
  (Z, ''), (J, ''), ('क' + Z + 'ख', 'कख'), ('त्रि' + J + 'म', 'त्रिम'), ('शङ्' + Z, 'शङ्'),      # joiners with no job are dropped
  ('गर्' + J + 'यो', 'गर्' + J + 'यो'), ('क्' + J + 'ष', 'क्' + J + 'ष'), ('शङ्' + Z + 'का', 'शङ्' + Z + 'का'),  # joiners with a job are kept
  ('र्' + Z + 'म', 'र्म'),                                                                       # G19, reph followed by ZWNJ
  ('ने\u200bपाल', 'नेपाल'), ('ने\ufeffपाल', 'नेपाल'), ('ने\u00adपाल', 'नेपाल'), ('ने\u2060पाल', 'नेपाल'),   # zero-width debris
  ('२०८२ साल', '२०८२ साल'), ('2082 साल', '2082 साल'), ('१२,३४५ रुपियाँ', '१२,३४५ रुपियाँ'),      # numerals, both scripts
  ('यहाँ ।। वहाँ', 'यहाँ ।। वहाँ'), ('वहाँ॥ यहाँ', 'वहाँ॥ यहाँ'), ('ॐ ॰ ऽ', 'ॐ ॰ ऽ'),           # punctuation and signs
  ('हांस्छ', 'हांस्छ'), ('हँसिलो', 'हँसिलो'), ('अंश', 'अंश'),                                  # no chandrabindu/anusvara change inside a word
  ('सँग सँग', 'सँग सँग'),
  ('https://ne.wikipedia.org/wiki/शहर_पोखरा', 'https://ne.wikipedia.org/wiki/शहर_पोखरा'),   # protected spans
  ('शहर@example.com', 'शहर@example.com'), ('#शहर #पर्यटन', '#शहर #पर्यटन'), ('@बिस_जना', '@बिस_जना'),
  ('`शहर` शहर', '`शहर` सहर'), ('C:\\शहर\\x शहर', 'C:\\शहर\\x सहर'), ('www.शहर.com/हामि', 'www.शहर.com/हामि'),
  ('वह हंस रही है ।', 'वह हंस रही है ।'), ('This is शहर in English text.', 'This is शहर in English text.'),   # other languages and scripts
  (unicodedata.normalize('NFD', 'क़ाफ़ी ढ़ाल'), unicodedata.normalize('NFD', 'क़ाफ़ी ढ़ाल')),   # nukta consonants stay decomposed; no crash
]
for s, want in UNI:
    out = run(s)
    check('unicode traps', out == nfc(want) or out == want, (s, want, out))
bad_joiner = lambda x: _re.search('(?<!्)[\u200c\u200d]', x)
for s, _ in UNI + [(s, 0) for s in ['', ' ', '\n', '।', 'a', '\u0900\u0901', 'ं', 'ा', '्', 'क्' * 40, 'ङ्' + Z + 'ग' * 3]]:
    out = run(s)
    check('unicode properties', run(out) == out, ('not idempotent', s, out))
    check('unicode properties', nfc(out) == out, ('not NFC-stable', s, out))
    check('unicode properties', not bad_joiner(out), ('joiner without virama', s, out))
check('unicode properties', clean('घर\u00a0मा') == 'घर मा', 'NBSP to space')
check('unicode properties', clean('घर\u2009मा') == 'घर मा', 'thin space to space')
# 9a. no no-op events: an apply or suggest event never has before == after, and a second pass over the output emits no apply event
noop, second_apply = [], []
for s in inputs:
    s = clean(s)
    out, recs = normalize(R, s)
    noop += [e for rec in recs for e in rec['events'] if e['action'] in ('apply', 'suggest') and e['before'] == e['after']]  # 'keep' reports from the context pass are informational
    second_apply += [e for rec in normalize(R, out)[1] for e in rec['events'] if e['action'] == 'apply']
check('no-op events', not noop, noop[:3])
check('second pass emits no apply event', not second_apply, second_apply[:3])
# 9b. position-dependent rules: a final halant is not carried into suffixed forms (p.59 lists bare forms only)
for s, want in [('संसदमा बहस भयो ।', 'संसदमा बहस भयो ।'), ('परिषदका सदस्य आए ।', 'परिषदका सदस्य आए ।'),
                ('विद्वानले भने ।', 'विद्वानले भने ।'), ('यो संसद हो ।', 'यो संसद् हो ।'), ('संसद्मा छ ।', 'संसद्मा छ ।')]:
    check('suffix policy', run(s) == nfc(want), (s, want, run(s)))
# 9e. stems keep their respelling when a joined p.50 ending follows (position-independent rules only); also stable on a second run
for s, want in [('शहरपर्तिर घर ।', 'सहरपर्तिर घर ।'), ('शहरबमोजिम काम ।', 'सहरबमोजिम काम ।'), ('शहरअनुसार काम ।', 'सहरअनुसार काम ।'),
                ('शहरहरूअनुसार काम ।', 'सहरहरूअनुसार काम ।'), ('सहरअनुसार काम ।', 'सहरअनुसार काम ।'),
                ('कानुनबमोजिम काम ।', 'कानुनबमोजिम काम ।'), ('नियमअनुसार काम ।', 'नियमअनुसार काम ।')]:
    check('joined endings', run(s) == nfc(want), (s, want, run(s)))
    check('joined endings', run(run(s)) == run(s), s)
# 9f. regression: stacked plural + postposition reached the stem only after the two-ending peel (found on CV line 265)
for s, want in [('के तपाईंहरुसँग जान्छु ?', 'के तपाईँहरूसँग जान्छु ?'), ('तपाईंलाई भन्छु ।', 'तपाईँलाई भन्छु ।'), ('तपाईंहरूसँग छु ।', 'तपाईँहरूसँग छु ।')]:
    check('stacked endings', run(s) == nfc(want), (s, want, run(s)))
    check('stacked endings', run(run(s)) == run(s), s)
# 9g. D8: homograph and person cues, rows added from the gold-sheet audit
for s, want in [('उसले गर्नुहुन्छ ।', 'उसले गर्नु हुन्छ ।'), ('तपाईं भन्नुहुन्छ ।', 'तपाईँ भन्नु हुन्छ ।'), ('सक्नुहुन्छ ।', 'सक्नु हुन्छ ।'), ('हुनुहुन्थ्यो ।', 'हुनु हुन्थ्यो ।'),   # D9: p.52 split applies to the honorific too
                ('गरि दियो ।', 'गरिदियो ।'), ('खाइ सक्यो ।', 'खाइसक्यो ।'), ('चल्नु पर्थ्यो ।', 'चल्नु पर्थ्यो ।'), ('छुट्ने छ ।', 'छुट्ने छ ।'),
                ('उसले काम गर्नुपर्छ ।', 'उसले काम गर्नु पर्छ ।'), ('हुनुथियो ।', 'हुनु थियो ।'), ('घर बनाउनुपर्नेछ ।', 'घर बनाउनु पर्ने छ ।'),        # book p.52: still split
                ('रामलाई चिन्छौं तिमीले ?', 'रामलाई चिन्छौं तिमीले ?'), ('तिमी भन्छौं ।', 'तिमी भन्छौं ।'), ('तिमी गर्थ्यौं ।', 'तिमी गर्थ्यौं ।'),   # 2nd person: no chandrabindu
                ('हामी भन्छौं ।', 'हामी भन्छौँ ।'), ('हामी चिन्छौं ।', 'हामी चिन्छौँ ।'), ('हामी भन्छौं र तिमी ?', 'हामी भन्छौं र तिमी ?'),
                ('आज चाहीं ।', 'आज चाहिँ ।'), ('आज चाहीँ ।', 'आज चाहिँ ।'), ('आज चाहिँ ।', 'आज चाहिँ ।'),
                ('म तपाई जस्तो ।', 'म तपाईँ जस्तो ।'), ('तपाईहरुको घर ।', 'तपाईँहरूको घर ।'), ('श्रोतहरु ।', 'स्रोतहरू ।'), ('स्रोत हो ।', 'स्रोत हो ।')]:
    check('D8 cues', run(s) == nfc(want), (s, want, run(s)))
    check('D8 cues', run(run(s)) == run(s), s)
# 9h. join cues (kp_context.yaml join_cues), constructed from BIS contexts
for s, want in [('२१ कि.मी मा रहेको ।', '२१ कि.मी मा रहेको ।'), ('सेक्टर १७ बी मा अवस्थित ।', 'सेक्टर १७ बी मा अवस्थित ।'), ('यो को हो ?', 'यो को हो ?'),
                ('गर्न को नआउलान् ?', 'गर्न को नआउलान् ?'), ('१९७० को चुनाउमा ।', '१९७० को चुनाउमा ।'), ('घर बाट आयो ।', 'घरबाट आयो ।'), ('राम की पैदी ।', 'राम की पैदी ।')]:
    check('join cues', run(s) == nfc(want), (s, want, run(s)))
# 9i. KP-RA: repha vs eyelash-ra minimal pairs, ऱ normalization, 3-consonant guard (Rai et al. 2026)
for s, want in [('उसले गऱ्यो ।', 'उसले गर्\u200dयो ।'), ('उसले गर्यो ।', 'उसले गर्\u200dयो ।'), ('कार्य गर्यो ।', 'कार्य गर्\u200dयो ।'), ('सूर्य र्याक ।', 'सूर्य र्\u200dयाक ।'),
                ('पुऱ्याएर ।', 'पुर्\u200dयाएर ।'), ('उसले हेर्यो ।', 'उसले हेर्\u200dयो ।'), ('टक्र्याएको ।', 'टक्र्याएको ।'), ('पर्यावरण र पर्यटन ।', 'पर्यावरण र पर्यटन ।'),
                ('कार्यक्रम कार्यालय ।', 'कार्यक्रम कार्यालय ।'), ('पर्याप्त मर्यादा ।', 'पर्याप्त मर्यादा ।'), ('आश्चर्य ।', 'आश्चर्य ।'), ('गर्‍यो ।', 'गर्‍यो ।'),
                ('काम गर्नुपर्यो ।', 'काम गर्नु पर्\u200dयो ।')]:
    check('KP-RA', run(s) == nfc(want), (s, want, run(s)))
    check('KP-RA', run(run(s)) == run(s), s)
    check('KP-RA', '\u0931' not in run(s), s)
# 9j. KP-RA -यौ / -यौँ (D9 extension)
for s, want in [('हामीले गर्यौं ।', 'हामीले गर्\u200dयौँ ।'), ('तिमीले गर्यौ ।', 'तिमीले गर्\u200dयौ ।'), ('हामी पर्यौ ।', 'हामी पर्\u200dयौ ।'), ('हामीले हेर्यौ ।', 'हामीले हेर्\u200dयौ ।'),
                ('तिमीले गर्यौं ।', 'तिमीले गर्\u200dयौं ।'), ('फक्र्यौ ।', 'फक्र्यौ ।'), ('टक्र्याएको ।', 'टक्र्याएको ।'), ('कार्य सूर्य पर्यावरण ।', 'कार्य सूर्य पर्यावरण ।')]:
    check('KP-RA yau', run(s) == nfc(want), (s, want, run(s)))
    check('KP-RA yau', run(run(s)) == run(s), s)
# 9d. R14 precision: a copula, particle, postposition or the same word is not a host for a joined postposition (p.50)
def r14_suggestions(s): return [e for rec in normalize(R, s)[1] for e in rec['events'] if e['rule'] == 'KP-R14' and e['action'] == 'suggest']
for s in ['को को आए ।', 'यो हो की त्यो ।', 'यो पनि को हो ?', 'राम छ की छैन ?']:
    check('R14 precision', not r14_suggestions(s), (s, r14_suggestions(s)))
for s in ['आज को कुरा हो ।', 'राम्रो सँग बस ।', 'कलेज मा पढ ।', 'अहिले सम्म आएन ।']:
    check('R14 precision', len(r14_suggestions(s)) == 1, (s, r14_suggestions(s)))
    check('R14 precision', run(s) == s, (s, run(s)))   # a suggestion never changes the text
# 9c. D7: name-capable forms are suggestions only; unambiguous tatsama words take the final halant (p.59)
for s, want in [('बुद्धिमान प्रधान आए ।', 'बुद्धिमान प्रधान आए ।'), ('जगत छेत्री आए ।', 'जगत छेत्री आए ।'), ('शरद छेत्री आए ।', 'शरद छेत्री आए ।'),
                ('महान नेता हुन् ।', 'महान नेता हुन् ।'), ('बलवान मान्छे हो ।', 'बलवान मान्छे हो ।'), ('श्रीमान आए ।', 'श्रीमान आए ।'),
                ('आयुष्मान भव ।', 'आयुष्मान भव ।'), ('सम्राट अशोक आए ।', 'सम्राट् अशोक आए ।'), ('भगवान आए ।', 'भगवान् आए ।'), ('भाग्यवान छ ।', 'भाग्यवान् छ ।'), ('धनवान आए ।', 'धनवान आए ।'), ('यथावत राख ।', 'यथावत् राख ।'),
                ('अर्थात तिमी ।', 'अर्थात् तिमी ।'), ('संवत २०८२ ।', 'संवत् २०८२ ।'), ('पार्षद आए ।', 'पार्षद् आए ।'),
                ('उपनिषद पढ ।', 'उपनिषद् पढ ।'), ('भगवत गीता ।', 'भगवत् गीता ।')]:
    check('D7 name policy', run(s) == nfc(want), (s, want, run(s)))
    check('second run changes nothing', run(run(s)) == run(s), s)
# 10. pattern_tests in the rule files, run through the real engine word by word (adversarial: includes must-not-change rows)
for r in rules:
    for t in r.get('pattern_tests', []):
        a, b = nfc(t['in']), nfc(t['out'])
        got, evs = R.word(a)
        # a row is met if the engine applies it, or leaves the word alone and reports it as a suggestion (R12.c)
        suggested = got == a and any(e['action'] == 'suggest' and nfc(e['after']) == b for e in evs)
        check('pattern tests', got == b or suggested, (r['id'], a, b, got))
        check('pattern tests', R.word(b)[0] == b, (r['id'], 'not stable', b, R.word(b)[0]))
for g, (ok, n) in counts.items(): print(f'{g}: {ok}/{n}')
print('rule conflicts:', R.conflicts or 'none', '| dictionary:', 'loaded' if R.heads else 'not loaded')
for f in fails[:80]: print(' FAIL', f)
print(len(fails), 'failures')
sys.exit(1 if fails else 0)
