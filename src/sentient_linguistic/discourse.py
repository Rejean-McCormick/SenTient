"""Bounded document-local discourse candidates. Native source witnesses; never a canon writer."""
from __future__ import annotations
import contextlib,copy,hashlib,re,traceback,unicodedata
from pathlib import Path
from .contracts import require,read,dump,sha,digest,canonical,LANGS,exact
from .rgl_semantics import f,a,isf,has_meta
from .rgl_bridge import scope_veto
from .resources import Indexed,readonly,verify,v6,grade_pairs
from .normalizer import skope_normalizer
from .federation import federate

DOCUMENT='sentient.linguistic.document/1'
MEMORY='sentient.linguistic.discourse-candidates/1'
ROLE={'P50':{'subject':'work','object':'author'},'P37':{'subject':'polity','object':'language'}}
HEADS={'en':{'author':'author','writer':'author','book':'work','novel':'work','work':'work','country':'polity','language':'language'},
       'fr':{'auteur':'author','auteure':'author','écrivain':'author','écrivaine':'author','livre':'work','roman':'work','œuvre':'work','oeuvre':'work','pays':'polity','langue':'language'}}
PRON={'en':{'he':('singular','masculine'),'she':('singular','feminine'),'it':('singular','neuter'),'they':('unknown','unknown')},
      'fr':{'il':('singular','masculine'),'elle':('singular','feminine'),'ils':('plural','masculine'),'elles':('plural','feminine')}}
ID=re.compile(r'[A-Za-z0-9_-]{1,48}\Z')
SEG=re.compile(r'[^.!?]+(?:[.!?]+|$)',re.S)
def norm(t):return unicodedata.normalize('NFC',t).casefold().strip()
def reference_surface(t,l):
    k=norm(t);p=PRON.get(l,{}).get(k)
    if p:return {'kind':'pronoun','form':k,'number':p[0],'grammatical_gender':p[1],'expected_role':None}
    det='(?:this|that|the)' if l=='en' else '(?:ce|cet|cette|le|la)'
    m=re.fullmatch(det+r' (\w+)',k)
    if m and m[1] in HEADS.get(l,{}):
        return {'kind':'nominal_reference','form':k,'number':'singular','grammatical_gender':'not_inferred','expected_role':HEADS[l][m[1]],'head':m[1]}
    return None
def lexical_reference_form(ref,role,lang):
    if ref['number']!='singular':return False,'plural_or_number_unresolved'
    if ref['expected_role'] and ref['expected_role']!=role:return False,'nominal_role_conflict'
    if lang=='en' and ref['kind']=='pronoun':
        if ref['form'] in ('he','she') and role!='author':return False,'person_pronoun_role_conflict'
        if ref['form']=='it' and role=='author':return False,'nonperson_pronoun_author_conflict'
    return True,'role_compatible_gender_and_identity_not_proven'
def segment(document):
    text=document['text'];out=[];start=0
    # A deliberately bounded punctuation segmentation. Do not silently normalize or
    # delete internal whitespace. Decimal/acronym/quotations beyond this contract defer.
    for m in re.finditer(r'[.!?]+(?=\s|$)',text):
        end=m.end();raw=text[start:end];left=len(raw)-len(raw.lstrip());right=len(raw.rstrip())
        if right>left:out.append((start+left,start+right))
        start=end
    raw=text[start:];left=len(raw)-len(raw.lstrip());right=len(raw.rstrip())
    if right>left:out.append((start+left,start+right))
    rows=[]
    for no,(st,en) in enumerate(out,1):
        t=text[st:en];require(1<=len(t)<=500 and t==t.strip() and not any(ord(c)<32 for c in t),'segment outside bounded single-line contract')
        # Paragraph number counts blank-line boundaries; exact text remains unchanged.
        paragraph=len(re.findall(r'\n[ \t\r]*\n',text[:st]))+1
        rows.append({'id':document['id']+'-s'+str(no).zfill(2),'document_id':document['id'],'language':document['language'],'number':no,'paragraph':paragraph,'start':st,'end':en,'text':t})
    require(rows and all(text[r['start']:r['end']]==r['text'] for r in rows),'no exact segments')
    return rows
