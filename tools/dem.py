import numpy as np,io,urllib.request,math
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import map_coordinates
from common import *
def tiles(z,lon0,lon1,lat0,lat1):
    n=2**z; tx=lambda lo:(lo+180)/360*n; ty=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    x0,x1,y0,y1=int(tx(lon0)),int(tx(lon1)),int(ty(lat1)),int(ty(lat0))
    m=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    def g(t):
        x,y=t
        for k in range(4):
            try:
                a=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png",timeout=20).read())).convert("RGB")).astype(np.float32); break
            except Exception as e: err=e
        else: raise err
        m[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    with ThreadPoolExecutor(16) as ex: list(ex.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]))
    def s(lon,lat):
        X=((lon+180)/360*n-x0)*256-.5; Y=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-y0)*256-.5
        return map_coordinates(m,[Y,X],order=1,mode="nearest")
    return s
def grid(w,h,res):  # vertex grid incl. both edges, row0=north
    x=np.arange(int(w/res)+1)*res-w/2; y=h/2-np.arange(int(h/res)+1)*res
    return ll(*np.meshgrid(x,y))
lo,la=grid(W,H,50); np.save("dem_in.npy",tiles(12,lo.min(),lo.max(),la.min(),la.max())(lo,la))
lo,la=grid(256000,256000,500); np.save("dem_out.npy",tiles(9,lo.min(),lo.max(),la.min(),la.max())(lo,la)); print("dem ok")
