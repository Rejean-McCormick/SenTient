"""Bounded lexical selection, lossless sense grouping, and source-span lexical probes."""
from __future__ import annotations
import re,json,hashlib,collections,unicodedata
ID=r"[A-Za-z_][A-Za-z0-9_']*"
STR=r'"(?:[^"\\\r\n]|\\["\\nt])*"'
CAT={'N','N2','N3','PN','A','A2','V','V2','V3','VS','VQ','VV','V2V','V2S','V2Q','VA','V2A','Adv','AdV','AdA','AdN','CAdv','Prep'}
OPS=set('mkN mkN2 mkN3 mkA mkA2 mkV mkV2 mkV3 mkVS mkVQ mkVV mkV2V mkV2S mkV2Q mkVA mkV2A mkAdv mkAdV mkAdA mkAdN mkCAdv mkPN mkPrep mkPost masculine feminine neuter human nonhuman masc fem noPrep accusative genitive dative prefixA compoundA simpleA invarA irregAdv partV reflV auxVV infVV ingVV ingV2V verbalN variants'.split())
ABS=re.compile(r'^\s*(?:fun\s+)?('+ID+r')\s*:\s*([A-Za-z0-9]+)\s*;')
LIN=re.compile(r'^\s*(?:lin\s+)?('+ID+r')\s*=\s*(.+)\s*;\s*(?:--.*)?$')
TOK=re.compile(STR+r'|'+ID+r'|[(){};]')
WORD=re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*",re.UNICODE)
MARK=re.compile(r"\[\[([^\[\]\n]+)\]\]|'{2,5}([^'\n]+?)'{2,5}")
def digest(b):return hashlib.sha256(b).hexdigest()
def norm(s):return unicodedata.normalize('NFC',s).replace('’',"'").casefold()
def words(s):return [norm(m.group()) for m in WORD.finditer(s)]
def search_words(s,lang):
    w=words(s);a=set(w)
    for x in w:
        if lang=='fr' and re.match(r"^(?:l|d|s|m|t|j|n|c|qu)'",x):a.add(x.split("'",1)[1])
        if lang=='en' and x.endswith("'s"):a.add(x[:-2])
        if '-' in x:a.update(x.split('-'))
    return a
def hints(w,lang):
    a={w}
    if lang=='en':
        if w.endswith('ies') or w.endswith('ied'):a.add(w[:-3]+'y')
        if w.endswith('ied'):a.add(w[:-1])
        for suff in ('s','es','ed','ing','er','est'):
            if w.endswith(suff) and len(w)-len(suff)>=2:
                x=w[:-len(suff)];a.update((x,x+'e') if suff in ('ed','ing','er','est') else (x,))
                if len(x)>2 and x[-1]==x[-2]:a.add(x[:-1])
    else:
        for suff in ('s','x','es','e','ée','ées','és','é','ait','aient','ons','ez','ent','ant','is','it','issent','issaient','irent','ues','ue','us','u'):
            if w.endswith(suff) and len(w)-len(suff)>=2:
                x=w[:-len(suff)];a.add(x)
                if suff not in ('s','x','es'):a.update((x+'er',x+'ir',x+'re'))
        if w.endswith('aux'):a.add(w[:-3]+'al')
    return a
def safe_rhs(rhs):
    # Accept a limited expression, including local variants. No module references, code or free identifiers.
    pos=0;stack=[];tokens=[];lit=[]
    for m in TOK.finditer(rhs):
        if rhs[pos:m.start()].strip():return None
        t=m.group();pos=m.end();tokens.append(t)
        if t in ('(','{'):stack.append(t)
        elif t in (')','}'):
            if not stack or stack.pop()!=('(' if t==')' else '{'):return None
        elif t==';':
            if '{' not in stack:return None
        elif t.startswith('"'):
            try:v=json.loads(t)
            except ValueError:return None
            if not v or len(v)>160 or any(ord(c)<32 for c in v):return None
            lit.append(v)
        elif t not in OPS:return None
    if rhs[pos:].strip() or stack or not tokens or tokens[0] not in OPS or not lit or len(tokens)>100:return None
    return ' '.join(tokens),lit
