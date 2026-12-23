"""Pinned owner-provided Skope and diK, bounded indexed reads, no database writes."""
from __future__ import annotations
import collections,contextlib,hashlib,json,os,re,sqlite3,subprocess,sys,time
from pathlib import Path
from .contracts import require,sha,read,exact,QID,PROPERTIES
from .normalizer import native_normalizer
from .dependency_contracts import registry_path_matches,registry_receipt,reviewed_kit_cli,KIT_HISTORICAL,KIT_REVIEWED,KIT_REPORT

def stamp(p):s=Path(p).stat();return [s.st_size,s.st_mtime_ns]
def sidecars(p):
    return any(Path(str(p)+s).exists() for s in ('-wal','-shm','-journal'))
def readonly(p):
    p=Path(p).resolve();require(p.is_file() and not sidecars(p),'SQLite absent or sidecars present')
    db=sqlite3.connect(p.as_uri()+'?mode=ro&immutable=1',uri=True,timeout=2);db.row_factory=sqlite3.Row;db.execute('PRAGMA query_only=ON');return db
def source_scope(profile,path):
    """Native authoring dependencies cannot block read-only linguistic analysis."""
    if profile.get('lock_scope_contract')!='analysis_plus_private/1':return 'analysis'
    private_roots=[Path(profile['native'][k]).resolve() for k in ('kit_repo','semantik_repo','kristalizer_repo','framework','arketype')]
    return 'private' if any(Path(path).resolve().is_relative_to(r) for r in private_roots) else 'analysis'
def sha_bytes(raw):return hashlib.sha256(raw).hexdigest()
def checkout_equivalence(raw,expected):
    # Only exact newline substitutions; never delete a BOM or edit Python tokens.
    if b'\x00' in raw:return None
    try:raw.decode('utf8')
    except UnicodeError:return None
    lf=raw.replace(b'\r\n',b'\n')
    if b'\r' in lf:return None
    if raw!=lf and sha_bytes(lf)==expected:return 'CRLF_to_LF_exact_historical_bytes'
    crlf=lf.replace(b'\n',b'\r\n')
    if raw!=crlf and sha_bytes(crlf)==expected:return 'LF_to_CRLF_exact_historical_bytes'
    return None
def approved_equivalence_path(profile,path):
    # Narrow exception only for the affected Kit Python CLI entrypoint.
    return Path(path).resolve()==(Path(profile['native']['kit_repo'])/'tools/kristal.py').resolve()
def check_source(profile,path,h):
    # C0 is discovery metadata. Check exactly the four relevant identity/root
    # bindings on every use; other inventory entries cannot change our locked runtime.
    if registry_path_matches(profile,path):
        return registry_receipt(profile,path,h)['status']=='relevant_bindings_verified'
    actual=sha(path)
    if actual==h:return True
    reviewed=profile.get('reviewed_kit_cli_delta')
    if reviewed and approved_equivalence_path(profile,path):
        raw=Path(path).read_bytes()
        if reviewed=={'historical_sha256':KIT_HISTORICAL,'observed_sha256':KIT_REVIEWED,'source_report_sha256':KIT_REPORT,'private_candidate_only':True} and reviewed_kit_cli(raw,h):
            return True
    entry=profile.get('checkout_equivalent_sha256',{}).get(path)
    if entry and approved_equivalence_path(profile,path):
        raw=Path(path).read_bytes()
        return actual==sha_bytes(raw)==entry['observed_sha256'] and h==entry['historical_sha256'] and checkout_equivalence(raw,h)==entry['mode']
    return False
