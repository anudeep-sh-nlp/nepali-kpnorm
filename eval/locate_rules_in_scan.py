"""Locate each rule correction in the scanned book, using Tesseract OCR text of the page halves.
usage: python3 eval/locate_rules_in_scan.py OCR_DIR   (OCR_DIR holds h<PDFpage><L|R>.txt made with `tesseract ... -l hin --psm 4`;
book page p >= 25 is PDF page p//2+1, left half if p is even). Hindi OCR is noisy: this finds candidates for a visual check, it verifies nothing.
Do not commit the OCR text: it is derived from the copyrighted book (CLAUDE.md, rights hygiene)."""
import glob, yaml, re, unicodedata, collections, json, sys
OCR = sys.argv[1]
def skel(s):
    s=unicodedata.normalize('NFC',s)
    return re.sub('[^क-हअ-औ]','',s)        # consonants and independent vowels only
def pagetext(p):
    n=p//2+1; side='L' if p%2==0 else 'R'
    try: return open(f'{OCR}/h{n}{side}.txt',encoding='utf-8').read()
    except FileNotFoundError: return ''
cache={}
def words_skels(p):
    if p not in cache:
        txt=pagetext(p); cache[p]=(set(skel(w) for w in re.findall('[ऀ-ॿ‌‍]+',txt)), skel(txt))
    return cache[p]
def found(word,p):
    ws,full=words_skels(p); k=skel(word)
    if len(k)<2: return None
    return k in ws or (len(k)>=3 and k in full)
def walk(r):
    for q in r.get('parts',[]) or []: yield from walk(q)
    yield r
res=collections.defaultdict(list)
for f in sorted(glob.glob('rules/kp_rules_*.yaml')):
    for top in yaml.safe_load(open(f,encoding='utf-8'))['rules']:
        for r in walk(top):
            for c in r.get('corrections',[]) or []:
                p=c.get('page') or (r.get('resolution_pages') or r.get('basis_pages') or r.get('pages') or [None])[0]
                if isinstance(p,list): p=p[0]
                rights=c['right'] if isinstance(c['right'],list) else [c['right']]
                act=c.get('action',r.get('default_action')); ev=c.get('evidence')
                ws=[c['wrong']]+rights
                # words of the phrase
                toks=[t for w in ws for t in w.split() ]
                at=[found(t,p) for t in toks]; near=[found(t,q) for t in toks for q in (p-1,p+1) if 25<=q<=59]
                if any(a for a in at): cls='on_page'
                elif any(near): cls='neighbour_page'
                else:
                    anywhere=any(found(t,q) for t in toks for q in range(25,60))
                    cls='other_page' if anywhere else 'not_found'
                res[(ev,act,cls)].append((f.split('kp_rules_')[1][:-5],r['id'],c['wrong'],rights[0],p))
for k in sorted(res,key=str): print(k,len(res[k]))
json.dump({str(k):v for k,v in res.items()},open(sys.argv[2] if len(sys.argv)>2 else '/dev/null','w'),ensure_ascii=False)
