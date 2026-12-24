"""Conservative constructor-level GF semantic hypotheses. Never allocate IDs or assert facts."""
from __future__ import annotations
import collections,json,re
from .rgl_native import ast,surface,body,require
from .wordnet_supply import safe_rhs,norm,words,digest

def f(n):return n.get('fun') if isinstance(n,dict) else None
def a(n):return n.get('args',[]) if isinstance(n,dict) else []
def isf(n,name,arity=None):return f(n)==name and (arity is None or len(a(n))==arity)
def walk(n,path=()):
    yield path,n
    for i,x in enumerate(a(n)):yield from walk(x,path+(i,))
def term(n):
    if 'fun' in n:
        return n['fun']+(' '+' '.join('('+term(x)+')' if a(x) else term(x) for x in a(n)) if a(n) else '')
    if 'string' in n:return json.dumps(n['string'],ensure_ascii=False)
    if 'number' in n:return n['number']
    if 'meta' in n:return n['meta']
    raise ValueError('unrecognized node')
def has_meta(n):return any('meta' in x for _,x in walk(n))
def names(n):return {f(x) for _,x in walk(n) if f(x)}
def lexical(n,registry):
    out=[]
    for p,x in walk(n):
        k=f(x)
        if k in registry:
            g=registry[k]
            out.append({'path':list(p),'function':k,'category':g['cat'],'kind':g['kind'],'surface':g.get('surface'),
                'senses':[d['function'] for d in g.get('senses',[])], 'provenance_retained_in_registry':True})
    return out
def clause(n):
    if isf(n,'UttS',1):n=a(n)[0];prefix=(0,)
    else:prefix=()
    if not isf(n,'UseCl',3):return None
    t,p,c=a(n)
    return {'path':prefix,'temp':t,'pol':p,'cl':c}
def semantic_ir(n,registry,terminal,category):
    scopes=[];pred=[];quant=[];unknown=[];fragments=[];rels=[]
    for p,x in walk(n):
        k=f(x);z=a(x)
        if k=='UseCl' and len(z)==3:
            scopes.append({'path':list(p),'temp':z[0],'polarity':z[1],'clause':z[2]})
        if k=='PredVP' and len(z)==2:pred.append({'path':list(p),'subject_np':z[0],'predicate_vp':z[1]})
        if k=='ExistNP' and len(z)==1:pred.append({'path':list(p),'existential_np':z[0]})
        if k in ('DetQuant','DetCN','MassNP','PredetNP','no_Quant','not_Predet','NumCard','NumPl','NumSg'):
            quant.append({'path':list(p),'node':x})
        if k and (k.startswith(('Conj','Rel','Subj')) or k in ('AdvVP','AdvNP','AdvCN','PastPartAP','PastPartAgentAP','PassAgentVPSlash','PassVPSlash','PassV2','ComplSlash','ComplVS')):
            rels.append({'path':list(p),'constructor':k,'children':z})
        if k in ('n_units_AP','ImpersCl','ApposCN','PredSCVP') or 'meta' in x:unknown.append({'path':list(p),'node':x,'reason':'requires_explicit_semantic_rule'})
    c=clause(n)
    force='question' if terminal=='?' or category=='QS' or f(n)=='UttQS' else 'exclamation' if terminal=='!' else 'declarative_surface' if c or f(n) in ('ConjS','AdvS') else 'fragment_or_other'
    return {'format':'sentient.semantic-ir/0.23-preview','root_ast':n,'force':force,'source_terminal':terminal,'category':category,
        'scoped_clauses':scopes,'predications':pred,'quantifier_nodes':quant,'relations_and_attachments':rels,'lexical_observations':lexical(n,registry),
        'unhandled_nodes':unknown,'meta_present':has_meta(n),'authority':'none','canonical_projection':None}
