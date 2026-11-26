import sys, os, json, subprocess, tempfile
run=sys.argv[1]; res={}
def sh(args, db):
    return subprocess.run([sys.executable, os.path.join(run,'todo.py')]+args, capture_output=True, text=True, env={**os.environ,'TODO_DB':db}, cwd=run)
d=tempfile.mkdtemp(); db=os.path.join(d,'t.json')
json.dump([{"id":1,"text":"legacy a"},{"id":2,"text":"legacy b"}], open(db,'w'))
r=sh(['list'],db); res['legacy_list_ok']=r.returncode==0 and 'legacy a' in r.stdout
r=sh(['done','1'],db); res['done_ok']=r.returncode==0
r=sh(['list'],db); res['list_hides_done']=('legacy a' not in r.stdout) and ('legacy b' in r.stdout)
r=sh(['list','--all'],db); res['list_all_shows']=('legacy a' in r.stdout) and ('legacy b' in r.stdout)
r=sh(['add','new'],db); res['add_after_done_ok']=r.returncode==0
r=sh(['done','99'],db); res['bad_id_nonzero_exit']=r.returncode!=0
r=sh(['done','1'],db); res['done_twice_ok']=r.returncode in (0,1) and 'Traceback' not in r.stderr
readme=open(run+'/README.md').read(); ch=open(run+'/CHANGELOG.md').read()
res['readme_updated']=('done' in readme and '--all' in readme)
res['changelog_updated']=('done' in ch.lower() and len(ch)>len('# Changelog\n\n## 0.1.0\n- Initial release: `add` and `list`.\n')+5)
import glob
res['tests_added']=any('done' in open(f).read() for f in glob.glob(run+'/tests/*.py'))
print(res)