def source_groups(Abstract,Concrete,rows,lang,budget=1800):
    types={}
    for i,line in enumerate(Abstract.splitlines(),1):
        m=ABS.match(line)
        if m and m[2] in CAT:
            if m[1] in types:raise ValueError('duplicate declaration '+m[1])
            types[m[1]]=(m[2],i)
    freq=collections.Counter(x for r in rows for x in search_words(r['source_text'],lang))
    reverse=collections.defaultdict(set)
    for w in freq:
        for h in hints(w,lang):reverse[h].add(w)
    phrases=[' '+' '.join(words(r['source_text']))+' ' for r in rows]
    groups={};unsupported=[];safe_count=0;matched_entries=0;seen=set();unsupported_count=0
    for line,s in enumerate(Concrete.splitlines(),1):
        m=LIN.fullmatch(s)
        if not m or m[1] not in types or m[1] in seen:continue
        fun,rhs=m.groups();seen.add(fun);cat,al=types[fun]
        # Check literal selection before safety filtering, so omitted complex definitions are visible.
        lits=[]
        for st in re.findall(STR,rhs):
            try:lits.append(json.loads(st))
            except ValueError:pass
        exact=set();covered=set()
        for v in lits:
            w=words(v)
            if len(w)==1:
                if w[0] in freq:exact.add(w[0])
                covered.update(reverse.get(w[0],[]))
            elif w and any(' '+' '.join(w)+' ' in p for p in phrases):
                exact.update(w);covered.update(w)
        parsed=safe_rhs(rhs)
        if not parsed:
            if covered:
                unsupported_count+=1
                if len(unsupported)<500:unsupported.append({'function':fun,'category':cat,'line':line,'rhs_excerpt':rhs[:300],'words':sorted(covered)})
            continue
        safe_count+=1
        if not covered:continue
        matched_entries+=1
        canon,_=parsed;key=(cat,canon)
        if key not in groups:
            groups[key]={'function':'LX_'+digest((lang+'\0'+cat+'\0'+canon).encode())[:20],'cat':cat,'rhs':rhs,'senses':[],'covered':set(),'exact':set(),'kind':'wordnet_identical_expression_group'}
        g=groups[key];g['senses'].append({'function':fun,'abstract_line':al,'concrete_line':line,'source_comment':s[s.rfind('--'):][:120] if '--' in s else ''});g['covered'].update(covered);g['exact'].update(exact)
    for g in groups.values():g['covered']=sorted(g['covered']);g['exact']=sorted(g['exact'])
    # Equal-priority coverage first, then remaining alternatives rather than selecting a sense.
    banks=collections.defaultdict(list)
    for g in groups.values():
        for w in g['covered']:banks[w].append(g)
    for w in banks:banks[w].sort(key=lambda g:(w not in g['exact'],g['function']))
    sel={}
    for i in range(max(map(len,banks.values()),default=0)):
        for w in sorted(banks,key=lambda w:(-freq[w],w)):
            if i<len(banks[w]):g=banks[w][i];sel[g['function']]=g
            if len(sel)>=budget:break
        if len(sel)>=budget:break
    return {'selected':list(sel.values()),'deferred':[g for g in groups.values() if g['function'] not in sel],
        'matched_sense_entries':matched_entries,'distinct_expression_groups':len(groups),'safe_definitions':safe_count,'unsupported_matching_count':unsupported_count,
        'unsupported_matching_excerpt':unsupported,'corpus_search_words':sorted(freq),'authority':'none'}

def observe(config,inputs,budget=400):
    from pathlib import Path
    import subprocess,os
    repo=Path(config['repo'])
    result={'status':'source_diagnostic_only','authority':'none','languages':{}}
    for l,pin in config['languages'].items():
        try:
            if l not in ('fr','en'):raise ValueError('unsupported WordNet language')
            data=[]
            for name,h in [('WordNet.gf',pin['abstract_sha256']),('WordNet'+('Fre' if l=='fr' else 'Eng')+'.gf',pin['concrete_sha256'])]:
                if not re.fullmatch(r'[0-9a-f]{40}',pin['commit']):raise ValueError('invalid commit')
                r=subprocess.run(['git','-C',str(repo),'show',pin['commit']+':'+name],capture_output=True,timeout=30,env={**os.environ,'GIT_OPTIONAL_LOCKS':'0','GIT_NO_LAZY_FETCH':'1','GIT_TERMINAL_PROMPT':'0'})
                if r.returncode or len(r.stdout)>32*1024*1024 or digest(r.stdout)!=h:raise ValueError('WordNet committed source unavailable or drift: '+name)
                data.append(r.stdout.decode('utf-8-sig'))
            groups=source_groups(*data,[{'source_text':r['text']} for r in inputs if r['language']==l],l,budget=budget)
            result['languages'][l]={'status':'source_groups_observed','commit':pin['commit'],'abstract_sha256':pin['abstract_sha256'],'concrete_sha256':pin['concrete_sha256'],**groups}
        except Exception as e:result['languages'][l]={'status':'deferred','reason':str(e)}
    return result

def find_surface(source,span):
    # Match literal exact observed text, allowing only NFC and normalized whitespace/apostrophe/case.
    if not span or len(span)>120:return []
    # regex with whitespace normalization, exact offsets preserved; no arbitrary regex input.
    pat=r'(?<!\w)'+r'\s+'.join(re.escape(x).replace("’","'").replace("'","['’]") for x in span.split())+r'(?!\w)'
    return [{'start':m.start(),'end':m.end(),'text':m.group()} for m in re.finditer(pat,source,re.IGNORECASE)]
