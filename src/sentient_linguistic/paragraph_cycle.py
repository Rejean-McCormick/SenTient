"""Explicit two-sentence authored-fixture projection, native batch only.

No identity selection from rank, no inference from an absent edge, no canon write.
The contextual assertion's proof quote is the whole exact paragraph.
"""
from __future__ import annotations
import copy,importlib.util,traceback,sys
from pathlib import Path
from types import SimpleNamespace
from .contracts import require,read,dump,sha,canonical,QID,LANGS,exact
from .discourse import load_documents,run_document,compose
from .rgl_bridge import hypotheses,scope_veto
from .resources import verify
from .engine import fresh_out
from .native_builder import build_native,realize
from .transport import meaning,ref

PARAGRAPH='sentient.linguistic.private-paragraph-fixture/1'
def one(xs,message):
    require(len(xs)==1,message)
    return xs[0]
def validate_selection(s):
    require(isinstance(s,dict) and set(s)=={'format','scope','documents'} and s['format']==PARAGRAPH and s['scope']=='authored_test_fixture_private_only','explicit private fixture selection required')
    require(isinstance(s['documents'],list) and 1<=len(s['documents'])<=2,'paragraph trial budget')
    seen=set();seen_pairs=set()
    for x in s['documents']:
        require(set(x)=={'document_id','document_sha256','first_pair','second_pair','first_witness_id','link_id','context_id'} and isinstance(x['document_id'],str) and x['document_id'] not in seen,'invalid/duplicate paragraph selection')
        seen.add(x['document_id'])
        for k in ('first_pair','second_pair'):
            p=x[k];require(isinstance(p,list) and len(p)==3 and p[1]=='P50' and all(isinstance(p[i],str) and QID.fullmatch(p[i]) for i in (0,2)),'only explicit P50 entity pair allowed')
        require(x['first_pair'][2]==x['second_pair'][2] and x['first_pair'][0]!=x['second_pair'][0],'paragraph requires distinct works and one common selected author')
        for key in ('first_pair','second_pair'):
            t=tuple(x[key]);require(t not in seen_pairs,'duplicate selected triple');seen_pairs.add(t)
    return s
def allpairs(relations):return [p for r in relations for p in r['supported_pairs']]
def pairkey(p):return [p['subject_qid'],p['property'],p['object_qid']]
def chosen(pairs,key,frame):
    p=one([p for p in pairs if pairkey(p)==key],'explicit pair not uniquely witnessed in fresh observations')
    require(p['observed_compact_edge'] is True and p['authority']=='none' and p['identity_selected'] is False,'pair not an observation')
    for k,q in (('subject',key[0]),('object',key[2])):
        e=p[k+'_evidence'];require(e['qid']==q and exact(e['term'],frame[k]['term']),'selected pair lexical span drift')
    return p