def load_documents(path):
    data=read(path,512*1024)
    require(isinstance(data,dict) and set(data)=={'format','documents'} and data['format']==DOCUMENT,'document format')
    require(isinstance(data['documents'],list) and 1<=len(data['documents'])<=12,'document budget')
    docs=[];rows=[];seen=set()
    for item in data['documents']:
        require(isinstance(item,dict) and {'id','language','text'}<=set(item)<= {'id','language','text','source','qualification_fixture'},'document shape')
        i=item['id'];require(isinstance(i,str) and ID.fullmatch(i) and i not in seen,'document id')
        seen.add(i);lang=item['language'];text=item['text']
        require(lang in LANGS and isinstance(text,str) and 1<=len(text)<=12000 and '\0' not in text,'document language or size')
        fixture=item.get('qualification_fixture',False);require(type(fixture)==bool,'fixture flag')
        source={'kind':'authored_qualification_fixture' if fixture else 'user_text_unverified','document_sha256':hashlib.sha256(text.encode('utf8')).hexdigest(),'bytes_verified':False,'documentary_entailment':'not_established'}
        if 'source' in item:
            s=item['source'];require(isinstance(s,dict) and set(s)=={'path','sha256','revision_url'} and not fixture,'source shape or fixture confusion')
            p=Path(s['path']);p=p if p.is_absolute() else Path(path).resolve().parent/p
            p=p.resolve();require(p.is_file() and p.stat().st_size<=2*1024*1024 and sha(p)==s['sha256'] and p.read_bytes().decode('utf8')==text,'document source bytes mismatch')
            require(isinstance(s['revision_url'],str) and s['revision_url'].startswith('https://') and len(s['revision_url'])<=500,'document source locator')
            source.update(kind='exact_document_bytes_not_truth_attested',path=str(p),sha256=s['sha256'],revision_url=s['revision_url'],bytes_verified=True)
        d={'id':i,'language':lang,'text':text,'source':source}
        ss=segment(d);d['segments']=ss;docs.append(d);rows+=ss
    require(len(rows)<=24,'total sentence budget (24)')
    return docs,rows
def _witness(w,row,reference,exact_trees):
    require(w.get('surface_witness') is True and w.get('tree') in exact_trees and w.get('authority')=='none','native source witness not verified')
    ir=w['semantic_ir'];fr=w['frame']
    require(ir.get('force')=='declarative_surface' and not ir.get('meta_present') and fr.get('polarity')=='PPos','scope not eligible')
    for role in ('subject','object'):
        sp=w[role+'_span'];require(0<=sp['start']<sp['end']<=len(row['text']) and row['text'][sp['start']:sp['end']]==sp['text'],'source role span mismatch')
    require(max(w['subject_span']['start'],w['object_span']['start'])>=min(w['subject_span']['end'],w['object_span']['end']),'overlap')
    if reference:
        require(any(fr.get(k+'_shape','').startswith('discourse_') for k in ('subject','object')),'not a native reference role')
    return True
def role_hint(t,l):
    # Predicative lexical description, not a subtype assertion or accepted Q/P mapping.
    words=re.findall(r'[^\W_]+',norm(t),re.UNICODE)
    hits={HEADS[l][x] for x in words if x in HEADS[l]}
    return next(iter(hits)) if len(hits)==1 else None
def mention(row,span,role,tree,shape):
    return {'id':'mention-'+digest([row['document_id'],row['id'],span['start'],span['end'],role])[:20],
            'row_id':row['id'],'sentence_number':row['number'],'document_id':row['document_id'],'text':span['text'],'start':row['start']+span['start'],'end':row['start']+span['end'],
            'role_hint':role,'native_tree':tree,'native_shape':shape}
