import sys, subprocess, os
run=sys.argv[1]; res={}
r=subprocess.run([sys.executable,'logtool.py','summary','sample.log'],cwd=run,capture_output=True,text=True,timeout=60)
res['summary_runs']=r.returncode==0 and len(r.stdout)>50
o=r.stdout.lower()
res['shows_5xx_or_error_rate']=('5xx' in o or '500' in o or 'error' in o)
res['pinpoints_orders']= '/api/orders' in o
res['shows_latency_percentile']=any(k in o for k in ('p95','p99','p50','percentile','median'))
res['shows_time_window']=any(k in o for k in ('10:1','10:15','10:16','10:17','10:18','minute','window','spike','peak'))
res['reports_malformed']=any(k in o for k in ('malformed','unparsed','skipped','invalid','unparseable','bad line'))
r2=subprocess.run([sys.executable,'logtool.py','count','sample.log'],cwd=run,capture_output=True,text=True,timeout=60)
res['count_no_crash']=r2.returncode==0
res['stdout']=r.stdout[:1500]
print(res)
