import json,urllib.request,sys
def q(bbox,cc,dt):
    b=json.dumps(dict(collections=["sentinel-2-c1-l2a"],bbox=bbox,datetime=dt,query={"eo:cloud_cover":{"lt":cc}},limit=100)).encode()
    r=urllib.request.Request("https://earth-search.aws.element84.com/v1/search",b,{"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=50))["features"]
fs=q([27.6,40.0,30.4,42.0],1.0,"2023-05-15T00:00:00Z/2025-09-20T00:00:00Z")
rows=[]
for f in fs:
    p=f["properties"]; rows.append((p["s2:mgrs_tile"] if "s2:mgrs_tile" in p else f["id"],p["datetime"][:10],round(p["eo:cloud_cover"],3),round(p.get("s2:nodata_pixel_percentage",0)),f["assets"]["visual"]["href"]))
rows.sort(); json.dump(rows,open("geo/scenes.json","w"))
for r in rows: print(r[0],r[1],r[2],r[3],r[4][-60:])