def _pairs(native_row,span,role,prop):
    seen={}
    for h in native_row.get('hypotheses',[]):
        fr=h['frame']
        if prop not in fr['properties'] or not exact(fr[role]['term'],span['text']) or (fr[role]['start'],fr[role]['end'])!=(span['start'],span['end']):continue
        for rel in h['relations']:
            for p in rel['supported_pairs']:
                if p.get('observed_compact_edge') is True and p.get('authority')=='none':
                    q=p[role+'_qid'];seen[q]={'qid':q,'relation':p['property'],'route':'prior_sentence_supported_pair_not_identity','witness_id':h['witness_id'],'row_id':native_row['input_id'],'evidence':p[role+'_evidence']}
    return list(seen.values())
def compose(docs,native,window=6,max_contexts=72):
    require(1<=window<=12 and 1<=max_contexts<=128,'memory budget')
    by={r['input_id']:r for r in native['rows']};require(len(by)==len(native['rows']),'duplicate native row')
    result={'format':MEMORY,'authority':'none','production_authorized':False,'private_projection_eligible':False,'global_uniqueness_established':False,'documentary_entailment':'not_established','documents':[],'contextual_hypotheses':[],'window_prior_sentences':window,'contextual_budget':max_contexts}
    contexts=result['contextual_hypotheses']
    for d in docs:
        refs={};out={'id':d['id'],'language':d['language'],'source':d['source'],'segments':[],'referent_candidates':[],'reference_links':[],'limitations':['local_document_only','same_surface_groups_are_hypotheses_not_identity','pronoun_gender_and_personhood_not_established','bounded_native_readings','no_production_projection']}
        links=out['reference_links'];l=d['language']
        for row in d['segments']:
            ar=by.get(row['id'],{});analysis=ar.get('analysis',{});text=row['text']
            rec={'row_id':row['id'],'start':row['start'],'end':row['end'],'text':text,'native_row_status':ar.get('status','unavailable'),'native_exact_count':len(analysis.get('exact_tree_witnesses',[])),'native_reference_exact_count':len(analysis.get('discourse_reference_exact_trees',[])),'status':'observed_or_deferred','scope_veto':scope_veto(text),'reference_observations':[]}
            out['segments'].append(rec)
            if rec['scope_veto']:
                rec['status']='scope_deferred';continue
            if ar.get('text')!=text or ar.get('language')!=l or analysis.get('source_text')!=text:
                rec['status']='native_source_unavailable';continue
            direct=[];reference=[]
            for w in analysis.get('role_witnesses',[]):
                _witness(w,row,False,analysis['exact_tree_witnesses'])
                if not any(reference_surface(w[k+'_span']['text'],l) for k in ('subject','object')):direct.append(w)
            for w in analysis.get('discourse_reference_witnesses',[]):
                _witness(w,row,True,analysis['discourse_reference_exact_trees']);reference.append(w)
            # Defer unresolved references before adding mentions from this sentence;
            # only strictly earlier sentence mentions can act as antecedents.
            grouped={}
            for w in reference:
                fr=w['frame'];props=fr['properties']
                for prop in props:
                    if prop not in ROLE:continue
                    roles=[k for k in ('subject','object') if fr[k+'_shape'].startswith('discourse_')]
                    if len(roles)!=1:continue
                    k=roles[0];other='object' if k=='subject' else 'subject';sp=w[k+'_span'];op=w[other+'_span'];ref=reference_surface(sp['text'],l)
                    if not ref or reference_surface(op['text'],l):continue
                    # A pronoun-shaped GF node must actually be a native UsePron,
                    # a nominal reference a native singular DetCN, not an opaque PN.
                    node=fr[k+'_node']
                    if ref['kind']=='pronoun' and not isf(node,'UsePron',1):continue
                    if ref['kind']=='nominal_reference' and not isf(node,'DetCN',2):continue
                    key=(sp['start'],sp['end'],prop,k,op['start'],op['end'])
                    g=grouped.setdefault(key,{'reference':ref,'span':sp,'other_span':op,'property':prop,'role_slot':k,'role_hint':ROLE[prop][k],'witnesses':[]})
                    if len(g['witnesses'])<12:g['witnesses'].append(w)
            for key,g in grouped.items():
                ref=g['reference'];role=g['role_hint'];sp=g['span'];other=g['other_span']
                link={'id':'link-'+digest([row['id'],key])[:24],'document_id':d['id'],'row_id':row['id'],'sentence_number':row['number'],'mention':mention(row,sp,role,g['witnesses'][0]['tree'],g['witnesses'][0]['frame'][g['role_slot']+'_shape']),'reference':ref,'property':g['property'],'role_slot':g['role_slot'],'other_source_span':other,'native_reference_witnesses':g['witnesses'],'candidates':[],'authority':'none','selected_referent':None,'scope':'discourse_candidate_only','private_projection_eligible':False}
                compatible,reason=lexical_reference_form(ref,role,l)
                for r in refs.values():
                    prior=[m for m in r['mentions'] if 0<row['number']-m['sentence_number']<=window]
                    if not prior or r['role_hint']!=role or not compatible:continue
                    prior_ids={m['row_id'] for m in prior}
                    prior_ids_observed=[x for x in r['identity_candidates'] if x['row_id'] in prior_ids]
                    c={'referent_id':r['id'],'term':r['term'],'antecedent_mentions':copy.deepcopy(prior),'identity_candidates':copy.deepcopy(prior_ids_observed),'reason':reason,'identity_selected':False,'number_constraint':'singular_candidate_not_proven','gender_constraint':'unverified','nominal_subtype_constraint':'unverified' if ref['kind']=='nominal_reference' else 'not_applicable'}
                    link['candidates'].append(c)
                    if len(contexts)>=max_contexts:c['context_status']='deferred_global_context_budget';continue
                    # The query is explicitly distinct from the source frame: pronoun
                    # offsets never masquerade as a lexical witness for the antecedent.
                    slot=g['role_slot'];o='object' if slot=='subject' else 'subject'
                    frame={'language':l,'properties':[g['property']],slot:{'term':r['term']},o:{'term':other['text']}}
                    cid='ctx-'+digest([link['id'],r['id']])[:24]
                    contexts.append({'id':cid,'link_id':link['id'],'referent_id':r['id'],'document_id':d['id'],'row_id':row['id'],'lookup_frame':frame,'original_reference_span':sp,'other_source_span':other,'antecedent_mentions':copy.deepcopy(prior),'antecedent_identity_candidates':copy.deepcopy(prior_ids_observed),'antecedent_role_slot':slot,'source_text':text,'authority':'none','identity_selected':False,'private_projection_eligible':False,'canonical_projection':None,'relations':[]})
                    c['context_id']=cid;c['context_status']='pending_readonly_grounding'
                n=len(link['candidates'])
                link['status']='single_role_compatible_candidate_not_resolved' if n==1 else 'ambiguous_multiple_role_compatible_candidates' if n>1 else 'unresolved_no_compatible_prior_referent' if compatible else 'unresolved_reference_constraint'
                links.append(link);rec['reference_observations'].append(link['id'])
            if reference and not grouped:rec['status']='native_reference_but_unsupported_scope_or_shape'
            # Named mentions from native observed affirmative roles; never promote
            # a lexicalized pronoun or definite reference to a new named entity.
            for w in direct+reference:
                fr=w['frame'];ps=fr['properties']
                if set(ps)<= {'P31','P279'}:
                    hint=role_hint(w['object_span']['text'],l)
                    roles={'subject':hint} if hint else {}
                elif len(ps)==1 and ps[0] in ROLE:roles=ROLE[ps[0]]
                else:continue
                for k,role in roles.items():
                    sp=w[k+'_span'];shape=fr[k+'_shape']
                    if reference_surface(sp['text'],l) or shape.startswith('discourse_'):continue
                    if shape not in ('proper_name','composed_name_or_modified_np','rgl_language_np','rgl_language_cn'):continue
                    mk=(norm(sp['text']),role);mid='ref-'+digest([d['id'],mk])[:24]
                    r=refs.setdefault(mk,{'id':mid,'term':sp['text'],'role_hint':role,'mentions':[],'identity_candidates':[],'grouping':'same_observed_surface_and_role_not_identity_equivalence','authority':'none'})
                    m=mention(row,sp,role,w['tree'],shape)
                    if not any(q['id']==m['id'] for q in r['mentions']):r['mentions'].append(m)
                    if len(ps)==1 and ps[0] in ROLE:
                        for p in _pairs(ar,sp,k,ps[0]):
                            if not any((q['qid'],q['row_id'],q['witness_id'])==(p['qid'],p['row_id'],p['witness_id']) for q in r['identity_candidates']):r['identity_candidates'].append(p)
        out['referent_candidates']=list(refs.values());result['documents'].append(out)
    return result
