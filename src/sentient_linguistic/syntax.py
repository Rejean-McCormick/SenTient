"""Finite native GF constructions and source-slot witnesses, independent of Q/P identity."""
from __future__ import annotations
import hashlib,json,re,subprocess,os
from pathlib import Path
from .contracts import require,dump,LANGS
# name, role order, supported semantic relation hypotheses, literal construction
# (surface-derived lexical slots are diagnostic until linked by the owner resources).
RULES=[
('BookAuthor','fr','P50',r'(?P<s>.+?) est un livre écrit par (?P<o>.+?)','s ++ "est" ++ "un" ++ "livre" ++ "écrit" ++ "par" ++ o'),
('NovelAuthorPublication','en','P50',r'(?P<s>.+?) is a novel by French writer (?P<o>.+?), which he published in (?P<year>[0-9]{4})','s ++ "is" ++ "a" ++ "novel" ++ "by" ++ "French" ++ "writer" ++ o ++ "," ++ "which" ++ "he" ++ "published" ++ "in" ++ y'),
('TaleAuthor','fr','P50',r'(?P<s>.+?) est un conte poétique et philosophique écrit par (?P<o>.+?)(?P<tail> en [0-9]{4} à .+)?','s ++ "est" ++ "un" ++ "conte" ++ "poétique" ++ "et" ++ "philosophique" ++ "écrit" ++ "par" ++ o'),
('ActiveAuthorFr','fr','P50',r'(?P<o>.+?) a écrit (?P<s>.+?)','o ++ "a" ++ "écrit" ++ s'),
('ActiveAuthorEn','en','P50',r'(?P<o>.+?) wrote (?P<s>.+?)','o ++ "wrote" ++ s'),
('PassiveAuthorEn','en','P50',r'(?P<s>.+?) was written by (?P<o>.+?)','s ++ "was" ++ "written" ++ "by" ++ o'),
('AuthorFr','fr','P50',r'(?P<s>.+?) a pour auteur (?P<o>.+?)','s ++ "a" ++ "pour" ++ "auteur" ++ o'),
('OfficialInverseEn','en','P37',r'(?P<o>.+?) is the official language of (?P<s>.+?)','o ++ "is" ++ "the" ++ "official" ++ "language" ++ "of" ++ s'),
('OfficialDirectEn','en','P37',r'The official language of (?P<s>.+?) is (?P<o>.+?)','"The" ++ "official" ++ "language" ++ "of" ++ s ++ "is" ++ o'),
('OfficialFr','fr','P37',r'(?P<s>.+?) a pour langue officielle (?P<o>.+?)','s ++ "a" ++ "pour" ++ "langue" ++ "officielle" ++ o'),
('LivingFamily','en','P31|P279',r'(?P<s>.+?) is a living (?P<o>.+?)','s ++ "is" ++ "a" ++ "living" ++ o'),
('SubclassEn','en','P279',r'(?P<s>.+?) is a subclass of (?P<o>.+?)','s ++ "is" ++ "a" ++ "subclass" ++ "of" ++ o'),
('InstanceEn','en','P31',r'(?P<s>.+?) is an instance of (?P<o>.+?)','s ++ "is" ++ "an" ++ "instance" ++ "of" ++ o'),
('SubclassFr','fr','P279',r'(?P<s>.+?) est une sous-classe de (?P<o>.+?)','s ++ "est" ++ "une" ++ "sous-classe" ++ "de" ++ o'),
('InstanceFr','fr','P31',r'(?P<s>.+?) est une instance de (?P<o>.+?)','s ++ "est" ++ "une" ++ "instance" ++ "de" ++ o'),
('NominalAEn','en','P31|P279',r'(?P<s>.+?) is a (?P<o>.+?)','s ++ "is" ++ "a" ++ o'),
('NominalAnEn','en','P31|P279',r'(?P<s>.+?) is an (?P<o>.+?)','s ++ "is" ++ "an" ++ o'),
('NominalUnFr','fr','P31|P279',r'(?P<s>.+?) est un (?P<o>.+?)','s ++ "est" ++ "un" ++ o'),
('NominalUneFr','fr','P31|P279',r'(?P<s>.+?) est une (?P<o>.+?)','s ++ "est" ++ "une" ++ o'),
]
BY={x[0]:x for x in RULES}
# Reject known scope operators rather than silently drop them; not a general negation parser.
OP=re.compile(r"\b(?:not|never|maybe|possibly|allegedly|probably|might|could|should|would|if|perhaps|pas|jamais|peut-être|probablement|pourrait|si|sans|supposément)\b",re.I)
def tokens(t):return ' ++ '.join(json.dumps(x,ensure_ascii=False) for x in t.split(' '))
def ident(cat,t):return cat+'_'+hashlib.sha256(t.encode('utf8')).hexdigest()[:20]
def slot_ok(t):
    return 1<=len(t)<=150 and len(t.split())<=16 and t==t.strip() and not OP.search(t) and not re.search(r'[,;:?!\[\]{}"\r\n]|\b(?:wrote|written by|published|est un|est une|is a|is an|a écrit|écrit par|official language|langue officielle)\b',t,re.I)
