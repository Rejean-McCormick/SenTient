"""Private, entity-only native transport; literals and qualifiers not admitted by this route."""
import copy,hashlib,re
from .contracts import require,canonical as canon,digest,dump,LANGS
def ref(ns,k):return 'kristal-v11:'+hashlib.sha256(ns.encode('utf8')).hexdigest()[:24]+'/'+k
def literal_id(o):return 'lit_'+digest(o)
def kid(k,prefix):return isinstance(k,str) and re.fullmatch(prefix+r'[1-9][0-9]*',k) is not None
def meaning(a):return {k:copy.deepcopy(a[k]) for k in ('subject','predicate','object')}|{'qualifiers':copy.deepcopy(a.get('qualifiers',[]))}
def validate_core(c):
    require(set(c)=={'subject','predicate','object','qualifiers'} and kid(c['subject'],'KQ') and kid(c['predicate'],'KP'),'typed core schema')
    require(c['qualifiers']==[] and set(c['object'])=={'kind','id'} and c['object']['kind']=='entity' and kid(c['object']['id'],'KQ'),'private route entity-only unqualified')
    return c
def make_ir(ns,c):
    return {'format':'sentient.semantic-projection-ir/1','namespace_id':ns,'force':'assertion','polarity':'positive','modality':'unmodalized','temporal_scope':'not_inferred','core':validate_core(copy.deepcopy(c)),'authority':'none','admission':'not_requested'}
def request_factory(namespace,graph_id,graph_sha,a,language,runtime_id,operation,roles,support_context,support_property='sentient:explicit-primary-selection',allow_typed=False):
    """Parameterised SemantiK 1.0 factory grounded in observed native contract.
    Only exact entity or plain string literals here. Other typed data remains in full IR."""
    c=validate_core(meaning(a));require(language in LANGS,'runtime language')
    require(support_property in ('sentient:explicit-primary-selection','sentient:private-documentary-projection'),'unknown support contract')
    require(operation in ('clause.transitive_event','clause.passive_event') and set(roles)=={'agent','patient'} and set(roles.values())=={'role:subject','role:object'},'explicit route contract')
    require(re.fullmatch(r'[0-9a-f]{64}',graph_sha),'graph hash')
    require(kid(a['id'],'KA') and a['sources'] and all(kid(x,'KS') for x in a['sources']),'KA/KS missing')
    s='n_'+c['subject'];p=ref(namespace,c['predicate']);o=c['object']
    nodes=[{'id':s,'kind':'entity_ref','external_ref':ref(namespace,c['subject'])}]
    if o['kind']=='entity':
        ob='n_'+o['id']
        if ob!=s:nodes.append({'id':ob,'kind':'entity_ref','external_ref':ref(namespace,o['id'])})
    else:
        require(set(o)=={'kind','datatype','value'} and (o['datatype']=='string' or (allow_typed and o['datatype'] in ('integer','boolean'))),'literal outside observed native SemantiK contract')
        ob=literal_id(o);nodes.append({'id':ob,'kind':'literal','value':o['value'],'datatype':o['datatype']})
    sid='s_'+a['id'];refs=[ref(namespace,a['id']),*[ref(namespace,k) for k in a['sources']]]
    ctx=lambda property_ref,value:{'subject_id':sid,'property_ref':property_ref,'value':value}
    r={'schema_version':'1.0','semantic_graph':{'graph_id':'g_'+a['id'],'nodes':nodes,
         'statements':[{'id':sid,'predicate_ref':p,'arguments':[{'role_ref':'semantic-role:subject','value_id':s},{'role_ref':'semantic-role:object','value_id':ob}],'polarity':'positive','source_refs':refs}]},
       'obligations':[{'obligation_id':'o_'+a['id'],'semantic_refs':[sid],'force':'PRESENT','ordering':'FIXED','source_refs':refs}],
       'context':{'target_language':language,'target_locale':language},'constraints':{'allowed_block_kinds':['utterance'],'opening_policy':'forbidden','closing_policy':'forbidden','list_policy':'forbidden','output_format':'structured'},
       'capability_profile':runtime_id,'runtime_selector':{'runtime_set_id':runtime_id},'supporting_context':[
          ctx('sa:operation',operation),ctx('sa:role-map',roles),ctx('sa:slot-map',{**roles,'predicate':'ref:'+p}),
          ctx('kristal-v11:canonical-assertion-id',{'namespace_id':namespace,'ka_id':a['id'],'ks_ids':a['sources'],'graph_id':graph_id,'graph_sha256':graph_sha}),
          ctx(support_property,support_context)]}
    r['request_id']='sha256:'+digest(r);return r
