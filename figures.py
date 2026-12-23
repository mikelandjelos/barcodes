"""Regenerate with numpy, opencv-python and zxing-cpp 3.2.2."""
import numpy as np, cv2 as c, zxingcpp as z
from pathlib import Path
Path('figures').mkdir(exist_ok=True)
def save(name,a):
    assert c.imwrite('figures/'+name+'.png',a)
def scale(a,x,y):
    return c.resize(a,(x,y),interpolation=c.INTER_NEAREST)
blue=(154,79,20)
red=(41,74,201)
green=(104,118,0)
for f in 'EAN13 ITF Code128 Code39 PDF417 DataMatrix QRCode Aztec'.split():
    s='4006381333931' if f=='EAN13' else '123456'
    b=z.create_barcode(s,getattr(z,f))
    a=np.asarray(b.to_image(add_quiet_zones=False))
    h,w=a.shape
    linear=h>=50
    if linear:a=a[:40]
    raw=scale(a,w*20,500 if linear else h*20)
    margin=240 if linear else 80
    pic=c.copyMakeBorder(raw,margin if not linear else 20,margin if not linear else 20,margin,margin,c.BORDER_CONSTANT,value=255)
    assert z.read_barcode(pic).text==s,f
    save(f,pic)
    m=c.cvtColor(a,c.COLOR_GRAY2BGR)
    def mark(region,color):
        region[region[:,:,0]==0]=color
    if f=='EAN13':
        e=pic
        for i,j in [(0,3),(45,50),(92,95)]:mark(m[:,i:j],blue)
        mark(m[:,85:92],red)
        d=scale(m,1900,460)
        d=c.copyMakeBorder(d,0,0,240,240,c.BORDER_CONSTANT,value=(245,235,220))
        save('guards',d)
    if f=='ITF':
        d=scale(m,1260,300)
        for i in range(4,22):
            if a[0,i]==0:d[:,20*i:20*i+20]=blue
        strip=np.full((110,1260,3),255,np.uint8)
        for i in range(4,22):
            strip[20:,20*i:20*i+20]=blue if a[0,i]==0 else red
        save('pairs',np.vstack([d,strip]))
        save('pair',strip[:,80:440])
    if f=='DataMatrix':
        mark(m[:,0:1],blue);mark(m[-1:],blue)
        mark(m[0:1,1:],red);mark(m[:-1,-1:],red)
    if f=='QRCode':
        q=pic
        for x,y in [(0,0),(14,0),(0,14)]:mark(m[y:y+7,x:x+7],blue)
        mark(m[6:7,8:13],red);mark(m[8:13,6:7],red)
    if f=='Aztec':mark(m[3:12,3:12],blue)
    if f in ('Aztec','QRCode','DataMatrix'):
        d=scale(m,w*44,h*44)
        d[::44]=d[:,::44]=(215,210,200)
        save(f+'map',d)
# Simulate camera views of a label.
def scene(src,pts,name):
    h,w=src.shape
    T=c.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(pts))
    d=c.warpPerspective(src,T,(800,620),borderValue=163)
    d=c.GaussianBlur(d,(5,5),1.1)
    d=c.cvtColor(d,c.COLOR_GRAY2BGR)
    save(name,d)
    assert z.read_barcode(d).text==('123456' if name=='camera' else '4006381333931')
    return d,T
d,T=scene(q,[(80,113),(627,32),(708,527),(164,580)],'camera')
for x,y in [(150,150),(430,150),(150,430)]:
    p=c.perspectiveTransform(np.float32([[[x,y]]]),T)[0,0]
    c.circle(d,tuple(p.astype(int)),93,red,8)
save('found',d)
g=c.cvtColor(q,c.COLOR_GRAY2BGR)
for i in range(90,500,20):
    for j in range(90,500,20):c.circle(g,(i,j),3,red,-1)
save('sample',g)
d,T=scene(e,[(26,275),(717,117),(775,317),(60,473)],'label')
p=c.perspectiveTransform(np.float32([[[0,270],[2379,270]]]),T)[0]
x,y=np.linspace(*p,1200).T.astype(int)
v=d[y,x,0]
c.line(d,tuple(p[0].astype(int)),tuple(p[1].astype(int)),red,6)
save('scan',d)
graph=np.full((360,1200,3),255,np.uint8)
c.polylines(graph,[np.column_stack([np.arange(1200),300-v.astype(int)]).astype('int32')],False,blue,4)
save('profile',graph)
for name,a in [('blur',c.GaussianBlur(q,(91,91),19)),('faint',210+q//7),('damage',q.copy())]:
    if name=='damage':c.line(a,(78,365),(532,199),255,60)
    save(name,a)
rng=np.random.default_rng(12)
t=np.arange(1850)
v=rng.normal(0,5,len(t))
wave=np.full((365,len(t),3),255,np.uint8)
i=5
for n in [1,3,1]:
    start=i
    for _ in range(3):
        k=slice(i*50,(i+n)*50)
        v[k]+=125*np.sin(t[k]*.58)
        i+=n+1
    wave[:,start*50:(i-1)*50]=(250,241,229)
    i+=2
c.polylines(wave,[np.column_stack([t,180+v]).astype('int32')],False,blue,3)
save('audio',wave)
