"""Optional, read-only lexical federation. Observations and sense alternatives, never identity approval."""
from __future__ import annotations
import collections,contextlib,json,os,re,subprocess,sys,time,unicodedata
from pathlib import Path
from .contracts import require,sha,exact,QID
from .resources import readonly,stamp,sidecars
CAP=32
def bounded(db,sql,args,key,deadline,cap=CAP):
    require(time.monotonic()<deadline,'route time budget')
    plan=[r[3] for r in db.execute('EXPLAIN QUERY PLAN '+sql,args)]
    require(plan and all('SEARCH ' in x.upper() and 'SCAN ' not in x.upper() and 'AUTOMATIC' not in x.upper() for x in plan) and any(re.search(r'\b'+key+r'\s*=\s*\?',x,re.I) for x in plan),'unindexed query refused: '+str(plan))
    end=min(deadline,time.monotonic()+3)
    db.set_progress_handler(lambda:int(time.monotonic()>end),500)
    try:
        with contextlib.closing(db.execute(sql,args)) as c:
            rows=[dict(x) for x in c.fetchmany(cap+1)]
        return rows[:cap],len(rows)>cap,plan
    finally:db.set_progress_handler(None,0)

def v57_lookup(db,q,end):
    out=[];truncated=False;plans=[]
    # Exact surface in the per-language file; source_language_code is provenance.
    for t in q['forms']:
        lem,o,p=bounded(db,'SELECT uid,lemma_key,lemma,pos,semantic_status FROM lexemes INDEXED BY lexemes_by_lemma WHERE lemma=? LIMIT ?',(t,CAP+1),'lemma',end);plans+=p;truncated|=o
        forms,o,p=bounded(db,'SELECT uid,source_row_id,source_id,source_line,source_language_code,form_surface,form_key,grammatical_features,external_id,language_qid FROM observations INDEXED BY observations_by_form WHERE form_surface=? LIMIT ?',(t,CAP+1),'form_surface',end);plans+=p;truncated|=o
        for x in lem:
            rows,o,p=bounded(db,'SELECT uid,source_row_id,source_id,source_line,source_language_code,form_surface,form_key,grammatical_features,external_id,language_qid FROM observations INDEXED BY observations_by_uid WHERE uid=? LIMIT ?',(x['uid'],9),'uid',end,8);plans+=p;truncated|=o
            out.append({'uid':x['uid'],'surface':t,'kind':'lemma','lexeme':x,'source_observations':rows,'source':'dik_v57','language':q['language']})
        for x in forms:out.append({'uid':x['uid'],'surface':t,'kind':'form','source_observation':x,'source':'dik_v57','language':q['language']})
    return out,truncated,plans

def lexemes_lookup(db,q,end):
    # Producer normalization not yet sealed. Test finite explicit keys ONLY;
    # exact observed surface/locale required. Never claim exhaustive absence.
    out=[];truncated=False;plans=[];l=q['language']
    for t in q['forms']:
        for n in sorted({t,unicodedata.normalize('NFC',t).casefold(),unicodedata.normalize('NFKC',t).casefold()}):
            lem,o,p=bounded(db,'SELECT lexeme_id,lang,language_qid,lexical_category_qid,lemma,lemma_norm FROM lexeme INDEXED BY idx_lexeme_lang_lemma WHERE lang=? AND lemma_norm=? LIMIT ?',(l,n,CAP+1),'lemma_norm',end);plans+=p;truncated|=o
            forms,o,p=bounded(db,'SELECT form_id,lexeme_id,representation,representation_norm FROM form INDEXED BY idx_form_representation WHERE representation_norm=? LIMIT ?',(n,CAP+1),'representation_norm',end);plans+=p;truncated|=o
            items=[(x,None) for x in lem if exact(x['lemma'],t)]
            for f in forms:
                if not exact(f['representation'],t):continue
                parents,o,p=bounded(db,'SELECT lexeme_id,lang,language_qid,lexical_category_qid,lemma FROM lexeme WHERE lexeme_id=? LIMIT 2',(f['lexeme_id'],),'lexeme_id',end,1);plans+=p;truncated|=o
                items.extend((x,f) for x in parents if x['lang']==l)
            for x,f in items:
                if x['lang']!=l:continue
                senses,o,p=bounded(db,'SELECT sense_id,lexeme_id,gloss FROM sense INDEXED BY idx_sense_lexeme WHERE lexeme_id=? LIMIT ?',(x['lexeme_id'],17),'lexeme_id',end,16);plans+=p;truncated|=o
                links=[]
                for s in senses:
                    rs,o,p=bounded(db,'SELECT sense_id,item_qid FROM sense_item WHERE sense_id=? LIMIT ?',(s['sense_id'],17),'sense_id',end,16);plans+=p;truncated|=o
                    links.extend({'qid':r['item_qid'],'sense':s} for r in rs if isinstance(r['item_qid'],str) and QID.fullmatch(r['item_qid']))
                out.append({'source':'wikidata_lexemes','language':l,'surface':f['representation'] if f else x['lemma'],'lexeme':x,'form':f,'possible_sense_links':links,'key_scope':'finite_probe_not_producer_contract'})
    return out,truncated,plans