def select(docs,native,memory,selection):
    """Validate exact chosen pairs against native witness and contextual continuity."""
    validate_selection(selection)
    require(native['status']=='native_rgl_candidate_route_observed' and native['authority']=='none' and memory['authority']=='none' and memory['production_authorized'] is False,'native candidate evidence missing')
    rebuilt=compose(docs,native);by={d['id']:d for d in docs};rows={r['input_id']:r for r in native['rows']}
    result=[]
    for x in selection['documents']:
        did=x['document_id'];d=by[did];lang=d['language']
        require(d['source']['kind']=='authored_qualification_fixture' and d['source']['document_sha256']==x['document_sha256'] and not d['source']['bytes_verified'] and len(d['segments'])==2 and 5<=len(d['text'])<=500,'only exact authored two-sentence fixture permitted')
        require(native['compile'][lang]['status']=='native_compiled','native grammar unavailable')
        s1,s2=d['segments'];require(not any(scope_veto(s['text']) for s in (s1,s2)),'nonaffirmative trial source')
        r=rows[s1['id']];a=r['analysis']
        require(r['status']=='native_rgl_observed' and r['scope_veto'] is False and a['source_text']==s1['text'] and r['language']==lang,'first source role drift')
        h=one([h for h in r['hypotheses'] if h['witness_id']==x['first_witness_id']],'first direct witness not found')
        b=one([h0 for h0 in hypotheses({'id':s1['id'],'text':s1['text'],'language':lang},a)[0] if h0['witness_id']==h['witness_id']],'first role cannot be reconstructed')
        require(b['frame']==h['frame'] and b['native_role_witnesses']==h['native_role_witnesses'] and h['grounding_status']=='supported_candidates' and h['frame']['properties']==['P50'] and h['authority']=='none','direct role reconstruction drift')
        require(h['native_role_witnesses'] and all(w['tree'] in a['exact_tree_witnesses'] for w in h['native_role_witnesses']),'direct exact tree unavailable')
        first=chosen(allpairs(h['relations']),x['first_pair'],h['frame'])
        d0=one([q for q in rebuilt['documents'] if q['id']==did],'rebuilt document missing')
        d1=one([q for q in memory['documents'] if q['id']==did],'grounded document missing')
        l0=one([l for l in d0['reference_links'] if l['id']==x['link_id']],'native discourse link unavailable')
        l1=one([l for l in d1['reference_links'] if l['id']==x['link_id']],'grounded discourse link unavailable')
        require(len(d0['reference_links'])==len(d1['reference_links'])==1 and len(l0['candidates'])==len(l1['candidates'])==1 and l0['selected_referent'] is None and l1['selected_referent'] is None and l0['row_id']==s2['id'] and l0['role_slot']=='object' and l0['property']=='P50','ambiguous or unsupported contextual link refused')
        require(l0['native_reference_witnesses']==l1['native_reference_witnesses'] and l0['mention']==l1['mention'],'reference witness drift')
        c0=one([c for c in rebuilt['contextual_hypotheses'] if c['id']==x['context_id']],'rebuilt context unavailable')
        c=one([c for c in memory['contextual_hypotheses'] if c['id']==x['context_id']],'grounded context unavailable')
        for k in ('link_id','document_id','row_id','lookup_frame','original_reference_span','other_source_span','antecedent_mentions','antecedent_identity_candidates','antecedent_role_slot','source_text','referent_id'):
            require(c[k]==c0[k],'context changed between native witness and grounding: '+k)
        require(c['link_id']==l0['id'] and c['document_id']==did and c['row_id']==s2['id'] and c['status']=='contextual_supported_candidates' and c['identity_selected'] is False and c['authority']=='none','context unsupported')
        second=chosen(allpairs(c['relations']),x['second_pair'],c['lookup_frame'])
        q=x['first_pair'][2];require(q in c['continuity']['shared_candidate_qids'] and c['continuity']['identity_selected'] is False and second['discourse_identity_continuity']=='same_external_candidate_observed_in_prior_sentence','missing common external candidate')
        first_obj=h['frame']['object'];mentions=c['antecedent_mentions']
        require(any(m['row_id']==s1['id'] and m['document_id']==did and m['start']==s1['start']+first_obj['start'] and m['end']==s1['start']+first_obj['end'] and m['text']==first_obj['term'] and d['text'][m['start']:m['end']]==m['text'] for m in mentions),'no exact preceding author span')
        require(any(t['qid']==q and t['row_id']==s1['id'] and t['witness_id']==h['witness_id'] for t in c['antecedent_identity_candidates']),'selected author absent from first native role')
        require(d['text'][l0['mention']['start']:l0['mention']['end']]==l0['mention']['text'] and l0['mention']['start']>=s2['start'],'reference span drift')
        result.append({'selection':x,'document':d,'first':{'row':s1,'frame':h['frame'],'witness':h,'selected_pair':first,'all_pairs':allpairs(h['relations'])},'second':{'row':s2,'frame':c['lookup_frame'],'link':l1,'context':c,'selected_pair':second,'all_pairs':allpairs(c['relations'])},'authority':'none','semantic_approval':False})
    return result