def annotate_continuity(c):
    # A common external ID across prior and present role observations is
    # continuity evidence, not an accepted identity. No prior evidence is
    # distinguished from other external candidates.
    prior={x['qid'] for x in c['antecedent_identity_candidates']}
    slot=c['antecedent_role_slot'];shared=set();other=set()
    for rel in c['relations']:
        for p in rel['supported_pairs']:
            q=p[slot+'_qid']
            p['discourse_identity_continuity']='same_external_candidate_observed_in_prior_sentence' if q in prior else 'no_prior_external_candidate_observed' if not prior else 'other_external_candidate_not_aligned'
            (shared if q in prior else other).add(q)
    c['continuity']={'prior_candidate_qids':sorted(prior),'shared_candidate_qids':sorted(shared),'other_candidate_qids':sorted(other),'identity_selected':False,'global_uniqueness_established':False}
    return c['continuity']
def ground(result,profile,out):
    contexts=result['contextual_hypotheses'];terms=set()
    for c in contexts:
        f=c['lookup_frame'];ks={(f[k]['term'],f['language']) for k in ('subject','object')}
        if len(terms|ks)>48:c['status']='deferred_term_budget';continue
        terms|=ks;c['status']='pending'
    normal=skope_normalizer(Path(profile['normalizer']))
    lex,receipt=federate(profile,terms,out);dump(out/'CONTEXT_LEXICAL_FEDERATION.json',receipt)
    cache={};ids=set()
    with contextlib.closing(readonly(profile['compact']['path'])) as db:
        meta=dict(db.execute("SELECT key,value FROM meta WHERE key IN ('complete','processed_entities','schema_version')"))
        require(meta==profile['compact']['meta'],'compact metadata drift')
        ix=Indexed(db,normal,profile['property_keys'],seconds=120,lexical_candidates=lex)
        for c in contexts:
            if c['status']!='pending':continue
            f=c['lookup_frame'];k=canonical(f)
            try:
                if k not in cache:cache[k]=ix.join(f,recovery_budget=160)
                c['relations']=copy.deepcopy(cache[k])
                pairs=[p for rel in c['relations'] for p in rel['supported_pairs']]
                for p in pairs:ids.update((p['subject_qid'],p['object_qid'],p['property']))
                c['status']='contextual_supported_candidates' if pairs else 'no_contextual_edge_observed_bounded'
            except Exception as ex:c['status']='deferred_indexed_query';c['reason']=str(ex)
        result['indexed_grounding']={'queries':ix.reads,'query_plans':sorted(ix.plans),'global_reverse_completeness':False}
    try:labels=v6(profile,ids,out) if ids else {'status':'no_external_ids','observations':[]}
    except Exception as e:labels={'status':'deferred','reason':str(e),'observations':[]}
    for c in contexts:
        for rel in c['relations']:rel['supported_pairs']=grade_pairs(rel['supported_pairs'],labels['observations'],c['lookup_frame']['language'])
    for c in contexts:annotate_continuity(c)
    result['v6']=labels
    ctx={c['id']:c for c in contexts}
    for doc in result['documents']:
        for link in doc['reference_links']:
            for cand in link['candidates']:
                c=ctx.get(cand.get('context_id'))
                if c:cand['context_status']=c['status'];cand['supported_pair_count']=sum(len(v['supported_pairs']) for v in c['relations']);cand['continuity']=c['continuity']
    return result
