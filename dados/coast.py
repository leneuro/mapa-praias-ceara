import json
from shapely.geometry import shape, Point, LineString
from shapely.ops import unary_union
d=json.load(open('dados/mun.json'))
geoms={f['properties']['name']:shape(f['geometry']) for f in d['features']}
st=unary_union(list(geoms.values())).buffer(0)
if st.geom_type=='MultiPolygon': st=max(st.geoms,key=lambda g:g.area)
ring=list(st.exterior.coords)[:-1]
def near(p):
    return min(range(len(ring)),key=lambda i:(ring[i][0]-p[0])**2+(ring[i][1]-p[1])**2)
a=near((-37.25,-4.83)); b=near((-41.3,-2.9))
print(ring[a],ring[b],len(ring))
n=len(ring)
arc1=[ring[(a+k)%n] for k in range(((b-a)%n)+1)]
arc2=[ring[(a-k)%n] for k in range(((a-b)%n)+1)]
m=lambda arc:sum(p[1] for p in arc)/len(arc)
coast=max([arc1,arc2],key=m)
print(len(coast), coast[0], coast[-1])
# coastal municipalities: those touching coast line
cl=LineString(coast)
cm=[k for k,g in geoms.items() if g.boundary.buffer(0.002).intersection(cl).length>0.01]
print(cm)
json.dump({'coast':[[round(y,5),round(x,5)] for x,y in coast]},open('dados/coast.json','w'))
# simplified state outline & coastal muni outlines
out={'state':[[round(y,4),round(x,4)] for x,y in st.simplify(0.003).exterior.coords]}
mun={}
for k in cm:
    g=geoms[k].simplify(0.002)
    polys=[g] if g.geom_type=='Polygon' else list(g.geoms)
    mun[k]=[[[round(y,4),round(x,4)] for x,y in p.exterior.coords] for p in polys]
out['mun']=mun
json.dump(out,open('dados/base.json','w'))
