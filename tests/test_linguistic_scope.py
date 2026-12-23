import tempfile,unittest
from pathlib import Path
from src.sentient_linguistic.contracts import sha,dump
from src.sentient_linguistic.resources import verify,source_scope,checkout_equivalence,sha_bytes
from src.sentient_linguistic.private_cycle import execute

def fixture(root):
    root=Path(root)
    def f(rel,data=b'pass\n'):
        p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return p
    dik=f('dik/src/dik/__init__.py');normal=f('skope/db.py')
    kit=f('kit/tools/kristal.py');core=f('kit/tools/kristal_v11_core.py')
    kr=f('kr/kristalizer/__init__.py');sa=f('sem/src/semantik_architect/__init__.py')
    fw=f('fw/contract.json',b'{}');ark=f('ark/catalogue.json',b'{}')
    db=f('data/compact.sqlite',b'fixture');vd=f('data/v6.sqlite',b'fixture');gf=f('gf.exe',b'fixture')
    pins={str(p):sha(p) for p in (dik,normal,kit,core,kr,sa,fw,ark)}
    profile={'format':'sentient.linguistic.local-profile/1','lock_scope_contract':'analysis_plus_private/1','private_configuration_ready':True,
        'source_sha256':pins,'checkout_equivalent_sha256':{},'property_keys':{'P31':31,'P279':279,'P37':37,'P50':50},
        'sqlite_stat':{str(p):[p.stat().st_size,p.stat().st_mtime_ns] for p in (db,vd)},'gf':{'path':str(gf),'sha256':sha(gf)},'dik_repo':str(root/'dik'),'compact':{'path':str(db)},'normalizer':str(normal),'dik_sqlite':[str(vd)],
        'native':{k:str(root/v) for k,v in {'kit_repo':'kit','kristalizer_repo':'kr','semantik_repo':'sem','framework':'fw','arketype':'ark'}.items()},'protected_roots':[str(root/'data')]}
    return profile,kit,core,normal,dik
class ScopeTests(unittest.TestCase):
    def test_native_drift_does_not_execute_or_block_analysis(self):
        with tempfile.TemporaryDirectory() as d:
            p,kit,_,_,_=fixture(d)
            kit.write_bytes(b'raise RuntimeError("must not execute")\n')
            self.assertEqual(source_scope(p,str(kit)),'private')
            self.assertTrue(verify(p,scope='analysis'))
            with self.assertRaisesRegex(ValueError,'locked source drift'):verify(p,scope='private')
            profile=Path(d)/'profile.json';dump(profile,p);out=Path(d)/'private_output'
            with self.assertRaisesRegex(ValueError,'locked source drift'):
                execute({'profile_sha256':sha(profile)},profile,{},out)
            self.assertFalse(out.exists())
    def test_analysis_drift_blocks_both(self):
        with tempfile.TemporaryDirectory() as d:
            p,_,_,normal,_=fixture(d);normal.write_bytes(b'changed')
            for scope in ('analysis','private'):
                with self.assertRaisesRegex(ValueError,'locked source drift'):verify(p,scope=scope)
    def test_kit_exact_newline_equivalence_and_frozen_observed_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p,kit,core,_,_=fixture(d);expected=p['source_sha256'][str(kit)]
            raw=b'pass\r\n';kit.write_bytes(raw)
            mode=checkout_equivalence(raw,expected)
            self.assertEqual(mode,'CRLF_to_LF_exact_historical_bytes')
            p['checkout_equivalent_sha256'][str(kit)]={'historical_sha256':expected,'observed_sha256':sha(kit),'mode':mode}
            self.assertTrue(verify(p,scope='private'))
            self.assertEqual(p['source_sha256'][str(kit)],expected)
            core.write_bytes(raw)
            # Even a fabricated entry for another source is refused.
            p['checkout_equivalent_sha256'][str(core)]=p['checkout_equivalent_sha256'][str(kit)]
            with self.assertRaises(ValueError):verify(p,scope='private')
    def test_no_bom_or_semantic_changes_accepted(self):
        expected=sha_bytes(b'pass\n')
        self.assertIsNone(checkout_equivalence(b'\xef\xbb\xbfpass\n',expected))
        self.assertIsNone(checkout_equivalence(b'pass # changed\n',expected))
    def test_private_unready_and_legacy_scope(self):
        with tempfile.TemporaryDirectory() as d:
            p,kit,_,_,_=fixture(d);p['private_configuration_ready']=False
            self.assertTrue(verify(p,scope='analysis'))
            with self.assertRaisesRegex(ValueError,'configuration'):verify(p,scope='private')
            p.pop('lock_scope_contract');kit.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'locked source drift'):verify(p)
if __name__=='__main__':unittest.main()