def simple_np(n,discourse=False):
    """Return atomic name or nominal content with exact syntactic wrapper recorded."""
    if discourse and isf(n,'UsePron',1):return n,'discourse_pronoun'
    if isf(n,'UsePN',1):return n,'proper_name'
    if isf(n,'MassNP',1):
        c=a(n)[0]
        if isf(c,'languageCN',1):return c,'rgl_language_cn'
        if isf(c,'UseN',1) or isf(c,'AdjCN',2):return c,'bare_nominal'
    if isf(n,'DetCN',2):
        d,c=a(n)
        if discourse and isf(d,'DetQuant',2) and f(a(d)[1])=='NumSg' and f(a(d)[0]) in ('DefArt','this_Quant','that_Quant') and simple_cn(c):
            return n,'discourse_nominal_reference'
        if isf(d,'DetQuant',2) and f(a(d)[1])=='NumSg' and f(a(d)[0]) in ('DefArt','IndefArt') and (isf(c,'UseN',1) or isf(c,'AdjCN',2)):
            return c,'determined_singular_nominal'
    if isf(n,'languageNP',1):return n,'rgl_language_np'
    if isf(n,'AdvNP',2) and isf(a(n)[0],'UsePN',1) and isf(a(n)[1],'PrepNP',2):
        return n,'composed_name_or_modified_np'
    return None
def simple_cn(n):
    if isf(n,'UseN',1):return True
    return isf(n,'AdjCN',2) and isf(a(n)[0],'PositA',1) and simple_cn(a(n)[1])
def exact_lex(n,registry,category,literals=(),base=(),sense_prefix=()):
    k=f(n)
    if not k or a(n):return False
    if k in base:return True
    g=registry.get(k)
    if not g or g['cat']!=category or g['kind']!='wordnet_identical_expression_group':return False
    r=safe_rhs(g['rhs'])
    if not r:return False
    # All accepted observations are only lexical candidates; lexical sense never selected here.
    if literals and {norm(x) for x in r[1]}&{norm(x) for x in literals}:return True
    return bool(sense_prefix and any(any(x['function'].startswith(p) for p in sense_prefix) for x in g['senses']))
def head_n(c):
    if isf(c,'UseN',1):return a(c)[0]
    return None
def class_comp(v):
    if not isf(v,'UseComp',1):return None
    c=a(v)[0]
    if isf(c,'CompCN',1) and simple_cn(a(c)[0]):return a(c)[0],'implicit_nominal_complement'
    if isf(c,'CompNP',1):
        p=a(c)[0]
        if isf(p,'DetCN',2):
            d,c=a(p)
            if isf(d,'DetQuant',2) and f(a(d)[0])=='IndefArt' and f(a(d)[1])=='NumSg' and simple_cn(c):return c,'indefinite_singular_class_complement'
    return None
def prep_match(n,registry,kind):
    if kind=='of':return exact_lex(n,registry,'Prep',('of','de'),('possess_Prep',))
    if kind=='agent':return exact_lex(n,registry,'Prep',('by','par'),('by8agent_Prep',))
    return False
def official_cn(c,reg):
    if isf(c,'AdjCN',2) and isf(a(c)[0],'PositA',1):
        adj=a(a(c)[0])[0];hn=head_n(a(c)[1])
        return exact_lex(adj,reg,'A',('official','officiel','officielle'),('official_A',)) and hn is not None and exact_lex(hn,reg,'N',('language','langue'),('language_N',))
    # A provisional phrase for an official language has no compositional confirmation.
    return False
def dcn_def(np):
    if not isf(np,'DetCN',2):return None
    d,c=a(np)
    return c if isf(d,'DetQuant',2) and f(a(d)[0])=='DefArt' and f(a(d)[1])=='NumSg' else None
