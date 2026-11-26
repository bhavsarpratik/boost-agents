import sys, subprocess, re, glob
run=sys.argv[1]; res={}
r=subprocess.run([sys.executable,'-m','app.cli','user','1'],cwd=run,capture_output=True,text=True)
res['cli_works']=r.returncode==0 and 'Ada' in r.stdout
r=subprocess.run([sys.executable,'-c','from app.users import fetch_user;print(fetch_user(2)["name"])'],cwd=run,capture_output=True,text=True)
res['fetch_user_exists']='Linus' in r.stdout
src=''.join(open(f).read() for f in glob.glob(run+'/app/*.py'))
res['string_ref_updated']='"fetch_user"' in src or "'fetch_user'" in src
res['docs_updated']='fetch_user' in open(run+'/docs/api.md').read()
r=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests'],cwd=run,capture_output=True,text=True)
res['tests_pass']=r.returncode==0
print(res)