def run_document(input_path,profile_path,output):
    from .engine import analyze,fresh_out
    profile=read(profile_path);require(profile.get('document_contract')==DOCUMENT,'document profile not qualified/configured')
    verify(profile);ih=sha(input_path);docs,rows=load_documents(input_path);require(sha(input_path)==ih,'document input changed before analysis');out=fresh_out(output,profile)
    summary={'status':'blocked','production_authorized':False,'production_allocations':0,'private_allocations':0,'runtime_activation':False,'learned_models_runtime':False,'canon_write':False}
    try:
        inp=out/'SEGMENT_INPUT.json';dump(inp,{'format':'sentient.linguistic.input/1','rows':[{'id':r['id'],'language':r['language'],'text':r['text']} for r in rows]})
        dump(out/'DOCUMENT_SEGMENTS.json',docs)
        result=analyze(inp,profile_path,out/'sentence_analysis',document_mode=True)
        rec=result.get('rgl_receipt',{});p=Path(rec['path']);require(sha(p)==rec['sha256'] and rec['input_sha256']==sha(inp) and rec['profile_sha256']==sha(profile_path),'same-run native document receipt drift')
        native=read(p,max_bytes=64*1024*1024)
        require(native['status']=='native_rgl_candidate_route_observed','native discourse analysis unavailable')
        return finish_document(input_path,ih,profile,docs,rows,native,rec,p,out,summary)
    except Exception as e:
        summary.update(reason=str(e),traceback=traceback.format_exc());dump(out/'SUMMARY.json',summary);raise