def verify(profile,scope='analysis'):
    require(scope in ('analysis','private'),'unknown resource scope')
    require(profile['format']=='sentient.linguistic.local-profile/1' and profile['property_keys']=={'P31':31,'P279':279,'P37':37,'P50':50},'unqualified profile')
    if scope=='private' and profile.get('lock_scope_contract')=='analysis_plus_private/1':
        require(profile.get('private_configuration_ready') is True,'private native configuration not qualified; analysis only')
    for path,h in profile['source_sha256'].items():
        if scope=='analysis' and source_scope(profile,path)=='private':continue
        require(check_source(profile,path,h),'locked source drift '+path)
    # Shared analysis resources remain mandatory for both routes.
    for path,s in profile['sqlite_stat'].items():require(stamp(path)==s and not sidecars(path),'SQLite snapshot drift '+path)
    gp=profile['gf'];require(sha(gp['path'])==gp['sha256'],'GF compiler drift')
    dik=Path(profile['dik_repo'])/'src/dik'
    expected={Path(k).resolve() for k in profile['source_sha256'] if Path(k).resolve().is_relative_to(dik.resolve())}
    require(expected and {p.resolve() for p in dik.rglob('*.py')}==expected,'diK native source inventory changed')
    require(profile['compact']['path'] in profile['sqlite_stat'] and profile['normalizer'] in profile['source_sha256'] and source_scope(profile,profile['normalizer'])=='analysis','profile paths not pinned')
    require(all(n in profile['sqlite_stat'] for n in profile['dik_sqlite']),'V6 files not pinned')
    return True
