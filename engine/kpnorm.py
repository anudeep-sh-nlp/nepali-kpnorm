"""kpnorm 0.2: Kalebung Prastavana orthographic normalizer for Nepali.

Every change comes from a rule file entry and is reported with its rule and book page.
What the rules do not decide is left as written. Needs only PyYAML; the dictionary is optional.

usage: python3 kpnorm.py --rules DIR [--lexicon dict.json] [--trace out.jsonl] [--html] [input.txt]
"""
import argparse, glob, html, json, os, re, sys, unicodedata
import yaml

ZWNJ, ZWJ, VIRAMA = '‌', '‍', '्'
nfc = lambda s: unicodedata.normalize('NFC', s)
strip = lambda s: s.replace(ZWNJ, '')
DEV = '[ऀ-ॿ\u200d]'                                       # Devanagari, including the joiner in पुर्‍याउ
WORD = re.compile('[ऀ-ॣॱ-ॿ‌‍]+')
PROTECTED_SPAN = re.compile(r'(?:https?://|www\.)\S+|\S+@\S+\.\S+|[#@][^\s।,]+|`[^`\n]*`|\b[A-Za-z]:\\\S+')   # URLs, emails, #tags, @names, `code`, C:\paths
# Dotted abbreviations (p.54) are kept exactly as written (default D2).
ABBREV = re.compile('(?:(?<![ऀ-ॿ])[ऀ-ॣ]{1,3}\\.\\s?){2,}')

# Language guard. These word lists are project engineering, not rules of the book.
HINDI = set('हैं था थी थे नहीं और में से का की के को यह वह लिए गया गयी हुआ रहा रही रहे भी क्या कि पर ने हो'.split())
# 'है' is left out on purpose: it is also a very common Nepali particle.
HINDI_ONLY = set('हैं हूँ नहीं और में लिए गया गयी हुआ यह वह क्या रहा रही'.split())
MARATHI_ONLY = set('आहे आहेत आणि नाही होते झाले'.split())
NEPALI = set('छ छन् छु छौ छौँ छौं हो थियो थिए थिइन् र मा को का की ले लाई यो त्यो पनि भने गर्न गर्ने गरेको भएको हुन्छ अनि तर'.split())
NEPALI_ENDING = re.compile('(?:हरू|हरु|लाई|देखि|्छ|्छन्|ेको|नुभयो|एका|िन्छ|्यो)$')

INFLECT = ['हरूलाई', 'हरूको', 'हरूका', 'हरूकी', 'हरूले', 'हरूमा', 'हरू', 'लाई', 'बाट', 'देखि', 'सम्म', 'सँग',
           'को', 'का', 'की', 'ले', 'मा', 'मै',
           'पर्तिर', 'बमोजिम', 'अनुसार']                   # printed joined on p.50 (घरपर्तिर, कानुनबमोजिम, नियमअनुसार); a stem respelling does not depend on position


def clean(text, from_html=False):
    """Web pre-stage: remove markup and invisible debris without touching meaningful joiners."""
    if from_html:
        text = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', text)
        text = re.sub(r'(?i)<(br|/p|/div|/li|/h\d)\b[^>]*>', '\n', text)
        text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
    text = nfc(text)
    # vowel letters typed as two pieces, common on the web
    for bad, good in (('अा', 'आ'), ('अो', 'ओ'), ('अौ', 'औ'), ('आे', 'ओ'), ('आै', 'औ'), ('एे', 'ऐ')):
        text = text.replace(bad, good)
    text = re.sub('[​⁠﻿­]', '', text)
    text = re.sub('[   ]', ' ', text)
    text = re.sub(f'(?<!{VIRAMA}){ZWNJ}', '', text)            # ZWNJ means something only after virama
    text = re.sub(f'{ZWNJ}(?![क-हक़-य़])', '', text)  # and only before a consonant
    text = re.sub(f'(?<!{VIRAMA}){ZWJ}', '', text)
    text = re.sub(f'{ZWNJ}{{2,}}', ZWNJ, text)
    return re.sub(r'[ \t]+', ' ', text)


def language(sentence):
    """'ne' only when nothing points elsewhere; otherwise the sentence is not touched."""
    letters = [c for c in sentence if c.isalpha()]
    if not letters: return 'none'
    if sum('ऀ' <= c <= 'ॿ' for c in sentence) < 0.5 * len(letters): return 'other'
    words = [strip(w) for w in WORD.findall(sentence)]
    ne = sum(w in NEPALI for w in words) + sum(bool(NEPALI_ENDING.search(w)) for w in words)
    hi_only = sum(w in HINDI_ONLY for w in words)
    if sum(w in MARATHI_ONLY for w in words) > ne: return 'other'
    if hi_only and (hi_only >= ne or sum(w in HINDI for w in words) > ne): return 'other'
    return 'ne'