def r4_candidates(response,lang,term,source_sha1):
    if (response['source_sha1']!=source_sha1 or response['publication_authorized'] is not False
        or response['semantic_equivalence_approved'] is not False or response['canonical_mutation'] is not False):
        raise ValueError('R4 scope or authority mismatch')
    a=response['lexical_matches'];b=response['possible_sense_links']
    def key(x):return unicodedata.normalize('NFKC',x).strip().casefold()
    lids=set()
    for x in a['rows']:
        if x['locale']!=lang or key(x['value'])!=key(term) or x['kind'] not in ('lemma','form'):raise ValueError('R4 wrong term observation')
        if exact(x['value'],term):lids.add(x['lid'])
    result=[]
    for x in b['rows']:
        if x['lid'] not in lids:
            if a['truncated'] or any(y['lid']==x['lid'] for y in a['rows']):continue
            raise ValueError('R4 sense without matching lexeme')
        q=x['canonical_qid']
        if x['state'] not in ('EXPLICIT_CANONICAL_CANDIDATE','EXPLICIT_R2_CORRECTED_CANDIDATE') or x['rank'] not in ('normal','preferred') or not isinstance(q,str) or not QID.fullmatch(q):continue
        if not x['sid'].startswith(x['lid']+'-S'):raise ValueError('R4 sense identity mismatch')
        result.append({'qid':q,'lid':x['lid'],'sid':x['sid'],'state':x['state'],'original_qid':x['original_qid'],'source':'r4_possible_sense_link_not_equivalence'})
    return result,bool(a['truncated'] or b['truncated'])


def snapshot(route):
    p=Path(route['path']);require(stamp(p)==route['stamp'] and not sidecars(p),'optional snapshot drift '+str(p))
    if 'manifest' in route:require(sha(route['manifest'])==route['manifest_sha256'],'R4 manifest drift')
    return p

def federate(profile,terms,work):
    terms=sorted(set(terms));require(len(terms)<=48,'lexical term budget')
    report={'authority':'none','global_complete':False,'routes':{},'deferred_routes':['Cygnet locale not qualified','V5.8 crosswalk not qualified','uncompiled V6 locales'],'terms':[list(t) for t in terms]}
    candidates=collections.defaultdict(list)
    for name,route in profile.get('federated_lexical',{}).get('routes',{}).items():
        observations=[];pending=[];end=time.monotonic()+120
        subset=[(t,l) for t,l in terms if not name.startswith('v57_') or name.endswith('_'+l)]
        try:
            p=snapshot(route)
            if name=='r4':
                request={'repo':profile['dik_repo'],'work':str(work),'allowed':[str(p)],'route':'r4','dest':str(p.parent),'terms':[{'term':t,'language':l,'key':[t,l]} for t,l in subset]}
                if subset:
                    r=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('_dik_worker.py'))],input=json.dumps(request),encoding='utf8',capture_output=True,timeout=120,cwd=work,env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':str(Path(profile['dik_repo'])/'src')})
                    require(r.returncode==0 and len(r.stdout)<20_000_000,'R4 native query blocked: '+r.stderr[-1000:])
                    response=json.loads(r.stdout);require([(x['term'],x['language']) for x in response]==subset,'R4 response scope drift')
                else:response=[]
                for x in response:
                    t,l=x['term'],x['language']
                    try:
                        require('response' in x,x.get('error','R4 response absent'))
                        rs,tr=r4_candidates(x['response'],l,t,profile['dik_source_sha1'])
                        observations.append({**x,'status':'native_observed','truncated':tr})
                        pending.extend(((t,l),{**e,'term':t,'locale':l,'route':'dik_r4_possible_sense_not_equivalence','authority':'none'}) for e in rs)
                    except Exception as e:observations.append({'term':t,'language':l,'status':'deferred','reason':str(e)})
            elif name in ('v57_fr','v57_en','wikidata_lexemes'):
                fn=lexemes_lookup if name=='wikidata_lexemes' else v57_lookup
                with contextlib.closing(readonly(p)) as db:
                    for t,l in subset:
                        try:
                            rows,tr,plans=fn(db,{'forms':[t],'language':l},end)
                            observations.append({'term':t,'language':l,'status':'indexed_observed','rows':rows,'truncated':tr,'query_plans':sorted(set(plans))})
                            if name=='wikidata_lexemes':
                                for row in rows:
                                    for link in row['possible_sense_links']:
                                        pending.append(((t,l),{'qid':link['qid'],'term':row['surface'],'locale':l,'route':'wikidata_lexeme_possible_sense_not_equivalence','lexeme_id':row['lexeme']['lexeme_id'],'sense':link['sense'],'authority':'none'}))
                        except Exception as e:observations.append({'term':t,'language':l,'status':'deferred','reason':str(e)})
            else:raise ValueError('unknown lexical source')
            snapshot(route)
            # Do not release any observations or candidates from a changed snapshot.
            report['routes'][name]={'status':'observed' if any(x['status'].endswith('_observed') for x in observations) else 'deferred','path':str(p),'rows':observations}
            for key,e in pending:
                if e not in candidates[key]:candidates[key].append(e)
        except Exception as e:report['routes'][name]={'status':'deferred','reason':str(e),'rows':[]}
    report['candidate_terms']=len(candidates);report['candidate_term_caps']=[{'term':t,'language':l,'count':len(v),'used_cap':32} for (t,l),v in candidates.items() if len(v)>32]
    return candidates,report