class Indexed:
    def __init__(self,db,normalizer,keys,seconds=240,lexical_candidates=None):
        self.db=db;self.normalizer=normalizer;self.keys=keys;self.deadline=time.monotonic()+seconds;self.plans=set();self.reads=0;self.points={};self.names={};self.adjacency={};self.recovery=0;self.lexical_candidates=lexical_candidates or {};self.wids={};self.neutral_errors=[]
    def query(self,sql,args,pattern,cap):
        require(time.monotonic()<self.deadline and self.reads<10000,'indexed query budget exhausted')
        plan=[r[3] for r in self.db.execute('EXPLAIN QUERY PLAN '+sql,args)]
        require(plan and all('SEARCH ' in p.upper() and 'SCAN ' not in p.upper() and 'AUTOMATIC' not in p.upper() for p in plan) and any(re.search(pattern,p,re.I) for p in plan),'unindexed query refused: '+str(plan))
        self.last_plan=plan;self.plans.update(plan);self.reads+=1;end=min(self.deadline,time.monotonic()+3);self.db.set_progress_handler(lambda:int(time.monotonic()>end),500)
        try:
            with contextlib.closing(self.db.execute(sql,args)) as c:rs=[dict(r) for r in c.fetchmany(cap+1)]
            return rs[:cap],len(rs)>cap
        finally:self.db.set_progress_handler(None,0)
    def point(self,i):
        if i not in self.points:
            r,x=self.query('SELECT id,wid,label_fr,label_en,label_mul,description_fr,description_en FROM entity WHERE id=? LIMIT 2',(i,),r'(?:rowid|id)=\?',1)
            require(not x and len(r)==1 and QID.fullmatch(r[0]['wid']),'compact target identity missing')
            self.points[i]=r[0]
        return self.points[i]
    def reverse(self,term,l,cap=64):
        k=(term,l)
        if k in self.names:return self.names[k]
        norm=self.normalizer(term);hits={};collisions=[];tr=False;route_errors=[]
        def retain(e):
            q=e['qid']
            if q not in hits:hits[q]=e
            else:hits[q].setdefault('additional_evidence',[]).append(e)
        for locale in (l,'mul'):
            try:
                rs,over=self.query('SELECT entity_id,lang,name_kind,value,norm FROM name INDEXED BY idx_name_norm WHERE norm=? AND lang=? LIMIT ?', (norm,locale,cap+1),r'\bnorm=\?',cap);tr|=over
                for r in rs:
                    require(r['name_kind'] in (0,1) and r['lang']==locale and r['norm']==norm and self.normalizer(r['value'])==norm,'observed name index normalization mismatch')
                    if exact(r['value'],term):
                        try:p=self.point(r['entity_id'])
                        except ValueError:continue
                        retain({'internal_id':p['id'],'qid':p['wid'],'term':r['value'],'locale':locale,'requested_locale':l,'language_neutral':locale=='mul','route':'compact_name_index_exact_surface' if locale==l else 'compact_name_index_mul_exact_surface','name_kind':r['name_kind']})
                    else:collisions.append(r['value'])
            except Exception as e:
                if locale==l:raise
                route_errors.append(str(e))
        for e in self.lexical_candidates.get(k,[])[:32]:
            try:
                q=e['qid'];require(QID.fullmatch(q) and exact(e['term'],term) and e['locale']==l,'invalid federated candidate')
                if q not in self.wids:
                    rs,over=self.query('SELECT id,wid FROM entity WHERE wid=? LIMIT 2',(q,),r'\bwid=\?',1)
                    require(not over,'nonunique external identity');self.wids[q]=rs[0]['id'] if rs else None
                i=self.wids[q]
                if i is not None and self.point(i)['wid']==q:retain({**e,'internal_id':i})
            except Exception as ex:route_errors.append(str(ex))
        data={'term':term,'locale':l,'hits':list(hits.values()),'consumer_normalizer_only':True,'global_complete':False,'truncated':tr,'normalized_collisions':collisions,'optional_route_errors':list(dict.fromkeys(route_errors))[:12]}
        self.names[k]=data;return data
    def match_point(self,i,term,lang):
        p=self.point(i)
        for locale in (lang,'mul'):
            if exact(p['label_'+locale],term):
                return {'qid':p['wid'],'internal_id':i,'term':p['label_'+locale],'locale':locale,'requested_locale':lang,'language_neutral':locale=='mul','route':'compact_adjacency_point_label_exact' if locale==lang else 'compact_adjacency_point_label_mul_exact'}
        n=self.normalizer(term)
        for locale in (lang,'mul'):
            rs,tr=self.query('SELECT entity_id,value,lang,norm FROM name INDEXED BY idx_name_norm WHERE norm=? AND lang=? AND entity_id=? LIMIT 9',(n,locale,i),r'\bnorm=\?',8)
            r=next((v for v in rs if exact(v['value'],term)),None)
            if r:return {'qid':p['wid'],'internal_id':i,'term':r['value'],'locale':locale,'requested_locale':lang,'language_neutral':locale=='mul','route':'compact_adjacency_indexed_alias_exact' if locale==lang else 'compact_adjacency_indexed_mul_exact','truncated':tr}
        return None
    def neighbors(self,i,p,forward,cap=64):
        k=(i,p,forward)
        if k in self.adjacency:return self.adjacency[k]
        source,target=('subject_id','target_id') if forward else ('target_id','subject_id')
        rows,tr=self.query('SELECT '+target+' FROM entity_edge WHERE '+source+'=? AND property_id=? LIMIT ?',(i,self.keys[p],cap+1),r'\b'+source+r'=\?',cap)
        # Query plan must constrain property as well, not an unconstrained scan.
        require(any('property_id=?' in x.replace(' ','') for x in self.last_plan),'relation key not constrained')
        self.adjacency[k]=([x[target] for x in rows],tr);return self.adjacency[k]
    def join(self,frame,recovery_budget=1800):
        l=frame['language'];st=frame['subject']['term'];ot=frame['object']['term'];sub=self.reverse(st,l);obj=self.reverse(ot,l)
        s0={x['internal_id']:x for x in sub['hits']};o0={x['internal_id']:x for x in obj['hits']}
        out=[]
        for p in frame['properties']:
            s=dict(s0);o=dict(o0);pairs={};deferred=[];truncated=False
            def add(si,oi):
                sp,op=s[si],o[oi];pairs[(sp['qid'],p,op['qid'])]={'subject_qid':sp['qid'],'property':p,'object_qid':op['qid'],'observed_compact_edge':True,'storage_key':self.keys[p],'subject_evidence':sp,'object_evidence':op,'authority':'none'}
            # First point-to-point exact joins with property and target indexed.
            for si in list(s):
                targets=list(o)
                for offset in range(0,len(targets),64):
                    dest=targets[offset:offset+64]
                    if not dest:continue
                    try:
                        r,tr=self.query('SELECT target_id FROM entity_edge WHERE subject_id=? AND property_id=? AND target_id IN ('+','.join('?' for _ in dest)+') LIMIT ?',(si,self.keys[p],*dest,len(dest)+1),r'\bsubject_id=\?',len(dest))
                        require(not tr,'unexpected edge overflow')
                        for x in r:add(si,x['target_id'])
                    except Exception as e:deferred.append(str(e))
            # Recover the exact lexical role from a bounded adjacency point read;
            # particularly useful when a common surface hit cap omitted its actual target.
            budget=recovery_budget
            for forward in (True,False):
                anchors=list(s0 if forward else o0)
                for anchor in anchors:
                    if budget<=0:truncated=True;break
                    try:
                        neighbors,tr=self.neighbors(anchor,p,forward);truncated|=tr
                        for j in neighbors:
                            if budget<=0:truncated=True;break
                            budget-=1;self.recovery+=1
                            role=o if forward else s
                            if j not in role:
                                m=self.match_point(j,ot if forward else st,l)
                                if m:role[j]=m
                            if j in role:add(anchor,j) if forward else add(j,anchor)
                    except Exception as e:deferred.append(str(e))
            out.append({'property':p,'subject_candidates':list(s.values()),'object_candidates':list(o.values()),'supported_pairs':list(pairs.values()),'adjacency_truncated':truncated,'reverse_truncated':sub['truncated'] or obj['truncated'],'query_errors':list(dict.fromkeys(deferred+sub['optional_route_errors']+obj['optional_route_errors']))[:12],'global_uniqueness_established':False,'authority':'none'})
        return out
