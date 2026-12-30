import json,ssl,time,urllib.request,urllib.error
from cluster import Cluster
import tls
c=Cluster(8700)
for _ in range(200):
    if c.leader() is not None: break
    time.sleep(.05)
def code(ctx,route,body):
    try: urllib.request.urlopen(f'https://127.0.0.1:8700/{route}',json.dumps(body).encode(),timeout=2,context=ctx);return 200
    except urllib.error.HTTPError as e: return e.code
    except OSError: return 'refused'
assert code(ssl.create_default_context(cafile=c.dir+'/ca.pem'),'submit',{'cmd':'x'})=='refused';print('PASS no certificate is refused')
assert code(tls.context(c.dir,'node1'),'submit',{'cmd':'x'})==403;print('PASS a node cannot act as client')
assert code(tls.context(c.dir,'node1'),'vote',{'from':2,'term':999})==403;print('PASS a node cannot impersonate another')
c.submit()
for _ in range(100):
    r=c.route('model-1')
    if r['worker']: break
    time.sleep(.05)
assert r['worker']=='worker-2';print('PASS router reads committed placement')
c.stop()
