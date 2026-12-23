import contextlib,sqlite3,tempfile,unittest
from pathlib import Path
from src.sentient_linguistic.resources import readonly,Indexed,stamp
from src.sentient_linguistic.federation import federate,r4_candidates
from src.sentient_linguistic.contracts import sha
from src.sentient_linguistic.syntax import frame
class FederatedTests(unittest.TestCase):
    def fixture(self,path):
        with contextlib.closing(sqlite3.connect(path)) as db:
            db.executescript('CREATE TABLE entity(id INTEGER PRIMARY KEY,wid TEXT UNIQUE,label_fr TEXT,label_en TEXT,label_mul TEXT,description_fr TEXT,description_en TEXT); CREATE TABLE name(entity_id INTEGER,lang TEXT,name_kind INTEGER,value TEXT,norm TEXT); CREATE INDEX idx_name_norm ON name(norm,entity_id,lang); CREATE TABLE entity_edge(subject_id INTEGER,property_id INTEGER,target_id INTEGER,PRIMARY KEY(subject_id,property_id,target_id)) WITHOUT ROWID; CREATE INDEX idx_edge_target ON entity_edge(target_id,property_id,subject_id);')
            db.executemany('INSERT INTO entity VALUES(?,?,?,?,?,?,?)',[(1,'Q1',None,'Emma',None,None,None),(2,'Q2',None,None,'Jane Austen',None,None),(3,'Q3',None,'Jane Austen',None,None,None),(4,'Q4',None,None,None,None,None),(5,'Q5',None,None,None,None,None)])
            db.executemany('INSERT INTO name VALUES(?,?,?,?,?)',[(1,'en',0,'Emma','emma'),(3,'en',0,'Jane Austen','jane austen')])
            db.executemany('INSERT INTO entity_edge VALUES(?,?,?)',[(1,50,2),(1,50,4)]);db.commit()
    def test_neutral_and_sense_edges_require_actual_relation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.sqlite';self.fixture(p);h=sha(p)
            extra={('Jane Austen','en'):[{'qid':q,'term':'Jane Austen','locale':'en','route':'wikidata_lexeme_possible_sense_not_equivalence'} for q in ['Q4','Q5']]}
            with contextlib.closing(readonly(p)) as db:
                ix=Indexed(db,str.casefold,{'P50':50},lexical_candidates=extra)
                f,_=frame({'language':'en','text':'Jane Austen wrote Emma.'})
                r=ix.join(f)[0];by={x['object_qid']:x for x in r['supported_pairs']}
                self.assertEqual(set(by),{'Q2','Q4'})
                self.assertEqual(by['Q2']['object_evidence']['locale'],'mul')
                self.assertTrue(by['Q2']['object_evidence']['language_neutral'])
                self.assertEqual(by['Q4']['object_evidence']['route'],'wikidata_lexeme_possible_sense_not_equivalence')
                self.assertFalse(r['global_uniqueness_established'])
            self.assertEqual(h,sha(p))
    def test_optional_stamp_drift(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.sqlite';self.fixture(p)
            c,r=federate({'federated_lexical':{'routes':{'v57_en':{'path':str(p),'stamp':[0,0]}}}},[('Emma','en')],Path(d))
            self.assertFalse(c);self.assertEqual(r['routes']['v57_en']['status'],'deferred')
    def test_r4_preserves_rank_scope_and_exact_text(self):
        response={'source_sha1':'id','publication_authorized':False,'semantic_equivalence_approved':False,'canonical_mutation':False,'lexical_matches':{'rows':[{'locale':'en','value':'Emma','kind':'lemma','lid':'L1'}],'truncated':False},'possible_sense_links':{'rows':[{'lid':'L1','sid':'L1-S1','canonical_qid':'Q1','original_qid':'Q1','state':'EXPLICIT_CANONICAL_CANDIDATE','rank':'normal'},{'lid':'L1','sid':'L1-S2','canonical_qid':'Q2','original_qid':'Q2','state':'EXPLICIT_CANONICAL_CANDIDATE','rank':'deprecated'}],'truncated':False}}
        self.assertEqual([r['qid'] for r in r4_candidates(response,'en','Emma','id')[0]],['Q1'])
        with self.assertRaises(ValueError):r4_candidates(response,'fr','Emma','id')
        response['publication_authorized']=True
        with self.assertRaises(ValueError):r4_candidates(response,'en','Emma','id')
if __name__=='__main__':unittest.main()
