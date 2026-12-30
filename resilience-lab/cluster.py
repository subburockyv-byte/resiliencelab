"""Starts, crashes and partitions a five-process Raft cluster."""
import tls,atexit,json,os,subprocess,sys,tempfile,urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
class Cluster:
    def __init__(s,base):
        s.base,s.dir,s.p,s.n=base,tempfile.mkdtemp(),{},0
        tls.make(s.dir);s.ctx=tls.context(s.dir,'client')
        for i in range(5): s.start(i)
        atexit.register(s.stop)
    def start(s,i):
        if i not in s.p: s.p[i]=subprocess.Popen([sys.executable,'-B',f'{HERE}/raft.py',str(i),str(s.base),s.dir])
    def kill(s,i):
        if i in s.p: s.p[i].kill();s.p.pop(i).wait()
    def stop(s):
        for i in list(s.p): s.kill(i)
    def call(s,i,route='',body=None):
        try: return json.load(urllib.request.urlopen(f'https://127.0.0.1:{s.base+i}/{route}',None if body is None else json.dumps(body).encode(),timeout=1,context=s.ctx))
        except OSError: return None
    def state(s): return [s.call(i) if i in s.p else None for i in range(5)]
    def split(s,group):
        for i in range(5): s.call(i,'block',{'peers':[j for j in range(5) if (i in group)!=(j in group)]})
    def leader(s,among=range(5)):
        found=[(d['term'],i) for i,d in enumerate(s.state()) if d and i in among and d['role']=='leader']
        return max(found)[1] if found else None
    def submit(s):
        i=s.leader()
        if i is None: return
        s.n+=1;s.call(i,'submit',{'cmd':f'model-{s.n} -> worker-{s.n%3+1}'})
    def route(s,model):
        i=s.leader()
        d=None if i is None else s.call(i)
        for e in reversed(d['log'] if d else []):
            name,worker=e.split(' -> ')
            if name==model: return {'model':model,'worker':worker,'term':d['term']}
        return {'model':model,'worker':None}
