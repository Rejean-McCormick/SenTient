"""Synthetic logic fixtures only. Native GF/Kit qualification runs separately."""
import copy,hashlib,tempfile,unittest
from pathlib import Path
from src.sentient_linguistic.discourse import compose,annotate_continuity
from src.sentient_linguistic.rgl_bridge import hypotheses
from src.sentient_linguistic.paragraph_cycle import select,make_batch,graph_links,PARAGRAPH,validate_selection
from test_linguistic_discourse import doc,native_author

def pair(s,st,o,ot):
    return {'subject_qid':s,'property':'P50','object_qid':o,'observed_compact_edge':True,'authority':'none','identity_selected':False,'subject_evidence':{'qid':s,'term':st},'object_evidence':{'qid':o,'term':ot}}
def fixture():
    d=doc('a','Jane Austen wrote Emma. She wrote Pride and Prejudice.')
    d['source']['document_sha256']=hashlib.sha256(d['text'].encode()).hexdigest()
    a,b=d['segments'];r=native_author(a,'Emma','Jane Austen');rr=native_author(b,'Pride and Prejudice','She','author')
    r['scope_veto']=False
    h=hypotheses({'id':a['id'],'language':'en','text':a['text']},r['analysis'])[0][0]
    h['grounding_status']='supported_candidates';h['relations']=[{'supported_pairs':[pair('Q1','Emma','Q2','Jane Austen')]}];r['hypotheses']=[h]
    n={'status':'native_rgl_candidate_route_observed','authority':'none','compile':{'en':{'status':'native_compiled'}},'rows':[r,rr]}
    m=compose([d],n);c=m['contextual_hypotheses'][0];c['relations']=[{'supported_pairs':[pair('Q3','Pride and Prejudice','Q2','Jane Austen')]}];c['status']='contextual_supported_candidates';annotate_continuity(c)
    l=m['documents'][0]['reference_links'][0]
    sel={'format':PARAGRAPH,'scope':'authored_test_fixture_private_only','documents':[{'document_id':'a','document_sha256':d['source']['document_sha256'],'first_pair':['Q1','P50','Q2'],'second_pair':['Q3','P50','Q2'],'first_witness_id':h['witness_id'],'link_id':l['id'],'context_id':c['id']}]}
    return [d],n,m,sel
class ParagraphTests(unittest.TestCase):
    def test_select_and_source_quotes(self):
        d,n,m,s=fixture();selected=select(d,n,m,s)
        with tempfile.TemporaryDirectory() as t:
            src,rows,terms=make_batch(selected,Path(t)/'fixtures')
            self.assertEqual(len(rows),2)
            self.assertEqual(rows[1][0]['source_evidence']['raw_span'],d[0]['text'])
            self.assertEqual(rows[0][0]['source_evidence']['raw_span'],d[0]['segments'][0]['text'])
            self.assertEqual(src['a']['path'].read_bytes(),d[0]['text'].encode())
            self.assertEqual(len(terms),3)
    def test_ambiguous_link_refused(self):
        d,n,m,s=fixture();l=m['documents'][0]['reference_links'][0];l['candidates'].append(copy.deepcopy(l['candidates'][0]))
        with self.assertRaisesRegex(ValueError,'ambiguous'):select(d,n,m,s)
    def test_wrong_pair_rejected(self):
        d,n,m,s=fixture();s['documents'][0]['second_pair'][0]='Q999'
        with self.assertRaisesRegex(ValueError,'pair not uniquely witnessed'):select(d,n,m,s)
    def test_reference_span_tampering_refused(self):
        d,n,m,s=fixture();m=copy.deepcopy(m);m['contextual_hypotheses'][0]['original_reference_span']['start']=1
        with self.assertRaisesRegex(ValueError,'context changed|reference witness drift'):select(d,n,m,s)
    def test_missing_shared_identity_refused(self):
        d,n,m,s=fixture();m['contextual_hypotheses'][0]['continuity']['shared_candidate_qids']=[]
        with self.assertRaisesRegex(ValueError,'common external'):select(d,n,m,s)
    def test_nonfixture_refused(self):
        d,n,m,s=fixture();d[0]['source']['kind']='user_text_unverified'
        with self.assertRaisesRegex(ValueError,'authored'):select(d,n,m,s)
    def test_graph_shared_kq_and_proofs(self):
        d,n,m,s=fixture();selected=select(d,n,m,s)
        matched={};g={'namespace_id':'test:private','assertions':[],'sources':['KS1','KS2']};rr=[]
        for i,r in enumerate(d[0]['segments']):
            a={'id':'KA'+str(i+1),'subject':'KQ'+str(1+i*2),'predicate':'KP50','object':{'kind':'entity','id':'KQ2'},'sources':['KS'+str(i+1)]}
            p={'quote':r['text'] if i==0 else d[0]['text'],'offset':0,'document_sha256':d[0]['source']['document_sha256']}
            matched[r['id']]={'assertion':a,'proof':p};g['assertions'].append(a)
            for l in ('fr','en'):rr.append({'id':r['id'],'language':l,'KA':a['id'],'KS':a['sources'],'status':'pass'})
        self.assertEqual(graph_links(g,matched,selected,rr,rr)[0]['shared_KQ'],'KQ2')
        matched[d[0]['segments'][1]['id']]['proof']['quote']='She wrote Pride and Prejudice.'
        with self.assertRaisesRegex(ValueError,'provenance drift'):graph_links(g,matched,selected,rr,rr)
