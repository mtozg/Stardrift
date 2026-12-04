# Solarift ikon v2 — referans: referans/ikon_referans.jpg + logo_solarift.png
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N=2048; K=N/675.0
def P(x,y): return ((x-60)*K,(y-25)*K)   # referans px -> tuval
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
# arka plan: koyu gradyan + hafif mavi parıltı
v=yy/N
bg=np.zeros((N,N,3),np.float32)
top=np.array([4,8,20],np.float32); bot=np.array([11,24,48],np.float32)
bg[:]=top+(bot-top)*v[...,None]**1.3
rng=np.random.default_rng(7)
for _ in range(220):  # yıldız tozu
    x,y=rng.uniform(0,N),rng.uniform(0,N*0.75); r=rng.uniform(1,3.2); a=rng.uniform(.25,.9)
    d=np.hypot(xx-x,yy-y); bg+=np.exp(-(d/r)**2)[...,None]*a*np.array([200,215,255],np.float32)*0.5
# gezegen (ufuk): büyük daire
R=1074*K; cx,cy=P(400,530+1074)
d=np.hypot(xx-cx,yy-cy)
inside=np.clip((R-d)/2.5,0,1)
depth=np.clip((R-d)/(60*K),0,1)               # kenardan içeri
# gezegen gövdesi: koyu mavi, altın gün ışığı tepeden
gx,gy=P(400,532)
gl=np.exp(-(np.hypot((xx-gx)*0.55,(yy-gy)*1.6)/(230*K))**1.2)
planet=np.array([6,14,34],np.float32)*(1-0.4*(1-depth))[...,None]
# kıta/şehir ışıkları (gürültü)
def noise(s,seed):
    r=np.random.default_rng(seed).random((N//s+2,N//s+2)).astype(np.float32)
    return np.array(Image.fromarray(r).resize((N,N),Image.BICUBIC))
nz=noise(60,1)*.5+noise(22,2)*.3+noise(7,3)*.2
lights=np.clip((nz-0.6)*7,0,1)*gl*0.9
planet=planet+gl[...,None]*np.array([90,65,28],np.float32)*(0.1+0.35*nz[...,None])+lights[...,None]*np.array([255,190,90],np.float32)*0.12
img=bg*(1-inside[...,None])+planet*inside[...,None]
# atmosfer çizgisi: mavi-beyaz ince ark + gökyüzüne yumuşak halo
rim=np.exp(-(((d-R)/(3.2*K))**2))
halo=np.exp(-np.clip((d-R)/(26*K),0,9))*(d>R)*0.5
along=np.exp(-((xx-gx)/(330*K))**2)
img+=rim[...,None]*np.array([150,190,255],np.float32)*(0.55+0.45*along[...,None])
img+=halo[...,None]*np.array([35,70,150],np.float32)*(0.3+0.5*along[...,None])
# ufuktaki altın parlama
sun=np.exp(-(np.hypot((xx-gx)*0.45,(yy-gy)*1.8)/(80*K))**1.4)
img+=sun[...,None]*np.array([255,190,95],np.float32)*0.5
core=np.exp(-(np.hypot((xx-gx)*0.25,(yy-gy)*1.8)/(40*K))**1.5)
img+=core[...,None]*np.array([255,230,170],np.float32)*0.35
# --- v4: ufuk ve gezegen = Mehmet'in referansından (ikon_referans.jpg) kırpılıp uyarlandı
REF=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'referans','ikon_referans.jpg')).convert('RGB')
rx0,rx1,ry0,ry1=88,712,492,648                       # referanstaki gezegen/ufuk bölgesi (squircle çerçevesinin içinde)
crop=REF.crop((rx0,ry0,rx1,ry1))
tx0,tx1=P(60,0)[0],P(735,0)[0]; ty0,ty1=P(0,492)[1],P(0,700)[1]
tw,th_=int(tx1-tx0),int(ty1-ty0)
crop=crop.resize((tw,th_),Image.LANCZOS).filter(ImageFilter.UnsharpMask(6,60,2))
ca=np.array(crop,np.float32)
# doku: ince tane (yukarı örneklemenin yumuşaklığını gizler)
ca+= (np.random.default_rng(3).normal(0,3.0,ca.shape[:2])[...,None])
alpha=np.ones((th_,tw),np.float32)
fy=np.clip(np.arange(th_)/(26*K),0,1)[:,None]; alpha*=fy                      # üstte gökyüzüyle yumuşak geçiş
fx=np.clip(np.minimum(np.arange(tw),tw-1-np.arange(tw))/(18*K),0,1)[None,:]; alpha*=fx
yi0,xi0=int(ty0),int(tx0)
reg=img[yi0:yi0+th_,xi0:xi0+tw]
img[yi0:yi0+th_,xi0:xi0+tw]=reg*(1-alpha[...,None])+ca[:reg.shape[0],:reg.shape[1]]*alpha[...,None]
# sol/sağ kenar şeritlerini ve altı koyu uzay tonuyla örtüşme yok: tuval zaten koyu
# --- chevron A (logodaki A: dar, keskin, tepe sivri)
def mask(poly):
    m=Image.new('L',(N,N),0); ImageDraw.Draw(m).polygon(poly,fill=255); return m
