import sys, importlib, glob, os
run=sys.argv[1]; sys.path.insert(0,run); res={}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'expected.py')).read())
from importlib import import_module
fmt=import_module('lib.fmt')
res['legacy_deleted']=not hasattr(fmt,'legacy_format')
ok=0
for n,val,places,sep in CASES:
    try:
        m=import_module('reports.'+n)
        s=f"{val:,.{places}f}"; s=s.replace(',',sep) if sep!=',' else s
        if m.render(val)==f"{n}: {s}": ok+=1
    except Exception: pass
res['all_16_correct']=ok==16
res['n_correct']=ok
src=''.join(open(f).read() for f in glob.glob(run+'/reports/*.py'))
res['no_legacy_refs']='legacy_format' not in src
print(res)