def make_batch(selected,folder):
    """Persist exact qualification text; no contextual paraphrase used as source."""
    folder.mkdir()
    docs={};rows=[];terms={}
    for x in selected:
        d=x['document'];did=d['id'];path=folder/(did+'.txt');path.write_bytes(d['text'].encode('utf8'))
        require(sha(path)==x['selection']['document_sha256'],'fixture byte drift')
        docs[did]={'path':path,'sha256':sha(path),'language':d['language'],'url':'urn:sentient:qualification:paragraph:'+did+':'+sha(path)}
        for k,which in [('first','first_pair'),('second','second_pair')]:
            v=x[k];row=v['row'];p=x['selection'][which];frame=copy.deepcopy(v['frame'])
            frame['source_clause']=row['text']
            frame['unprojected_context']={'source_span_role_witness':v,'selection_scope':'explicit_authored_fixture_only','semantic_approval':False,'tense_qualifiers_not_inferred':True}
            # The first assertion cites its direct sentence. The contextual
            # assertion cites the entire paragraph (both antecedent and pronoun).
            ev={'raw_span':row['text'],'start_character':row['start']} if k=='first' else {'raw_span':d['text'],'start_character':0}
            require(d['text'][ev['start_character']:ev['start_character']+len(ev['raw_span'])]==ev['raw_span'],'quote drift')
            rows.append(({'id':row['id'],'document_id':did,'text':row['text'],'frame':frame,'source_evidence':ev},tuple(p)))
            for role,q in [('subject',p[0]),('object',p[2])]:
                value=frame[role]['term']
                if q in terms:require(terms[q]['term']==value,'fixture repeated entity label conflict')
                else:terms[q]={'term':value,'source_locale':d['language'],'source_grade':'authored_fixture_candidate_surface_verbatim_not_translation'}
    return docs,rows,terms
def lexical(profile,terms,observations):
    labels={l:{} for l in LANGS}
    for v in observations:
        q=v['external_id'];l=v['requested_locale']
        if q not in terms or l not in LANGS:continue
        ob=v.get('observations',{}).get(l,{})
        t=ob.get('label')
        if isinstance(t,str) and t and v.get('effective_locale')==l and v.get('mode')=='EXACT' and v.get('source_sha1')==profile['dik_source_sha1'] and ob.get('state')=='LABEL_FOUND':
            old=labels[l].get('K'+q);require(old is None or old['term']==t,'conflicting native lexical observations')
            labels[l]['K'+q]={'term':t,'source_grade':'native_V6_exact','observation':v}
    for l in LANGS:
        for q,t in terms.items():labels[l].setdefault('K'+q,t)
    return labels
def graph_links(g,matched,selected,full,primary):
    """Verify each paragraph shares an actual native KQ and preserves every KA/KS."""
    n=2*len(selected);require(len(g['assertions'])==len(g['sources'])==len(matched)==n,'native paragraph cardinality drift')
    ns=g['namespace_id'];links=[]
    for x in selected:
        d=x['document'];rid=[s['id'] for s in d['segments']];a,b=[matched[i]['assertion'] for i in rid];pa,pb=[matched[i]['proof'] for i in rid]
        q='K'+x['selection']['first_pair'][2]
        require(a['object']==b['object']=={'kind':'entity','id':q} and a['subject']!=b['subject'] and a['id']!=b['id'] and set(a['sources']).isdisjoint(b['sources']),'native graph lost distinct assertions or common author')
        require(pa['quote']==d['segments'][0]['text'] and pb['quote']==d['text'] and pb['offset']==0 and pa['document_sha256']==pb['document_sha256']==d['source']['document_sha256'],'native paragraph provenance drift')
        links.append({'document_id':d['id'],'namespace_id':ns,'shared_KQ':q,'KA':[a['id'],b['id']],'KS':[a['sources'],b['sources']],'context_proof_full_paragraph':True,'native_shared_entity_verified':True})
    expected={(rid,l,x['assertion']['id'],tuple(x['assertion']['sources'])) for rid,x in matched.items() for l in LANGS}
    for rows in (full,primary):
        require(len(rows)==len(expected) and {(r['id'],r['language'],r['KA'],tuple(r['KS'])) for r in rows if r['status']=='pass'}==expected,'native bilingual realization incomplete')
    return links
