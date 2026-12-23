"""Read-only native diK adapter: exact local files, no network or persistent writes."""
import contextlib,io,json,os,runpy,sqlite3,sys,time,urllib.parse,urllib.request
from pathlib import Path

def main():
    req=json.load(sys.stdin);work=Path(req['work']).resolve();allowed={Path(p).resolve() for p in req['allowed']}
    real=sqlite3.connect;opened=[]
    def connect(database,*args,**kwargs):
        raw=os.fspath(database)
        if raw==':memory:':raise ValueError('memory DB disabled for strict resource lookup')
        if raw.startswith('file:'):
            u=urllib.parse.urlsplit(raw);raw=urllib.request.url2pathname(urllib.parse.unquote(u.path))
            if u.netloc:raw='//'+u.netloc+raw
        p=Path(raw).resolve()
        if p not in allowed or any(Path(str(p)+s).exists() for s in ('-wal','-shm','-journal')):raise ValueError('SQLite path/sidecar refused: '+str(p))
        # Do not permit positional connection flags to bypass the explicit URI.
        db=real(p.as_uri()+'?mode=ro&immutable=1',uri=True,timeout=2)
        db.execute('PRAGMA query_only=ON')
        def authorizer(action,a,b,c,d):
            if action in (sqlite3.SQLITE_ATTACH,sqlite3.SQLITE_DETACH):return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        db.set_authorizer(authorizer);opened.append(db);return db
    sqlite3.connect=sqlite3.dbapi2.connect=connect
    def audit(event,args):
        if event.startswith('socket.') or event in ('subprocess.Popen','os.system','os.startfile','os.exec','os.spawn','sqlite3.enable_load_extension','sqlite3.load_extension'):raise PermissionError('native lookup cannot use '+event)
        if event=='open':
            name,mode,flags=args
            if isinstance(name,int):return
            if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
                raise PermissionError('native lookup cannot write files')
        if event in ('os.remove','os.rename','os.rmdir','os.mkdir','os.link','os.symlink','os.chmod','os.truncate','os.utime'):raise PermissionError('native lookup cannot mutate files')
    sys.addaudithook(audit)
    sys.path.insert(0,str(Path(req['repo'])/'src'))
    try:
        if req['route']=='r4':
            from dik.capitalisation_r4 import query
            rows=[]
            for x in req['terms']:
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        result=query(Path(req['dest']),term=x['term'],lang=x['language'],limit=64)
                    rows.append({**x,'response':result})
                except Exception as e:rows.append({**x,'error':str(e)})
            print(json.dumps(rows,ensure_ascii=False))
        elif req['route']=='v6':
            sys.argv=['dik','world','v6-lookup','--collection',req['collection'],'--id',*req['ids'],'--locale','fr','en']
            buf=io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:runpy.run_module('dik.cli',run_name='__main__')
                except SystemExit as e:
                    if e.code not in (0,None):raise
            print(json.dumps(json.loads(buf.getvalue()),ensure_ascii=False))
        else:raise ValueError('unknown route')
    finally:
        for db in opened:db.close()
if __name__=='__main__':main()