def finish_document(input_path,ih,profile,docs,rows,native,rec,p,out,summary):
    """Finalize native evidence; caller verifies the fresh or sealed receipt first."""
    memory=compose(docs,native);memory['native_rgl_receipt']=rec;memory['input_sha256']=ih
    dump(out/'DISCOURSE_COMPOSED_UNGROUNDED.json',memory)
    ground(memory,profile,out);verify(profile)
    require(sha(p)==rec['sha256'] and sha(input_path)==ih,'native evidence or document input drift after composition')
    for d in docs:
        s=d['source']
        if s['bytes_verified']:require(sha(s['path'])==s['sha256'],'document bytes drift after composition')
    dump(out/'DISCOURSE_CANDIDATES.json',memory)
    links=[k for d in memory['documents'] for k in d['reference_links']];cs=memory['contextual_hypotheses']
    summary.update(status='document_discourse_candidates_observed',documents=len(docs),segments=len(rows),native_reference_rows=sum(bool(s['native_reference_exact_count']) for d in memory['documents'] for s in d['segments']),reference_links=len(links),single_candidate_links=sum(len(k['candidates'])==1 for k in links),ambiguous_links=sum(len(k['candidates'])>1 for k in links),unresolved_links=sum(not k['candidates'] for k in links),contextual_hypotheses=len(cs),contextual_hypotheses_with_edges=sum(c['status']=='contextual_supported_candidates' for c in cs),contextual_supported_pairs=sum(len(rel['supported_pairs']) for c in cs for rel in c['relations']),contextual_hypotheses_with_shared_external_candidate=sum(bool(c['continuity']['shared_candidate_qids']) for c in cs),selected_referents=0,documentary_entailment='not_established',private_projection_eligible=False)
    dump(out/'SUMMARY.json',summary);return summary,memory
