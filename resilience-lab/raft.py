"""One Raft node: elections, log replication, persistence. Usage: raft.py ID BASE_PORT DATA_DIR"""
import tls,json,os,random,sys,threading,time,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
me,base,data=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
peers=[i for i in range(5) if i!=me];path=f'{data}/node{me}.json';lock=threading.RLock()
term,vote,log=0,None,[{'term':0,'cmd':None}]
if os.path.exists(path): term,vote,log=json.load(open(path))
role,commit,blocked,votes,nxt,match='follower',0,set(),set(),{},{}
mine=tls.context(data,f'node{me}')
def timeout(): return time.time()+random.uniform(.6,1.2)
deadline=timeout()
def save():
    with open(path+'.tmp','w') as f: json.dump([term,vote,log],f);f.flush();os.fsync(f.fileno())
    os.replace(path+'.tmp',path)
def follow(t):
    global term,vote,role,deadline
    if t>term: term,vote=t,None;save()
    if role=='leader': deadline=timeout()
    role='follower'
def on_vote(m):
    global vote,deadline
    if m['term']>term: follow(m['term'])
    fresh=(m['last_term'],m['last_index'])>=(log[-1]['term'],len(log)-1)
    ok=m['term']==term and vote in(None,m['from']) and fresh
    if ok: vote=m['from'];save();deadline=timeout()
    return {'term':term,'ok':ok}
def on_append(m):
    global commit,deadline
    if m['term']<term: return {'term':term,'ok':False}
    follow(m['term']);deadline=timeout();p=m['prev']
    if p>=len(log) or log[p]['term']!=m['prev_term']: return {'term':term,'ok':False}
    for k,e in enumerate(m['entries'],p+1):
        if k<len(log) and log[k]['term']!=e['term']: del log[k:]
        if k>=len(log): log.append(e)
    save();commit=max(commit,min(m['commit'],p+len(m['entries'])))
    return {'term':term,'ok':True}
def post(peer,route,body):
    req=urllib.request.Request(f'https://127.0.0.1:{base+peer}/{route}',json.dumps(body).encode())
    return json.load(urllib.request.urlopen(req,timeout=.5,context=mine))
def talk(peer):
    global commit
    while True:
        time.sleep(.08)
        with lock:
            if peer in blocked or role=='follower': continue
            t=term;m={'from':me,'term':t}
            if role=='candidate': kind='vote';m.update(last_index=len(log)-1,last_term=log[-1]['term'])
            else:
                kind='append';p=nxt[peer]-1;m.update(prev=p,prev_term=log[p]['term'],entries=log[p+1:],commit=commit)
        try: r=post(peer,kind,m)
        except OSError: continue
        with lock:
            if r['term']>term: follow(r['term']);continue
            if term!=t: continue
            if kind=='vote' and role=='candidate' and r['ok']:
                votes.add(peer)
                if len(votes)>=3: lead()
            elif kind=='append' and role=='leader':
                if r['ok']:
                    match[peer]=p+len(m['entries']);nxt[peer]=match[peer]+1
                    for n in range(len(log)-1,commit,-1):
                        if log[n]['term']==term and 1+sum(v>=n for v in match.values())>=3: commit=n;break
                else: nxt[peer]=max(1,nxt[peer]-1)
def lead():
    global role
    role='leader'
    for p in peers: nxt[p],match[p]=len(log),0
    log.append({'term':term,'cmd':None});save()
def timer():
    global term,vote,role,votes,deadline
    while True:
        time.sleep(.05)
        with lock:
            if role!='leader' and time.time()>deadline:
                term+=1;vote,role,votes=me,'candidate',{me};save();deadline=timeout()
class H(BaseHTTPRequestHandler):
    def reply(s,d,code=200):
        s.send_response(code);s.end_headers();s.wfile.write(json.dumps(d).encode())
    def do_GET(s):
        with lock: s.reply({'role':role,'term':term,'commit':commit,'blocked':sorted(blocked),'log':[e['cmd'] for e in log[1:commit+1] if e['cmd']],'uncommitted':len(log)-1-commit})
    def do_POST(s):
        global blocked
        m=json.loads(s.rfile.read(int(s.headers['Content-Length'])))
        who=dict(x[0] for x in s.connection.getpeercert()['subject'])['commonName']
        allowed='client' if s.path in('/block','/submit') else f"node{m.get('from')}"
        if who!=allowed: return s.reply({'error':'identity not allowed'},403)
        with lock:
            if s.path=='/block': blocked=set(m['peers']);s.reply({})
            elif s.path=='/submit':
                if role!='leader': return s.reply({'ok':False},409)
                log.append({'term':term,'cmd':m['cmd']});save();s.reply({'ok':True})
            elif m['from'] in blocked: s.reply({},503)
            else: s.reply(on_vote(m) if s.path=='/vote' else on_append(m))
    def log_message(s,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',base+me),H)
server.socket=tls.context(data,f'node{me}',True).wrap_socket(server.socket,server_side=True,do_handshake_on_connect=False)
server.handle_error=lambda *a:None
for p in peers: threading.Thread(target=talk,args=(p,),daemon=True).start()
threading.Thread(target=timer,daemon=True).start()
server.serve_forever()
