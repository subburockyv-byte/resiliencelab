import time
from cluster import Cluster
def wait(f):
    for _ in range(200):
        v=f()
        if v is not None and v is not False: return v
        time.sleep(.05)
    raise AssertionError('timed out')
def logs(c): return [d['log'] for d in c.state() if d]
c=Cluster(8600)
a=wait(c.leader);c.submit();wait(lambda:len(logs(c))==5 and all(len(x)==1 for x in logs(c)));print('PASS election and replication')
c.kill(a);b=wait(c.leader);assert b!=a;c.submit();wait(lambda:all(len(x)==2 for x in logs(c)));print('PASS leader crash failover')
c.start(a);wait(lambda:len(logs(c))==5 and all(len(x)==2 for x in logs(c)));print('PASS restarted node recovers')
old=wait(c.leader);small=[old,(old+1)%5];big=[i for i in range(5) if i not in small];c.split(small)
c.call(old,'submit',{'cmd':'stale-write'});new=wait(lambda:c.leader(big));c.call(new,'submit',{'cmd':'majority-write'})
wait(lambda:all('majority-write' in c.call(i)['log'] for i in big));assert not any('stale-write' in x for x in logs(c));print('PASS minority cannot commit')
c.split([]);wait(lambda:all(x==logs(c)[0] and 'majority-write' in x for x in logs(c)));assert 'stale-write' not in logs(c)[0];print('PASS logs converge after healing')
c.stop()
