"""Owner-local candidate input/output contracts; not a Framework admission contract."""
from __future__ import annotations
import hashlib,json,re,unicodedata
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode('utf8')).hexdigest()
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,max_bytes=16*1024*1024):
    p=Path(p);require(p.is_file() and p.stat().st_size<=max_bytes,'missing/oversize JSON: '+str(p))
    return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,d):
    p=Path(p);p.write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf8')
def exact(a,b):return isinstance(a,str) and isinstance(b,str) and unicodedata.normalize('NFC',a).casefold()==unicodedata.normalize('NFC',b).casefold()
QID=re.compile(r'Q[1-9][0-9]*\Z');PID=re.compile(r'P[1-9][0-9]*\Z')
PROPERTIES=('P31','P279','P37','P50')
LANGS=('fr','en')
def plain(s):
    s=re.sub(r"'{2,5}",'',s)
    s=re.sub(r'\[\[([^\[\]|]+)(?:\|([^\[\]]+))?\]\]',lambda m:m.group(2) or m.group(1),s)
    require(not any(x in s for x in ('[[',']]','{{','}}','<','>')),'unsupported markup')
    return s
def source_check(row,base):
    d=row.get('source')
    if d is None:return {'kind':'user_text_unverified','source_verified':False,'private_projection_eligible':False}
    require(isinstance(d,dict) and set(d)-{'source_scope'}=={'path','sha256','revision_url','source_id','start','end','markup'},'invalid source envelope')
    scope=d.get('source_scope','documentary')
    require(scope in ('documentary','authored_test_fixture'),'invalid source scope')
    require(isinstance(d['path'],str) and len(d['path'])<=1024,'source path')
    p=Path(d['path']);p=(base/p).resolve() if not p.is_absolute() else p.resolve()
    require(p.is_file() and p.stat().st_size<=2*1024*1024 and re.fullmatch(r'[a-f0-9]{64}',d['sha256']) and sha(p)==d['sha256'],'exact document SHA mismatch')
    body=p.read_bytes().decode('utf8');start,end=d['start'],d['end']
    require(type(start)==type(end)==int and 0<=start<end<=len(body) and end-start<=500,'source span budget')
    quote=body[start:end]
    require(d['markup'] in ('plain','wikitext') and (plain(quote) if d['markup']=='wikitext' else quote)==row['text'],'source quote mismatch')
    require(re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',d['source_id']) and isinstance(d['revision_url'],str) and len(d['revision_url'])<=500 and (d['revision_url'].startswith('https://') or d['revision_url'].startswith('urn:')),'source identity/locator')
    fixture=scope=='authored_test_fixture'
    if fixture:require(d['revision_url'].startswith('urn:sentient:qualification:') and d['markup']=='plain','fixture source locator/markup')
    else:require(not d['revision_url'].startswith('urn:sentient:qualification:'),'fixture cannot masquerade as documentary source')
    return {'kind':'authored_test_fixture_bytes_verified_not_documentary' if fixture else 'source_bytes_verified_not_truth_attested','source_scope':scope,'source_verified':True,'private_projection_eligible':not fixture,'fixture_projection_eligible':fixture,'path':str(p),'sha256':d['sha256'],'revision_url':d['revision_url'],'source_id':d['source_id'],'start':start,'end':end,'markup':d['markup'],'quote':quote}
def validate_inputs(p):
    d=read(p,512*1024);require(set(d)=={'format','rows'} and d['format']=='sentient.linguistic.input/1','input format')
    require(isinstance(d['rows'],list) and 1<=len(d['rows'])<=24,'input row budget')
    out=[];ids=set()
    for r in d['rows']:
        require(isinstance(r,dict) and set(r)<= {'id','language','text','source'} and {'id','language','text'}<=set(r),'input row shape')
        require(isinstance(r['id'],str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}',r['id']) and r['id'] not in ids,'invalid/duplicate input id')
        require(isinstance(r['language'],str) and re.fullmatch(r'[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*',r['language']),'invalid language')
        t=r['text'];require(isinstance(t,str) and 1<=len(t)<=500 and t==t.strip() and not any(ord(c)<32 for c in t),'invalid text/length')
        ids.add(r['id'])
        try:s=source_check(r,Path(p).resolve().parent)
        except Exception as e:s={'kind':'invalid_source_envelope','source_verified':False,'private_projection_eligible':False,'reason':str(e)}
        out.append({'id':r['id'],'language':r['language'],'text':t,'source':s})
    return out
