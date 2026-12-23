"""Finite, identity-explicit GF transport and native SemantiK realization.
This is NOT an unrestricted natural-language grammar.
"""
from __future__ import annotations
import copy,json,re,shutil
from pathlib import Path
from .syntax import gfcall
from .contracts import sha
from .transport import (LANGS,canon,digest,dump,require,ref,literal_id,meaning,make_ir,validate_core)
CON={'fr':'SenProjectFre','en':'SenProjectEng'}
RID=lambda l:'sentient-strict-private-'+l+'-1'
def clean_words(s):
    # Deliberately narrow: don't silently repair a lexical term.
    return isinstance(s,str) and 0<len(s)<=150 and s==' '.join(s.split()) and all(x.isalnum() for x in s.split())
def q(s):return json.dumps(s,ensure_ascii=False)
def words(text):return ' ++ '.join(q(x) for x in text.split(' '))
def ef(k):return 'E_'+k
def pf(k):return 'P_'+k
def rf(k):return 'R_'+k
def vf(o):return ef(o['id']) if o['kind']=='entity' else 'L_'+digest(o)
def full_tree(a):
    c=meaning(a);tail='NoQ'
    for x in reversed(c['qualifiers']):tail=f'AddQ {pf(x["predicate"])} {vf(x["object"])} ({tail})'
    return f'Full {ef(c["subject"])} {pf(c["predicate"])} {vf(c["object"])} ({tail})'
def primary_tree(a):return f'{rf(a["predicate"])} {ef(a["subject"])} {vf(a["object"])}'
def tokenize(t):
    ss=re.findall(r'[A-Za-z][A-Za-z0-9_]*|[()]',t)
    require(re.sub(r'\s+','',t)==''.join(ss),'GF tree syntax');return ss
def decode_full(t,values,props,ns):
    tokens=tokenize(t);i=0
    def eat(s=None):
        nonlocal i
        require(i<len(tokens),'truncated GF tree');x=tokens[i];i+=1
        if s is not None:require(x==s,'unexpected GF constructor')
        return x
    def val():
        n=eat();require(n in values,'unknown GF value');return copy.deepcopy(values[n])
    def prop():
        n=eat();require(n in props,'unknown GF property');return props[n]
    def qs(depth=0):
        require(depth<=5,'qualifier tree budget')
        grouped=i<len(tokens) and tokens[i]=='('
        if grouped:eat('(')
        f=eat()
        if f=='NoQ':r=[]
        else:
            require(f=='AddQ','unknown qualifier constructor')
            r=[{'predicate':prop(),'object':val()}]+qs(depth+1)
        if grouped:eat(')')
        return r
    eat('Full');s=val();require(s['kind']=='entity','subject not entity');p=prop();o=val();qualifiers=qs()
    require(i==len(tokens),'trailing GF tree')
    return make_ir(ns,{'subject':s['id'],'predicate':p,'object':o,'qualifiers':qualifiers})
def decode_primary(t,values,rels,ns):
    ss=tokenize(t);require(len(ss)==3 and ss[0] in rels and all(s in values for s in ss[1:]),'native primary tree syntax')
    s,o=values[ss[1]],values[ss[2]];require(s['kind']=='entity','primary subject not entity')
    return {'namespace_id':ns,'subject':s['id'],'predicate':rels[ss[0]],'object':copy.deepcopy(o),'qualifiers':'not_verbalized_in_primary_surface'}
def value_terms(o,lang,labels):
    if o['kind']=='entity':
        k=o['id'];entry=labels.get(lang,{}).get(k);t=entry.get('term') if entry else None
        return ((t+' ' if clean_words(t) else '')+('référence ' if lang=='fr' else 'reference ')+k,
                ((entry.get('source_grade','native_direct_label')+'_with_id') if clean_words(t) else 'identity_only_no_lexical_claim'))
    v=o['value'];d=o['datatype'];s=canon(v) if type(v) is not str else v
    safe=bool(s and len(s)<=120 and re.fullmatch(r'[\w][\w :._+/-]*',s,re.UNICODE) and s==' '.join(s.split()))
    tag='L'+digest(o)
    prefix=('littéral ' if lang=='fr' else 'literal ')+d
    # Preserve the exact typed value in the registry. An unsafe display string is
    # represented by a reversible reference, not an invented lexical label.
    return (prefix+' '+(s+' ' if safe else '')+('code ' if lang=='fr' else 'code ')+tag,
            'typed_value_with_exact_display' if safe else 'typed_literal_registry_reference_only')
def property_terms(k,lang,labels):
    e=labels.get(lang,{}).get(k);t=e.get('term') if e else None
    return ((t+' ' if clean_words(t) else '')+('référence ' if lang=='fr' else 'reference ')+k,
            'native_direct_label_with_id' if clean_words(t) else 'identity_only_no_lexical_claim')
