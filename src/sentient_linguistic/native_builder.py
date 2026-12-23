"""One real native private batch, complete typed and primary source-linked replays."""
from __future__ import annotations
import inspect,json,os,shutil,subprocess,sys
from pathlib import Path
from types import SimpleNamespace
from .transport import require,dump,meaning,make_ir,request_factory
from .contracts import sha
from .realization import (CON,RID,words,build_grammar,full_tree,decode_full,primary_tree,decode_primary,linear,parse,candidate_files,native_render)
from .syntax import gfcall


def build_native(a,work,out,docs,selected,fw,ark,snapshot,kit,projection_route='strict',source_scope='documentary'):
    require(source_scope in ('documentary','authored_test_fixture') and projection_route in ('strict','rgl'),'invalid private scope')
    require(source_scope!='authored_test_fixture' or projection_route=='rgl','fixture isolation required')
    sys.path.insert(0,str(snapshot))
    from kristalizer import documentary as native
    require(Path(native.__file__).resolve().is_relative_to(snapshot) and Path(inspect.getfile(native.build_private)).resolve().is_relative_to(snapshot),'wrong native documentary module')
    args={};facts=[];scope={}
    for r,(s,p,o) in selected:
        sid=r['document_id'];d=docs[sid];ev=r['source_evidence']
        if sid not in args:args[sid]={'path':d['path'],'sha256':d['sha256'],'qids':[],'language':d['language'],'url':d['url']}
        args[sid]['qids']=sorted(set(args[sid]['qids'])|{s,o})
        f={'source_id':sid,'subject_id':s,'predicate':p,'object':{'type':'entity','value':o},'quote':ev['raw_span'],'start_offset':ev['start_character'],'statement':r['text'],'context':{}}
        facts.append(f);scope[r['id']]={'fact':f,'unprojected_context':r['frame']['unprojected_context'],'source_clause':r['frame']['source_clause'],'source_frame':r['frame'],'source_scope':source_scope,'projection_route':projection_route,'not_inferred':['unprojected_context','qualifiers','publication_date','identity_equivalence']}
    dump(out/'NATIVE_INPUT_BATCH.json',{'facts':scope,'documents':{k:{**v,'path':str(v['path'])} for k,v in args.items()},'semantic_authority':'none','projection_route':projection_route,'source_scope':source_scope,'private_trial_only':True,'production_authorized':False})
    original=subprocess.run;calls=[]
    def guard(cmd,*aa,**kw):
        require(isinstance(cmd,(list,tuple)) and not kw.get('shell'),'unsafe child')
        t=[str(x) for x in cmd];low=[x.lower() for x in t]
        require(not any(x in ('publish','activate','release','deploy','push','upload') or x.startswith(('publish-','activate-','deploy-')) for x in low),'publication or activation command refused')
        require(Path(t[0]).resolve()==Path(sys.executable).resolve(),'native builder child not current Python')
        require(any(Path(x).suffix=='.py' and Path(x).resolve().is_relative_to(a.kit_repo.resolve()) for x in t[1:]),'child outside canonical Kit')
        # Only commands witnessed in actual DOC274. Never launch arbitrary CLI operations.
        scriptpos=next(i for i,v in enumerate(t) if Path(v).suffix=='.py' and Path(v).resolve().is_relative_to(a.kit_repo.resolve()))
        require(scriptpos+1<len(t),'missing Kit operation')
        op=t[scriptpos+1];require(op in ('--help','-h','--version','init','register-artifact','enable-v11','check-v11','check','build-v9'),'native command not qualified: '+op)
        if op not in ('--help','-h','--version'):require(scriptpos+2<len(t) and Path(t[scriptpos+2]).resolve().is_relative_to(work),'native command outside private work')
        calls.append(t);return original(cmd,*aa,**kw)
    slug=('sentient-rgl-fixture-' if source_scope=='authored_test_fixture' else ('sentient-rgl-private-' if projection_route=='rgl' else 'sentient-strict-private-'))+__import__('uuid').uuid4().hex[:12];private=work/'documentary_batch';require(not private.exists(),'private output collision')
    subprocess.run=guard
    try:result=native.project(private,slug,'SenTient isolated authored qualification fixture' if source_scope=='authored_test_fixture' else 'SenTient private documentary candidate',args,facts,{f['predicate'] for f in facts},ark,a.kit_repo,fw,locales=('fr','en'))
    finally:subprocess.run=original;dump(out/'NATIVE_BUILD_COMMANDS.json',calls)
    dump(out/'NATIVE_DOCUMENTARY_RESULT.json',result)
    n=len(facts);require(result=={'status':'BUILT_PRIVATE','assertions':n,'deferred':0,'proofs':n,'publication_authorized':False,'independent_qualification':'NOT_ESTABLISHED'},'native batch build differs from requested candidates')
    w=private/'PRIVATE_BUILD';require((w/kit.CONFIG).is_file() and (w/'build/v9/state-snapshot.json').is_file(),'qualified build workspace not found')
    v=kit.validate(w);files=v['files'];read=lambda p:json.loads(p.read_bytes());g=read(files['graph']);reg=read(files['registry']);cross=read(files['crosswalk']);proofs=read(private/'documentary-proofs.json')
    require(g==read(private/'graph.json') and reg==read(private/'registry.json') and cross==read(private/'crosswalk.json'),'native workspace artifact drift')
    ns='kristal:documentary-candidate:'+slug
    require(g['namespace_id']==ns and reg['namespace_id']==ns and len(g['assertions'])==n and len(proofs)==n and len(g['sources'])==n,'native graph namespace/count drift')
    kas={x['id']:x for x in g['assertions']};matched={};refids=set()
    for rid,item in scope.items():
        fact=item['fact'];pp=[p for p in proofs if p['proposal']==fact];require(len(pp)==1,'missing or duplicated native proof')
        p=pp[0];ass=kas[p['KA']];d=args[fact['source_id']]
        require(meaning(ass)=={'subject':'K'+fact['subject_id'],'predicate':'K'+fact['predicate'],'object':{'kind':'entity','id':'K'+fact['object']['value']},'qualifiers':[]} and ass['sources']==[p['KS']],'native source/semantic drift')
        require(p['source_id']==fact['source_id'] and p['offset']==fact['start_offset'] and p['quote']==fact['quote'] and p['document_sha256']==d['sha256'] and p['source_url']==d['url'] and p['entailment']=='NOT_INDEPENDENTLY_QUALIFIED' and sha(private/p['file'])==d['sha256'],'native proof bytes drift')
        matched[rid]={'assertion':ass,'proof':p,'source_scope':item};refids|={ass['subject'],ass['predicate'],ass['object']['id'],ass['id'],p['KS']}
    require({x['id'] for x in reg['identities']}==refids and all(x['status']=='provisional' for x in reg['identities']),'native registry provisional scope')
    expect={(x,x[1:]) for x in g['entities']+g['properties']}
    require(len(cross['mappings'])==len(expect) and {(m['local_ref']['id'],m['external_ref']['id']) for m in cross['mappings']}==expect and all(m['status']=='candidate' and m['local_ref']['namespace_id']==ns for m in cross['mappings']),'candidate external mapping drift')
    require(read(w/'build/v9/state-snapshot.json')['schema_version']=='9.0','real Kit build state missing')
    gh=sha(files['graph']);dump(out/'PRIVATE_NATIVE_BATCH.json',{'workspace':str(w),'graph':g,'graph_sha256':gh,'registry':reg,'crosswalk':cross,'proofs':proofs,'matched':matched,'state_sha256':sha(w/'build/v9/state-snapshot.json'),'production_authorized':False})
    return g,matched,gh
