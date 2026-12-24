"""Source-first strict runtime. No learned model, no identity auto-selection."""
from __future__ import annotations
import contextlib,traceback
from pathlib import Path
from .contracts import *
from .syntax import frame,compile_source,witness
from .resources import Indexed,readonly,verify,v6,grade_pairs
from .normalizer import skope_normalizer
from .federation import federate
from .wordnet_supply import observe
from .rgl_bridge import run as run_rgl

def fresh_out(path,profile):
    p=Path(path).resolve()
    for root in profile['protected_roots']:
        r=Path(root).resolve()
        require(not p.is_relative_to(r) and not r.is_relative_to(p),'output overlaps protected root: '+str(r))
    p.mkdir(parents=True,exist_ok=False)
    return p

def analyze(input_path,profile_path,output,enable_rgl=True,document_mode=False):
    profile=read(profile_path);verify(profile)
    inputs=validate_inputs(input_path);out=fresh_out(output,profile)
    summary={'status':'blocked','authority':'none','production_authorized':False,'learned_models_runtime':False,'runtime_activation':False,'owner_snapshot_checks_passed':False,'verification_scope':'analysis_only','private_native_projection_qualified':False}
    try:
        rows=[]
        for r in inputs:
            f,reason=frame(r)
            if document_mode and f:
                from .discourse import reference_surface
                if any(reference_surface(f[k]['term'],r['language']) for k in ('subject','object')):
                    f=None;reason='document_reference_requires_native_discourse_witness'
            rows.append({'input':r,'frame':f,'status':'deferred','reason':reason,'native_witness':None,'relations':[],'identity_selected':False,'admission':'not_requested'})
        fs=[r['frame'] for r in rows if r['frame']]
        if fs:
            pgf=compile_source(profile['gf']['path'],out/'source_GF',fs)
            for r in rows:
                if r['frame']:
                    r['native_witness']=witness(profile['gf']['path'],pgf,r['frame'])
                    if r['native_witness']['status']!='pass':r['reason']='native_surface_not_uniquely_replayed'
        normal=skope_normalizer(Path(profile['normalizer']))
        terms=[(r['frame'][role]['term'],r['input']['language']) for r in rows if r['native_witness'] and r['native_witness']['status']=='pass' for role in ('subject','object')]
        lexical,lex_report=federate(profile,terms,out)
        dump(out/'LEXICAL_FEDERATION.json',lex_report)
        wn=observe(profile['federated_lexical']['wordnet'],inputs,budget=1000 if enable_rgl and profile.get('native_rgl') else 400) if profile.get('federated_lexical',{}).get('wordnet') else {'status':'not_configured','languages':{}}
        dump(out/'WORDNET_SUPPLY.json',wn)
        ids=set()
        with contextlib.closing(readonly(profile['compact']['path'])) as db:
            meta=dict(db.execute("SELECT key,value FROM meta WHERE key IN ('complete','processed_entities','schema_version')"))
            require(meta==profile['compact']['meta'],'compact metadata drift')
            ix=Indexed(db,normal,profile['property_keys'],lexical_candidates=lexical)
            for r in rows:
                if not r['native_witness'] or r['native_witness']['status']!='pass':continue
                try:
                    r['relations']=ix.join(r['frame'])
                    pairs=[p for rel in r['relations'] for p in rel['supported_pairs']]
                    for p in pairs:ids.update((p['subject_qid'],p['object_qid'],p['property']))
                    r['status']='candidate_review_required' if pairs else 'deferred'
                    r['reason']='native_surface_and_compact_edge_not_identity_approval' if pairs else 'no_supported_edge_observed_in_bounded_reads'
                except Exception as e:r['reason']='indexed_route_deferred: '+str(e)
            diagnostics={'query_plans':sorted(ix.plans),'indexed_queries':ix.reads,'adjacency_point_checks':ix.recovery,'global_reverse_completeness':False,'producer_normalizer_verified':False}
        try:labels=v6(profile,ids,out) if ids else {'status':'no_external_ids','observations':[],'deferred_ids':[],'authority':'none'}
        except Exception as e:labels={'status':'deferred','reason':str(e),'observations':[],'deferred_ids':sorted(ids),'authority':'none'}
        for r in rows:
            for rel in r['relations']:
                rel['supported_pairs']=grade_pairs(rel['supported_pairs'],labels['observations'],r['input']['language'])
        verify(profile)
        summary.update(status='strict_candidates_observed',owner_snapshot_checks_passed=True,inputs=len(rows),native_surface_witnesses=sum(bool(r['native_witness'] and r['native_witness']['status']=='pass') for r in rows),supported_candidate_rows=sum(r['status']=='candidate_review_required' for r in rows),supported_pairs=sum(len(x['supported_pairs']) for r in rows for x in r['relations']),v6_status=labels['status'],global_uniqueness_established=False,diagnostics=diagnostics)
        allpairs=[p for r in rows for rel in r['relations'] for p in rel['supported_pairs']]
        def evidence(p):
            for k in ('subject_evidence','object_evidence'):
                e=p[k];yield e
                yield from e.get('additional_evidence',[])
        summary['neutral_lexical_supported_pairs']=sum(any(e.get('language_neutral') for e in evidence(p)) for p in allpairs)
        summary['federated_sense_supported_pairs']=sum(any('not_equivalence' in e.get('route','') for e in evidence(p)) for p in allpairs)
        summary['wordnet_source_routes']={k:v['status'] for k,v in wn['languages'].items()}
        summary['lexical_routes']={k:v['status'] for k,v in lex_report['routes'].items()}
        rgl=run_rgl(profile,inputs,rows,wn,out,normal,document_mode=document_mode) if enable_rgl else {'status':'strict_only_requested','rows':[]}
        rgl_by={r['input_id']:r for r in rgl['rows']}
        for r in rows:
            ar=rgl_by.get(r['input']['id'],{})
            r['rgl_hypotheses']=[{'witness_id':h['witness_id'],'frame':h['frame'],'grounding_status':h.get('grounding_status'),'supported_pairs':[p for rel in h['relations'] for p in rel['supported_pairs']],'private_projection_eligible':False} for h in ar.get('hypotheses',[])]
            ev=r['input']['source']
            for h in r['rgl_hypotheses']:
                h['private_review_gate']='explicit_documentary_selection_required' if h['supported_pairs'] and ev.get('private_projection_eligible') else ('explicit_fixture_selection_required' if h['supported_pairs'] and ev.get('fixture_projection_eligible') else 'source_or_supported_pair_missing')
        def rgl_has(r):return any(h['supported_pairs'] for h in r['rgl_hypotheses'])
        for r in rows:
            r['overall_candidate_status']='candidate_review_required' if rgl_has(r) or r['status']=='candidate_review_required' else 'deferred'
        summary['overall_supported_inputs']=sum(r['overall_candidate_status']=='candidate_review_required' for r in rows)
        summary['rgl_status']=rgl['status']
        summary['rgl_compile']={l:v['status'] for l,v in rgl.get('compile',{}).items()}
        summary['rgl_native_surface_inputs']=sum(bool(r.get('analysis',{}).get('exact_tree_witnesses')) for r in rgl['rows'])
        summary['rgl_role_inputs']=sum(bool(r['hypotheses']) for r in rgl['rows'])
        summary['rgl_supported_inputs']=sum(rgl_has(r) for r in rows)
        summary['rgl_additional_supported_inputs']=sum(rgl_has(r) and r['status']!='candidate_review_required' for r in rows)
        verify(profile)
        result={'format':'sentient.linguistic.candidates/1','profile_sha256':sha(profile_path),'input_sha256':sha(input_path),'rows':rows,'v6':labels,'summary':summary}
        if (out/'RGL_ANALYSIS.json').is_file():
            result['rgl_receipt']={'path':str(out/'RGL_ANALYSIS.json'),'sha256':sha(out/'RGL_ANALYSIS.json'),'profile_sha256':result['profile_sha256'],'input_sha256':result['input_sha256'],'authority':'none'}
        dump(out/'CANDIDATES.json',result)
        dump(out/'SUMMARY.json',summary)
        return result
    except Exception as e:
        summary['reason']=str(e);summary['traceback']=traceback.format_exc();dump(out/'SUMMARY.json',summary);raise
