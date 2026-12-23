"""Explicit, fresh, private documentary selection and native cycle. Never an admission."""
from __future__ import annotations
import importlib.util,os,sys,traceback
from pathlib import Path
from types import SimpleNamespace
from .contracts import *
from .engine import analyze,fresh_out
from .resources import verify
from .native_builder import build_native,realize
from .rgl_projection import choose_rgl,validate_selection,SCHEMA

def choose(result,selection,allow_fixture=False):
    if selection.get('format')==SCHEMA:return choose_rgl(result,selection,allow_fixture)
    require(set(selection)=={'format','row_id','subject_qid','property','object_qid','scope'} and selection['format']=='sentient.linguistic.private-selection/1' and selection['scope']=='private_only','exact private selection required')
    require(QID.fullmatch(selection['subject_qid']) and QID.fullmatch(selection['object_qid']) and selection['property'] in PROPERTIES,'invalid selected relation')
    r=[x for x in result['rows'] if x['input']['id']==selection['row_id']]
    require(len(r)==1,'selected input missing')
    r=r[0];i=r['input'];f=r['frame'];ev=i['source']
    require(r['status']=='candidate_review_required' and r['native_witness']['status']=='pass' and ev['source_verified'] and ev.get('private_projection_eligible') is True,'same-run source and native witness required')
    require(sha(ev['path'])==ev['sha256'],'source drift before private projection')
    chosen=(selection['subject_qid'],selection['property'],selection['object_qid'])
    seen=[p for rel in r['relations'] for p in rel['supported_pairs'] if (p['subject_qid'],p['property'],p['object_qid'])==chosen]
    require(len(seen)==1 and seen[0]['observed_compact_edge'],'selected pair not grounded in fresh bounded observations')
    # Explicit selection is a trial scope, not an equivalence, statement proof or semantic approval.
    source={'path':Path(ev['path']),'sha256':ev['sha256'],'language':i['language'],'url':ev['revision_url']}
    row={'id':i['id'],'document_id':ev['source_id'],'text':i['text'],'frame':f,'source_evidence':{'raw_span':ev['quote'],'start_character':ev['start']}}
    return row,chosen,{ev['source_id']:source},seen[0]