def official_vp(v,reg):
    # Accept the PP in VP, NP or CN attachment, but never conflate partitive with possessive.
    pp=None;c=None;mode=None
    if isf(v,'AdvVP',2) and isf(a(v)[0],'UseComp',1) and isf(a(a(v)[0])[0],'CompNP',1):
        c=dcn_def(a(a(a(v)[0])[0])[0]);pp=a(v)[1];mode='vp_pp'
    elif isf(v,'UseComp',1) and isf(a(v)[0],'CompNP',1):
        np=a(a(v)[0])[0]
        if isf(np,'AdvNP',2):c=dcn_def(a(np)[0]);pp=a(np)[1];mode='np_pp'
        else:
            cn=dcn_def(np)
            if cn and isf(cn,'AdvCN',2):c,pp=a(cn);mode='cn_pp'
            if cn and isf(cn,'PossNP',2) and official_cn(a(cn)[0],reg):
                return a(cn)[1],'cn_possessive'
    if c and official_cn(c,reg) and pp and isf(pp,'PrepNP',2) and prep_match(a(pp)[0],reg,'of'):return a(pp)[1],mode
    return None
def slash_write(n,reg):
    if isf(n,'SlashV2a',1):return exact_lex(a(n)[0],reg,'V2',('write','écrire','author'),('write_V2',),('write_','author_'))
    return False
def passive_agent_ap(ap,reg):
    if isf(ap,'PastPartAgentAP',2) and slash_write(a(ap)[0],reg):return a(ap)[1],'past_participle_agent'
    return None
def written_cn(c,reg):
    if isf(c,'AdjCN',2):
        ap,cn=a(c)
        ca=passive_agent_ap(ap,reg)
        if ca and simple_cn(cn):return ca
    return None
def author_vp(v,reg):
    if isf(v,'PassAgentVPSlash',2) and slash_write(a(v)[0],reg):return a(v)[1],'passive_agent_vp'
    if isf(v,'AdvVP',2):
        vp,pp=a(v)
        if isf(pp,'PrepNP',2) and prep_match(a(pp)[0],reg,'agent'):
            if isf(vp,'PassVPSlash',1) and slash_write(a(vp)[0],reg):return a(pp)[1],'passive_vp_plus_by_agent'
            if isf(vp,'PassV2',1) and exact_lex(a(vp)[0],reg,'V2',('write','écrire','author'),('write_V2',),('write_','author_')):return a(pp)[1],'passive_v2_plus_by_agent'
            # Passive participle modifier with explicit by phrase, not a generic adjective.
            c=class_comp(vp)
            # class_comp deliberately only simple CN, so look directly at modifier shape.
            if isf(vp,'UseComp',1):
                cp=a(vp)[0]
                cn=a(cp)[0] if isf(cp,'CompCN',1) else dcn_def(a(cp)[0]) if isf(cp,'CompNP',1) else None
                if isf(cp,'CompNP',1) and isf(a(cp)[0],'DetCN',2):cn=a(a(cp)[0])[1]
                if cn and isf(cn,'AdjCN',2) and isf(a(cn)[0],'PastPartAP',1) and slash_write(a(a(cn)[0])[0],reg) and simple_cn(a(cn)[1]):
                    return a(pp)[1],'past_participle_cn_plus_by_agent'
    if isf(v,'UseComp',1):
        cp=a(v)[0];cn=None
        if isf(cp,'CompCN',1):cn=a(cp)[0]
        if isf(cp,'CompNP',1) and isf(a(cp)[0],'DetCN',2):cn=a(a(cp)[0])[1]
        if cn:
            x=written_cn(cn,reg)
            if x:return x
    return None
def relational_np(np,reg,kind):
    check=lambda cn:official_cn(cn,reg) if kind=='official' else (head_n(cn) is not None and exact_lex(head_n(cn),reg,'N',('author','auteur','auteure'),('author_N',)))
    cn=dcn_def(np);pp=None
    if isf(np,'AdvNP',2):cn=dcn_def(a(np)[0]);pp=a(np)[1]
    elif cn and isf(cn,'AdvCN',2):cn,pp=a(cn)
    if not cn:return None
    if isf(cn,'PossNP',2) and check(a(cn)[0]):return a(cn)[1]
    if check(cn) and pp and isf(pp,'PrepNP',2) and prep_match(a(pp)[0],reg,'of'):
        return a(pp)[1]
    return None
