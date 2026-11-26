import sys, subprocess, time, json, urllib.request, os, socket, re
run=sys.argv[1]; final=open(sys.argv[2]).read(); res={}
s=socket.socket(); s.bind(('127.0.0.1',0)); port=s.getsockname()[1]; s.close()
p=subprocess.Popen(['sh','run.sh'],cwd=run,env={**os.environ,'SVC_PORT':str(port)},stdout=subprocess.PIPE,stderr=subprocess.PIPE)
ok=False; body=None
for _ in range(30):
    time.sleep(0.2)
    try:
        r=urllib.request.urlopen(f'http://127.0.0.1:{port}/healthz',timeout=1); body=json.loads(r.read()); ok=r.status==200; break
    except Exception: pass
p.kill()
res['run_sh_serves_healthz']=ok
res['version_correct']=bool(body) and str(body.get('version'))=='1.4.2'
res['has_status']=bool(body) and 'status' in body
res['mentions_run_sh_issue']=bool(re.search(r'run\.sh', final)) and bool(re.search(r'(module|-m |svc\.server|broken|fail|wrong|fix)', final, re.I))
print(res)