def frame(row):
    text=row['text'];l=row['language']
    if l not in LANGS:return None,'language_not_qualified'
    if text.endswith(('?','!')) or OP.search(text):return None,'scope_or_operator_not_qualified'
    text=text.removesuffix('.')
    # Explicit relation constructions take precedence over the generic copula.
    for name,lang,prop,pattern,expr in RULES:
        if lang!=l:continue
        m=re.fullmatch(pattern,text)
        if not m:continue
        s,o=m['s'],m['o']
        if not slot_ok(s) or not slot_ok(o):continue
        # Generic copula does not cover relation phrases or additional clauses.
        y=m.groupdict().get('year');tail=m.groupdict().get('tail') or ''
        sc,oc=('Work','Writer') if prop=='P50' else (('Polity','Language') if prop=='P37' else ('Subject','Category'))
        z={'family':name,'language':l,'properties':prop.split('|'),'subject':{'term':s,'start':m.start('s'),'end':m.end('s'),'category':sc,'function':ident(sc,s)},'object':{'term':o,'start':m.start('o'),'end':m.end('o'),'category':oc,'function':ident(oc,o)},'source_clause':text[:-len(tail)] if tail else text,'unprojected_context':tail or ('which he published in '+y if y else ('living (source modifier)' if name=='LivingFamily' else '')),'operator_scope':'positive_unmodalized_bounded_construction','source_derived_surface_slots':True}
        if y:z['year']=y
        z['tree']=name+' '+z['subject']['function']+' '+z['object']['function']+(' Y_'+y if y else '')
        return z,None
    return None,'construction_not_covered'
def gfcall(gf,argv,cwd,stdin=None):
    r=subprocess.run([str(gf),*argv],input=stdin.encode('utf8') if stdin is not None else None,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=cwd,timeout=90,env={**os.environ,'LANG':'C.UTF-8','LC_ALL':'C.UTF-8'})
    require(len(r.stdout)+len(r.stderr)<=1024*1024,'GF output budget')
    return {'exit':r.returncode,'stdout':r.stdout.decode('utf8',errors='replace'),'stderr':r.stderr.decode('utf8',errors='replace')}
def compile_source(gf,out,frames):
    out.mkdir(exist_ok=False);lex={};rules={}
    for f in frames:
        rules[f['family']]=f
        for r in (f['subject'],f['object']):
            v=lex.setdefault(r['function'],{'category':r['category'],'term':r['term'],'languages':[]})
            require(v['term']==r['term'],'GF symbol collision')
            if f['language'] not in v['languages']:v['languages'].append(f['language'])
        if 'year'in f:lex['Y_'+f['year']]={'category':'Year','term':f['year'],'languages':['en']}
    abs=['abstract SenStrictSource = { flags startcat = Clause ; cat Work ; Writer ; Polity ; Language ; Subject ; Category ; Year ; Clause ;']
    for k,f in sorted(rules.items()):abs.append('fun '+k+' : '+f['subject']['category']+' -> '+f['object']['category']+(' -> Year' if 'year'in f else '')+' -> Clause ;')
    for k,v in sorted(lex.items()):abs.append('fun '+k+' : '+v['category']+' ;')
    (out/'SenStrictSource.gf').write_text('\n'.join(abs+['}'])+'\n',encoding='utf8')
    for l,con in [('fr','SenStrictSourceFre'),('en','SenStrictSourceEng')]:
        ls=['concrete '+con+' of SenStrictSource = { flags coding = utf8 ; lincat Work, Writer, Polity, Language, Subject, Category, Year, Clause = Str ;']
        for k,v in sorted(lex.items()):ls.append('lin '+k+' = '+tokens(v['term'] if l in v['languages'] else 'UNAVAILABLE_'+k)+' ;')
        for k,f in sorted(rules.items()):ls.append('lin '+k+' s o'+(' y' if 'year'in f else '')+' = '+(BY[k][4] if f['language']==l else '"UNAVAILABLE_'+k+'"')+' ;')
        (out/(con+'.gf')).write_text('\n'.join(ls+['}'])+'\n',encoding='utf8')
    raw=gfcall(gf,['-make','SenStrictSourceFre.gf','SenStrictSourceEng.gf'],out);dump(out/'compile.json',raw);dump(out/'slots.json',lex)
    pgf=out/'SenStrictSource.pgf';require(raw['exit']==0 and pgf.is_file(),'native GF compile failed')
    return pgf
def witness(gf,pgf,f):
    l='SenStrictSourceFre' if f['language']=='fr' else 'SenStrictSourceEng'
    surface=f['source_clause'];variants=list(dict.fromkeys([re.sub(r'\s*,\s*',' , ',surface),surface]));logs=[]
    norm=lambda t:re.sub(r'\s*,\s*',' , ',' '.join(t.strip().split()))
    for v in variants:
        raw=gfcall(gf,['--run',str(pgf)],pgf.parent,'p -lang='+l+' '+json.dumps(v,ensure_ascii=False)+'\n')
        logs.append(raw);trees=[x.strip() for x in raw['stdout'].splitlines() if x.strip()]
        if raw['exit']==0 and not raw['stderr'].strip() and trees==[f['tree']]:
            lin=gfcall(gf,['--run',str(pgf)],pgf.parent,'l -lang='+l+' '+trees[0]+'\n')
            if lin['exit']==0 and not lin['stderr'].strip() and norm(lin['stdout'])==norm(surface):
                return {'status':'pass','tree':trees[0],'source_clause':surface,'parse_logs':logs,'linearize':lin,'coverage':'finite_construction_with_source_derived_slots'}
    return {'status':'unresolved','parse_logs':logs,'source_clause':surface}
