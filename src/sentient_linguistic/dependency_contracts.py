"""Narrow owner metadata contract and one byte-exact reviewed private Kit delta."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from .contracts import require
KIT_HISTORICAL='e4ad7505cda3461711e2a9c933b367cd0814941ee99d9bbeb69b25404ca4b605'
KIT_REVIEWED='ae6a9ef8b2dbc68089dac0c81a82b7ce47afbc2538831416d029455267fe5b8a'
KIT_REPORT='e3eee98aaddb1810d7d223df5c100f2ce7ef1bad15197cac4d7731cb37f7590b'
# Exact changes reconstructed against the historic Git blob. No regex-based
# relaxation, no equivalence for general code changes, no owner-file rewrite.
KIT_REPLACEMENTS=(
    (b'def write_json(path: Path, obj) -> None:\n',
     b'def write_json(path: Path, obj, *, sync: bool = False) -> None:\n'),
    (b'        f.write("\\n")\n\n\ndef slugify',
     b'        f.write("\\n")\n        if sync:\n            # Windows needs a writable descriptor for os.fsync.\n            f.flush()\n            os.fsync(f.fileno())\n\n\ndef slugify'),
    (b'            write_json(tmp, activation)\n            with tmp.open("rb") as f: os.fsync(f.fileno())\n',
     b'            write_json(tmp, activation, sync=True)\n'),
)
def h(raw):return hashlib.sha256(raw).hexdigest()
def undo_kit_delta(raw):
    result=raw
    for old,new in reversed(KIT_REPLACEMENTS):
        require(result.count(new)==1,'Kit reviewed delta not present exactly once')
        result=result.replace(new,old,1)
    return result
def reviewed_kit_cli(raw,expected):
    if expected!=KIT_HISTORICAL or h(raw)!=KIT_REVIEWED:return False
    try:return h(undo_kit_delta(raw))==expected
    except ValueError:return False
def registry_path_matches(profile,path):
    c=profile.get('registry_contract')
    return isinstance(c,dict) and Path(c.get('path','')).resolve()==Path(path).resolve()
def registry_receipt(profile,path,expected):
    c=profile['registry_contract']
    require(c['format']=='senTient.c0.relevant-bindings/1' and c['historical_sha256']==expected,'C0 registry contract mismatch')
    require(Path(path).is_file() and Path(path).stat().st_size<=16*1024*1024,'C0 registry size/path')
    raw=Path(path).read_bytes()
    d=json.loads(raw.decode('utf-8-sig'))
    if isinstance(d,dict):d=d.get('repositories')
    require(isinstance(d,list),'C0 registry must be an array of repository records')
    required=c['required_repositories']
    require(set(required)=={'Rejean-McCormick/'+k for k in ('EncyKlopedia','SenTient','Skope','diK')},'C0 registry required identities changed')
    rows=[]
    for name,root in sorted(required.items()):
        found=[r for r in d if isinstance(r,dict) and str(r.get('github_repo','')).lower().rstrip('/')==name.lower()]
        actual=found[0].get('local_root') if len(found)==1 else None
        ok=(isinstance(actual,str) and Path(actual).is_absolute() and Path(root).is_absolute() and Path(actual).resolve()==Path(root).resolve())
        rows.append({'identity':name,'expected_root':root,'observed_root':actual,'matching_records':len(found),'match':bool(ok)})
    return {'status':'relevant_bindings_verified' if all(r['match'] for r in rows) else 'relevant_bindings_drift',
            'observed_sha256':h(raw),'historical_sha256':expected,'rows':rows,'full_registry_identical':h(raw)==expected,'registry_used_as_executable_source':False}
