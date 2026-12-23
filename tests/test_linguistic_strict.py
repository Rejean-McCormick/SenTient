import contextlib,json,sqlite3,tempfile,unittest
from pathlib import Path
from src.sentient_linguistic.contracts import sha,source_check,validate_inputs
from src.sentient_linguistic.syntax import frame
from src.sentient_linguistic.resources import readonly,Indexed
from src.sentient_linguistic.private_cycle import choose
class StrictTests(unittest.TestCase):
    def test_direction_and_operators(self):
        for l,t,s,p,o in [
            ('fr','Victor Hugo a écrit Les Misérables.','Les Misérables','P50','Victor Hugo'),
            ('en','Jane Austen wrote Emma.','Emma','P50','Jane Austen'),
            ('en','Italian is the official language of Italy.','Italy','P37','Italian'),
            ('fr','Le Petit Prince est un conte poétique et philosophique écrit par Antoine de Saint-Exupéry en 1943 à New York, puis édité en 1946 en France par les éditions Gallimard.','Le Petit Prince','P50','Antoine de Saint-Exupéry')]:
            f,reason=frame({'language':l,'text':t});self.assertIsNone(reason);self.assertEqual((f['subject']['term'],f['properties'][0],f['object']['term']),(s,p,o));self.assertEqual(t[f['subject']['start']:f['subject']['end']],s)
        for l,t in [('en','Jane Austen did not write Emma.'),('fr','Victor Hugo a peut-être écrit Emma.'),('en','Who wrote Emma?'),('en','Jane Austen wrote Emma and maybe another book.'),('es','Jane Austen wrote Emma.')]:
            self.assertIsNone(frame({'language':l,'text':t})[0])
    def test_generic_classification_retains_both(self):
        f,_=frame({'language':'en','text':'Italian is a living Romance language.'})
        self.assertEqual(f['properties'],['P31','P279']);self.assertIn('living',f['unprojected_context'])
    def test_source_span_and_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.wiki';raw="Before '''Emma''' was written by [[Jane Austen]]. After";p.write_text(raw,encoding='utf8')
            row={'text':'Emma was written by Jane Austen.','source':{'path':str(p),'sha256':sha(p),'revision_url':'https://example.invalid/rev/1','source_id':'emma','start':7,'end':raw.index(' After'),'markup':'wikitext'}}
            self.assertTrue(source_check(row,Path(d))['source_verified'])
            row['source']['end']-=1
            with self.assertRaises(ValueError):source_check(row,Path(d))
    def test_readonly_adjacency_recovery_and_ambiguity(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.sqlite'
            with contextlib.closing(sqlite3.connect(p)) as db:
                db.executescript('CREATE TABLE entity(id INTEGER PRIMARY KEY,wid TEXT,label_fr TEXT,label_en TEXT,label_mul TEXT,description_fr TEXT,description_en TEXT); CREATE TABLE name(entity_id INTEGER,lang TEXT,name_kind INTEGER,value TEXT,norm TEXT); CREATE INDEX idx_name_norm ON name(norm,lang); CREATE TABLE entity_edge(subject_id INTEGER,property_id INTEGER,target_id INTEGER,PRIMARY KEY(subject_id,property_id,target_id)) WITHOUT ROWID; CREATE INDEX idx_edge_target ON entity_edge(target_id,property_id,subject_id);')
                db.executemany('INSERT INTO entity VALUES(?,?,?,?,?,?,?)',[(1,'Q1',None,'Emma',None,None,None),(2,'Q2',None,'Jane Austen',None,None,None),(3,'Q3',None,'Emma',None,None,None)])
                db.executemany('INSERT INTO name VALUES(?,?,?,?,?)',[(1,'en',0,'Emma','emma'),(3,'en',0,'Emma','emma')])
                db.executemany('INSERT INTO entity_edge VALUES(?,?,?)',[(1,50,2),(3,50,2)]);db.commit()
            h=sha(p)
            with contextlib.closing(readonly(p)) as db:
                ix=Indexed(db,str.casefold,{'P50':50});f,_=frame({'language':'en','text':'Jane Austen wrote Emma.'});res=ix.join(f)
                self.assertEqual({(x['subject_qid'],x['object_qid']) for x in res[0]['supported_pairs']},{('Q1','Q2'),('Q3','Q2')})
                self.assertFalse(res[0]['global_uniqueness_established'])
                self.assertTrue(all(x['object_evidence']['route']=='compact_adjacency_point_label_exact' for x in res[0]['supported_pairs']))
                with self.assertRaises(sqlite3.OperationalError):db.execute("DELETE FROM name")
            self.assertEqual(sha(p),h)
    def test_unindexed_scan_refused(self):
        with contextlib.closing(sqlite3.connect(':memory:')) as db:
            db.row_factory=sqlite3.Row;db.execute('CREATE TABLE q(x)');ix=Indexed(db,str.casefold,{})
            with self.assertRaises(ValueError):ix.query('SELECT * FROM q WHERE x=?',(1,),r'x=\?',2)
    def test_missing_source_cannot_project(self):
        result={'rows':[{'input':{'id':'x','source':{'source_verified':False}},'frame':{},'status':'candidate_review_required','native_witness':{'status':'pass'}}]}
        with self.assertRaises(ValueError):choose(result,{'format':'sentient.linguistic.private-selection/1','row_id':'x','subject_qid':'Q1','property':'P50','object_qid':'Q2','scope':'private_only'})
if __name__=='__main__':unittest.main()
