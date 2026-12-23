"""Native GF driver. Explicit empty parses, scoped operators and bounded alternatives."""
from __future__ import annotations
import os,subprocess,time,re,json,hashlib,tarfile
from pathlib import Path
from .wordnet_supply import ID,STR,digest,norm
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')
def require(x,s):
    if not x:raise ValueError(s)
def git(repo,args,timeout=90):
    r=subprocess.run(['git','-C',str(repo),*args],capture_output=True,timeout=timeout,env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_TERMINAL_PROMPT':'0','GIT_OPTIONAL_LOCKS':'0'})
    require(r.returncode==0,'git '+str(args[:2])+': '+r.stderr.decode('utf8',errors='replace')[-1000:])
    return r.stdout
def head(repo):return git(repo,['rev-parse','HEAD']).decode().strip()
def export_rgl(repo,commit,work):
    require(head(repo)==commit,'RGL HEAD drift')
    work.mkdir(parents=True,exist_ok=False);archive=work/'source.tar'
    with archive.open('wb') as f:r=subprocess.run(['git','-C',str(repo),'archive','--format=tar',commit,'src'],stdout=f,stderr=subprocess.PIPE,timeout=180,env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_TERMINAL_PROMPT':'0','GIT_OPTIONAL_LOCKS':'0'})
    require(r.returncode==0 and archive.stat().st_size<=768*1024*1024,'RGL archive failed or oversize')
    h=sha(archive);count=size=0
    with tarfile.open(archive,'r:') as z:
        for m in z:
            p=Path(m.name);require(p.parts and p.parts[0]=='src' and not p.is_absolute() and '..' not in p.parts and ':' not in m.name and '\\' not in m.name,'unsafe source path')
            d=work.joinpath(*p.parts);require(d.resolve().is_relative_to(work.resolve()),'archive escape')
            if m.isdir():d.mkdir(parents=True,exist_ok=True);continue
            if not m.isfile() or d.suffix in ('.gfo','.pgf'):continue
            count+=1;size+=m.size;require(count<=30000 and size<=640*1024*1024,'source extraction budget')
            d.parent.mkdir(parents=True,exist_ok=True)
            with z.extractfile(m) as src,d.open('xb') as out:
                for b in iter(lambda:src.read(1024*1024),b''):out.write(b)
    archive.unlink();require(head(repo)==commit,'RGL HEAD drift')
    return {'head':commit,'archive_sha256':h,'files':count,'bytes':size,'working_tree_used':False}
def call(gf,work,args,command=None,timeout=25):
    env={**os.environ,'GF_LIB_PATH':str(work/'src'),'LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}
    try:
        r=subprocess.run([str(gf),*args],cwd=work,env=env,input=command.encode('utf8') if command else None,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        a,b=r.stdout,r.stderr
        status='observed' if len(a)+len(b)<=4*1024*1024 else 'output_budget'
        return {'status':status,'exit':r.returncode,'stdout':a[:4*1024*1024].decode('utf8',errors='replace'),'stderr':b[:512*1024].decode('utf8',errors='replace')}
    except subprocess.TimeoutExpired as e:return {'status':'timeout','exit':None,'stdout':(e.stdout or b'')[:16000].decode('utf8',errors='replace'),'stderr':(e.stderr or b'')[:16000].decode('utf8',errors='replace')}
def body(text):
    t=text.rstrip();return (t[:-1].rstrip(),t[-1]) if t[-1:] in ('.','?','!') else (t,None)
def surface(s):
    s=norm(s).strip();s=re.sub(r"\s*'\s*","'",s);s=re.sub(r'\s+([,;:.!?])',r'\1',s);return ' '.join(s.split())
def q(s):return json.dumps(s,ensure_ascii=False)
def morphology(gf,work,pgf,con,text):
    b,_=body(text)
    # GF's own tokenization, not a heuristic claim of missing lexical forms.
    cmds={'lexed':'ps -lextext '+q(b),'missing':'ps -lextext '+q(b)+' | ma -lang='+con+' -missing'}
    res={k:call(gf,work,['--run',str(pgf)],v+'\n') for k,v in cmds.items()}
    res['comparison']=morph_comparison(res['lexed'],res['missing'])
    return res
def morph_comparison(lexed,missing):
    if any(r['status']!='observed' or r['exit']!=0 or r['stderr'].strip() for r in (lexed,missing)):
        return {'status':'native_morphology_unavailable'}
    ls=lexed['stdout'].split();ms=missing['stdout'].split()
    if not ls:return {'status':'uninterpreted_lextext'}
    # The shell documents missing words in input order. Validate output before counting it.
    i=0
    for m in ms:
        while i<len(ls) and norm(ls[i])!=norm(m):i+=1
        if i==len(ls):return {'status':'uninterpreted_missing_output'}
        i+=1
    return {'status':'observed_missing_subsequence','token_count':len(ls),'missing_count':len(ms),'missing_tokens':ms}
TREE_TOK=re.compile(STR+r'|'+ID+r'|-?[0-9]+(?:\.[0-9]+)?|[()]|\?\d*')
def ast(t):
    p=0;ts=[]
    for m in TREE_TOK.finditer(t):
        if t[p:m.start()].strip():raise ValueError('unsupported tree token')
        ts.append(m.group());p=m.end()
    require(not t[p:].strip() and ts and len(ts)<=1800,'tree syntax or budget')
    i=0
    def expr():
        nonlocal i
        ls=[]
        while i<len(ts) and ts[i]!=')':
            tok=ts[i];i+=1
            if tok=='(':
                n=expr();require(i<len(ts) and ts[i]==')','unbalanced');i+=1
            elif tok.startswith('?'):n={'meta':tok}
            elif tok.startswith('"'):n={'string':json.loads(tok)}
            elif re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?',tok):n={'number':tok}
            else:n={'fun':tok,'args':[]}
            ls.append(n)
        require(ls,'empty expression')
        if len(ls)==1:return ls[0]
        h=ls[0];require('fun' in h and not h['args'],'nonconstant head');return {'fun':h['fun'],'args':ls[1:]}
    n=expr();require(i==len(ts),'trailing tree');return n
def parse_output(r,limit):
    if r['status']!='observed' or r['exit']!=0 or r['stderr'].strip():return 'native_error_or_timeout',[]
    vals=[]
    for t in r['stdout'].splitlines():
        t=t.strip()
        if not t:continue
        if re.fullmatch(r'(?i)(no trees found\.?|no parse\.?|parser failed\.?|sentence is not complete\.?)',t):continue
        if re.search(r'(?i)^(unknown word|unknown command|function .* is not in scope|parse error|syntax error|error:|sorry)',t):return 'native_diagnostic',[]
        try:n=ast(t)
        except (ValueError,RecursionError):return 'uninterpreted_native_output',[]
        if 'fun' not in n:return 'uninterpreted_native_output',[]
        vals.append((t,n))
    if not vals:return 'no_native_tree',[]
    return ('native_tree_budget_reached' if len(vals)>limit else 'native_trees_observed'),vals[:limit]
def ir(node,lex):
    funs=[];clauses=[];pred=[];meta=[];sp=[];sense=[]
    def walk(n,path):
        if 'fun' not in n:
            if 'meta' in n:meta.append(path)
            return
        f=n['fun'];a=n['args'];funs.append(f)
        if f=='UseCl' and len(a)==3:clauses.append({'path':path,'tense_ast':a[0],'polarity_ast':a[1],'clause_ast':a[2]})
        if f=='PredVP' and len(a)==2:pred.append({'path':path,'subject_ast':a[0],'predicate_ast':a[1]})
        if f in lex:
            x=lex[f]
            if x['kind']=='wordnet_identical_expression_group':sense.append({'path':path,'syntax_function':f,'candidates':[v['function'] for v in x['senses']]})
            else:sp.append({'path':path,'syntax_function':f,'surface':x['surface'],'category':x['cat'],'authority':'none'})
        for i,c in enumerate(a):walk(c,path+[i])
    walk(node,[])
    return {'clauses':clauses,'predications':pred,'all_functions':sorted(set(funs)),'sense_groups':sense,'surface_probes':sp,'meta_nodes':meta,
        'root':node.get('fun'),'negation_operators':sorted(set(funs)&{'PNeg','PPos','no_Quant','not_Predet'}),'relation_mapping':None,'authority':'none'}
def analyse(gf,work,pgf,con,row,lex,deadline,limit=32,check_limit=12):
    b,end=body(row['source_text']);cat='QS' if end=='?' else 'S'
    attempts=[];readings=[];status='not_attempted'
    # Direct input preserves name capitalization. Native lextext is a separate path.
    for category,style in ((cat,'lextext'),(cat,'direct'),('Utt','lextext')):
        if time.monotonic()>deadline:status='abstain_global_budget';break
        prefix='ps -lextext '+q(b)+' | ' if style=='lextext' else ''
        cmd=prefix+'p -lang='+con+' -cat='+category+(' '+q(b) if style=='direct' else '')+' | pt -number='+str(limit+1)+'\n'
        r=call(gf,work,['--run',str(pgf)],cmd,timeout=25)
        s,vals=parse_output(r,limit);attempts.append({'category':category,'style':style,'status':s,'native':r,'observed_tree_count':len(vals),'lower_bound':len(vals)+1 if s=='native_tree_budget_reached' else len(vals)})
        if not vals:status=s;continue
        status=s
        for t,n in vals[:check_limit]:
            if time.monotonic()>deadline:break
            rr=call(gf,work,['--run',str(pgf)],'l -all -lang='+con+' -bind -unlextext '+t+'\n',timeout=15)
            forms=[x.strip() for x in rr['stdout'].splitlines() if x.strip()]
            d=ir(n,lex)
            ok=rr['status']=='observed' and rr['exit']==0 and any(surface(x)==surface(b) for x in forms) and not d['meta_nodes']
            readings.append({'tree':t,'ast':n,'ir':d,'form_candidates':forms,'surface_roundtrip':ok,'category':category,'style':style,'native_linearization':rr})
        attempts[-1]['linearized_count']=sum(v['category']==category and v['style']==style for v in readings)
        # Continue if no surface witness in this mode; never treat a failed relinearization as final.
        if any(v['surface_roundtrip'] for v in readings):break
    exact=[x for x in readings if x['surface_roundtrip']]
    complete=bool(readings) and all(x['status']=='native_trees_observed' and x.get('linearized_count',0)==x['observed_tree_count'] for x in attempts if x['observed_tree_count'])
    if readings and not exact:status='native_trees_without_surface_witness'
    return {'status':status,'attempts':attempts,'readings':readings,'exact_sample_count':len(exact),'without_probe_exact':sum(not x['ir']['surface_probes'] for x in exact),
        'with_probe_exact':sum(bool(x['ir']['surface_probes']) for x in exact),'enumeration_complete_for_observed_attempt':complete,'terminal':end,
        'full_surface_not_semantic_equivalence':True,'authority':'none'}
def control_result(row,result):
    exact=[v for v in result['readings'] if v['surface_roundtrip']]
    expected=row['expected_polarity']
    correct=[];other=[]
    for v in exact:
        c=[x['polarity_ast'].get('fun') for x in v['ir']['clauses'] if x['path'] in ([],[0])]
        if c==[expected]:correct.append(v['tree'])
        else:other.append({'tree':v['tree'],'root_clause_polarities':c})
    return {'sentence_id':row['sentence_id'],'expected':expected,'matching_readings':len(correct),'conflicting_or_unresolved':other,'native_surface':bool(exact),
        'operator_observed':bool(correct),'strict_control':bool(correct) and not other and result['enumeration_complete_for_observed_attempt'],
        'authority':'none'}
def compile_groups(gf,work,out,lang,entries):
    suffix='Fre' if lang=='fr' else 'Eng';name='Sen22'+suffix;con=name+'C'
    dirs=['.','gfo']+['src/'+p for p in ('abstract','common','prelude','api','english','french','romance') if (work/'src'/p).is_dir()]
    (work/'gfo').mkdir(exist_ok=True)
    active=list(entries);omissions=[];logs=[]
    for attempt in range(5):
        if not active:break
        al=['abstract '+name+' = Lang ** {','flags startcat = S ;']+['fun '+g['function']+' : '+g['cat']+' ;' for g in active]+['}']
        cl=['--# -path='+':'.join(dirs),'concrete '+con+' of '+name+' = Lang'+suffix+' ** open Paradigms'+suffix+' in {','flags coding = utf8 ;']+['lin '+g['function']+' = '+g['rhs']+' ;' for g in active]+['}']
        for nm,lines in ((name,al),(con,cl)):
            (work/(nm+'.gf')).write_text('\n'.join(lines)+'\n',encoding='utf8')
            (out/(nm+'.gf')).write_bytes((work/(nm+'.gf')).read_bytes())
            for gfo in [work/(nm+'.gfo'),work/'gfo'/(nm+'.gfo')]:
                if gfo.exists():gfo.unlink()
        for p in work.rglob(name+'.pgf'):p.unlink()
        r=call(gf,work,['-make','--gf-lib-path=src','--gfo-dir=gfo',con+'.gf'],timeout=480)
        pgfs=list(work.rglob(name+'.pgf'))
        logs.append({'attempt':attempt+1,'active':len(active),'native':r,'pgfs':[p.relative_to(work).as_posix() for p in pgfs]});dump(out/(name+'_COMPILE.json'),logs)
        if r['status']=='observed' and r['exit']==0 and len(pgfs)==1:
            return pgfs[0],active,{'status':'native_compiled','pgf_sha256':sha(pgfs[0]),'active':len(active),'omissions':omissions}
        msg=r['stdout']+'\n'+r['stderr'];bad={g['function'] for g in active if re.search(r'\b'+g['function']+r'\b',msg)}
        for line in re.findall(re.escape(con)+r'\.gf:(\d+)',msg):
            n=int(line)-4
            if 0<=n<len(active):bad.add(active[n]['function'])
        if r['status']=='timeout' or not bad or len(bad)==len(active):break
        omissions.extend({'function':x['function'],'entry':x,'reason':'GF compile diagnostic implicated entry'} for x in active if x['function'] in bad)
        active=[x for x in active if x['function'] not in bad]
    return None,[],{'status':'native_compile_not_qualified','omissions':omissions,'active':0}
