import random,math,hmac,hashlib,heapq,json

def run(q):
    R=random.Random(int(q.get('seed',1)));hosts=['web','api','auth','db','cache','build','admin','backup']
    pos=[(60,180),(170,100),(170,270),(420,100),(300,40),(300,320),(420,260),(540,180)]
    E=[(0,1),(0,2),(1,3),(1,4),(2,6),(2,5),(5,6),(6,3),(3,7),(6,7)]
    bad=R.choice([0,1,2,5])
    ev=[hosts[R.randrange(8)] if R.random()>.25 else hosts[bad] for _ in range(4000)]
    W=64;T=[[0]*W for _ in range(4)];seen=0;found=None;exact={}
    for n,h in enumerate(ev):
        exact[h]=exact.get(h,0)+1;cells=[int(hashlib.sha256(f'{i}{h}'.encode()).hexdigest(),16)%W for i in range(4)]
        for i,c in enumerate(cells):T[i][c]+=1
        est=min(T[i][c] for i,c in enumerate(cells))
        if found is None and n>100 and est/(n+1)>.22: found,seen=h,n+1
    src=hosts.index(found);adj={i:[b if a==i else a for a,b in E if i in(a,b)] for i in range(8)}
    if q.get('contain'): adj={i:([] if i==src else [j for j in v if j!=src]) for i,v in adj.items()}
    rank=[float(i==src) for i in range(8)]
    for _ in range(30): rank=[.25*(i==src)+.75*sum(rank[j]/len(adj[j]) for j in adj[i]) for i in range(8)]
    risk={hosts[i]:round(rank[i]*100,1) for i in range(8)}
    return dict(title='Telemetry Threat Mesh Simulator',note='Synthetic events. No eBPF, AI model or live blocking.',
      toggles=[['contain','Contain source']],
      metrics={'Detected source':found,'Events to detect':seen,'Sketch counters':4*W,'Count error':min(T[i][int(hashlib.sha256(f'{i}{found}'.encode()).hexdigest(),16)%W] for i in range(4))-exact[found],'Hosts at risk':sum(v>3 for k,v in risk.items() if k!=found)-0 if not q.get('contain') else 0},
      nodes=[[*pos[i],'bad' if i==src else 'warn' if risk[h]>8 else 'ok',h] for i,h in enumerate(hosts)],
      edges=[(a,b) for a,b in E if b in adj[a]],bars=risk,
      log=[f'ALERT {found}: event share above 22%',('Contained in simulation' if q.get('contain') else 'Awaiting containment'),'Runbook RB-1: isolate host, rotate credentials, keep logs'])