def build_grammar(gf,out,selected,labels):
    out.mkdir(parents=True,exist_ok=False);values={};props={};relations={};modes={}
    def addv(o):
        key=vf(o);require(key not in values or values[key]==o,'GF value collision');values[key]=o
    for x in selected:
        a=x['assertion'];c=meaning(a);addv({'kind':'entity','id':c['subject']});addv(c['object'])
        props[pf(c['predicate'])]=c['predicate'];relations[rf(c['predicate'])]=c['predicate']
        actual=x['route']
        old=modes.setdefault(c['predicate'],actual)
        if old!=actual:modes[c['predicate']]={'mode':'explicit_property_representation','external_property':None}
        for qq in c['qualifiers']:props[pf(qq['predicate'])]=qq['predicate'];addv(qq['object'])
    abs_lines=['abstract SenProject = { flags startcat = Sentence ; cat Val ; Prop ; Qs ; Sentence ;',
               'fun Full : Val -> Prop -> Val -> Qs -> Sentence ; NoQ : Qs ; AddQ : Prop -> Val -> Qs -> Qs ;']
    abs_lines += ['fun '+k+' : Val ;' for k in sorted(values)]+['fun '+k+' : Prop ;' for k in sorted(props)]+['fun '+k+' : Val -> Val -> Sentence ;' for k in sorted(relations)]+['}']
    (out/'SenProject.gf').write_text('\n'.join(abs_lines)+'\n',encoding='utf8')
    displays={}
    for l in LANGS:
        fr=l=='fr';lin=['concrete '+CON[l]+' of SenProject = { flags coding = utf8 ; lincat Val, Prop, Qs, Sentence = Str ;']
        d={}
        for f,o in sorted(values.items()):
            txt,grade=value_terms(o,l,labels);d[f]={'surface':txt,'grade':grade};lin.append('lin '+f+' = '+words(txt)+' ;')
        for f,k in sorted(props.items()):
            txt,grade=property_terms(k,l,labels);d[f]={'surface':txt,'grade':grade};lin.append('lin '+f+' = '+words(txt)+' ;')
        lin.append('lin NoQ = '+q('fin' if fr else 'end')+' ;')
        lin.append('lin AddQ p v rest = '+q('qualificatif' if fr else 'qualifier')+' ++ p ++ '+q('valeur' if fr else 'value')+' ++ v ++ rest ;')
        lin.append('lin Full s p o qs = '+q('assertion')+' ++ '+q('sujet' if fr else 'subject')+' ++ s ++ '+q('propriété' if fr else 'property')+' ++ p ++ '+q('objet' if fr else 'object')+' ++ o ++ qs ;')
        for f,k in sorted(relations.items()):
            mode=modes[k];ext=mode['external_property']
            if ext in ('P31','P279'):
                mid={'P31':('est une instance de','is an instance of'),'P279':('est une sous-classe de','is a subclass of')}[ext][0 if fr else 1]
                expr='s ++ '+words(mid)+' ++ o'
            else:
                expr=q('sujet' if fr else 'subject')+' ++ s ++ '+q('propriété' if fr else 'property')+' ++ '+words(d[pf(k)]['surface'])+' ++ '+q('objet' if fr else 'object')+' ++ o'
            lin.append('lin '+f+' s o = '+expr+' ;')
        lin.append('}');(out/(CON[l]+'.gf')).write_text('\n'.join(lin)+'\n',encoding='utf8');displays[l]=d
    reg={'values':values,'properties':props,'relations':relations,'routes_by_property':modes,'displays':displays,'authority':'none','closed_world_identity_explicit':True}
    dump(out/'registry.json',reg)
    raw=gfcall(gf,['-make',CON['fr']+'.gf',CON['en']+'.gf'],out);dump(out/'compile.json',raw)
    pgf=out/'SenProject.pgf';require(raw['exit']==0 and pgf.is_file(),'GF compilation failed')
    return pgf,reg
def normalize_tree(t):return re.sub(r'\s+',' ',t.strip()).replace('(NoQ)','NoQ')
def linear(gf,pgf,l,tree):
    raw=gfcall(gf,['--run',str(pgf)],pgf.parent,'l -lang='+CON[l]+' '+tree+'\n')
    require(raw['exit']==0 and not raw['stderr'].strip(),'GF native linearization failed')
    rows=[x.strip() for x in raw['stdout'].splitlines() if x.strip()]
    require(len(rows)==1,'nonunique native surface')
    return rows[0],raw
def parse(gf,pgf,l,text,expected):
    logs=[]
    variants=[('direct',text)]
    if text and text[0].isupper():variants.append(('initial_capitalization_only',text[0].lower()+text[1:]))
    for mode,s in variants:
        raw=gfcall(gf,['--run',str(pgf)],pgf.parent,'p -lang='+CON[l]+' '+q(s)+'\n')
        rows=[x.strip() for x in raw['stdout'].splitlines() if x.strip()]
        logs.append({'mode':mode,'raw':raw})
        if raw['exit']==0 and not raw['stderr'].strip() and len(rows)==1 and normalize_tree(rows[0])==normalize_tree(expected):
            return rows[0],logs,mode
    raise ValueError('native parse-back not exact: '+repr(logs)[:1600])
