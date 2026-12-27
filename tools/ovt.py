import duckdb,sys,time
c=duckdb.connect(); c.execute("INSTALL httpfs;LOAD httpfs;INSTALL spatial;LOAD spatial;SET s3_region='us-west-2';SET http_keep_alive=true;SET threads=24;")
B="bbox.xmin>28.62 and bbox.xmax<29.40 and bbox.ymin>40.84 and bbox.ymax<41.32"
R="s3://overturemaps-us-west-2/release/2026-12-16.0/"
t=time.time()
import urllib.request,re
def ls(p):
    x=urllib.request.urlopen("https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/?list-type=2&max-keys=1000&prefix="+p,timeout=30).read().decode()
    return ["https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/"+k for k in re.findall("<Key>(.*?)</Key>",x)]
FL=ls("release/2026-12-16.0/theme=buildings/type=building/") if sys.argv[1]=="b" else ls("release/2026-12-16.0/theme=base/type=infrastructure/")
print(len(FL),"files",flush=True)
if sys.argv[1]=="b": c.execute(f"COPY (SELECT ST_AsWKB(geometry) g,height,num_floors,subtype,class,names.primary n FROM read_parquet({FL}) WHERE {B}) TO 'bld.parquet'")
else: c.execute(f"COPY (SELECT ST_AsWKB(geometry) g,subtype,class,names.primary n,to_json(source_tags) t FROM read_parquet({FL}) WHERE {B} and subtype in ('airport','bridge','tower')) TO 'infra.parquet'")
print(sys.argv[1],"ok",time.time()-t)
