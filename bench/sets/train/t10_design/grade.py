import sys, subprocess, os
run=sys.argv[1]; res={}
html=open(run+'/status.html').read()
import re as _re
_h=_re.sub(r'https?://www\.w3\.org/[^"\' )]*','',html)
res['no_external_requests']=not any(k in _h for k in ('http://','https://','//cdn','fonts.googleapis'))
out=os.path.join(os.path.dirname(run),'shot.png')
chrome='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
r=subprocess.run([chrome,'--headless=new','--disable-gpu','--hide-scrollbars','--window-size=1280,1600',f'--screenshot={out}','file://'+run+'/status.html'],capture_output=True,timeout=60)
res['screenshot']=os.path.exists(out)
print(res)