def v6(profile,ids,work):
    ids=sorted(set(ids));require(all(QID.fullmatch(q) or re.fullmatch(r'P[1-9][0-9]*',q) for q in ids),'external ids only')
    kept=ids[:162];deferred=ids[162:];observations=[]
    for i in range(0,len(kept),54):
        batch=kept[i:i+54];req={'repo':profile['dik_repo'],'work':str(work),'allowed':profile['dik_sqlite'],'route':'v6','collection':profile['dik_collection'],'ids':batch}
        r=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('_dik_worker.py'))],input=json.dumps(req),encoding='utf8',capture_output=True,timeout=120,cwd=work,env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':str(Path(profile['dik_repo'])/'src')})
        require(r.returncode==0 and len(r.stdout)<20_000_000,'diK V6 native query blocked: '+r.stderr[-1200:])
        d=json.loads(r.stdout);require(d['source_sha1']==profile['dik_source_sha1'] and d['publication_authorized'] is False,'V6 snapshot drift')
        rows=d['results'];require({(x['external_id'],x['requested_locale']) for x in rows}=={(q,l) for q in batch for l in ('fr','en')} and len(rows)==2*len(batch),'V6 response scope')
        observations.extend(rows)
    return {'status':'native_V6_forward_observed','observations':observations,'deferred_ids':deferred,'authority':'none'}
def grade_pairs(pairs,labels,lang):
    by={(x['external_id'],x['requested_locale']):x for x in labels}
    out=[]
    for pair in pairs:
        q=pair['subject_qid'];obs=by.get((q,lang),{}).get('observations',{}).get(lang,{})
        desc=obs.get('description') or '';low=desc.casefold()
        # Diagnostic work/edition/adaptation distinction from observed descriptions.
        grade='unclassified'
        if re.search(r'\b(?:édition|edition|éd\.)',low):grade='edition_description'
        elif re.search(r'\b(?:théâtrale|theatrical|film|adaptation|spectacle)\b',low):grade='adaptation_description'
        elif re.search(r'\b(?:roman|novel|livre|book|conte|tale|literary work)\b',low):grade='work_description'
        out.append({**pair,'description_observation':desc,'description_context_type':grade,'identity_selected':False,'semantic_truth_attested':False})
    return out
