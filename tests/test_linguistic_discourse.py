"""Logic fixtures, not a native Windows GF qualification."""
import copy,json,tempfile,unittest
from pathlib import Path
from src.sentient_linguistic.discourse import *
from src.sentient_linguistic.rgl_semantics import frames,semantic_ir
from src.sentient_linguistic.rgl_native import ast
from src.sentient_linguistic.rgl_bridge import span_probes

def doc(i,text,lang='en'):
    d={'id':i,'language':lang,'text':text,'source':{'kind':'authored_qualification_fixture','bytes_verified':False}}
    d['segments']=segment(d);return d

def native_author(row,work,author,ref=None):
    # Different tree paths exercise role inversion; simulated native receipt only.
    n1='(UsePron she_Pron)' if ref=='author' else '(UsePN AuthorPN)'
    n2='(UsePron it_Pron)' if ref=='work' else '(UsePN WorkPN)'
    tree='UseCl (TTAnt TPast ASimul) PPos (PredVP '+n1+' (ComplSlash (SlashV2a write_V2) '+n2+'))'
    node=ast(tree);fr=frames(node,{},'.','S',discourse=bool(ref))[0]
    sp=lambda x:{'text':x,'start':row['text'].index(x),'end':row['text'].index(x)+len(x)}
    w={'frame':fr,'subject_span':sp(work),'object_span':sp(author),'tree':tree,'semantic_ir':semantic_ir(node,{},'.','S'),'surface_witness':True,'authority':'none'}
    return {'input_id':row['id'],'language':row['language'],'text':row['text'],'status':'native_rgl_observed','hypotheses':[],
            'analysis':{'source_text':row['text'],'exact_tree_witnesses':[tree] if not ref else [],
                         'role_witnesses':[w] if not ref else [],'discourse_reference_witnesses':[w] if ref else [],'discourse_reference_exact_trees':[tree] if ref else []}}