def candidate_files(folder,pgf,lang,requests,reg,projector,allow_typed=False):
    folder.mkdir(parents=True,exist_ok=False);shutil.copyfile(pgf,folder/'grammar.pgf')
    rid=RID(lang);entries=[];ns=projector.ns
    for f,v in sorted(reg['values'].items()):
        sem=ref(ns,v['id']) if v['kind']=='entity' else literal_id(v)
        # only plain string literal route is exposed to native SemantiK.
        if v['kind']=='literal' and (set(v)!={'kind','datatype','value'} or v['datatype'] not in (('string','integer','boolean') if allow_typed else ('string',))):continue
        entries.append({'semantic_ref':sem,'language':lang,'lexical_ref':f,'source_kind':'project','use_for':'binding','binding_kind':'gf_expr','source_ref':'sha256:'+projector.h})
    for f,k in sorted(reg['relations'].items()):
        entries.append({'semantic_ref':ref(ns,k),'language':lang,'lexical_ref':f,'source_kind':'project','use_for':'binding','binding_kind':'gf_expr','source_ref':'sha256:'+projector.h})
    dump(folder/'lexicon.json',{'schema_version':'1.1','lexicon_id':rid+'-binding-only','source_kind':'project','entries':entries})
    dump(folder/'bridge.json',{'schema_version':'1.0','contract_version':'1.0','operations':{'clause.transitive_event':{'variants':[{'requires':['predicate','agent','patient'],'expression':'{predicate} {agent} {patient}','when':{'polarity':'positive'},'consumes_features':['polarity']}]}}})
    dump(folder/'profile.json',{'profile_id':'sentient-strict-private-'+lang,'profile_version':1,'required_operations':['clause.transitive_event'],'required_features':['polarity'],'required_block_kinds':['utterance'],'test_suite_ref':'conformance.suite.json'})
    dump(folder/'conformance.suite.json',{'schema_version':'1.0','suite_id':rid+'-suite','language':lang,'capability_profile':rid,'runtime_set_id':rid,'cases':[{'case_id':k,'request':r,'expected':{'coverage_complete':True}} for k,r in requests.items()]})
    names=('grammar.pgf','bridge.json','lexicon.json','profile.json','conformance.suite.json')
    dump(folder/'pipeline.lock.json',{'schema_version':'1.0','runtime_set_id':rid,'profile_id':rid,'language':lang,'concrete':CON[lang],'sa_gf_contract_version':'1.0','inputs':{n:sha(folder/n) for n in names},'staging_provenance':'SenTient strict isolated private documentary candidate; not release or activation'})
def native_render(candidate,r,tree,gf,pgf,l):
    from semantik_architect.domain.communication.request import CommunicationRequest
    from semantik_architect.application.planning.communication_planner import CommunicationPlanner
    from semantik_architect.adapters.realization.gf.bridge import GfBridgeRealizer
    req=CommunicationRequest.from_dict(r);require(canon(req.to_dict())==canon(r),'native request roundtrip drift')
    plan=candidate.plan(r);cp=CommunicationPlanner().plan(req);lc=candidate.lexicon.preflight(req,cp,candidate.runtime);bound=candidate.lexicon.bind(req,plan,lc,candidate.runtime)
    require(len(plan.units)==1 and plan.units[0].operation_id=='clause.transitive_event','native operation drift')
    u=plan.units[0];realizer=GfBridgeRealizer();expr=realizer._expression_for_unit(u,bound.for_unit(u.unit_id),realizer._bridge(candidate.runtime))
    require(expr==tree and list(u.semantic_refs)==[r['semantic_graph']['statements'][0]['id']],'native GF bridge roles drift: '+expr)
    result=candidate.render(r)
    require(result['language']==l and result['runtime']['runtime_set_id']==RID(l) and result['runtime']['capability_profile']==RID(l),'native runtime drift')
    refs=r['obligations'][0]['source_refs'];require(len(result['source_refs'])==len(refs) and set(result['source_refs'])==set(refs),'KA/KS trace lost')
    cov=result['coverage'];require(len(cov)==1 and cov[0]['obligation_id']==r['obligations'][0]['obligation_id'] and cov[0]['block_ids'] and cov[0]['realization_unit_ids'],'native obligation incomplete')
    actual=result['plain_text'];parsed,logs,mode=parse(gf,pgf,l,actual,tree)
    require(candidate.render(r)==result,'native nondeterministic result')
    return {'native_plan':{'gf_expression':expr,'operation':u.operation_id,'lexical_slots':u.lexical_slots,'source_statement_refs':list(u.semantic_refs),'native_request_roundtrip_exact':True},'native_result':result,'parse_back':parsed,'parse_logs':logs,'surface_mode':mode}