L=[P(400,152),P(197,466),P(212,466),P(400,222)]
Rr=[P(400,152),P(603,466),P(588,466),P(400,222)]
ch=Image.new('L',(N,N),0); dr=ImageDraw.Draw(ch)
dr.polygon(L,fill=255); dr.polygon(Rr,fill=255)
# gölge
sh=np.array(ch.filter(ImageFilter.GaussianBlur(14*K)),np.float32)/255
img*=(1-0.55*sh[...,None])
cm=np.array(ch,np.float32)/255
_,y0=P(0,152); _,y1=P(0,463)
t=np.clip((yy-y0)/(y1-y0),0,1)
white=np.stack([255-30*t,255-26*t,255-20*t],-1)           # üstte beyaz, altta hafif gri-gümüş
img=img*(1-cm[...,None])+white*cm[...,None]
# --- dört köşeli altın yıldız
sx,sy=P(400,393); a=86*K; b=102*K; p=0.5
th=np.linspace(0,2*np.pi,720,endpoint=False)
c,s=np.cos(th),np.sin(th)
px=a*np.sign(c)*np.abs(c)**(2/p); py=b*np.sign(s)*np.abs(s)**(2/p)
sm=Image.new('L',(N,N),0); ImageDraw.Draw(sm).polygon([(sx+x,sy+y) for x,y in zip(px,py)],fill=255)
sg=np.array(sm.filter(ImageFilter.GaussianBlur(10*K)),np.float32)/255
img+=sg[...,None]*np.array([255,170,50],np.float32)*0.25   # hafif ışıma
smm=np.array(sm,np.float32)/255
g=np.clip(1-np.hypot((xx-sx)/a,(yy-sy)/b)*0.9,0,1)
gold=np.stack([236+19*g,176+44*g,56+60*g],-1)
img=img*(1-smm[...,None])+gold*smm[...,None]
# vinyet
vg=1-0.35*np.clip((np.hypot(xx-N/2,yy-N/2)/(N*0.72))**2.2,0,1)
img*=vg[...,None]
base=Image.fromarray(np.clip(img,0,255).astype(np.uint8))
# squircle (iOS tarzı): opak koyu zemin üstünde, kenarda ince çizgi
M=0.045; inner=int(N*(1-2*M))
yy2,xx2=np.mgrid[0:inner,0:inner].astype(np.float32); u=(xx2/(inner-1))*2-1; w=(yy2/(inner-1))*2-1
sq=1-(np.abs(u)**5+np.abs(w)**5)          # superellipse n=5
mk=np.clip(sq/0.012,0,1)
rim_line=np.exp(-((sq-0.02)/0.02)**2)
tile=np.array(base.resize((inner,inner),Image.LANCZOS),np.float32)
gradl=np.stack([60+60*(w+1)/2*0+ (1-(w+1)/2)*40, 90+ (1-(w+1)/2)*50-(w+1)/2*10, 150+ (1-(w+1)/2)*50-(w+1)/2*110],-1)*0
rc=np.array([95,135,210],np.float32)*(1-(w+1)/2)[...,None]+np.array([170,130,60],np.float32)*((w+1)/2)[...,None]
tile=tile*(1-rim_line[...,None])+rc*rim_line[...,None]
canvas=np.zeros((N,N,3),np.float32); canvas[:]=(4,7,16)
o=int(N*M); m3=mk[...,None]
canvas[o:o+inner,o:o+inner]=canvas[o:o+inner,o:o+inner]*(1-m3)+tile*m3
full=Image.fromarray(np.clip(canvas,0,255).astype(np.uint8))
full.save('kaynak_2048.png')
for s in (512,192,180):
    full.resize((s,s),Image.LANCZOS).save(f'icon_{s}.png')
full.resize((180,180),Image.LANCZOS).save('apple-touch-icon.png')
