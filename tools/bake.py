"""Bakes downloaded open data into game/public/assets. Run in the folder holding the .npy/.parquet downloads."""
import numpy as np, duckdb, json, sys, os, shapely
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, binary_closing, map_coordinates, distance_transform_edt, median_filter
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
from common import *
OUT=os.environ.get("OUT","/home/user/Dogfall/game/public/assets/")
def grade(a):
    f=(a.astype(np.float32)/255)
    l=f.mean(-1,keepdims=True); f=l+(f-l)*.82                      # tame saturation
    f=np.clip(f*1.02+.012,0,1)**.80
    f=f*np.array([.97,1.0,1.03]); f=np.where(f>.72,.72+(f-.72)*.45,f)
    return (np.clip(f,0,1)*255).astype(np.uint8)
def infra():
    c=duckdb.connect(); rows=c.execute("select subtype,class,n,t,g from 'infra.parquet'").fetchall(); out=[]
    for st,cl,n,t,g in rows:
        geo=shapely.from_wkb(bytes(g)); geo=shapely.transform(geo,lambda p:np.stack(xy(p[:,0],p[:,1]),-1)); out.append((st,cl,n,json.loads(t) if t else {},geo))
    return out
def airports(inf):
    rw={}; taxi=[]; apron=[]
    for st,cl,n,t,g in inf:
        if st!="airport": continue
        if cl=="runway": rw.setdefault((t.get("ref"),round(g.centroid.x/20000)),[]).append((g,float(t.get("width",45))))
        elif cl=="taxiway" and g.geom_type=="LineString": taxi.append((np.array(g.coords),float(str(t.get("width","23")).split()[0].replace(",",".") or 23)))
        elif cl=="apron" and g.geom_type in("Polygon","MultiPolygon"): apron+=[p for p in (g.geoms if g.geom_type=="MultiPolygon" else [g])]
    R=[]
    for (ref,_),gs in rw.items():
        p=np.concatenate([np.array(g.coords) for g,_ in gs]); c=p.mean(0); d=np.linalg.svd(p-c,full_matrices=False)[2][0]
        if d[1]<0 or(abs(d[1])<1e-3 and d[0]<0): d=-d
        s=(p-c)@d; a,b=c+d*s.min(),c+d*s.max(); w=max(w for _,w in gs)
        if np.linalg.norm(b-a)>1200: R.append(dict(ref=ref,a=a,b=b,w=w))
    # OSM may list the same ref in two halves that fell in different buckets
    R.sort(key=lambda r:(str(r["ref"]),r["a"][0]))
    return R,taxi,apron
