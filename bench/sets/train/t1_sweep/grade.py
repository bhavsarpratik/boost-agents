import sys, importlib, subprocess
run=sys.argv[1]; sys.path.insert(0, run)
res={}
try:
    exp=importlib.import_module('ledger.export'); rep=importlib.import_module('ledger.report'); mon=importlib.import_module('ledger.money')
    cases={-5:'-0.05',-105:'-1.05',-100:'-1.00',0:'0.00',123456:'1234.56',7:'0.07'}
    res['export_fixed']=all(f",x,{v}" in exp.to_csv([{'id':'','desc':'x','cents':k}]).replace('\r','') for k,v in cases.items())
    res['shared_helper_fixed']=all(mon.cents_to_str(k)==v for k,v in cases.items())
    res['report_fixed']=rep.balance_line('a',[-5])=='a: -0.05'
except Exception as e:
    res['error']=repr(e)[:200]
import glob
tests=open(run+'/tests/test_export.py').read()+''.join(open(f).read() for f in glob.glob(run+'/tests/*.py'))
res['regression_test_added']=('-5' in tests or '-105' in tests or 'negative' in tests.lower() or 'refund' in tests.lower())
print(res)
