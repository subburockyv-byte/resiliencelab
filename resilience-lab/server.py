import json,os
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
import fabric,threat,grid
from cluster import Cluster
APPS={"fabric":fabric,"threat":threat,"grid":grid}
CLUSTER=None
def raft(u,q):
    global CLUSTER
    if CLUSTER is None: CLUSTER=Cluster(int(os.environ.get('RAFT_PORT',8500)))
    c=CLUSTER
    if u=='/raft/state': return c.state()
    if u=='/raft/route':
        i=c.leader();d=c.call(i) if i is not None else None
        return c.route(d['log'][-1].split(' -> ')[0] if d and d['log'] else 'model-1')
    do,n=q.get('do'),int(q.get('node',0))
    if do=='submit': c.submit()
    elif do=='kill': c.kill(n)
    elif do=='start': c.start(n)
    elif do=='heal': c.split([])
    elif do=='split' and c.leader() is not None: c.split([c.leader(),(c.leader()+1)%5])
    return {}
class H(BaseHTTPRequestHandler):
    def do_GET(s):
        u=urlparse(s.path);q={k:v[0] for k,v in parse_qs(u.query).items()}
        api=u.path=='/api'
        if u.path.startswith('/raft'):
            page=u.path=='/raft'
            body=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'raft.html'),'rb').read() if page else json.dumps(raft(u.path,q)).encode()
            s.send_response(200);s.send_header('Content-Type','text/html; charset=utf-8' if page else 'application/json');s.end_headers();return s.wfile.write(body)
        body=json.dumps(APPS.get(q.get('app'),fabric).run(q)).encode() if api else open(os.path.join(os.path.dirname(__file__),'index.html'),'rb').read()
        s.send_response(200);s.send_header('Content-Type','application/json' if api else 'text/html');s.end_headers();s.wfile.write(body)
    def log_message(s,*a):pass
port=int(os.environ.get('PORT',8000));print(f'Open http://127.0.0.1:{port}')
ThreadingHTTPServer(('127.0.0.1',port),H).serve_forever()
