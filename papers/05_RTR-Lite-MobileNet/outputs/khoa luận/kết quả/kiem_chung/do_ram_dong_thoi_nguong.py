import sys,os,io,time,zipfile,threading,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
O=sys.argv[1]; os.environ['GEMINI_API_KEY']=''; os.chdir(O+'/webapp/backend'); sys.path.insert(0,'.')
import torch,platform,win32process,win32api
from PIL import Image
import server; from model import load_model
print(platform.processor(),torch.get_num_threads()); 
import uvicorn,httpx
srv=uvicorn.Server(uvicorn.Config(server.app,host='127.0.0.1',port=8765,log_level='error')); threading.Thread(target=srv.run,daemon=True).start(); time.sleep(2)
b=open(O+'/webapp/frontend/public/samples/leaf_spot.jpg','rb').read(); U='http://127.0.0.1:8765'
off=dict(rollout=False,shap=False,occ=False,explain=False)
def P(q={}): 
    t=time.perf_counter(); r=httpx.post(U+'/predict',params=q,files={'file':('a.jpg',b,'image/jpeg')},timeout=60); return time.perf_counter()-t
P(off); a=[P(off)*1000 for _ in range(20)]; f=[P()for _ in range(4)]
print('fast ms med %.0f'%st.median(a),'full s med %.2f'%st.median(f),[round(x,2) for x in f],'RSS MB',win32process.GetProcessMemoryInfo(win32api.GetCurrentProcess()))
th=threading.Thread(target=P); th.start(); time.sleep(.3); t=time.perf_counter(); httpx.get(U+'/health',timeout=60); print('health while full predict: %.2fs'%(time.perf_counter()-t)); th.join()
r=httpx.post(U+'/predict',files={'file':('a.txt',b'xx','text/plain')},headers={'Origin':'http://localhost:3000'}); print('bad',r.status_code,'CORS hdr','access-control-allow-origin' in r.headers)
srv.should_exit=True
z=zipfile.ZipFile('C:/Users/lenov/Downloads/ChiliEdge-DS.zip'); L=[n for n in z.namelist() if '/test/' in n and n.endswith('.jpg')]
X=torch.stack([server._tf(Image.open(io.BytesIO(z.read(n))).convert('RGB')) for n in L]); Y=[server.CLASS_NAMES.index(n.split('/')[-2]) for n in L]
s42=load_model(O+'/results/notebook_c1/c14_s2_seed42.pth',num_classes=5,device='cpu')
A,B=server.model.state_dict(),s42.state_dict(); print('same weights',all(torch.equal(A[k],B[k]) for k in A))
def probs(m):
    with torch.no_grad(): return torch.cat([torch.softmax(m.eval()(X[i:i+32]),1) for i in range(0,len(X),32)])
for nm,m in(('web',server.model),('s42',s42)):
    p=probs(m); t=p.topk(2).values; ok=p.argmax(1)==torch.tensor(Y); un=(t[:,0]-t[:,1]<.15)|(t[:,0]<.6); ood=t[:,0]<.45
    print(nm,int(ok.sum()),len(Y),'uncertain',int(un.sum()),'of which wrong',int((un&~ok).sum()),'wrong total',int((~ok).sum()),'ood',int(ood.sum()))
