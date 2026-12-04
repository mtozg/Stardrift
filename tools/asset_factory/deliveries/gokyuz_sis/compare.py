"""Önce/sonra: eşdikdörtgen panoramadan 80° görüş açılı pencere (oyundaki kamera gibi) + tam harita. python compare.py"""
import numpy as np
from PIL import Image, ImageDraw
OLD='/tmp/gokwt/assets/img/env_sky.webp'; NEW='out/sky_hd_4096.webp'
def view(path, yaw, pitch, fov=80, w=900, h=560):
    im=np.asarray(Image.open(path).convert('RGB')); H,W=im.shape[:2]
    f=0.5*w/np.tan(np.radians(fov/2)); x=(np.arange(w)-w/2)/f; y=-(np.arange(h)-h/2)/f
    X,Y=np.meshgrid(x,y); Z=np.ones_like(X); d=np.stack([X,Y,Z],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
    cp,sp=np.cos(np.radians(pitch)),np.sin(np.radians(pitch)); cy,sy=np.cos(np.radians(yaw)),np.sin(np.radians(yaw))
    y1=d[...,1]*cp+d[...,2]*sp; z1=-d[...,1]*sp+d[...,2]*cp; x1=d[...,0]
    x2=x1*cy+z1*sy; z2=-x1*sy+z1*cy
    lon=np.arctan2(x2,z2); lat=np.arcsin(np.clip(y1,-1,1))
    u=((lon/np.pi+1)/2*W).astype(int)%W; v=((0.5-lat/np.pi)*H).astype(int).clip(0,H-1)
    return Image.fromarray(im[v,u])
for name,(yaw,pit) in {'a':(20,0),'b':(110,10),'c':(-60,-10)}.items():
    s=Image.new('RGB',(1800,590),(16,16,16)); d=ImageDraw.Draw(s)
    d.text((10,6),'ONCE env_sky 4096x2128',fill=(235,235,235)); d.text((910,6),'SONRA yeni panorama 4096x2048',fill=(235,235,235))
    s.paste(view(OLD,yaw,pit),(0,28)); s.paste(view(NEW,yaw,pit),(900,28)); s.save(f'once_sonra_gokyuzu_{name}.png')
s=Image.new('RGB',(1600,880),(16,16,16)); s.paste(Image.open(OLD).convert('RGB').resize((1600,420)),(0,0)); s.paste(Image.open(NEW).convert('RGB').resize((1600,420)),(0,450)); s.save('once_sonra_panorama_tam.png')
# sis: eski 3 | yeni 6
f=Image.new('RGB',(1536,1024),(0,0,0))
for i in range(3): f.paste(Image.open(f'/tmp/gokwt/assets/img/a3_fog{i}.webp').convert('RGB'),(i*512,0))
import glob
fs=sorted(glob.glob('out/sis_*.webp'))
fo=Image.new('RGB',(1536,1544),(0,0,0))
for i in range(3): fo.paste(Image.open(f'/tmp/gokwt/assets/img/a3_fog{i}.webp').convert('RGB'),(i*512,0))
for i,p in enumerate(fs): fo.paste(Image.open(p).convert('RGB'),((i%3)*512,512+(i//3)*512))
fo.save('once_sonra_sis.png')
