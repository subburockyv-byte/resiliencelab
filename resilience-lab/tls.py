"""Demo certificate authority and mutual-TLS contexts (needs the openssl command)."""
import ssl,subprocess
def make(d):
    def run(*a): subprocess.run(['openssl',*a],cwd=d,check=True,capture_output=True)
    run('req','-x509','-newkey','rsa:2048','-nodes','-days','2','-subj','/CN=demo-ca','-keyout','ca.key','-out','ca.pem','-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign')
    with open(d+'/ext','w') as f: f.write('subjectAltName=IP:127.0.0.1\nbasicConstraints=CA:FALSE\nauthorityKeyIdentifier=keyid\n')
    for n in ['node0','node1','node2','node3','node4','client']:
        run('req','-newkey','rsa:2048','-nodes','-subj','/CN='+n,'-keyout',n+'.key','-out',n+'.csr')
        run('x509','-req','-in',n+'.csr','-CA','ca.pem','-CAkey','ca.key','-CAcreateserial','-days','2','-extfile','ext','-out',n+'.pem')
def context(d,name,server=False):
    c=ssl.create_default_context(ssl.Purpose.CLIENT_AUTH if server else ssl.Purpose.SERVER_AUTH,cafile=d+'/ca.pem')
    c.load_cert_chain(f'{d}/{name}.pem',f'{d}/{name}.key')
    if server: c.verify_mode=ssl.CERT_REQUIRED
    return c