def name(x,y): return "LTBA" if x<-10000 and y<-5000 else "LTFM" if x<-15000 else "LTFJ" if x>20000 and y<-15000 else "SAM"
def rects(b):
    g=shapely.from_wkb(b); g=shapely.transform(g,lambda p:np.stack(xy(p[:,0],p[:,1]),-1)); ar=shapely.area(g)
    e=shapely.oriented_envelope(g); ok=shapely.get_type_id(e)==3; cc=np.zeros((len(g),5,2)); cc[ok]=shapely.get_coordinates(e[ok]).reshape(-1,5,2)
    u=cc[:,1]-cc[:,0]; v=cc[:,2]-cc[:,1]; w=np.hypot(*u.T); d=np.hypot(*v.T); c=cc[:,:4].mean(1); an=np.arctan2(u[:,1],u[:,0])
    f=np.sqrt(np.clip(ar/np.maximum(w*d,1),.35,1)); return np.stack([c[:,0],c[:,1],w*f,d*f,an,ar],-1)
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    inn=np.load("inner.npy"); wc=np.load("wc.npy"); dem=np.load("dem_in.npy"); inf=infra(); R,taxi,apron=airports(inf)
    # --- paved raster
    pv=Image.new("L",(6400,5120)); dr=ImageDraw.Draw(pv); P=lambda q:[((x+W/2)/10,(H/2-y)/10) for x,y in q]
    for r in R: dr.line(P([r["a"],r["b"]]),fill=255,width=max(4,round(r["w"]/10)))
    for q,w in taxi: dr.line(P(q),fill=255,width=3)
    for a in apron: dr.polygon(P(np.array(a.exterior.coords)),fill=255)
    pv=np.asarray(pv)>0
    # --- flatten airports (plane fit)
    h,w=dem.shape; gx,gy=np.meshgrid(np.arange(w)*50-W/2,H/2-np.arange(h)*50)
    pg=np.zeros((h,w),bool); yy,xx=np.nonzero(pv); pg[np.clip((yy+2)//5,0,h-1),np.clip((xx+2)//5,0,w-1)]=True
    sea=np.zeros_like(pg); ap=np.vectorize(name)(gx,gy)
    water=binary_closing(wc==80,iterations=2); water&=~pv
    for ship in (0,): # small non-water islands in open sea are ships
        from scipy.ndimage import label
        lb,n=label(~water); sz=np.bincount(lb.ravel()); water|=(sz[lb]<60)&~water
    ws=gaussian_filter(water.astype(np.float32),.8); wv=map_coordinates(ws,[(H/2-gy)/10-.5,(gx+W/2)/10-.5],order=1,mode="nearest")
    dem=gaussian_filter(dem,.6); dem=np.maximum(dem,.0); 
    dem=np.where((wv>.35)&(dem<12),0,dem); dem=np.where((wv<=.35)&(dem<1.2),1.2,dem)
    for k in ("LTBA","LTFM","LTFJ","SAM"):
        m=pg&(ap==k); 
        if not m.any(): continue
        A=np.stack([gx[m],gy[m],np.ones(m.sum())],-1)
        c=np.array([0,0,94.]) if k=="LTFM" else np.linalg.lstsq(A,dem[m],rcond=None)[0]
        for _ in range(0 if k=="LTFM" else 4):
            r=dem[m]-A@c; q=np.abs(r)<np.percentile(np.abs(r),75)+.1; c=np.linalg.lstsq(A[q],dem[m][q],rcond=None)[0]
        pl=c[0]*gx+c[1]*gy+c[2]; dist=distance_transform_edt(~m)*50; t=np.clip((dist-160)/(900 if k=="LTFM" else 350),0,1); t=t*t*(3-2*t); t=np.where(wv>.35,1,t)
        dem=pl*(1-t)+dem*t; print(k,"plane",c.round(5),"n",m.sum())
        for r in R:
            for e in "ab":
                x,y=r[e]
                if name(x,y)==k: r["h"+e]=float(c[0]*x+c[1]*y+c[2]); r["ap"]=k
    q=np.clip(np.round(dem*10),0,32000).astype(np.int16); dq=np.diff(q,axis=1,prepend=0).astype("<i2"); dq.tofile(OUT+"h_in.bin")
    # --- masks
    np.packbits(water,bitorder="little").tofile(OUT+"b_water.bin"); np.packbits(pv,bitorder="little").tofile(OUT+"b_paved.bin")
    tree=(wc==10)&~pv; np.packbits(tree[::2,::2],bitorder="little").tofile(OUT+"b_tree.bin")
    col=grade(inn)
    # inpaint water colour near coasts so land edges do not bleed dark
    for i in range(5):
        for j in range(4):
            s=np.s_[j*1280:j*1280+1280,i*1280:i*1280+1280]; Image.fromarray(col[s]).save(OUT+f"t{i}{j}.jpg",quality=84,subsampling=0)
            Image.fromarray((ws[s]*255).astype(np.uint8)).save(OUT+f"w{i}{j}.png",optimize=True)
    # --- outer
    o=np.load("outer.npy"); bad=o.max(-1)==0
    if bad.any(): idx=distance_transform_edt(bad,return_distances=False,return_indices=True); o=o[tuple(idx)]
    Image.fromarray(grade(o)).save(OUT+"outer.jpg",quality=85)
    od=np.load("dem_out.npy"); ow=np.load("wc_out.npy")==80; ow=binary_closing(ow,iterations=1); Image.fromarray((gaussian_filter(ow.astype(np.float32),.7)*255).astype(np.uint8)).save(OUT+"outer_w.png",optimize=True)
    od=np.maximum(od,0); q=np.round(od*4).clip(0,32000).astype(np.int16); np.diff(q,axis=1,prepend=0).astype("<i2").tofile(OUT+"h_out.bin")
    # --- buildings
    c=duckdb.connect(); t=c.execute("select g,height,num_floors,class,n from 'bld.parquet'").fetchall(); n=len(t); g=np.array([bytes(r[0]) for r in t],object)
    with ProcessPoolExecutor(4) as ex: rc=np.concatenate(list(ex.map(rects,np.array_split(g,16))))
    hh=np.array([r[1] if r[1] else (r[2]*3.15+.8 if r[2] else np.nan) for r in t],float); cls=np.array([r[3] or "" for r in t]); nm=[r[4] for r in t]
    x,y,w_,d_,an,ar=rc.T; kn=np.isfinite(hh); rng=np.random.default_rng(5)
    kt=cKDTree(rc[kn&(hh<70),:2]); dd,ii=kt.query(rc[:,:2],k=6); kh=np.median(hh[kn&(hh<70)][ii],1); wt=np.exp(-dd[:,0]/500)
    base=kh*wt+(1-wt)*np.where(ar<90,6.5,np.where(ar<1500,13.5,10)); est=np.round((base*rng.uniform(.75,1.25,n))/3.1)*3.1+.8
    est=np.where(ar<55,3.6,np.where(ar>2500,np.minimum(est,12),est)); 
    est=np.where((ar<450)&(est>40),24,est); hh=np.where(kn,hh,np.maximum(est,3.4))
    LM={"Ayasofya","Sultanahmet Camii","Süleymaniye Camii","Galata Kulesi","Çamlıca Televizyon Kulesi","Büyük Çamlıca Camii","Endem TV Kulesi"}
    mosque=(cls=="mosque")&(ar>60); lm=np.array([v in LM for v in nm]); px=np.clip(((x+W/2)/10).astype(int),0,6399); py=np.clip(((H/2-y)/10).astype(int),0,5119)
    inside=(abs(x)<W/2-20)&(abs(y)<H/2-20); keep=inside&(ar>38)&~mosque&~lm&(hh>2.5)&~pv[py,px]&(np.maximum(w_,d_)<420)&~((cls=="roof"))
    near=np.zeros(n,bool)
    for r in R: # nothing on the strips / their clearways
        d=r["b"]-r["a"]; L=np.hypot(*d); d=d/L; rx,ry=x-r["a"][0],y-r["a"][1]; s=rx*d[0]+ry*d[1]; near|=(s>-250)&(s<L+250)&(abs(rx*-d[1]+ry*d[0])<90)
    keep&=~near
    m3=median_filter(col,size=(3,3,1))[py,px].astype(float); jit=rng.uniform(.88,1.12,(n,1)); m3=np.clip(m3*jit*1.04+4,0,255)
    c565=((m3[:,0].astype(int)>>3)<<11)|((m3[:,1].astype(int)>>2)<<5)|(m3[:,2].astype(int)>>3)
    cx=((x+W/2)//1600).astype(int); cy=((H/2-y)//1600).astype(int); size=hh*np.sqrt(ar)*np.where(hh>45,4,1)
    ord_=np.lexsort((-size,cx,cy)); ord_=ord_[keep[ord_]]; cell=(cy*40+cx)[ord_]; cnt=np.bincount(cell,minlength=40*32).astype("<u4"); N=len(ord_)
    sq=lambda v,m:np.clip(np.round(np.sqrt(np.clip(v/m,0,1))*255),1,255).astype(np.uint8)
    ux=np.round(((x+W/2)-cx*1600)[ord_]*40).astype("<u2"); uy=np.round(((H/2-y)-cy*1600)[ord_]*40).astype("<u2")
    with open(OUT+"bld.bin","wb") as f:
        f.write(cnt.tobytes()); f.write(ux.tobytes()); f.write(uy.tobytes()); f.write(sq(w_[ord_],420).tobytes()); f.write(sq(d_[ord_],420).tobytes()); f.write(sq(hh[ord_],400).tobytes()); f.write(np.round((an[ord_]%np.pi)/np.pi*255).astype(np.uint8).tobytes()); f.write(c565[ord_].astype("<u2").tobytes())
    print("buildings",N,"max/cell",cnt.max(),"tall>100",(hh[ord_]>100).sum())
    mi=np.nonzero(mosque&inside&~lm)[0]; J={}
    J["mosques"]=[[round(x[i]),round(-y[i]),round(float(np.sqrt(ar[i])),1),round(float(an[i]),2)] for i in mi]
    J["runways"]=[dict(ref=r["ref"],ap=r["ap"],ax=round(r["a"][0],1),az=round(-r["a"][1],1),bx=round(r["b"][0],1),bz=round(-r["b"][1],1),ha=round(r["ha"],2),hb=round(r["hb"],2),w=r["w"]) for r in R]
    J["taxi"]=[[round(w),*[round(float(v),1) for a in q for v in (a[0],-a[1])]] for q,w in taxi]
    J["aprons"]=[[round(float(v),1) for a in np.array(a.exterior.simplify(1).coords)[:-1] for v in (a[0],-a[1])] for a in apron]
    J["bridges"]=[[nn,*[round(float(v)) for a in np.array(g.coords) for v in (a[0],-a[1])]] for st,cl,nn,_,g in inf if st=="bridge" and g.geom_type=="LineString" and nn in("Yavuz Sultan Selim Köprüsü","15 Temmuz Şehitler Köprüsü","Fatih Sultan Mehmet Köprüsü","Haliç Köprüsü","Galata Köprüsü","Atatürk Köprüsü")]
    J["landmarks"]=[[nm[i],round(x[i]),round(-y[i]),round(w_[i]),round(d_[i]),round(float(an[i]),3)] for i in np.nonzero(lm)[0]]
    json.dump(J,open(OUT+"geo.json","w"),ensure_ascii=False,separators=(",",":"))
    for k in ("runways","bridges","landmarks"): print(k,json.dumps(J[k],ensure_ascii=False)[:1800])
