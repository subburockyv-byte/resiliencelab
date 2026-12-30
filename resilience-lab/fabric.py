import random,math,hmac,hashlib,heapq,json

def parse(b):
    try:
        d=json.loads(b); assert isinstance(d,dict) and isinstance(d.get('prompt'),str) and len(d['prompt'])<4096; return True
    except (ValueError,AssertionError,RecursionError): return False
def run(q):
    R=random.Random(int(q.get('seed',1)));names=['edge-1','edge-2','edge-3','cloud-1','cloud-2','cloud-3']
    pos=[(80,70),(80,190),(80,310),(480,70),(480,190),(480,310)];E=[(a,b) for a in range(3) for b in range(3,6)]
    lat={e:R.randint(10,60) for e in E}
    key=b'demo-key';sig=lambda n,img:hmac.new(key,(n+img).encode(),hashlib.sha256).hexdigest()
    ok=[hmac.compare_digest(sig(n,'tampered' if q.get('tamper') and i==4 else 'good'),sig(n,'good')) for i,n in enumerate(names)]
    cut={3} if q.get('partition') else set()
    live=[i for i in range(3,6) if ok[i] and i not in cut]
    def sim(smart):
        S=random.Random(7);load={i:0.0 for i in live};cache={i:set() for i in live};out=[];hit=0
        for n in range(600):
            src,prefix=n%3,S.randrange(12)
            cost=lambda i:lat[src,i]+load[i]*8+(0 if prefix in cache[i] else 120)
            i=min(live,key=cost if smart else lambda i:load[i])
            h=prefix in cache[i];hit+=h;out.append(cost(i)+40);cache[i].add(prefix);load[i]+=1
            for j in load: load[j]=max(0,load[j]-.4)
        out.sort();return round(out[int(.99*len(out))]),round(hit/6)
    a,b=sim(True),sim(False)
    bad=sum(not parse(bytes(R.randrange(256) for _ in range(R.randrange(80)))) for _ in range(2000))
    return dict(title='Inference Fabric Simulator',note='Simulated nodes, latency and attestation. No real model or microVM.',
      toggles=[['partition','Partition cloud-1'],['tamper','Tamper cloud-2']],
      metrics={'p99 TTFT (cache-aware)':f'{a[0]} ms','p99 TTFT (least-load)':f'{b[0]} ms','Cache hit rate':f'{a[1]}%','Fuzz inputs rejected':f'{bad}/2000','Lease holder':names[live[0]]},
      nodes=[[*pos[i],'bad' if not ok[i] else 'warn' if i in cut else 'ok',names[i]] for i in range(6)],
      edges=[e for e in E if e[1] in live],bars={'cache-aware p99':a[0],'least-load p99':b[0]},
      log=[f'{names[i]}: '+('attestation FAILED' if not ok[i] else 'partitioned' if i in cut else 'attested') for i in range(6)])
