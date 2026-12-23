import json,tempfile,unittest
from pathlib import Path
from src.sentient_linguistic.dependency_contracts import registry_receipt,undo_kit_delta,reviewed_kit_cli,KIT_REPLACEMENTS,KIT_HISTORICAL
from src.sentient_linguistic.resources import check_source
from src.sentient_linguistic.contracts import sha
class RegistryTests(unittest.TestCase):
    def fixture(self,root):
        p=root/'repositories.json'
        names=['SenTient','Skope','diK','EncyKlopedia']
        required={'Rejean-McCormick/'+n:str(root/n) for n in names}
        rows=[{'github_repo':k,'local_root':v} for k,v in required.items()]
        p.write_text(json.dumps(rows),encoding='utf8');old=sha(p)
        profile={'registry_contract':{'format':'senTient.c0.relevant-bindings/1','path':str(p),'historical_sha256':old,'required_repositories':required}}
        return p,old,profile,rows
    def test_unrelated_registry_changes_not_runtime_drift(self):
        with tempfile.TemporaryDirectory() as d:
            p,old,profile,rows=self.fixture(Path(d))
            rows[0]['description']='changed metadata'
            rows.append({'github_repo':'Other/Unrelated','local_root':str(Path(d)/'unrelated')})
            p.write_text(json.dumps({'repositories':rows}),encoding='utf8')
            self.assertNotEqual(sha(p),old)
            self.assertTrue(check_source(profile,str(p),old))
            self.assertFalse(registry_receipt(profile,p,old)['full_registry_identical'])
    def test_root_change_or_duplicate_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p,old,profile,rows=self.fixture(Path(d))
            p.write_text(json.dumps(rows+[rows[0]]),encoding='utf8')
            self.assertFalse(check_source(profile,str(p),old))
            rows[0]['local_root']=str(Path(d)/'replacement')
            p.write_text(json.dumps(rows),encoding='utf8')
            self.assertFalse(check_source(profile,str(p),old))
    def test_missing_binding_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p,old,profile,rows=self.fixture(Path(d));p.write_text(json.dumps(rows[:-1]),encoding='utf8')
            self.assertFalse(check_source(profile,str(p),old))
class KitDeltaTests(unittest.TestCase):
    def test_inverse_change_only_exact(self):
        old=b'\n'.join(x[0] for x in KIT_REPLACEMENTS)
        new=b'\n'.join(x[1] for x in KIT_REPLACEMENTS)
        self.assertEqual(undo_kit_delta(new),old)
        self.assertFalse(reviewed_kit_cli(new,KIT_HISTORICAL)) # tiny fixture is not the reviewed full file
        with self.assertRaises(ValueError):undo_kit_delta(new+KIT_REPLACEMENTS[0][1])
        with self.assertRaises(ValueError):undo_kit_delta(old)
if __name__=='__main__':unittest.main()
