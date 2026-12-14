import json, math, sys
sys.path.insert(0,'/tmp/work')
from data import S,T,RMF,DUNAS
from shapely.geometry import shape, Point
d=json.load(open('dados/mun.json'))
geoms={f['properties']['name']:shape(f['geometry']) for f in d['features']}
coast=json.load(open('dados/coast.json'))['coast']  # [lat,lon]
def dist(a,b):
    R=6371; la=math.radians((a[0]+b[0])/2)
    return R*math.hypot(math.radians(b[0]-a[0]), math.radians(b[1]-a[1])*math.cos(la))
# densify ~0.2km
P=[coast[0]]
for p in coast[1:]:
    q=P[-1]; dd=dist(q,p); n=max(1,int(dd/0.2))
    for i in range(1,n+1): P.append([q[0]+(p[0]-q[0])*i/n, q[1]+(p[1]-q[1])*i/n])
cum=[0]
for i in range(1,len(P)): cum.append(cum[-1]+dist(P[i-1],P[i]))
def snap(p): return min(range(len(P)),key=lambda i:dist(P[i],p))
def at(km): return min(range(len(P)),key=lambda i:abs(cum[i]-km))
iPac=snap([-3.815,-38.405]); iCe=snap([-3.695,-38.595])
print('total km',round(cum[-1]),'nascente',round(cum[iPac]),'fortaleza',round(cum[iCe]-cum[iPac]),'poente',round(cum[-1]-cum[iCe]))
def muni(p):
    pt=Point(p[1],p[0])
    best=min(geoms,key=lambda k:geoms[k].distance(pt)); return best
def region(i): return 'nascente' if i<=iPac else ('poente' if i>=iCe else 'fortaleza')
out=[]; ivs=[]
for t in T:
    if 'c' in t:
        i=snap(t['c']); a=at(cum[i]-t['km']/2); b=at(cum[i]+t['km']/2)
    else:
        a,b=sorted([snap(t['a']),snap(t['b'])])
    if t['k']=='rmf_total': a,b=iPac,iCe
    ivs.append((a,b))
    mid=P[(a+b)//2]
    reg=region((a+b)//2)
    rm=any(x.strip() in RMF for x in t['m'].split('/'))
    out.append(dict(n=t['n'],m=t['m'],k=t['k'],law=t['law'],src=t['src'],r=reg,rmf=rm,
        km=round(cum[b]-cum[a],1),
        g=[[round(x,4),round(y,4)] for x,y in P[a:b+1:2]]+[[round(P[b][0],4),round(P[b][1],4)]]))
EXTRA=[("Bitupitá",[-2.885,-41.25]),("Camocim (sede)",[-2.90,-40.84]),("Tatajuba",[-2.875,-40.66]),
("Acaraú (sede)",[-2.88,-40.12]),("Aranaú",[-2.84,-40.21]),("Itarema (sede)",[-2.92,-39.915]),("Torrões",[-2.975,-39.76]),
("Moitas",[-3.035,-39.57]),("Pacheco",[-3.687,-38.62]),("Fortim (sede)",[-4.45,-37.80]),("Peroba",[-4.655,-37.455]),
("Barra Grande",[-4.62,-37.53])]
LM=[]
for n,p in EXTRA:
    i=snap(p); LM.append(dict(n=n,i=i,ll=[round(P[i][0],4),round(P[i][1],4)],x=1))
# gaps
merged=[]
for a,b in sorted(ivs):
    if merged and a<=merged[-1][1]: merged[-1][1]=max(merged[-1][1],b)
    else: merged.append([a,b])
gaps=[]; prev=0
for a,b in merged+[[len(P)-1,len(P)-1]]:
    if a-prev>2:
        # split gaps at municipality changes for labeling
        seg=list(range(prev,a+1)); cur=None; start=prev
        for i in seg[::5]+[a]:
            m=muni(P[i])
            if cur is None: cur=m
            if m!=cur or i==a:
                gaps.append((start,i,cur,m if i!=a else None)); start=i; cur=m
    prev=max(prev,b)
G=[]
def nameAt(idx,end):
    # prohibited stretch adjacent to coast index
    best=None
    for (a,b),t in zip(ivs,out):
        if (end and abs(b-idx)<=3) or ((not end) and abs(a-idx)<=3): best=t['n']
    return best
prevm=None
for a,b,m,nxt in gaps:
    if cum[b]-cum[a]<1: continue
    s=nameAt(a,True) or (('divisa com o RN' if a==0 else ('divisa '+prevm+' / '+m if prevm else 'início do trecho')))
    e=nameAt(b,False) or ('divisa com o PI' if b>=len(P)-2 else ('divisa '+m+' / '+nxt if nxt else 'fim do trecho'))
    via=[l['n'] for l in LM if a<=l['i']<=b]
    prevm=m
    G.append(dict(s=s,e=e,via=via,m=m,r=region((a+b)//2),rmf=m in RMF,km=round(cum[b]-cum[a],1),
      g=[[round(x,4),round(y,4)] for x,y in P[a:b+1:2]]+[[round(P[b][0],4),round(P[b][1],4)]]))
for t,(a,b) in zip(out,ivs): t['c']=[round(P[(a+b)//2][0],4),round(P[(a+b)//2][1],4)]
stats={}
for r in ['poente','nascente']:
    pk=sum(cum[b]-cum[a] for (a,b),t in zip(ivs,out) if t['r']==r)
    stats[r]=dict(total=round(cum[iPac] if r=='nascente' else cum[-1]-cum[iCe]),
       proib=round(sum(o['km'] for o in out if o['r']==r and o['k']!='ok')), livre=round(sum(g['km'] for g in G if g['r']==r)+sum(o['km'] for o in out if o['r']==r and o['k']=='ok')),
       n=sum(1 for o in out if o['r']==r and o['k']!='ok'))
print(stats)
from shapely.ops import unary_union
st=unary_union(list(geoms.values()))
DZ=[]
for z in DUNAS:
    a,bb=sorted([snap(z['a']),snap(z['b'])])
    seg=P[a:bb+1]
    # inland normal from chord
    dy=seg[-1][0]-seg[0][0]; dx=(seg[-1][1]-seg[0][1])*math.cos(math.radians(seg[0][0]))
    L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L  # (x=lon-scaled, y=lat)
    deg=z['depth']/111.0
    mid=seg[len(seg)//2]
    test=Point(mid[1]+nx*deg/math.cos(math.radians(mid[0])), mid[0]+ny*deg)
    if not st.contains(test): nx,ny=-nx,-ny
    inner=[[p[0]+ny*deg, p[1]+nx*deg/math.cos(math.radians(p[0]))] for p in seg]
    poly=seg[::2]+[seg[-1]]+inner[::-1][::2]
    reg='fortaleza' if z['m']=='Fortaleza' else ('nascente' if a<=iPac else ('poente' if a>=iCe else 'fortaleza'))
    DZ.append(dict(n=z['n'],m=z['m'],k=z['k'],law=z['law'],src=z['src'],r=reg,g=[[round(x,4),round(y,4)] for x,y in poly]))
base=json.load(open('dados/base.json'))
json.dump(dict(S={k:list(v) for k,v in S.items()},T=out,G=G,stats=stats,base=base,
  rmf=sorted(RMF),LM=LM,DZ=DZ),open('dados/mapdata.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print(os.path.getsize('dados/mapdata.json'))
for o in out: print(o['r'],o['n'],o['km'])