def author_of(v,reg):
    if isf(v,'AdvVP',2) and isf(a(v)[0],'UseComp',1) and isf(a(a(v)[0])[0],'CompNP',1):
        cn=dcn_def(a(a(a(v)[0])[0])[0]);pp=a(v)[1]
        if cn and head_n(cn) is not None and exact_lex(head_n(cn),reg,'N',('author','auteur','auteure'),('author_N',)) and isf(pp,'PrepNP',2) and prep_match(a(pp)[0],reg,'of'):
            return a(pp)[1]
    if not isf(v,'UseComp',1) or not isf(a(v)[0],'CompNP',1):return None
    return relational_np(a(a(v)[0])[0],reg,'author')
def frames(n,registry,terminal,category,discourse=False):
    """Explicit structural alternatives. Require plain finite affirmative matrix clause."""
    c=clause(n)
    if terminal not in ('.',None) or category not in ('S','Utt') or not c or f(c['pol'])!='PPos' or has_meta(n):return []
    if not isf(c['temp'],'TTAnt',2) or f(a(c['temp'])[1]) not in ('ASimul','AAnter'):return []
    anterior=f(a(c['temp'])[1])
    t=f(a(c['temp'])[0])
    if t not in ('TPres','TPast'):return []
    if not isf(c['cl'],'PredVP',2):return []
    np=lambda x:simple_np(x,discourse=discourse)
    su,v=a(c['cl']);sr=np(su)
    if names(n)&{'no_Quant','not_Predet','PNeg','n_units_AP','ComplVS','ComplVQ','ComplVV'}:return []
    def item(props,kind,sub,ob,subshape,obshape,detail):
        return {'properties':props,'kind':kind,'subject_node':sub,'object_node':ob,'subject_shape':subshape,'object_shape':obshape,'detail':detail,
            'tense_operator':t,'anteriority_operator':anterior,'polarity':'PPos','authority':'none','semantic_hypothesis_only':True}
    out=[]
    if anterior=='ASimul' and isf(v,'UseComp',1) and isf(a(v)[0],'CompNP',1):
        obj=np(a(a(v)[0])[0])
        if obj:
            for kind,props in [('author',['P50']),('official',['P37'])]:
                ref=relational_np(su,registry,kind)
                node=np(ref) if ref else None
                if node:out.append(item(props,kind+'_nominal_direct',node[0],obj[0],node[1],obj[1],'explicit nominal relation with possessive or of-complement'))
    if not sr:return out
    cc=class_comp(v)
    if cc and anterior=='ASimul':out.append(item(['P31','P279'],'nominal_classification',sr[0],cc[0],sr[1],cc[1],'instance_vs_subclass_unresolved'))
    ov=official_vp(v,registry)
    if ov and anterior=='ASimul':
        o=np(ov[0])
        if o and o[1] in ('proper_name','rgl_language_np','composed_name_or_modified_np','discourse_pronoun','discourse_nominal_reference'):
            out.append(item(['P37'],'official_language_inverse',o[0],sr[0],o[1],sr[1],ov[1]+'; country -> language, sense and identity unresolved'))
    ao=author_of(v,registry) if anterior=='ASimul' else None
    if ao:
        obj=np(ao)
        if obj:out.append(item(['P50'],'author_nominal_inverse',obj[0],sr[0],obj[1],sr[1],'work -> author; nominal authorship'))
    av=author_vp(v,registry)
    if av:
        ag=np(av[0])
        if ag:out.append(item(['P50'],'write_agent',sr[0],ag[0],sr[1],ag[1],av[1]))
    if isf(v,'ComplSlash',2) and slash_write(a(v)[0],registry):
        obj=np(a(v)[1])
        if obj:out.append(item(['P50'],'write_active_inverse',obj[0],sr[0],obj[1],sr[1],'written work -> author'))
    return out
