"""Permanent optional source-first RGL analysis and candidate grounding.
RGL witnesses supplement, never silently replace, the strict documentary route.
"""
from __future__ import annotations
import collections,contextlib,copy,json,re,time,shutil
from pathlib import Path
from .contracts import require,digest,dump,exact
from .syntax import OP
from .wordnet_supply import words,WORD,safe_rhs
from .rgl_native import export_rgl,compile_groups
from .rgl_parse import Driver,analyze as parse_native
from .resources import Indexed,readonly,v6,grade_pairs
from .federation import federate

def scope_veto(text):
    return text.endswith(('?','!')) or bool(OP.search(text))

def span_probes(inputs,strict,lang,limit=240,document_mode=False):
    """Source-only name hypotheses with exact spans; no QID or predicate supplied."""
    ev=collections.defaultdict(list)
    by={x['input']['id']:x for x in strict}
    joins={'de','du','des','d','of','the','with','and','et','la','le','les','van','von'}
    def add(r,start,end,route):
        t=r['text'][start:end]
        if document_mode:
            from .discourse import reference_surface
            if reference_surface(t,lang) or t.casefold() in ('he','she','it','they','this','that','the','il','elle','ils','elles','ce','cet','cette','ces','le','la','les'):return
        if not 1<=len(t)<=100 or not 1<=len(words(t))<=8 or not any(c.isalpha() for c in t) or not all(c.isalnum() or c.isspace() or c in "-'’." for c in t):return
        e={'input_id':r['id'],'start':start,'end':end,'text':t,'route':route}
        if e not in ev[t]:ev[t].append(e)
    for r in inputs:
        if r['language']!=lang:continue
        ts=list(WORD.finditer(r['text']))
        for i,m in enumerate(ts):
            if not m.group()[0].isupper():continue
            add(r,m.start(),m.end(),'orthographic_span_not_identity')
            for j in range(i+1,min(i+8,len(ts))):
                if not r['text'][ts[j-1].end():ts[j].start()].isspace():break
                w=ts[j].group()
                if not w[0].isupper() and w.casefold() not in joins:break
                if w[0].isupper():add(r,m.start(),ts[j].end(),'orthographic_multiword_span_not_identity')
        row=by[r['id']]
        if row.get('native_witness') and row['native_witness']['status']=='pass':
            for k in ('subject','object'):
                p=row['frame'][k];add(r,p['start'],p['end'],'strict_source_slot_not_identity')
    entries=[]
    for t,spans in sorted(ev.items(),key=lambda x:(-len(x[1]),-len(words(x[0])),x[0])):
        lit=json.dumps(t,ensure_ascii=False)
        shapes=[('PN','mkPN '+lit)] if lang=='en' else [('PN','mkPN '+lit+' '+g) for g in ('masculine','feminine')]
        for cat,rhs in shapes:
            if not safe_rhs(rhs):continue
            entries.append({'function':'SP_'+digest([lang,cat,rhs])[:20],'cat':cat,'rhs':rhs,'surface':t,'kind':'source_span_probe_not_lexical_authority','senses':[],'evidence':spans,'authority':'none'})
    return entries[:limit],max(0,len(entries)-limit)

def frame_key(w,lang,text):
    f=w['frame'];s=w['subject_span'];o=w['object_span']
    require(w['surface_witness'] and not w['semantic_ir']['meta_present'] and w['semantic_ir']['force']=='declarative_surface','unverified RGL frame')
    require(f['polarity']=='PPos' and set(f['properties'])<= {'P31','P279','P37','P50'} and f['properties'],'unsupported RGL scope')
    for span in (s,o):
        require(0<=span['start']<span['end']<=len(text) and text[span['start']:span['end']]==span['text'],'role span drift')
    require(max(s['start'],o['start'])>=min(s['end'],o['end']),'overlapping roles')
    # Exact source offsets and property alternatives, no semantic selection.
    return (lang,s['start'],s['end'],o['start'],o['end'],tuple(f['properties']))

def hypotheses(row,ar,capacity=12):
    if scope_veto(row['text']):return [],0
    by={};invalid=0
    for w in ar['role_witnesses']:
        try:
            key=frame_key(w,row['language'],row['text'])
            s,o=w['subject_span'],w['object_span']
            h=by.setdefault(key,{'witness_id':'rgl-'+digest([row['id'],key])[:24],'frame':{'language':row['language'],'properties':list(key[-1]),'subject':{'term':s['text'],'start':s['start'],'end':s['end']},'object':{'term':o['text'],'start':o['start'],'end':o['end']},'family':'RGL_structural_candidate','source_clause':row['text'],'authority':'none'},'native_role_witnesses':[],'relations':[],'authority':'none','private_projection_eligible':False})
            h['native_role_witnesses'].append(w)
        except (ValueError,KeyError,TypeError):invalid+=1
    return list(by.values())[:capacity],max(0,len(by)-capacity)+invalid