def natural_batch(gf,folder,matched,labels):
    folder.mkdir();values={};rels={}
    for row in matched.values():
        a=row['assertion'];values['E_'+a['subject']]={'kind':'entity','id':a['subject']};values['E_'+a['object']['id']]=a['object'];rels['R_'+a['predicate']]=a['predicate']
    abs=['abstract SenProject = { flags startcat = Sentence ; cat Val ; Sentence ;']
    abs.extend('fun '+k+' : Val ;' for k in sorted(values));abs.extend('fun '+k+' : Val -> Val -> Sentence ;' for k in sorted(rels));abs.append('}')
    (folder/'SenProject.gf').write_text('\n'.join(abs)+'\n',encoding='utf8')
    for l in ('fr','en'):
        lines=['concrete '+CON[l]+' of SenProject = { flags coding = utf8 ; lincat Val, Sentence = Str ;']
        for k,v in sorted(values.items()):
            lab=labels[l].get(v['id'])
            # Missing candidate labels never result in an invented translation.
            t=lab['term'] if lab else 'UNRESOLVED_'+v['id']
            lines.append('lin '+k+' = '+words(t)+' ;')
        for k,p in sorted(rels.items()):
            phrase={'KP37':('a pour langue officielle','has as an official language'),'KP50':('a pour auteur','was written by'),'KP31':('est une instance de','is an instance of'),'KP279':('est une sous-classe de','is a subclass of')}[p][0 if l=='fr' else 1]
            lines.append('lin '+k+' s o = s ++ '+words(phrase)+' ++ o ;')
        lines.append('}');(folder/(CON[l]+'.gf')).write_text('\n'.join(lines)+'\n',encoding='utf8')
    raw=gfcall(gf,['-make',CON['fr']+'.gf',CON['en']+'.gf'],folder);dump(folder/'compile.json',raw)
    pgf=folder/'SenProject.pgf';require(raw['exit']==0 and pgf.is_file(),'GF batch natural grammar failed')
    return pgf,{'values':values,'relations':rels}
