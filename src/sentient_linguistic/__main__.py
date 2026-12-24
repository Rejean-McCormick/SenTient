"""Run: python -B -m src.sentient_linguistic {analyze,analyze-document,private-cycle,private-paragraph-fixture} ..."""
import argparse,json,sys
from pathlib import Path
from .engine import analyze
def main():
    ap=argparse.ArgumentParser(description='Strict local deterministic SenTient candidate runtime; no production write.')
    sub=ap.add_subparsers(dest='command',required=True)
    for name in ('analyze','analyze-document','private-cycle','private-paragraph-fixture'):
        q=sub.add_parser(name)
        for arg in ('profile','input','out'):q.add_argument('--'+arg,type=Path,required=True)
        if name=='analyze':q.add_argument('--strict-only',action='store_true')
        if name=='private-cycle':
            q.add_argument('--selection',type=Path,required=True)
            q.add_argument('--authorize-private-projection',action='store_true',required=True)
            q.add_argument('--authorize-test-fixture',action='store_true')
        if name=='private-paragraph-fixture':
            q.add_argument('--selection',type=Path,required=True)
            q.add_argument('--authorize-private-paragraph-fixture',action='store_true',required=True)
    a=ap.parse_args()
    if a.command=='analyze':r=analyze(a.input,a.profile,a.out,enable_rgl=not a.strict_only)['summary']
    elif a.command=='analyze-document':
        from .discourse import run_document
        r,_=run_document(a.input,a.profile,a.out)
    elif a.command=='private-paragraph-fixture':
        from .paragraph_cycle import execute_fresh
        r=execute_fresh(a.input,a.profile,a.selection,a.out,authorize=a.authorize_private_paragraph_fixture)
    else:
        from .private_cycle import fresh
        r=fresh(a.input,a.profile,a.selection,a.out,allow_fixture=a.authorize_test_fixture)
    print(json.dumps(r,ensure_ascii=True,sort_keys=True),flush=True)
    return 0 if r['status'] in ('strict_candidates_observed','private_candidate_native_cycle_qualified','private_fixture_native_cycle_qualified','document_discourse_candidates_observed','private_paragraph_fixture_native_cycle_qualified') else 2
if __name__=='__main__':
    sys.dont_write_bytecode=True
    raise SystemExit(main())