class DiscourseTests(unittest.TestCase):
    def test_exact_offsets_and_paragraph_boundaries(self):
        d=doc('x','A wrote B.\r\n\r\nShe wrote C.')
        self.assertEqual([s['paragraph'] for s in d['segments']],[1,2])
        for s in d['segments']:self.assertEqual(d['text'][s['start']:s['end']],s['text'])
    def test_native_pronoun_opt_in_only(self):
        t=ast('UseCl (TTAnt TPast ASimul) PPos (PredVP (UsePron she_Pron) (ComplSlash (SlashV2a write_V2) (UsePN WorkPN)))')
        self.assertEqual(frames(t,{},'.','S'),[])
        self.assertEqual(frames(t,{},'.','S',discourse=True)[0]['object_shape'],'discourse_pronoun')
    def test_native_demonstrative_opt_in(self):
        t=ast('UseCl (TTAnt TPast ASimul) PPos (PredVP (DetCN (DetQuant this_Quant NumSg) (UseN novel_N)) (PassAgentVPSlash (SlashV2a write_V2) (UsePN AuthorPN)))')
        v=frames(t,{},'.','S',discourse=True)
        self.assertEqual(v[0]['subject_shape'],'discourse_nominal_reference')
        self.assertEqual(v[0]['properties'],['P50'])
    def test_link_has_two_exact_spans_not_identity(self):
        d=doc('a','Jane Austen wrote Emma. She wrote Pride and Prejudice.')
        n=[native_author(d['segments'][0],'Emma','Jane Austen'),native_author(d['segments'][1],'Pride and Prejudice','She','author')]
        m=compose([d],{'rows':n});lk=m['documents'][0]['reference_links'][0];c=m['contextual_hypotheses'][0]
        self.assertEqual(lk['candidates'][0]['term'],'Jane Austen')
        self.assertIsNone(lk['selected_referent']);self.assertFalse(c['private_projection_eligible'])
        self.assertEqual(c['lookup_frame']['object']['term'],'Jane Austen')
        self.assertEqual(c['original_reference_span']['text'],'She')
        self.assertEqual(c['antecedent_mentions'][0]['text'],'Jane Austen')
        self.assertEqual(lk['candidates'][0]['gender_constraint'],'unverified')
    def test_ambiguity_retained_no_edge_selection(self):
        d=doc('a','Jane Austen wrote Emma. Margaret Mitchell wrote Gone with the Wind. She wrote Pride and Prejudice.')
        n=[native_author(d['segments'][0],'Emma','Jane Austen'),native_author(d['segments'][1],'Gone with the Wind','Margaret Mitchell'),native_author(d['segments'][2],'Pride and Prejudice','She','author')]
        m=compose([d],{'rows':n});lk=m['documents'][0]['reference_links'][0]
        self.assertEqual(lk['status'],'ambiguous_multiple_role_compatible_candidates');self.assertEqual(len(lk['candidates']),2);self.assertIsNone(lk['selected_referent'])
    def test_no_cross_document_or_future_antecedent(self):
        d=doc('a','Jane Austen wrote Emma.');e=doc('b','She wrote Pride and Prejudice. Jane Austen wrote Emma.')
        n=[native_author(d['segments'][0],'Emma','Jane Austen'),native_author(e['segments'][0],'Pride and Prejudice','She','author'),native_author(e['segments'][1],'Emma','Jane Austen')]
        m=compose([d,e],{'rows':n});self.assertFalse(m['documents'][1]['reference_links'][0]['candidates'])
    def test_negative_and_question_do_not_add_mentions(self):
        d=doc('a','Jane Austen wrote Emma. She did not write Emma. Who wrote Emma?')
        n=[native_author(d['segments'][0],'Emma','Jane Austen'),native_author(d['segments'][1],'Emma','She','author')]
        m=compose([d],{'rows':n});self.assertEqual(m['documents'][0]['segments'][1]['status'],'scope_deferred')
        self.assertEqual(m['documents'][0]['segments'][2]['status'],'scope_deferred')
        self.assertFalse(m['contextual_hypotheses'])
    def test_span_and_tree_drift_rejected(self):
        d=doc('a','Jane Austen wrote Emma. She wrote Pride and Prejudice.')
        r=native_author(d['segments'][1],'Pride and Prejudice','She','author')
        r['analysis']['discourse_reference_witnesses'][0]['object_span']['start']=1
        with self.assertRaises(ValueError):compose([d],{'rows':[r]})
    def test_reference_not_opaque_pn(self):
        d=doc('a','She wrote Emma.')
        n=native_author(d['segments'][0],'Emma','She')
        m=compose([d],{'rows':[n]});self.assertFalse(m['documents'][0]['referent_candidates']);self.assertFalse(m['documents'][0]['reference_links'])
    def test_document_span_probes_exclude_reference(self):
        d=doc('x','She wrote Emma.');r=d['segments'][0]
        x,_=span_probes([r],[{'input':r,'native_witness':None}], 'en',document_mode=True)
        self.assertNotIn('She',{t['surface'] for t in x});self.assertIn('Emma',{t['surface'] for t in x})
    def test_no_plural_or_gender_selection(self):
        self.assertFalse(lexical_reference_form(reference_surface('They','en'),'author','en')[0])
        self.assertFalse(lexical_reference_form(reference_surface('She','en'),'work','en')[0])
        self.assertTrue(lexical_reference_form(reference_surface('Il','fr'),'author','fr')[0])
    def test_document_source_fixture_separation_and_exact_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'doc.txt';p.write_bytes(b'A wrote B.')
            i=Path(d)/'input.json';x={'format':DOCUMENT,'documents':[{'id':'a','language':'en','text':'A wrote B.','source':{'path':str(p),'sha256':sha(p),'revision_url':'https://example.invalid/revision'}}]}
            dump(i,x);docs,rs=load_documents(i);self.assertTrue(docs[0]['source']['bytes_verified']);self.assertEqual(len(rs),1)
            x['documents'][0]['qualification_fixture']=True;dump(i,x)
            with self.assertRaises(ValueError):load_documents(i)
    def test_context_budget_preserves_alternatives(self):
        d=doc('a','Jane Austen wrote Emma. Margaret Mitchell wrote Gone with the Wind. She wrote Pride and Prejudice.')
        n=[native_author(d['segments'][0],'Emma','Jane Austen'),native_author(d['segments'][1],'Gone with the Wind','Margaret Mitchell'),native_author(d['segments'][2],'Pride and Prejudice','She','author')]
        m=compose([d],{'rows':n},max_contexts=1);self.assertEqual(len(m['documents'][0]['reference_links'][0]['candidates']),2);self.assertEqual(len(m['contextual_hypotheses']),1)
    def test_window_no_unbounded_historical_reference(self):
        d=doc('a','Jane Austen wrote Emma. A. B. She wrote Pride and Prejudice.')
        n=[native_author(d['segments'][0],'Emma','Jane Austen'),native_author(d['segments'][3],'Pride and Prejudice','She','author')]
        m=compose([d],{'rows':n},window=2);self.assertFalse(m['documents'][0]['reference_links'][0]['candidates'])
    def test_identity_continuity_retains_competing_ids(self):
        c={'antecedent_role_slot':'object','antecedent_identity_candidates':[{'qid':'Q42'},{'qid':'Q45'}],'relations':[{'supported_pairs':[{'subject_qid':'Q99','object_qid':'Q42'},{'subject_qid':'Q99','object_qid':'Q43'}]}]}
        got=annotate_continuity(c)
        self.assertEqual(got['shared_candidate_qids'],['Q42']);self.assertEqual(got['other_candidate_qids'],['Q43'])
        self.assertFalse(got['identity_selected']);self.assertEqual(len(c['relations'][0]['supported_pairs']),2)
    def test_identity_candidates_from_older_mentions_not_promoted(self):
        d=doc('a','Jane Austen wrote Emma. A. Jane Austen wrote Emma. She wrote Pride and Prejudice.')
        a1=native_author(d['segments'][0],'Emma','Jane Austen');a2=native_author(d['segments'][2],'Emma','Jane Austen')
        sp=a1['analysis']['role_witnesses'][0]['object_span']
        a1['hypotheses']=[{'witness_id':'old','frame':{'properties':['P50'],'object':{'term':'Jane Austen','start':sp['start'],'end':sp['end']},'subject':{'term':'Emma','start':18,'end':22}},'relations':[{'supported_pairs':[{'authority':'none','observed_compact_edge':True,'object_qid':'Q42','subject_qid':'Q99','property':'P50','object_evidence':{},'subject_evidence':{}}]}]}]
        # The old name observation is outside the one-sentence memory window.
        r=native_author(d['segments'][3],'Pride and Prejudice','She','author')
        m=compose([d],{'rows':[a1,a2,r]},window=1)
        c=m['contextual_hypotheses'][0];self.assertEqual(c['antecedent_identity_candidates'],[])
    def test_context_ground_uses_owner_norm_and_real_readonly_index(self):
        import sqlite3
        from unittest.mock import patch
        from src.sentient_linguistic import discourse as mod
        d=doc('a','Jane Austen wrote Emma. She wrote Pride and Prejudice.')
        m=compose([d],{'rows':[native_author(d['segments'][0],'Emma','Jane Austen'),native_author(d['segments'][1],'Pride and Prejudice','She','author')]})
        m['contextual_hypotheses'][0]['antecedent_identity_candidates']=[{'qid':'Q2'}]
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'test.sqlite';n=root/'db.py'
            n.write_text("def _norm(text):\n    return text.strip().casefold()\n",encoding='utf8')
            with contextlib.closing(sqlite3.connect(p)) as db:
                db.executescript("CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT); CREATE TABLE entity(id INTEGER PRIMARY KEY,wid TEXT UNIQUE,label_fr TEXT,label_en TEXT,label_mul TEXT,description_fr TEXT,description_en TEXT); CREATE TABLE name(entity_id INTEGER,lang TEXT,name_kind INTEGER,value TEXT,norm TEXT); CREATE INDEX idx_name_norm ON name(norm,lang); CREATE TABLE entity_edge(subject_id INTEGER,property_id INTEGER,target_id INTEGER,PRIMARY KEY(subject_id,property_id,target_id)) WITHOUT ROWID; CREATE INDEX idx_edge_target ON entity_edge(target_id,property_id,subject_id);")
                db.executemany('INSERT INTO meta VALUES(?,?)',[('complete','1'),('processed_entities','2'),('schema_version','test')])
                db.executemany('INSERT INTO entity VALUES(?,?,?,?,?,?,?)',[(1,'Q1',None,'Pride and Prejudice',None,None,None),(2,'Q2',None,'Jane Austen',None,None,None)])
                db.executemany('INSERT INTO name VALUES(?,?,?,?,?)',[(1,'en',0,'Pride and Prejudice','pride and prejudice'),(2,'en',0,'Jane Austen','jane austen')])
                db.execute('INSERT INTO entity_edge VALUES(1,50,2)');db.commit()
            old=sha(p)
            profile={'normalizer':str(n),'compact':{'path':str(p),'meta':{'complete':'1','processed_entities':'2','schema_version':'test'}},'property_keys':{'P50':50}}
            with patch.object(mod,'federate',return_value=({},{})),patch.object(mod,'v6',return_value={'status':'fixture_only','observations':[]}):
                ground(m,profile,root)
            c=m['contextual_hypotheses'][0]
            self.assertEqual(c['status'],'contextual_supported_candidates')
            self.assertEqual(c['continuity']['shared_candidate_qids'],['Q2'])
            self.assertIsNone(m['documents'][0]['reference_links'][0]['selected_referent'])
            self.assertEqual(sha(p),old)