class Rules:
    def __init__(self, rules_dir, lexicon=None, use_linear=True):
        self.use_linear = use_linear
        self.single, self.phrase, self.protected, self.patterns = {}, {}, set(), []
        self.person2 = False                                     # set per sentence by normalize_sentence: a 2nd-person pronoun is present
        self.by_id, self.lexicon_rule = {}, None
        for path in sorted(glob.glob(os.path.join(rules_dir, 'kp_rules_*.yaml'))):
            for rule in yaml.safe_load(open(path, encoding='utf-8'))['rules']: self._add(rule)
        self.context = yaml.safe_load(open(os.path.join(rules_dir, 'kp_context.yaml'), encoding='utf-8'))
        self.heads = set()
        if lexicon:
            d = json.load(open(lexicon, encoding='utf-8'))
            if isinstance(d, dict): d = next(v for v in d.values() if isinstance(v, list))
            self.heads = {strip(nfc(e['word'])) for e in d if 'word' in e}
        self.conflicts = []
        for table in (self.single, self.phrase):
            for key, rows in table.items():
                targets = {tuple(r['right']) for r in rows}
                if len(targets) > 1: self.conflicts.append((key, sorted(targets)))

    def _add(self, rule, parent=None):
        self.by_id[rule['id']] = rule
        for part in rule.get('parts', []): self._add(part, rule)
        for group in rule.get('must_not_change', []):
            for w in group['words']:
                w = strip(nfc(w))
                if ' ' not in w: self.protected.add(w)
        for group in rule.get('book_lexicon', []):
            self.protected.update(strip(nfc(w)) for w in group['words'])
        for c in rule.get('corrections', []):
            right = c['right'] if isinstance(c['right'], list) else [c['right']]
            right = [nfc(x) for x in right]
            action = c.get('action', rule.get('action', 'suggest'))
            row = {'rule': rule['id'], 'page': c.get('page', rule.get('page')), 'right': right,
                   'action': 'suggest' if len(right) > 1 and action == 'apply' else action,
                   'evidence': c.get('evidence'), 'note': c.get('note'), 'suffix_policy': rule.get('suffix_policy'), 'person_sensitive': c.get('person_sensitive')}
            wrong = nfc(c['wrong'])
            if rule['id'] == 'KP-R13': continue                  # handled by clusters
            key = tuple(strip(wrong).split(' '))
            if len(key) == 1: self.single.setdefault(key[0], []).append(row)
            else: self.phrase.setdefault(key, []).append(row)
            if len(right) == 1 and ' ' not in right[0]: self.protected.add(strip(right[0]))
        prot = tuple(strip(nfc(w)) for g in rule.get('must_not_change', []) for w in g['words'])
        for p in rule.get('patterns', []):
            self.patterns.append(dict(p, rule=rule['id'], re=re.compile(p['regex']), prot=prot if p.get('protect_prefix') else ()))

    # ---- one word ---------------------------------------------------------
    def word(self, tok):
        """Apply the word rules until the word stops changing. -> (new_token, events)"""
        events = []
        for step in range(4):
            new, ev = self._word_once(tok)
            for e in ev:
                if (step == 0 or e['action'] == 'apply') and e not in events: events.append(e)
            if new == tok: break
            tok = new
        return tok, events

    def _word_once(self, tok):
        """One round. Events have rule, page, action, before, after."""
        ev, raw = [], tok
        for p in self.patterns:                                  # patterns that work on the raw form
            if p.get('on_raw') and p['re'].search(tok) and not any(strip(tok).startswith(w) for w in p['prot']):
                new = p['re'].sub(p['replace'], tok)
                act = 'suggest' if self.person2 and p.get('person_sensitive') and p['action'] == 'apply' else p['action']
                ev.append(self._event(p['rule'], p.get('page'), act, tok, new, 'person-dependent: 2nd person is written without chandrabindu' if act != p['action'] else None))
                if act == 'apply': tok = new
        form = strip(tok)
        rows = self.single.get(form)
        if rows:
            return self._listed(tok, form, rows, '', ev)
        if form in self.protected: return tok, ev
        for end in INFLECT:                                      # listed word carrying case or plural endings, up to two (हरू + अनुसार)
            if not form.endswith(end): continue
            rest = form[:-len(end)]
            for end2 in ('',) + tuple(INFLECT):
                if end2 and not rest.endswith(end2): continue
                stem, suffix = rest[:len(rest) - len(end2)], end2 + end
                if len(stem) >= 3 and stem in self.single and form not in self.heads:
                    rows = [r for r in self.single[stem] if ' ' not in r['right'][0]]
                    if rows: return self._listed(tok, stem, rows, suffix, ev)
                if len(stem) >= 2 and stem in self.protected:
                    return tok, ev
        new = self._verb_stem(form)
        if new:
            rule, page, out = new
            ev.append(self._event(rule, page, 'apply', tok, out))
            return out, ev
        for p in self.patterns:
            if p.get('on_raw') or not p['re'].search(form): continue
            out = p['re'].sub(p['replace'], form)
            act = 'suggest' if self.person2 and p.get('person_sensitive') and p['action'] == 'apply' else p['action']
            ev.append(self._event(p['rule'], p.get('page'), act, tok, out, 'person-dependent: 2nd person is written without chandrabindu' if act != p['action'] else None))
            if act == 'apply': tok, form = out, out
            else: break
        if 'ं' in form and self.heads and form not in self.heads and not any(e['rule'] == 'KP-R12' for e in ev):
            variants = {form[:i] + 'ँ' + form[i + 1:] for i, c in enumerate(form) if c == 'ं'}
            hit = sorted(variants & self.heads)
            if len(hit) == 1:
                # inside a word the dot may stand for a nasal consonant, so only a final one is changed
                act = 'apply' if form.endswith('ं') and form.count('ं') == 1 else 'suggest'
                ev.append(self._event('KP-R12', 29, act, tok, hit[0], 'R12.d: only the chandrabindu form is a headword'))
                if act == 'apply': tok = hit[0]
        return tok, ev

    def _listed(self, tok, form, rows, end, ev):
        targets = {tuple(r['right']) for r in rows}
        r = rows[0]
        if len(targets) > 1:
            ev.append(self._event('+'.join(x['rule'] for x in rows), r['page'], 'abstain', tok, tok, 'rules disagree'))
            return tok, ev
        action = r['action']
        if action == 'context': return tok, ev                   # decided by the context pass
        if self.person2 and action == 'apply' and r.get('person_sensitive'):
            action = 'suggest'                                   # 2nd-person subject: the verb takes no chandrabindu (D8)
        if end and action == 'apply' and r.get('suffix_policy') == 'suggest':
            action = 'suggest'                                   # position-dependent rule (word-final halant): the book gives bare forms only
        after = r['right'][0] + end
        if len(r['right']) == 1 and after == tok: return tok, ev  # row differs from the word only by a joiner it already lacks: no event
        ev.append(self._event(r['rule'], r['page'], action, tok, after if len(r['right']) == 1 else ' | '.join(x + end for x in r['right']), r['note']))
        return (after if action == 'apply' else tok), ev

    def _verb_stem(self, form):
        r3 = self.by_id.get('KP-R03', {})
        for v in r3.get('verb_stems', []):
            if form.startswith(v['wrong']) and form[len(v['wrong']):] in r3['verb_endings']:
                return 'KP-R03', v['page'], v['right'] + form[len(v['wrong']):]
        return None

    @staticmethod
    def _event(rule, page, action, before, after, note=None):
        e = {'rule': rule, 'page': page, 'action': action, 'before': before, 'after': after}
        if note: e['note'] = note
        return e

    # ---- two words ---------------------------------------------------------
    def pair(self, a, b, left='', gap='', nxt=''):
        """Decide whether two neighbouring words should be written together. -> (joined or None, event)
        left = word before a, gap = text between them, nxt = word after b ('' when punctuation lies between)."""
        fa, fb = strip(a), strip(b)
        rows = self.phrase.get((fa, fb))
        if rows and len({tuple(r['right']) for r in rows}) == 1:
            r = rows[0]
            ev = self._event(r['rule'], r['page'], r['action'], f'{a} {b}', r['right'][0], r['note'])
            return (r['right'][0] if r['action'] == 'apply' else None), ev
        r14, r17 = self.by_id.get('KP-R14', {}), self.by_id.get('KP-R17', {})
        if fb in r14.get('join_always', []) and fa not in ('र', 'तर', 'अनि', 'कि', 'वा') and not fa.endswith(VIRAMA):
            joined = a + b.replace('हरु', 'हरू')
            return joined, self._event('KP-R14', 50, 'apply', f'{a} {b}', joined)
        for c in r14.get('classifiers', []):
            if fb.startswith(c) and (fa in r14['number_words'] or re.fullmatch('[०-९]+', fa)):
                if fa == 'छ' or re.fullmatch('[०-९]+', fa):
                    return None, self._event('KP-R14', 50, 'suggest', f'{a} {b}', a + b)
                return a + b, self._event('KP-R14', 50, 'apply', f'{a} {b}', a + b)
        for s in r14.get('join_suggest', []):
            if fb == s and fa != fb and fa not in r14.get('not_hosts', []):
                if self._no_join_cue(fa, fb, left, gap, nxt): return None, None
                return None, self._event('KP-R14', 50, 'suggest', f'{a} {b}', a + b, 'may be a separate word')
        if fa[-1:] in ('ि', 'इ') and any(fb.startswith(v) for v in r17.get('vectors', [])) and self._absolutive(fa):
            return None, self._event('KP-R17', 51, 'suggest', f'{a} {b}', a + b, 'join if this is one compound verb')
        return None, None

    def _no_join_cue(self, fa, fb, left, gap, nxt):
        """kp_context.yaml join_cues: contexts where a suggested join is wrong. They only silence a suggestion."""
        c = self.context.get('join_cues') or {}
        if c.get('host_after_dot') and gap.strip() == '.': return True                       # कि.मी मा: tail of an abbreviation
        u = c.get('unit_host_after_digit')
        if u and re.search(r'[०-९0-9]\s*$', gap) and len(fa) <= u['max_len']: return True   # १७ बी मा, ५ मी मा
        if fb == 'को' and nxt and (nxt in c.get('question_ko_next', []) or any(nxt.endswith(e) for e in c.get('question_ko_next_ending', []))): return True   # को = who
        return False

    def _absolutive(self, w):
        if w.endswith('ि'): return (w[:-1] + VIRAMA + 'नु') in self.heads or (w[:-1] + 'नु') in self.heads
        return (w[:-1] + 'नु') in self.heads

    def split(self, tok):
        """Verb written solid that the book writes apart (17.4, 17.5, 17.6, auxiliaries)."""
        parts = self._split_once(strip(tok))
        if not parts: return tok, None
        head, tail, page = parts
        done = [head]
        while True:                                              # the part split off may itself be solid
            more = self._split_once(tail)
            if not more: break
            done.append(more[0]); tail = more[1]
        out = ' '.join(done + [tail])
        if head.endswith('नु') and parts[1] in self.by_id.get('KP-R17', {}).get('homograph_tails', []):
            return tok, self._event('KP-R17', page, 'suggest', tok, out, 'honorific or not: undecidable, left as written')
        return out, self._event('KP-R17', page, 'apply', tok, out)

    def _split_once(self, form):
        if form in self.protected or form in self.single: return None
        # stems that can stand before न/नु/ने without a virama; the last two cover causatives (बनाउ, पठाउ, आउ)
        open_stem = f'(?:जा|खा|हु|दि|लि|रु|धु|गा|पि|पिउ|{DEV}*ाउ|{DEV}*आउ)'
        stem = f'(?:{open_stem}|{DEV}*[क-ह]{VIRAMA})'
        tries = [
            (f'({stem}नु)(पर्[ऀ-ॿ‍]*|थियो|हुन्छ|हुन्थ्यो)', 52),
            (f'({stem}ने)(छ|छु|छन्|छौँ|हुँदा)', 52),
            (f'({stem}न)(सक्[ऀ-ॿ‍]*|लाग्[ऀ-ॿ‍]*|पाउँछ)', 52),
            ('([ऀ-ॿ]{2,}(?:दो|दा|दै|दी))(थियो|थिए|थिइन्|होला|होलान्|हुने|हो)', 52),
            ('([ऀ-ॿ]{2,}(?:्छ|्छन्|थियो))(होला|होलान्|होलिन्)', 52),
            ('([ऀ-ॿ]+(?:ेको|ेका|ेकी|एको|एका|एकी))(छ|छु|छन्|छौँ|थियो|थिए|थिइन्)', 30),
        ]
        for rx, page in tries:
            m = re.fullmatch(rx, form)
            if m: return m.group(1), m.group(2), page
        return None

    # ---- last pass ---------------------------------------------------------
    def linear(self, tok):
        r13 = self.by_id.get('KP-R13')
        if not r13 or not self.use_linear: return tok, None
        out = tok
        for cl in sorted(CLUSTERS, key=len, reverse=True):
            out = out.replace(cl, cl.replace(VIRAMA, VIRAMA + ZWNJ))
        if out == tok: return tok, None
        return out, self._event('KP-R13', 29, r13.get('default_action', 'apply'), tok, out, 'linear conjunct (decision D3)')


