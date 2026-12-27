import numpy as np, math
LAT0,LON0=41.08,29.01
KX=math.cos(math.radians(LAT0))*111412.84-93.5*math.cos(math.radians(3*LAT0)); KY=111132.92-559.82*math.cos(2*math.radians(LAT0))
W,H=64000,51200           # inner region, metres (x east, y north)
def ll(x,y): return LON0+np.asarray(x)/KX, LAT0+np.asarray(y)/KY
def xy(lon,lat): return (np.asarray(lon)-LON0)*KX,(np.asarray(lat)-LAT0)*KY