def execute_fresh(corpus,profile_path,selection_path,output,authorize=False,qualification_check=None):
    require(authorize,'explicit private paragraph fixture authorization required')
    p=read(profile_path);require(p.get('paragraph_private_contract')==PARAGRAPH,'profile not configured for private paragraph fixture')
    verify(p,scope='private');selhash=sha(selection_path);sel=validate_selection(read(selection_path));require(sha(selection_path)==selhash,'selection changed while reading');ih=sha(corpus)
    out=fresh_out(output,p);s={'status':'blocked','production_authorized':False,'production_allocations':0,'runtime_activation':False,'canon_write':False,'semantic_owner_approval':False,'qualification_fixture_only':True}
    try:
        docs,_=load_documents(corpus);_,memory=run_document(corpus,profile_path,out/'analysis')
        rec=memory['native_rgl_receipt'];native_path=Path(rec['path'])
        require(not rec.get('origin') and rec['profile_sha256']==sha(profile_path) and rec['input_sha256']==sha(out/'analysis/SEGMENT_INPUT.json') and sha(native_path)==rec['sha256'] and ih==sha(corpus),'fresh native analysis receipt required')
        native=read(native_path,max_bytes=64*1024*1024);require(native['v6']['status']==memory['v6']['status']=='native_V6_forward_observed','native lexical evidence unavailable')
        if qualification_check:qualification_check(memory,out)
        require(sha(selection_path)==selhash and sha(corpus)==ih,'selection or corpus changed before native projection')
        review=select(docs,native,memory,sel);dump(out/'PARAGRAPH_TRIAL_SELECTION_RECEIPT.json',{'selection':sel,'selected':review,'native_receipt':rec,'source_scope':'authored_test_fixture','semantic_owner_approval':False,'production_authorized':False})
        src,rows,terms=make_batch(review,out/'fixture_sources');labels=lexical(p,terms,native['v6']['observations']+memory['v6']['observations']);dump(out/'LEXICAL_BINDINGS.json',labels)
        n=p['native'];work=out/'work';work.mkdir();kr=Path(n['kristalizer_repo']).resolve();snapshot=work/'frozen_kristalizer';snapshot.mkdir()
        files=n['kristalizer_files'];actual={x.relative_to(kr).as_posix() for x in (kr/'kristalizer').rglob('*.py')}
        require(actual==set(files),'Kristalizer source inventory drift')
        for rel,h in files.items():
            f=kr/rel;require(f.resolve().is_relative_to(kr) and sha(f)==h,'Kristalizer source drift')
            t=snapshot/rel;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(f.read_bytes())
        for k in ('kit_repo','semantik_repo','framework','arketype'):require(Path(n[k]).is_dir(),'native dependency absent: '+k)
        kit_repo=Path(n['kit_repo']).resolve();spec=importlib.util.spec_from_file_location('sentient_native_paragraph_kit',kit_repo/'tools/kristal_v11_core.py')
        require(spec is not None and spec.loader is not None,'native Kit loader');kit=importlib.util.module_from_spec(spec);spec.loader.exec_module(kit)
        a=SimpleNamespace(kit_repo=kit_repo,semantik_repo=Path(n['semantik_repo']),gf_exe=Path(p['gf']['path']))
        g,matched,gh=build_native(a,work,out,src,rows,Path(n['framework']),Path(n['arketype']),snapshot,kit,projection_route='rgl',source_scope='authored_test_fixture')
        s.update(private_KA=len(g['assertions']),private_KS=len(g['sources']),namespace_id=g['namespace_id'])
        full,primary=realize(a,work,out,g,matched,gh,labels)
        links=graph_links(g,matched,review,full,primary);dump(out/'PARAGRAPH_NATIVE_LINKS.json',links)
        # SemantiK generates individual source-traceable sentences. Combine in
        # document order without claiming native paragraph-level discourse planning.
        paras=[]
        for x in review:
            d=x['document'];ids=[v['id'] for v in d['segments']]
            for l in LANGS:
                r=[one([v for v in primary if v['id']==i and v['language']==l],'realization missing') for i in ids]
                paras.append({'document_id':d['id'],'language':l,'text':' '.join(v['native_result']['plain_text'].rstrip('.')+'.' for v in r),'ordered_KA':[v['KA'] for v in r],'ordered_KS':[v['KS'] for v in r],'mode':'ordered_native_sentence_realizations_not_native_discourse_planner'})
        dump(out/'PARAGRAPH_REALIZATIONS.json',paras)
        verify(p,scope='private')
        require(all(sha(snapshot/rel)==h for rel,h in files.items()) and all(sha(v['path'])==v['sha256'] for v in src.values()) and sha(native_path)==rec['sha256'] and sha(corpus)==ih and sha(selection_path)==selhash and sha(profile_path)==rec['profile_sha256'],'private evidence mutated')
        s.update(status='private_paragraph_fixture_native_cycle_qualified',paragraphs=len(review),shared_native_entity_links=len(links),typed_pass=len(full),natural_pass=len(primary),paragraph_realizations=len(paras),native_discourse_planner=False,independent_entailment='not_established')
        dump(out/'SUMMARY.json',s);return s
    except Exception as e:
        s.update(reason=str(e),traceback=traceback.format_exc());dump(out/'SUMMARY.json',s);raise