# Clusters listed for KP-R13 in its rule file (default_action note).
CLUSTERS = [c.replace('्', VIRAMA) for c in ['ङ्क', 'ङ्ख', 'ङ्ग', 'ङ्घ', 'ङ्म', 'ट्ट', 'ढ्न', 'ड्न', 'ड्ग']]


def context_pass(rules, words, joined_to_next):
    """Ambiguous words: decide from the neighbours; never across punctuation."""
    spec, events = rules.context, []
    ends = spec['endings']

    def is_form(token, cue):
        if not token.startswith(cue): return False
        rest = token[len(cue):]
        while rest:
            e = next((e for e in sorted(ends, key=len, reverse=True) if rest.startswith(e)), None)
            if e is None: return False
            rest = rest[len(e):]
        return True

    def follower(k, n):
        if k + n >= len(words) or not all(joined_to_next[k:k + n]): return ''
        return strip(words[k + n])

    for k, tok in enumerate(words):
        form = strip(tok)
        for e in spec['words']:
            w, t = e['word'], e['target']
            if form == w:
                nxt, after = follower(k, 1), follower(k, 2)
                u = e.get('unsure_if')
                if nxt in e.get('keep_if_next', []) or any(nxt.startswith(p) for p in e.get('keep_if_next_prefix', [])):
                    d = 'keep'
                elif u and nxt == u['next'] and any(after.startswith(p) for p in u['after_prefix']):
                    d = 'suggest'
                elif any(is_form(nxt, c) for c in spec['cue_sets'].get(e.get('change_if_next'), [])) or any(
                        nxt.startswith(p) for p in e.get('change_if_next_prefix', [])):
                    d = 'apply'
                else:
                    d = 'suggest'
            elif form.startswith(w) and any(is_form(form[len(w):], c) for c in e.get('change_if_joined', [])):
                d = 'apply'
            else:
                continue
            if d == 'apply' and e.get('max_action') == 'suggest': d = 'suggest'
            new = t + form[len(w):]
            events.append((k, Rules._event(e['rule'], rules.by_id[e['rule']].get('basis_pages', [None])[0] if isinstance(rules.by_id[e['rule']].get('basis_pages'), list) else None,
                                           d, tok, new if d != 'keep' else tok, 'decided from neighbouring words')))
            if d == 'apply': words[k] = new
    return events


