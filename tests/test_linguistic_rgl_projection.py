import json,tempfile,unittest
from pathlib import Path
from src.sentient_linguistic.contracts import sha,dump,source_check
from src.sentient_linguistic.rgl_native import ast
from src.sentient_linguistic.rgl_semantics import frames,semantic_ir
from src.sentient_linguistic.rgl_bridge import hypotheses
from src.sentient_linguistic.rgl_parse import spans
from src.sentient_linguistic.rgl_projection import choose_rgl,SCHEMA
from src.sentient_linguistic.private_cycle import choose
TEXT='Jane Austen is the author of Emma.'
TREE='UseCl (TTAnt TPres ASimul) PPos (PredVP (UsePN Writer) (UseComp (CompNP (DetCN (DetQuant DefArt NumSg) (AdvCN (UseN LX_author) (PrepNP possess_Prep (UsePN Work)))))))'
REG={'LX_author':{'cat':'N','kind':'wordnet_identical_expression_group','rhs':'mkN "author"','senses':[{'function':'author_1_N'}]}}
class ProjectionTests(unittest.TestCase):
    def fixture(self,d,scope='documentary'):
        d=Path(d);p=d/'source.txt';p.write_bytes(TEXT.encode())
        url='urn:sentient:qualification:test:authored' if scope=='authored_test_fixture' else 'https://example.invalid/revision/1'
        i={'id':'x','language':'en','text':TEXT,'source':{'path':str(p),'sha256':sha(p),'revision_url':url,'source_id':'test','start':0,'end':len(TEXT),'markup':'plain','source_scope':scope}}
        ev=source_check(i,d);i['source']=ev
        n=ast(TREE);w={'frame':frames(n,REG,'.','S')[0],'subject_span':spans(['Emma'],TEXT)[0],'object_span':spans(['Jane Austen'],TEXT)[0],'tree':TREE,'semantic_ir':semantic_ir(n,REG,'.','S'),'surface_witness':True,'authority':'none'}
        raw={'source_text':TEXT,'sentence_id':'x','language':'en','exact_tree_witnesses':[TREE],'role_witnesses':[w]}
        hs,_=hypotheses(i,raw);h=hs[0]
        pair={'subject_qid':'Q1','property':'P50','object_qid':'Q2','observed_compact_edge':True,'authority':'none','identity_selected':False,'subject_evidence':{'qid':'Q1','term':'Emma'},'object_evidence':{'qid':'Q2','term':'Jane Austen'}}
        h['relations']=[{'supported_pairs':[pair]}];h['grounding_status']='supported_candidates'
        ar={'status':'native_rgl_candidate_route_observed','authority':'none','compile':{'en':{'status':'native_compiled'}},'rows':[{'input_id':'x','language':'en','text':TEXT,'scope_veto':False,'status':'native_rgl_observed','analysis':raw,'hypotheses':[h]}],'v6':{'status':'native_V6_forward_observed','observations':[]}}
        rp=d/'RGL_ANALYSIS.json';dump(rp,ar)
        receipt={'path':str(rp),'sha256':sha(rp),'authority':'none','profile_sha256':'p','input_sha256':'i'}
        r={'profile_sha256':'p','input_sha256':'i','rgl_receipt':receipt,'rows':[{'input':i,'status':'deferred','overall_candidate_status':'candidate_review_required','frame':None,'native_witness':None,'relations':[],'rgl_hypotheses':[{'frame':h['frame'],'witness_id':h['witness_id'],'supported_pairs':[pair]}]}]}
        sel={'format':SCHEMA,'row_id':'x','route':'rgl','scope':'private_only','witness_id':h['witness_id'],'subject_qid':'Q1','property':'P50','object_qid':'Q2','source_scope':scope}
        return r,sel,rp,p
    def test_documentary_rgl_no_strict_witness(self):
        with tempfile.TemporaryDirectory() as d:
            r,s,_,_=self.fixture(d);row,pair,docs,obs=choose_rgl(r,s)
            self.assertEqual(pair,('Q1','P50','Q2'));self.assertFalse(row['rgl_evidence']['strict_route_used'])
            self.assertEqual(row['frame']['subject']['term'],'Emma');self.assertEqual(row['source_scope'],'documentary')
            self.assertIn('all_native_role_witnesses',row['frame']['unprojected_context'])
    def test_fixture_requires_explicit_separate_authorization(self):
        with tempfile.TemporaryDirectory() as d:
            r,s,_,_=self.fixture(d,'authored_test_fixture')
            with self.assertRaises(ValueError):choose_rgl(r,s)
            row,_,_,_=choose_rgl(r,s,allow_fixture=True);self.assertEqual(row['source_scope'],'authored_test_fixture')
            fake={**s,'source_scope':'documentary'}
            with self.assertRaises(ValueError):choose_rgl(r,fake,allow_fixture=True)
            # Old strict route must not reinterpret a fixture as a documentary trial.
            r['rows'][0].update(status='candidate_review_required',native_witness={'status':'pass'},frame={})
            old={k:s[k] for k in ('row_id','subject_qid','property','object_qid','scope')};old['format']='sentient.linguistic.private-selection/1'
            with self.assertRaises(ValueError):choose(r,old)
    def test_wrong_pair_or_witness_refused(self):
        with tempfile.TemporaryDirectory() as d:
            r,s,_,_=self.fixture(d)
            for key,val in [('subject_qid','Q3'),('witness_id','rgl-bogus'),('property','P31')]:
                with self.assertRaises(ValueError):choose_rgl(r,{**s,key:val})
    def test_receipt_and_document_drift_refused(self):
        with tempfile.TemporaryDirectory() as d:
            r,s,rp,p=self.fixture(d)
            rp.write_bytes(rp.read_bytes()+b' ')
            with self.assertRaises(ValueError):choose_rgl(r,s)
            r['rgl_receipt']['sha256']=sha(rp);p.write_bytes(p.read_bytes()+b' ')
            with self.assertRaises(ValueError):choose_rgl(r,s)
    def test_summary_and_negative_scope_refused(self):
        with tempfile.TemporaryDirectory() as d:
            r,s,_,_=self.fixture(d)
            r['rows'][0]['rgl_hypotheses'][0]['supported_pairs']=[]
            with self.assertRaises(ValueError):choose_rgl(r,s)
            r['rows'][0]['input']['text']='Jane Austen is not the author of Emma.'
            with self.assertRaises(ValueError):choose_rgl(r,s)
    def test_fixture_locator_cannot_be_documentary(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.txt';p.write_bytes(TEXT.encode())
            row={'text':TEXT,'source':{'path':str(p),'sha256':sha(p),'revision_url':'urn:sentient:qualification:test:authored','source_id':'test','start':0,'end':len(TEXT),'markup':'plain'}}
            with self.assertRaises(ValueError):source_check(row,Path(d))
if __name__=='__main__':unittest.main()
