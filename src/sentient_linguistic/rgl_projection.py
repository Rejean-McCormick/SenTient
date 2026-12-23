"""Strictly scoped bridge from an observed RGL role witness to a private native proposal."""
from __future__ import annotations
from pathlib import Path
from .contracts import require,sha,read,canonical,source_check,QID,PROPERTIES,exact
from .rgl_bridge import hypotheses,scope_veto

SCHEMA='sentient.linguistic.private-selection/2'
def validate_selection(selection,allow_fixture=False):
    require(isinstance(selection,dict) and set(selection)=={'format','row_id','subject_qid','property','object_qid','scope','route','witness_id','source_scope'},'exact v2 selection required')
    require(selection['format']==SCHEMA and selection['scope']=='private_only' and selection['route']=='rgl','RGL private selection scope')
    require(selection['source_scope'] in ('documentary','authored_test_fixture'),'source scope')
    require(selection['source_scope']!='authored_test_fixture' or allow_fixture,'fixture requires independent explicit authorization')
    require(all(isinstance(selection[k],str) and QID.fullmatch(selection[k]) for k in ('subject_qid','object_qid')) and selection['property'] in PROPERTIES,'invalid selected relation')
    return selection

def _source(row,scope):
    i=row['input'];ev=i['source']
    require(ev.get('source_verified') is True and ev.get('source_scope','documentary')==scope,'same-run source scope not verified')
    key='fixture_projection_eligible' if scope=='authored_test_fixture' else 'private_projection_eligible'
    require(ev.get(key) is True,'source not eligible for selected scope')
    # Verify current source bytes, exact quote and character offsets again, not just a saved flag.
    src={k:ev[k] for k in ('path','sha256','revision_url','source_id','start','end','markup')}
    src['source_scope']=scope
    proof=source_check({'text':i['text'],'source':src},Path.cwd())
    require(proof['quote']==ev['quote'] and proof['source_verified'],'same-run quote or source drift')
    return proof

def choose_rgl(result,selection,allow_fixture=False):
    validate_selection(selection,allow_fixture)
    row=[x for x in result['rows'] if x['input']['id']==selection['row_id']]
    require(len(row)==1,'selected input missing');row=row[0];i=row['input']
    require(row.get('overall_candidate_status')=='candidate_review_required' and not scope_veto(i['text']),'candidate not eligible or nonaffirmative')
    ev=_source(row,selection['source_scope'])
    receipt=result.get('rgl_receipt',{})
    require(receipt.get('authority')=='none' and receipt.get('profile_sha256')==result.get('profile_sha256') and receipt.get('input_sha256')==result.get('input_sha256'),'RGL receipt missing or drift')
    rp=Path(receipt['path']);require(rp.name=='RGL_ANALYSIS.json' and sha(rp)==receipt['sha256'],'RGL evidence bytes drift')
    rgl=read(rp,max_bytes=64*1024*1024)
    require(rgl['status']=='native_rgl_candidate_route_observed' and rgl['authority']=='none' and rgl['compile'][i['language']]['status']=='native_compiled','native RGL compilation/analysis not qualified')
    ar=[r for r in rgl['rows'] if r['input_id']==i['id']]
    require(len(ar)==1,'missing RGL evidence row');ar=ar[0]
    require(ar['text']==i['text'] and ar['language']==i['language'] and ar['status']=='native_rgl_observed' and ar['scope_veto'] is False,'RGL source scope mismatch')
    h=[h for h in ar['hypotheses'] if h['witness_id']==selection['witness_id']]
    require(len(h)==1,'missing/ambiguous RGL witness');h=h[0]
    cand=[x for x in row['rgl_hypotheses'] if x['witness_id']==h['witness_id']]
    require(len(cand)==1 and cand[0]['frame']==h['frame'] and h['grounding_status']=='supported_candidates' and h['authority']=='none','RGL candidate summary mismatch')
    allpairs=[p for rel in h['relations'] for p in rel['supported_pairs']]
    require(canonical(allpairs)==canonical(cand[0]['supported_pairs']),'grounding evidence mismatch')
    pair=(selection['subject_qid'],selection['property'],selection['object_qid'])
    seen=[p for p in allpairs if (p['subject_qid'],p['property'],p['object_qid'])==pair]
    require(len(seen)==1 and seen[0]['observed_compact_edge'] is True and seen[0]['authority']=='none' and seen[0]['identity_selected'] is False,'selected pair absent or not a candidate')
    # Reconstruct structural hypothesis grouping from independently observed same-run role witnesses.
    raw=ar['analysis']
    require(raw['source_text']==i['text'] and raw['sentence_id']==i['id'] and raw['language']==i['language'],'native role source drift')
    rebuilt,_=hypotheses(i,raw)
    matched=[x for x in rebuilt if x['witness_id']==h['witness_id']]
    require(len(matched)==1 and matched[0]['frame']==h['frame'] and matched[0]['native_role_witnesses']==h['native_role_witnesses'],'RGL role hypothesis replay drift')
    witnesses=h['native_role_witnesses']
    require(witnesses and all(w['tree'] in raw['exact_tree_witnesses'] and w['surface_witness'] is True and w['frame']['polarity']=='PPos' and pair[1] in w['frame']['properties'] and w['semantic_ir']['force']=='declarative_surface' and not w['semantic_ir']['meta_present'] for w in witnesses),'native role witness incomplete')
    for k,q in [('subject',pair[0]),('object',pair[2])]:
        e=seen[0][k+'_evidence']
        require(e['qid']==q and exact(e['term'],h['frame'][k]['term']),'lexical binding or role surface drift')
    require(rgl['v6']['status']=='native_V6_forward_observed','RGL V6 identity observation unavailable')
    # Source grammatical operators survive as evidence only. No implicit qualifier or tense conversion.
    f={**h['frame'],'unprojected_context':{'tense_anteriority_not_inferred_as_qualifiers':True,'all_native_role_witnesses':witnesses,'unselected_semantic_alternatives_preserved':True},'operator_scope':'positive_unmodalized_RGL_candidate','projection_route':'rgl'}
    source={'path':Path(ev['path']),'sha256':ev['sha256'],'language':i['language'],'url':ev['revision_url'],'source_scope':selection['source_scope']}
    native_row={'id':i['id'],'document_id':ev['source_id'],'text':i['text'],'frame':f,'source_evidence':{'raw_span':ev['quote'],'start_character':ev['start']},'source_scope':selection['source_scope'],'projection_route':'rgl','rgl_evidence':{'receipt':receipt,'witness_id':h['witness_id'],'native_role_witnesses':witnesses,'candidate_pair_count':len(allpairs),'strict_route_used':False},'lexical_observations':rgl['v6']['observations']}
    return native_row,pair,{ev['source_id']:source},seen[0]