def normalize_sentence(rules, sentence, rounds=3):
    """Normalize one sentence. Returns (text, events).

    Every event carries 'word' (number of the first word it covers, counted in the sentence as given),
    'start' and 'end' (character positions in that sentence) and 'original' (the text found there).
    One round is meant to be enough; further rounds are a safety net and keep the same positions."""
    if language(sentence) != 'ne':
        return sentence, []
    frozen = [m.span() for rx in (PROTECTED_SPAN, ABBREV) for m in rx.finditer(sentence)]
    spans = [m.span() for m in WORD.finditer(sentence)
             if not any(m.start() < b and a < m.end() for a, b in frozen)]
    if not spans: return sentence, []
    words = [sentence[a:b] for a, b in spans]
    cues = rules.by_id.get('KP-R12', {}).get('second_person_cues', [])
    rules.person2 = any(strip(w).startswith(c) for w in words for c in cues)   # 2nd-person subject: -छौं is -छौ, not -छौँ
    gaps = [sentence[:spans[0][0]]] + [sentence[spans[i][1]:spans[i + 1][0]] for i in range(len(spans) - 1)] + [sentence[spans[-1][1]:]]
    near = [gaps[i + 1] == ' ' for i in range(len(words) - 1)] + [False]
    org = [(a, b, n) for n, (a, b) in enumerate(spans)]          # where each current word came from
    events, seen = [], set()

    def log(e, k, round_, last=None):
        a, b, n = org[k]
        if last is not None: b = org[last][1]
        key = (e['rule'], e['action'], a, b, e['after'])
        if key in seen or (round_ and e['action'] != 'apply'): return
        seen.add(key)
        events.append(dict(e, word=n, start=a, end=b, original=sentence[a:b]))

    for r in range(rounds):
        was = (list(words), list(gaps))
        for k, ev in context_pass(rules, words, near): log(ev, k, r)
        for k, tok in enumerate(words):
            words[k], ev = rules.word(tok)
            for e in ev: log(e, k, r)
        k = 0
        while k < len(words) - 1:                                # spacing: join
            if near[k]:
                joined, ev = rules.pair(words[k], words[k + 1], words[k - 1] if k else '', gaps[k], words[k + 2] if k + 2 < len(words) and near[k + 1] else '')
                if ev: log(ev, k, r, k + 1)
                if joined and ' ' not in joined:
                    joined, more = rules.word(joined)            # the joined word may need spelling rules
                    org[k] = (org[k][0], org[k + 1][1], org[k][2])
                    words[k], near[k], gaps[k + 1] = joined, near[k + 1], gaps[k + 2]
                    del words[k + 1], near[k + 1], gaps[k + 2], org[k + 1]
                    for e in more: log(e, k, r)
                    continue
            k += 1
        k = 0
        while k < len(words):                                    # spacing: split
            out, ev = rules.split(words[k])
            if ev: log(ev, k, r)
            if ev and ev['action'] == 'apply':
                pieces = out.split(' ')
                extra = len(pieces) - 1
                words[k:k + 1] = pieces
                org[k:k + 1] = [org[k]] * len(pieces)
                gaps[k + 1:k + 1] = [' '] * extra
                near[k:k] = [True] * extra
                for j in range(k, k + len(pieces)):              # each new word gets the spelling rules
                    words[j], more = rules.word(words[j])
                    for e in more: log(e, j, r)
                k += extra
            k += 1
        for k, tok in enumerate(words):                          # linear conjuncts, last
            words[k], ev = rules.linear(tok)
            if ev: log(ev, k, r)
        if (words, gaps) == was: break
    out = gaps[0] + ''.join(w + g for w, g in zip(words, gaps[1:]))
    return out, events