def execute(result,profile_path,selection,output,allow_fixture=False):
    p=read(profile_path);require(result['profile_sha256']==sha(profile_path),'profile mismatch');verify(p,scope='private')
    if selection.get('format')==SCHEMA:require(p.get('private_rgl_contract')==SCHEMA,'profile does not qualify RGL projection')
    out=fresh_out(output,p)
    summary={'status':'blocked','production_authorized':False,'runtime_activation':False,'canon_write':False,'owner_semantic_approval':False,'production_allocations':0}
    try:
        row,pair,docs,obs=choose(result,selection,allow_fixture)
        source_scope=row.get('source_scope','documentary');route=row.get('projection_route','strict')
        fixture=source_scope=='authored_test_fixture'
        labels={l:{} for l in LANGS};s,pr,o=pair
        for v in row.get('lexical_observations',result['v6']['observations']):
            q=v['external_id'];l=v['requested_locale']
            if q not in pair or l not in LANGS:continue
            ob=v.get('observations',{}).get(l,{})
            term=ob.get('label')
            if (isinstance(term,str) and term and v.get('effective_locale')==l and v.get('mode')=='EXACT' and v.get('source_sha1')==p['dik_source_sha1'] and ob.get('state')=='LABEL_FOUND'):
                labels[l]['K'+q]={'term':term,'source_grade':'native_V6_exact','observation':v}
        # For P50, proper names/title may remain verbatim, not a licensed translation.
        if pr=='P50':
            for l in LANGS:
                for q,role in [(s,'subject'),(o,'object')]:
                    if 'K'+q not in labels[l]:
                        labels[l]['K'+q]={'term':row['frame'][role]['term'],'source_grade':('authored_fixture_candidate_surface_verbatim_not_translation' if fixture else 'documentary_candidate_surface_verbatim_not_translation'),'source_locale':row['frame']['language']}
        require(all('K'+q in labels[l] for l in LANGS for q in (s,o)),'missing bilingual candidate labels')
        dump(out/'PRIVATE_SCOPE.json',{'selection':selection,'observed_pair':obs,'source_verified':True,'source_scope':source_scope,'documentary_evidence':not fixture,'qualification_fixture_only':fixture,'projection_route':route,'rgl_evidence':row.get('rgl_evidence'),'selected_by_explicit_trial_scope':True,'semantic_owner_approval':False,'production_authorized':False})
        dump(out/'LEXICAL_BINDINGS.json',labels)
        n=p['native'];work=out/'work';work.mkdir();kr=Path(n['kristalizer_repo']).resolve();snapshot=work/'frozen_kristalizer';snapshot.mkdir()
        files=n['kristalizer_files'];actual={x.relative_to(kr).as_posix() for x in (kr/'kristalizer').rglob('*.py')}
        require(actual==set(files),'Kristalizer source inventory drift')
        for rel,h in files.items():
            f=kr/rel;require(f.resolve().is_relative_to(kr) and sha(f)==h,'Kristalizer source drift')
            target=snapshot/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(f.read_bytes())
        for k in ('kit_repo','semantik_repo','framework','arketype'):require(Path(n[k]).is_dir(),'native dependency absent: '+k)
        kit_repo=Path(n['kit_repo']).resolve()
        spec=importlib.util.spec_from_file_location('sentient_native_kit_v11',kit_repo/'tools/kristal_v11_core.py')
        require(spec is not None and spec.loader is not None,'native Kit loader')
        kit=importlib.util.module_from_spec(spec);spec.loader.exec_module(kit)
        a=SimpleNamespace(kit_repo=kit_repo,semantik_repo=Path(n['semantik_repo']),gf_exe=Path(p['gf']['path']))
        g,matched,gh=build_native(a,work,out,docs,[(row,pair)],Path(n['framework']),Path(n['arketype']),snapshot,kit,projection_route=route,source_scope=source_scope)
        full,primary=realize(a,work,out,g,matched,gh,labels)
        verify(p,scope='private')
        require(all(sha(snapshot/rel)==h for rel,h in files.items()),'frozen native sources mutated')
        require(sha(docs[row['document_id']]['path'])==docs[row['document_id']]['sha256'],'document drift after private cycle')
        if route=='rgl':
            receipt=row['rgl_evidence']['receipt'];require(sha(receipt['path'])==receipt['sha256'],'RGL evidence drift after private cycle')
        summary.update(status=('private_fixture_native_cycle_qualified' if fixture else 'private_candidate_native_cycle_qualified') if len(full)==len(primary)==2 and all(r['status']=='pass' for r in full+primary) else 'private_build_observed_realization_partial',projection_route=route,source_scope=source_scope,documentary_evidence=not fixture,qualification_fixture_only=fixture,private_KA=len(g['assertions']),private_KS=len(g['sources']),typed_pass=sum(r['status']=='pass' for r in full),natural_pass=sum(r['status']=='pass' for r in primary),namespace_id=g['namespace_id'],independent_entailment='not_established')
        dump(out/'SUMMARY.json',summary);return summary
    except Exception as e:
        summary['reason']=str(e);summary['traceback']=traceback.format_exc();dump(out/'SUMMARY.json',summary);raise

def fresh(input_path,profile_path,selection_path,output,allow_fixture=False):
    p=read(profile_path);selection=read(selection_path)
    rgl=selection.get('format')==SCHEMA
    if rgl:
        require(p.get('private_rgl_contract')==SCHEMA,'profile does not qualify RGL projection')
        validate_selection(selection,allow_fixture)
    out=fresh_out(output,p)
    result=analyze(input_path,profile_path,out/'analysis',enable_rgl=rgl)
    return execute(result,profile_path,selection,out/'private',allow_fixture)
