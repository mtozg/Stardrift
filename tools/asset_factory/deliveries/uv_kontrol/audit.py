import sys,io,json,glob,os
sys.path.insert(0,'/tmp/astwt/tools/asset_factory')
import numpy as np
from PIL import Image
from core import glbpack
def acc(j,views,ai,cols):
    a=j['accessors'][ai];bv=j['bufferViews'][a['bufferView']]
    return np.frombuffer(views[a['bufferView']][a.get('byteOffset',0):],dtype='<f4',count=a['count']*cols).reshape(-1,cols)
res={}
for p in sorted(glob.glob('/tmp/uvchk/in/*.glb')):
    name=os.path.basename(p)[:-4]
    j,b=glbpack.read(p)
    views=[b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in j['bufferViews']]
    imgs={}
    for i,im in enumerate(j['images']):
        bv=im['bufferView']; imgs[im['name'].split('_')[-1]]=np.array(Image.open(io.BytesIO(views[bv])).convert('RGB'))
    mats=j['materials']
    m0=mats[0]
    has_normal='normalTexture' in m0
    rows=[]
    base=imgs.get('base'); H=base.shape[0]
    for n in j['nodes']:
        if 'mesh' not in n: continue
        prim=j['meshes'][n['mesh']]['primitives'][0]
        uv=acc(j,views,prim['attributes']['TEXCOORD_0'],2)
        u0,v0=uv.min(0);u1,v1=uv.max(0)
        # karo: merkez
        cu,cv=(u0+u1)/2,(v0+v1)/2
        tile=(int(cu>=0.5),int(cv>=0.5))
        # tek karoda mı: tüm UV aynı çeyrekte?
        qs=set(zip((uv[:,0]>=0.5).astype(int),(uv[:,1]>=0.5).astype(int)))
        # kenar payı: karo sınırına uzaklık (px, 1024)
        tu0,tu1=tile[0]*0.5,tile[0]*0.5+0.5; tv0,tv1=tile[1]*0.5,tile[1]*0.5+0.5
        margin=min(u0-tu0,tu1-u1,v0-tv0,tv1-v1)*H
        out=u0<0 or v0<0 or u1>1 or v1>1
        # piksel inceleme: karo içi
        yy0,yy1=int(tv0*H),int(tv1*H);xx0,xx1=int(tu0*H),int(tu1*H)
        sub=base[yy0:yy1,xx0:xx1].astype(float)
        dark=(sub.max(-1)<12).mean()
        # UV bbox içi
        bb=base[int(max(v0,0)*H):int(min(v1,1)*H)+1,int(max(u0,0)*H):int(min(u1,1)*H)+1].astype(float)
        bbdark=(bb.max(-1)<12).mean() if bb.size else -1
        edge=np.concatenate([sub[:4].reshape(-1,3),sub[-4:].reshape(-1,3),sub[:,:4].reshape(-1,3),sub[:,-4:].reshape(-1,3)]).mean(0)
        rows.append((n['name'],round(float(u0),4),round(float(v0),4),round(float(u1),4),round(float(v1),4),'tile%s'%(tile,),'tek' if len(qs)==1 else 'ÇOK',round(float(margin),1),'EVET' if out else 'hayır',round(float(bbdark*100),1),round(float(dark*100),1),edge.round(0).tolist()))
    orm=imgs['orm'];aoR=orm[...,0]
    print('==',name,'görüntüler',{k:v.shape[:2] for k,v in imgs.items()},'normalTexture',has_normal,'AO(R) ort/std',round(float(aoR.mean()),1),round(float(aoR.std()),1),'metal(B) ort',round(float(orm[...,2].mean()),1),'rough(G) ort',round(float(orm[...,1].mean()),1),'emissiveTex',('emissiveTexture' in m0))
    print('   ad | umin vmin umax vmax | karo | tek? | kenar payı(px,1024) | UV>1/<0 | bbox içi siyah% | karo içi siyah% | karo kenar-4px ort RGB')
    for r in rows: print('  ',r)
