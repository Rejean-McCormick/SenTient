"""Native RGL parse, whole tree replay, and exact source role spans."""
from __future__ import annotations
import time,json,itertools
from .rgl_native import call,parse_output,body,surface
from .rgl_semantics import term,frames,semantic_ir,clause,f,has_meta
from .wordnet_supply import find_surface
from .contracts import canonical as canon
class Driver:
    def __init__(self,gf,pgf,work,con,deadline):
        self.gf=gf;self.pgf=pgf;self.work=work;self.con=con;self.deadline=deadline;self.cache={}
    def lin(self,node):
        k=term(node)
        if k in self.cache:return self.cache[k]
        if time.monotonic()>self.deadline or len(self.cache)>=80:return []
        r=call(self.gf,self.work,['--run',str(self.pgf)],'l -all -lang='+self.con+' -bind -unlextext '+k+'\n',timeout=max(0.2,min(12,self.deadline-time.monotonic())))
        rr=[t.strip() for t in r['stdout'].splitlines() if t.strip()] if r['status']=='observed' and r['exit']==0 and not r['stderr'].strip() else []
        if any(x.lower().startswith(('function ','error:','unknown command','no linearization')) for x in rr):rr=[]
        self.cache[k]=rr;return rr
    def parse(self,text,limit=64):
        b,end=body(text);cat='QS' if end=='?' else 'S';attempts=[];trees={}
        for mode in ('direct','lextext'):
            if time.monotonic()>self.deadline:break
            q=json.dumps(b,ensure_ascii=False)
            cmd=('ps -lextext '+q+' | ' if mode=='lextext' else '')+'p -lang='+self.con+' -cat='+cat+(' '+q if mode=='direct' else '')+' | pt -number='+str(limit+1)+'\n'
            r=call(self.gf,self.work,['--run',str(self.pgf)],cmd,timeout=max(0.2,min(35,self.deadline-time.monotonic())))
            status,vs=parse_output(r,limit);attempts.append({'mode':mode,'status':status,'count':len(vs),'stderr':r['stderr'][:1000],'stdout_excerpt':r['stdout'][:300]})
            for t,n in vs:trees.setdefault(t,n)
        return cat,end,trees,attempts

def spans(forms,text):
    # Match actual character spans; dedup exact source occurrences. No free aliasing.
    out={}
    for t in forms:
        for p in find_surface(text,t):out[(p['start'],p['end'])]=p
    return list(out.values())

def analyze(row,driver,registry,document_mode=False):
    text=row['source_text'];cat,end,trees,attempts=driver.parse(text);b,_=body(text)
    witnesses=[];groups={};exact=[];tested=0
    # Group structural frames before expensive GF calls; preserve all candidates.
    for t,n in trees.items():
        for fr in frames(n,registry,end,cat):
            k=canon(fr);groups.setdefault(k,{'frame':fr,'trees':[]})['trees'].append((t,n))
    reference_witnesses=[];reference_groups={};reference_exact=[]
    if document_mode:
        for t,n in trees.items():
            for fr in frames(n,registry,end,cat,discourse=True):
                if not any(fr[k].startswith('discourse_') for k in ('subject_shape','object_shape')):continue
                k=canon(fr);reference_groups.setdefault(k,{'frame':fr,'trees':[]})['trees'].append((t,n))
        for g in list(reference_groups.values())[:16]:
            fr=g['frame']
            if time.monotonic()>driver.deadline:break
            if fr['tense_operator']!='TPres' and fr['properties']!=['P50']:continue
            ss=spans(driver.lin(fr['subject_node']),text);os=spans(driver.lin(fr['object_node']),text)
            if not ss or not os:continue
            for t,n in g['trees'][:3]:
                if not any(surface(y)==surface(b) for y in driver.lin(n)):continue
                ir=semantic_ir(n,registry,end,cat)
                if ir['force']!='declarative_surface' or ir['meta_present']:continue
                reference_exact.append(t)
                for sub,obj in itertools.product(ss,os):
                    if max(sub['start'],obj['start'])<min(sub['end'],obj['end']):continue
                    reference_witnesses.append({'frame':fr,'subject_span':sub,'object_span':obj,'tree':t,'semantic_ir':ir,'surface_witness':True,'authority':'none'})
                break
    # Whole-tree verification then native role span. Do not infer facts from lexical probes.
    for g in list(groups.values())[:24]:
        fr=g['frame']
        if time.monotonic()>driver.deadline:break
        # Past events have no automatic timeless semantics except P50 author
        # convention remains a candidate, not an assertion of truth.
        if fr['tense_operator']!='TPres' and fr['properties']!=['P50']:continue
        ss=spans(driver.lin(fr['subject_node']),text);os=spans(driver.lin(fr['object_node']),text)
        if not ss or not os:continue
        for t,n in g['trees'][:3]:
            tested+=1
            forms=driver.lin(n)
            if not any(surface(y)==surface(b) for y in forms):continue
            ir=semantic_ir(n,registry,end,cat)
            # Negative, hypothetical / scope-changing or malformed analyses never projected.
            if ir['force']!='declarative_surface' or ir['meta_present']:continue
            exact.append(t)
            for s,o in itertools.product(ss,os):
                if max(s['start'],o['start'])<min(s['end'],o['end']):continue
                witnesses.append({'frame':fr,'subject_span':s,'object_span':o,'tree':t,'semantic_ir':ir,'surface_witness':True,'authority':'none'})
            break
    if not exact:
        for t,n in list(trees.items())[:8]:
            if not has_meta(n) and any(surface(y)==surface(b) for y in driver.lin(n)):exact.append(t)
    controls=[]
    for t in exact[:8]:
        n=trees[t];c=clause(n);controls.append({'tree':t,'polarity':f(c['pol']) if c else None,'category':cat})
    result={'sentence_id':row['sentence_id'],'language':row['language'],'source_text':text,'attempts':attempts,'native_tree_count':len(trees),'structural_groups':len(groups),'groups_budget_limited':len(groups)>24,'tested_frames':tested,'exact_tree_witnesses':sorted(set(exact)),'operator_observations':controls,'role_witnesses':witnesses,'enumeration_exhaustive':False,'authority':'none'}
    if document_mode:result.update(discourse_reference_witnesses=reference_witnesses,discourse_reference_exact_trees=sorted(set(reference_exact)),discourse_reference_group_count=len(reference_groups),discourse_reference_groups_limited=len(reference_groups)>16)
    return result
