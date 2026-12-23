"""Run: python -B -m src.sentient_linguistic {analyze,private-cycle} ..."""
import argparse,json,sys
from pathlib import Path
from .engine import analyze
def main():
    ap=argparse.ArgumentParser(description='Strict local deterministic SenTient candidate runtime; no production write.')
    sub=ap.add_subparsers(dest='command',required=True)
    for name in ('analyze','private-cycle'):
        q=sub.add_parser(name)
        for arg in ('profile','input','out'):q.add_argument('--'+arg,type=Path,required=True)
        if name=='analyze':q.add_argument('--strict-only',action='store_true')
        if name=='private-cycle':
            q.add_argument('--selection',type=Path,required=True)
            q.add_argument('--authorize-private-projection',action='store_true',required=True)
            q.add_argument('--authorize-test-fixture',action='store_true')
    a=ap.parse_args()
    if a.command=='analyze':r=analyze(a.input,a.profile,a.out,enable_rgl=not a.strict_only)['summary']
    else:
        from .private_cycle import fresh
        r=fresh(a.input,a.profile,a.selection,a.out,allow_fixture=a.authorize_test_fixture)
    print(json.dumps(r,ensure_ascii=True,sort_keys=True),flush=True)
    return 0 if r['status'] in ('strict_candidates_observed','private_candidate_native_cycle_qualified','private_fixture_native_cycle_qualified') else 2
if __name__=='__main__':
    sys.dont_write_bytecode=True
    raise SystemExit(main())
