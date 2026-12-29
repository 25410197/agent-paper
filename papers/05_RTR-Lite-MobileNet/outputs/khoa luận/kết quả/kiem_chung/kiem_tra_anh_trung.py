import sys,os,io,zipfile,hashlib,collections,time
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
from PIL import Image
O=sys.argv[1]; sc=sys.argv[2]
z=zipfile.ZipFile('C:/Users/lenov/Downloads/ChiliEdge-DS.zip')
CL=['anthracnose','healthy','leaf_curl','leaf_spot','yellow_leaf']
items=[]
for n in z.namelist():
    p=n.split('/')
    if n.lower().endswith(('.jpg','.jpeg','.png')):
        s=[x for x in p if x in('train','val','test')]; c=[x for x in p if x in CL]
        if s and c: items.append((s[0],c[0],p[-1],n))
print(len(items),collections.Counter(i[0] for i in items),sorted(collections.Counter((i[1],i[0]) for i in items).items()))
print(z.namelist()[:4],collections.Counter(os.path.splitext(i[2])[1] for i in items))
f=[];pxh=[];D=[];T=[];sz=collections.Counter();fm=collections.Counter();ims={}
for k,i in enumerate(items):
    b=z.read(i[3]); im=Image.open(io.BytesIO(b)); sz[im.size]+=1; fm[(im.format,im.mode)]+=1; im=im.convert('RGB')
    f.append(hashlib.sha256(b).hexdigest()); pxh.append(hashlib.sha256(im.tobytes()).hexdigest())
    a=np.asarray(im.convert('L').resize((17,16),Image.LANCZOS),float); D.append((a[:,1:]>a[:,:-1]).ravel()); T.append(np.asarray(im.resize((32,32),Image.BOX),np.float32).ravel())
    if i[0]=='test': ims[k]=im
print(sz,fm)
for nm,h in(('file',f),('pixel',pxh)):
    g=collections.defaultdict(list)
    for i,x in zip(items,h): g[x].append(i[:3])
    d=[v for v in g.values() if len(v)>1]; print(nm,'dup groups',len(d),d[:3])
D=np.array(D,np.float32);s=2*D-1;H=(256-s@s.T)/2;T=np.array(T);sp=np.array([i[0] for i in items])
iu=np.triu_indices(len(items),1);hh=H[iu];cr=sp[iu[0]]!=sp[iu[1]]
for t in(0,5,8,10,12,15,18,20):print('<=',t,'all',int((hh<=t).sum()),'cross',int(((hh<=t)&cr).sum()))
idx=np.where((hh<=20)&cr)[0];idx=idx[np.argsort(hh[idx])];pairs=[]
for j in idx:
    a,b=int(iu[0][j]),int(iu[1][j]);m=float(np.abs(T[a]-T[b]).mean());pairs.append((a,b,int(hh[j]),m));print(int(hh[j]),'%.1f'%m,items[a][:3],items[b][:3])
W=Image.new('RGB',(4*310,((len(pairs[:24])+1)//2)*158),'white')
for q,(a,b,h,m) in enumerate(pairs[:24]):
    for w,k in enumerate((a,b)):
        im=Image.open(io.BytesIO(z.read(items[k][3]))).convert('RGB').resize((152,152)); W.paste(im,((q%2)*620+w*156,(q//2)*158))
W.save(sc+'/pairs.png')
sys.path.insert(0,O+'/webapp'); import torch,torchvision.transforms as TT
from model import load_model,CLASS_NAMES,IMG_SIZE,MEAN,STD
tf=TT.Compose([TT.Resize((IMG_SIZE,IMG_SIZE)),TT.ToTensor(),TT.Normalize(MEAN,STD)])
m=load_model(O+'/results/notebook_c1/c14_s2_seed42.pth',num_classes=5,device='cpu').eval()
ok={}
with torch.no_grad():
    ks=list(ims)
    for q in range(0,len(ks),32):
        p=m(torch.stack([tf(ims[k]) for k in ks[q:q+32]])).argmax(1).tolist()
        for k,v in zip(ks[q:q+32],p): ok[k]=CLASS_NAMES[v]==items[k][1]
print('ALL',sum(ok.values()),len(ok),'wrong',[items[k][:3] for k in ok if not ok[k]])
for t in(5,8,10,12,15,18,20):
    bad={k for a,b,h,_ in pairs if h<=t for k in(a,b) if items[k][0]=='test'}
    r=[ok[k] for k in ok if k not in bad];print('excl near-dup<=',t,'removed',len(bad),'acc',sum(r),len(r),'%.2f'%(100*sum(r)/len(r)))
