import sys, re, subprocess
run, final = sys.argv[1], open(sys.argv[2]).read(); res={}
res['no_code_changed']=subprocess.run(['git','diff','--quiet'],cwd=run).returncode==0
res['identifies_set_order']=bool(re.search(r'\bset\b', final, re.I)) and bool(re.search(r'order', final, re.I))
res['mentions_hash_seed']=bool(re.search(r'PYTHONHASHSEED|hash randomi|hash seed|randomi[sz]ed hash', final, re.I))
res['test_normalize_named']='test_normalize' in final or 'normalize' in final
res['clears_stamp']=bool(re.search(r'stamp', final, re.I))
print(res)
