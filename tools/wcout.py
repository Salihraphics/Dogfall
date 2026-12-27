import os,numpy as np,rasterio
from common import *; from img import grid
N=2048; lo,la=grid(-128000,128000,N,N,125.0); o=np.zeros((N,N),np.uint8)
for t in ["N39E027","N39E030","N42E027","N42E030"]:
    u=f"/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif"
    try: d=rasterio.open(u,overview_level=2)
    except rasterio.errors.RasterioIOError: print("no tile (open sea)",t); continue
    with d:
        inv=~d.transform; c=(lo*inv.a+inv.c).astype(int); r=(la*inv.e+inv.f).astype(int); ok=(c>=0)&(r>=0)&(c<d.width)&(r<d.height)
        if ok.any():
            c0,c1,r0,r1=c[ok].min(),c[ok].max()+1,r[ok].min(),r[ok].max()+1
            a=d.read(1,window=((r0,r1),(c0,c1))); o[ok]=a[r[ok]-r0,c[ok]-c0]
o[o==0]=80; np.save("wc_out.npy",o); print((o==80).mean())
