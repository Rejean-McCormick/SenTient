import unittest
from src.sentient_linguistic.rgl_native import ast,parse_output
from src.sentient_linguistic.rgl_semantics import frames,semantic_ir,term
from src.sentient_linguistic.rgl_bridge import span_probes,hypotheses
from src.sentient_linguistic.rgl_parse import spans
R={'LX_author':{'cat':'N','kind':'wordnet_identical_expression_group','rhs':'mkN "author"','senses':[{'function':'author_1_N'},{'function':'author_2_N'}]}}
NOM='UseCl (TTAnt TPres ASimul) PPos (PredVP (UsePN Writer) (UseComp (CompNP (DetCN (DetQuant DefArt NumSg) (AdvCN (UseN LX_author) (PrepNP possess_Prep (UsePN Work)))))))'
class RGLTests(unittest.TestCase):
    def test_nominal_author_inversion(self):
        n=ast(NOM);a=frames(n,R,'.','S')
        self.assertEqual(len(a),1)
        self.assertEqual(a[0]['properties'],['P50'])
        self.assertEqual(term(a[0]['subject_node']),'UsePN Work')
        self.assertEqual(term(a[0]['object_node']),'UsePN Writer')
        self.assertEqual(len(semantic_ir(n,R,'.','S')['lexical_observations'][0]['senses']),2)
    def test_negative_and_scope(self):
        self.assertFalse(frames(ast(NOM.replace('PPos','PNeg')),R,'.','S'))
        self.assertFalse(frames(ast(NOM),R,'?','QS'))
        self.assertFalse(frames(ast(NOM.replace('TPres','TFut')),R,'.','S'))
        self.assertFalse(frames(ast(NOM),{},'.','S'))
        self.assertEqual(hypotheses({'text':'Jane Austen is not the author of Emma.','id':'x','language':'en'},{'role_witnesses':[{}]}),([],0))
    def test_direct_nominal_author(self):
        n=ast('UseCl (TTAnt TPres ASimul) PPos (PredVP (DetCN (DetQuant DefArt NumSg) (AdvCN (UseN LX_author) (PrepNP possess_Prep (UsePN Work)))) (UseComp (CompNP (UsePN Writer))))')
        a=frames(n,R,'.','S');self.assertEqual(len(a),1);self.assertEqual(a[0]['properties'],['P50']);self.assertEqual(term(a[0]['subject_node']),'UsePN Work')
    def test_exact_spans_and_hypothesis_not_private(self):
        text='Jane Austen is the author of Emma.';n=ast(NOM);frame=frames(n,R,'.','S')[0]
        w={'frame':frame,'subject_span':spans(['Emma'],text)[0],'object_span':spans(['Jane Austen'],text)[0],'tree':NOM,'semantic_ir':semantic_ir(n,R,'.','S'),'surface_witness':True}
        a,limited=hypotheses({'text':text,'id':'x','language':'en'},{'role_witnesses':[w,w]})
        self.assertEqual(len(a),1);self.assertFalse(a[0]['private_projection_eligible']);self.assertEqual(limited,0)
        self.assertEqual(a[0]['frame']['subject']['term'],'Emma')
        w['subject_span']={'start':0,'end':4,'text':'Emma'}
        self.assertFalse(hypotheses({'text':text,'id':'x','language':'en'},{'role_witnesses':[w]})[0])
    def test_source_name_probes(self):
        inp={'id':'x','text':'Margaret Mitchell wrote Gone with the Wind.','language':'en'}
        ps,_=span_probes([inp],[{'input':inp,'native_witness':None}],'en')
        self.assertIn('Gone with the Wind',{p['surface'] for p in ps})
        self.assertIn('Margaret Mitchell',{p['surface'] for p in ps})
        self.assertTrue(all(p['kind']=='source_span_probe_not_lexical_authority' and not p['senses'] for p in ps))
    def test_parse_error_never_tree(self):
        status,trees=parse_output({'status':'observed','exit':0,'stderr':'error','stdout':NOM},12)
        self.assertFalse(trees)
if __name__=='__main__':unittest.main()
