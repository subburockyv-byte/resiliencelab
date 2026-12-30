import random,math,hmac,hashlib,heapq,json

def run(q):
    seed=int(q.get('seed',1));N=24
    E=[(i,i+1) for i in range(N) if i%6<5]+[(i,i+6) for i in range(18)]
    def cascade(s,shed):
        R=random.Random(s);load=[R.uniform(40,70) for _ in range(N)];cap=[l*R.uniform(1.15,1.7) for l in load]
        if shed: load=[l*.85 for l in load]
        dead=set();todo=[R.randrange(N)];steps=0
        while todo:
            steps+=1
            for i in todo:
                dead.add(i)
                nb=[b if a==i else a for a,b in E if i in(a,b)];nb=[j for j in nb if j not in dead and j not in todo]
                for j in nb: load[j]+=load[i]/len(nb)*.8
            todo=[i for i in range(N) if i not in dead and load[i]>cap[i]]
        return dead,steps
    key=b'demo-key';sign=lambda c:hmac.new(key,c,hashlib.sha256).hexdigest()
    cmd=b'shed:15';tag=sign(cmd)
    if q.get('attack'): cmd=b'shed:99'
    accepted=hmac.compare_digest(sign(cmd),tag)
    shed=bool(q.get('shed')) and accepted
    dead,steps=cascade(seed,shed)
    mc=lambda s:round(sum(len(cascade(i,s)[0]) for i in range(300))/300,1)
    a,b=mc(False),mc(True)
    return dict(title='Grid Cascade Digital Twin',note='Toy load-redistribution model, not a power-flow solver. No vision model or LLM.',
      toggles=[['shed','Shed 15% load'],['attack','Tamper with command']],
      metrics={'Failed substations':f'{len(dead)}/{N}','Cascade rounds':steps,'Command':'accepted' if accepted else 'REJECTED','Replay identical':cascade(seed,shed)==(dead,steps)},
      nodes=[[60+i%6*96,40+i//6*90,'bad' if i in dead else 'ok',f'S{i+1}'] for i in range(N)],edges=E,
      bars={'No action: mean failures':a,'Shedding: mean failures':b},
      log=['Rule-based advisor: '+(f'shedding cuts mean failures by {round(a-b,1)}' if a-b>1 else 'benefit unclear, ask an operator'),'300 Monte Carlo runs per policy'])