def sentences(text):
    return [s for s in re.findall(r'[^।॥?!\n]*(?:[।॥?!]+[^\S\n]*)?\n?', text) if s]


def normalize(rules, text, from_html=False):
    """Normalize a whole text. Returns (text, records). Event positions refer to each record's 'input'."""
    if from_html: text = clean(text, True)
    out, records = [], []
    for n, raw in enumerate(sentences(text)):
        sent = clean(raw)
        new, events = normalize_sentence(rules, sent)
        out.append(new)
        record = {'sentence': n, 'language': language(sent), 'input': sent, 'output': new, 'events': events}
        if raw != sent: record['before_cleanup'] = raw
        records.append(record)
    return ''.join(out), records


__version__ = '0.3.1'


def default_rules_dir():
    """Rules next to a source checkout, else the copy installed under <prefix>/share/kpnorm/rules."""
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.path.join(here, '..', 'rules'), os.path.join(sys.prefix, 'share', 'kpnorm', 'rules'),
              os.path.join(getattr(sys, 'base_prefix', sys.prefix), 'share', 'kpnorm', 'rules'),
              os.path.join(os.path.expanduser('~'), '.local', 'share', 'kpnorm', 'rules')):
        if os.path.isfile(os.path.join(d, 'kp_context.yaml')): return os.path.normpath(d)
    raise SystemExit('kpnorm: rules directory not found; pass --rules DIR')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('input', nargs='?')
    ap.add_argument('--rules', default=None, help='rules directory (default: the copy next to the source or installed with the package)')
    ap.add_argument('--version', action='version', version='kpnorm ' + __version__)
    ap.add_argument('--lexicon')
    ap.add_argument('--trace')
    ap.add_argument('--html', action='store_true')
    ap.add_argument('--no-linear', action='store_true', help='do not rewrite conjuncts in linear form (KP-R13)')
    a = ap.parse_args(argv)
    rules = Rules(a.rules or default_rules_dir(), a.lexicon, not a.no_linear)
    text = open(a.input, encoding='utf-8').read() if a.input else sys.stdin.read()
    out, records = normalize(rules, text, a.html)
    sys.stdout.write(out)
    if a.trace:
        with open(a.trace, 'w', encoding='utf-8') as f:
            for r in records: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    n = {k: sum(e['action'] == k for r in records for e in r['events']) for k in ('apply', 'suggest', 'abstain', 'keep')}
    print(f"\n[kpnorm] sentences {len(records)}, left alone as not Nepali {sum(r['language'] == 'other' for r in records)}, "
          f"changes {n['apply']}, suggestions {n['suggest']}", file=sys.stderr)


if __name__ == '__main__':
    main()
