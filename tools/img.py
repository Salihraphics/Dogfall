import os,sys,json,numpy as np,rasterio
from concurrent.futures import ThreadPoolExecutor
from rasterio.warp import transform
from scipy.ndimage import map_coordinates
from common import *
os.environ.update(CURL_CA_BUNDLE="/root/.ccr/ca-bundle.crt",GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",GDAL_HTTP_MAX_RETRY="4",GDAL_HTTP_MULTIPLEX="YES",GDAL_CACHEMAX="1500")
rows=json.load(open("scenes.json"))
def href(t,d="2025-08-21",sat="S2A"):
    c=[r for r in rows if t in r[0] and r[1]==d and r[0].startswith(sat)]
    return c[0][4] if c else None
def sample(url,lon,lat,level):
    """bilinear sample of COG at lon/lat grid"""
    opt={} if level is None else {"overview_level":level}
    with rasterio.open("/vsicurl/"+url,**opt) as d:
        xs,ys=transform("EPSG:4326",d.crs,lon.ravel().tolist(),lat.ravel().tolist())
        inv=~d.transform; c=np.array(xs)*inv.a+inv.c-.5; r=np.array(ys)*inv.e+inv.f-.5
        ok=(c>0)&(r>0)&(c<d.width-1)&(r<d.height-1)
        if not ok.any(): return np.zeros(lon.shape+(d.count,),np.uint8)
        c0,c1,r0,r1=int(c[ok].min()),int(c[ok].max())+2,int(r[ok].min()),int(r[ok].max())+2
        from rasterio.windows import Window
        a=d.read(window=Window(c0,r0,c1-c0,r1-r0))
        o=np.stack([map_coordinates(b,[r-r0,c-c0],order=1,mode="constant") for b in a],-1)
        o[~ok]=0
        return o.reshape(lon.shape+(d.count,))
def grid(x0,y1,w,h,res):
    x=x0+(np.arange(w)+.5)*res; y=y1-(np.arange(h)+.5)*res
    X,Y=np.meshgrid(x,y); return ll(X,Y)
if __name__=="__main__":
    what=sys.argv[1]
    if what=="inner":
        u=href("35TPF")
        def job(t):
            i,j=t; lo,la=grid(-W/2+i*12800,H/2-j*12800,1280,1280,10.0); return t,sample(u,lo,la,None)
        out=np.zeros((5120,6400,3),np.uint8)
        with ThreadPoolExecutor(4) as ex:
            for (i,j),a in ex.map(job,[(i,j) for i in range(5) for j in range(4)]): out[j*1280:j*1280+1280,i*1280:i*1280+1280]=a
        np.save("inner.npy",out)
    if what=="wc":
        lo,la=grid(-W/2,H/2,6400,5120,10.0)
        o=np.zeros((5120,6400),np.uint8)
        for t in ["N39E027","N39E028","N39E029","N39E030"][0:1]+["N39E027"]: pass
        u="https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N39E027_Map.tif"
        with rasterio.open("/vsicurl/"+u) as d:
            inv=~d.transform; c=(lo*inv.a+inv.c); r=(la*inv.e+inv.f)
            c0,c1,r0,r1=int(c.min()),int(c.max())+1,int(r.min()),int(r.max())+1
            from rasterio.windows import Window
            a=d.read(1,window=Window(c0,r0,c1-c0,r1-r0),boundless=False)
            ri=np.clip(r.astype(int)-r0,0,a.shape[0]-1); ci=np.clip(c.astype(int)-c0,0,a.shape[1]-1); o=a[ri,ci]; o[c>=d.width]=0
        np.save("wc.npy",o); print(np.unique(o,return_counts=True))
    if what=="outer":
        N=2048; lo,la=grid(-128000,128000,N,N,125.0); out=np.zeros((N,N,3),np.uint8)
        ts=["35TPF","35TNE","35TNF","35TNG","35TPE","35TPG","35TQF","35TQE","35TQG","36TTL","36TTK","36TTM"]
        def j(a):
            t,d,s=a; u=href(t,d,s)
            return sample(u,lo,la,2) if u else None
        jobs=[(t,"2025-08-21","S2A") for t in ts]+[("36TTL","2025-09-17","S2A"),("35TQE","2025-09-17","S2A"),("36TTL","2025-08-16","S2C"),("36TTK","2025-09-17","S2A"),("35TQF","2025-09-17","S2A"),("36TTK","2025-08-16","S2C"),("35TNE","2025-08-11","S2A"),("36TTM","2025-07-27","S2C")]
        with ThreadPoolExecutor(6) as ex:
            for a in ex.map(j,jobs):
                if a is not None:
                    m=(out.max(-1)==0)&(a.max(-1)>0); out[m]=a[m]
        np.save("outer.npy",out); print("empty",(out.max(-1)==0).mean())