def run(profile,inputs,strict,wn,out,normal,document_mode=False):
    cfg=profile.get('native_rgl')
    if not cfg:return {'status':'not_configured','rows':[],'authority':'none'}
    result={'status':'deferred','authority':'none','rows':[],'private_projection_authorized':False,'grammar_exhaustive':False,'compile':{}}
    folder=out/'RGL';folder.mkdir(exist_ok=False)
    try:
        require(cfg['gf_sha256']==profile['gf']['sha256'],'RGL compiler profile drift')
        work=folder/'work'
        receipt=export_rgl(Path(cfg['repo']),cfg['commit'],work)
        require(receipt['files']==cfg['files'] and receipt['bytes']==cfg['bytes'],'RGL committed source inventory drift')
        result['source']=receipt
        # Worktree is never used; GF output stays in this run.
        grammars={}
        gf=profile['gf']['path']
        for l in ('fr','en'):
            if not any(r['language']==l for r in inputs):continue
            supply=wn['languages'].get(l,{})
            if supply.get('status')!='source_groups_observed':
                result['compile'][l]={'status':'deferred_wordnet_source'};continue
            probes,omitted=span_probes(inputs,strict,l,document_mode=document_mode)
            entries=supply['selected']+probes
            pgf,active,info=compile_groups(gf,work,folder,l,entries)
            result['compile'][l]={**info,'wordnet_expression_groups':len(supply['selected']),'source_span_probes':len(probes),'omitted_probe_budget':omitted,'deferred_wordnet_groups':len(supply['deferred'])}
            dump(folder/('ACTIVE_LEXICAL_REGISTRY_'+l+'.json'),active)
            if pgf:grammars[l]=(pgf,{x['function']:x for x in active})
        result['status']='native_compiled_partial' if grammars else 'deferred_no_native_grammar'
        print('RGL compiled', {l:x['status'] for l,x in result['compile'].items()},flush=True)
        # Prefer inputs without any strict supported pair. Negative controls remain diagnostic.
        by={r['input']['id']:r for r in strict}
        prioritized=sorted(inputs,key=lambda x:(bool(by[x['id']]['relations'] and by[x['id']]['status']=='candidate_review_required'),scope_veto(x['text']),x['id']))
        global_deadline=time.monotonic()+min(600,int(cfg.get('analysis_seconds',420)))
        doc_cache={}
        for r in prioritized:
            row={'input_id':r['id'],'language':r['language'],'text':r['text'],'scope_veto':scope_veto(r['text']),'status':'deferred','hypotheses':[]}
            if r['language'] not in grammars:row['reason']='grammar_unavailable'
            elif time.monotonic()>=global_deadline and not (document_mode and (r['language'],r['text']) in doc_cache):row['reason']='global_analysis_budget_exhausted'
            else:
                pgf,registry=grammars[r['language']];con='Sen22'+('Fre' if r['language']=='fr' else 'Eng')+'C'
                try:
                    key=(r['language'],r['text'])
                    if document_mode and key in doc_cache:
                        ar=copy.deepcopy(doc_cache[key]);ar['same_batch_reused_from']=ar['sentence_id'];ar['sentence_id']=r['id']
                    else:
                        driver=Driver(gf,pgf,work,con,min(global_deadline,time.monotonic()+45))
                        ar=parse_native({'sentence_id':r['id'],'language':r['language'],'source_text':r['text']},driver,registry,document_mode=document_mode)
                        if document_mode and (ar['exact_tree_witnesses'] or ar.get('discourse_reference_exact_trees')):doc_cache[key]=copy.deepcopy(ar)
                    h,limited=hypotheses(r,ar)
                    if document_mode:
                        from .discourse import reference_surface
                        h=[x for x in h if not any(reference_surface(x['frame'][k]['term'],r['language']) for k in ('subject','object'))]
                    row.update(status='native_rgl_observed',analysis=ar,hypotheses=h,deferred_frame_count=limited)
                    print('RGL',r['id'],'trees',ar['native_tree_count'],'exact',len(ar['exact_tree_witnesses']),'frames',len(h),flush=True)
                except Exception as e:row['reason']=str(e)
            result['rows'].append(row)
        # Bound total roles before optional lexical joins. Strict results use their own budget.
        terms=set();active=[]
        for row in result['rows']:
            for h in row['hypotheses']:
                f=h['frame'];ks={(f[k]['term'],f['language']) for k in ('subject','object')}
                if len(terms|ks)>48:h['grounding_status']='deferred_global_role_budget';continue
                terms|=ks;active.append(h)
        extra,lex=federate(profile,terms,folder);dump(folder/'LEXICAL_FEDERATION.json',lex)
        ids=set()
        with contextlib.closing(readonly(profile['compact']['path'])) as db:
            meta=dict(db.execute("SELECT key,value FROM meta WHERE key IN ('complete','processed_entities','schema_version')"))
            require(meta==profile['compact']['meta'],'compact metadata drift')
            ix=Indexed(db,normal,profile['property_keys'],lexical_candidates=extra)
            for h in active:
                try:
                    h['relations']=ix.join(h['frame'])
                    pairs=[p for rel in h['relations'] for p in rel['supported_pairs']]
                    for p in pairs:ids.update((p['subject_qid'],p['object_qid'],p['property']))
                    h['grounding_status']='supported_candidates' if pairs else 'no_supported_edge_observed'
                except Exception as e:h['grounding_status']='deferred_indexed_route';h['reason']=str(e)
            result['indexed_queries']=ix.reads
        try:labels=v6(profile,ids,folder) if ids else {'status':'no_external_ids','observations':[]}
        except Exception as e:labels={'status':'deferred','reason':str(e),'observations':[]}
        for row in result['rows']:
            for h in row['hypotheses']:
                for rel in h['relations']:rel['supported_pairs']=grade_pairs(rel['supported_pairs'],labels['observations'],row['language'])
        result['v6']=labels
        result['status']='native_rgl_candidate_route_observed' if grammars else result['status']
    except Exception as e:result['status']='partial_or_deferred';result['error']=str(e)
    # Retain hashes, generated GF sources, logs and witnesses. Remove transient source/gfo/pgf.
    work=folder/'work'
    if work.is_dir():
        try:shutil.rmtree(work)
        except OSError as e:result['scratch_cleanup_deferred']=str(e)

    dump(out/'RGL_ANALYSIS.json',result)
    return result
