"""Exact-headword test: Nepali words against Monier-Williams (CDSL csl-orig, CC BY-NC-SA 3.0).
Usage: python3 -I mw_match.py mw.txt sabdakosh.json rules_dir"""
import re,sys,json,yaml,glob,random
V=dict(zip('aAiIuUfFxXeEoO',['अ','आ','इ','ई','उ','ऊ','ऋ','ॠ','ऌ','ॡ','ए','ऐ','ओ','औ']))
M=dict(zip('aAiIuUfFxXeEoO',['','ा','ि','ी','ु','ू','ृ','ॄ','ॢ','ॣ','े','ै','ो','ौ']))
C=dict(zip('kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh','क ख ग घ ङ च छ ज झ ञ ट ठ ड ढ ण त थ द ध न प फ ब भ म य र ल व श ष स ह'.split()))
O={'M':'ं','H':'ः','~':'ँ',"'":'ऽ','L':'ळ'}
def deva(s):
    out,cons='',False
    for ch in s:
        if ch in C or ch=='L':
            if cons: out+='्'
            out+=C.get(ch,'ळ'); cons=True
        elif ch in V:
            out+=M[ch] if cons else V[ch]; cons=False
        elif ch in O:
            out+=O[ch]; cons=False
        else: return None
    return out+('्' if cons else '')
def fold(w):
    """Spell a homorganic nasal + virama as anusvara, so both Sanskrit spellings match."""
    w=w.replace('‌','').replace('‍','')
    return re.sub(r'ङ्(?=[कखगघ])|ञ्(?=[चछजझ])|ण्(?=[टठडढ])|न्(?=[तथदध])|म्(?=[पफबभ])','ं',w)
mw_path,dic,rules=sys.argv[1:4]
mw={fold(d) for d in (deva(k) for k in re.findall(r'<k1>([^<]+)<k2>',open(mw_path,encoding='utf-8').read())) if d}
heads=sorted({x['word'].strip() for x in json.load(open(dic,encoding='utf-8')) if x.get('word') and ' ' not in x['word'].strip()})
hit=[h for h in heads if fold(h) in mw]
print('MW headwords (Devanagari, distinct):',len(mw))
print('Shabdakosh single-word headwords:',len(heads),' exact MW match:',len(hit),f'({100*len(hit)/len(heads):.1f}%)')
R={}
for f in glob.glob(rules+'/kp_rules_*.yaml'):
    for r in yaml.safe_load(open(f,encoding='utf-8'))['rules']: R[r['id']]=r
def forms(ids,key):
    s=set()
    for i in ids:
        for c in R[i].get('corrections') or []:
            v=c[key]; 
            for w in (v if isinstance(v,list) else [v]):
                if ' ' not in str(w): s.add(str(w))
    return s
tat=forms(['KP-R01'],'right')
for m in R['KP-R01'].get('must_not_change') or []: tat|={str(w) for w in m['words'] if ' ' not in str(w)}
nonr=forms(['KP-R02','KP-R05','KP-R07'],'right')-tat
nonw=forms(['KP-R02','KP-R05','KP-R07'],'wrong')-tat
for name,s in (('book tatsama words (should match)',tat),('book NON-tatsama correct spellings (should not match)',nonr),('book NON-tatsama WRONG spellings (should not match)',nonw)):
    h=sorted(w for w in s if fold(w) in mw)
    print(f'\n{name}: {len(h)} of {len(s)} match'); print(' matched:',' '.join(h)); print(' unmatched:',' '.join(sorted(s-set(h))))
print('\ncitation forms:',{w:fold(w) in mw for w in 'राजा राजन् विद्वान् विद्वस् जगत् जगत'.split()})
print('dictionary has:',{w:w in set(heads) for w in 'राजा विद्वान् जगत् जगत'.split()})
random.seed(5); print('\nrandom matched headwords:',' '.join(random.sample(hit,40)))
