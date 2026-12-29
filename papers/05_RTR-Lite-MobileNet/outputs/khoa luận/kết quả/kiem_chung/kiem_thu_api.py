import sys,os,io,time,threading,json
sys.stdout.reconfigure(encoding='utf-8')
O=sys.argv[1]; os.environ['GEMINI_API_KEY']=''   # offline mode, no external call
os.chdir(O+'/webapp/backend'); sys.path.insert(0,'.')
from PIL import Image
import server
from fastapi.testclient import TestClient
c=TestClient(server.app,raise_server_exceptions=False)
assert server.GEMINI_API_KEY==''
S=O+'/webapp/frontend/public/samples/'
r=c.get('/health'); print('health',r.status_code,r.json())
r=c.get('/info'); print('info',r.status_code,r.json())
def P(b,name='a.jpg',mt='image/jpeg',**q):
    t=time.perf_counter(); r=c.post('/predict',params=q,files={'file':(name,b,mt)}); return r,(time.perf_counter()-t)*1000
off=dict(rollout=False,shap=False,occ=False,explain=False)
for k in server.CLASS_NAMES:
    r,ms=P(open(S+k+'.jpg','rb').read()); j=r.json()
    print('full',k,'->',j['top'],j['confidence'],j['uncertain'],j['ood'],'expl',j['explanation'],[x for x in('rollout','shap','occ','consensus') if x in j],round(ms))
b=open(S+'leaf_spot.jpg','rb').read()
for q in (dict(blur=3),dict(dark=.4),dict(noise=.1),dict(blur=2,dark=.4)):
    r,ms=P(b,**off,**q); print('corrupt',q,r.status_code,r.json()['top'],r.json()['confidence'],round(ms))
r,ms=P(b,**off); print('xai off',r.status_code,sorted(r.json()),round(ms))
r,_=P(b,rollout=True,shap=False,occ=False); print('1 xai: consensus?', 'consensus' in r.json())
buf=io.BytesIO(); Image.open(io.BytesIO(b)).convert('RGBA').save(buf,'PNG'); r,_=P(buf.getvalue(),'a.png','image/png',**off); print('png rgba',r.status_code)
r,_=P(b'not an image','x.txt','text/plain',**off); print('bad file',r.status_code,r.text[:80])
r,_=P(b[:200],**off); print('truncated',r.status_code,r.text[:80])
print('missing file',c.post('/predict').status_code)
r=c.post('/chat',json={'question':'Bệnh này là gì?'}); print('chat nokey',r.status_code,r.json())
print('chat no question',c.post('/chat',json={}).status_code)