def realize(a,work,out,g,matched,gh,labels):
    ns=g['namespace_id'];gf=a.gf_exe.resolve();alls=[x['assertion'] for x in matched.values()]
    pgf,reg=build_grammar(gf,work/'typed_transport',[{'assertion':x,'route':{'mode':'explicit_property_representation','external_property':None}} for x in alls],labels)
    full=[];primary=[]
    for rid,x in matched.items():
        a0=x['assertion']
        for l in ('fr','en'):
            r={'id':rid,'KA':a0['id'],'KS':a0['sources'],'language':l,'status':'blocked'}
            try:
                t=full_tree(a0);surface,_=linear(gf,pgf,l,t);tree,logs,mode=parse(gf,pgf,l,surface,t);ir=decode_full(tree,reg['values'],reg['properties'],ns)
                require(ir==make_ir(ns,meaning(a0)),'full typed candidate drift')
                r.update(status='pass',surface=surface,tree=tree,ir=ir)
            except Exception as e:r['reason']=str(e)
            full.append(r)
    dump(out/'FULL_TYPED_GF_ROUNDTRIPS.json',full)
    pgf,reg=natural_batch(gf,work/'natural_P50_classification',matched,labels)
    os.environ['SEMANTIK_GF_EXECUTABLE']=str(gf);sys.path.insert(0,str((a.semantik_repo/'src').resolve()))
    from semantik_architect.conformance import candidate
    require(Path(candidate.__file__).resolve().is_relative_to((a.semantik_repo/'src').resolve()),'wrong native SemantiK source')
    for l in ('fr','en'):
        for rid,x in matched.items():
            ass=x['assertion'];row={'id':rid,'language':l,'KA':ass['id'],'KS':ass['sources'],'status':'deferred'}
            try:
                require(all(k in labels[l] for k in (ass['subject'],ass['object']['id'])),'missing lexical surface')
                req=request_factory(ns,g['graph_id'],gh,ass,l,RID(l),'clause.transitive_event',{'agent':'role:subject','patient':'role:object'},support_context={'scope':'private_candidate_only','document_sha256':x['proof']['document_sha256'],'source_frame':rid,'source_scope':x['source_scope']['source_scope'],'projection_route':x['source_scope']['projection_route']},support_property='sentient:private-documentary-projection')
                folder=work/('SA_'+l+'_'+rid);candidate_files(folder,pgf,l,{ass['id']:req},reg,SimpleNamespace(ns=ns,h=gh));c=candidate.CandidateConformance(folder,RID(l))
                tree=primary_tree(ass);got=native_render(c,req,tree,gf,folder/'grammar.pgf',l)
                dec=decode_primary(got['parse_back'],reg['values'],reg['relations'],ns);require(all(dec[k]==ass[k] for k in ('subject','predicate','object')),'native returned changed roles')
                require('UNRESOLVED_' not in got['native_result']['plain_text'],'unresolved lexical sentinel')
                row.update(status='pass',request=req,decoded_primary=dec,surface_grade='author_natural' if ass['predicate']=='KP50' else 'controlled_classification',**got)
                print(l,rid,got['native_result']['plain_text'],'PASS',flush=True)
            except Exception as e:row['reason']=str(e);print(l,rid,'DEFERRED',str(e)[:220],flush=True)
            primary.append(row);dump(out/'NATIVE_SEMANTIK_ROUNDTRIPS.json',primary)
    for folder in work.iterdir():
        if folder.is_dir() and (folder.name.startswith('SA_') or folder.name in ('typed_transport','natural_P50_classification')):
            dest=out/('CONTRACT_'+folder.name);dest.mkdir(exist_ok=False)
            for p in folder.iterdir():
                if p.suffix in ('.gf','.json','.pgf'):shutil.copyfile(p,dest/p.name)
    return full,primary
