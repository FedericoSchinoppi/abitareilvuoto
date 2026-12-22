#!/usr/bin/env python3
"""Allarga la mappa di mappa.html con un anello di città presa da OpenStreetMap.

Uso:  python3 sorgenti/espandi-mappa.py <cartella con i file .osm dell'anello> <margine in metri>
Il file .osm si scarica da api.openstreetmap.org/api/0.6/map?bbox=… (a tessere).

Coordinate mappa: metri, x verso est, y verso sud, origine in lat 45.484513, lon 9.192000
(ricavata confrontando 103 edifici: errore medio 1,2 m).
Si aggiunge solo ciò che sta FUORI dal rettangolo attuale (MAP.R), quindi la parte già disegnata non cambia.
Altezze come nel resto della mappa: piani × 3,3 + 1,5 m; senza dati 18 / 21,3 / 24,6 m.
"""
import json, math, sys, glob, pathlib, xml.etree.ElementTree as ET

ROOT=pathlib.Path(__file__).resolve().parent.parent
LAT0,LON0=45.484512786575976,9.191999834554954
K=111320.0;KC=K*math.cos(math.radians(45.486))
def P(la,lo):return ((lo-LON0)*KC,-(la-LAT0)*K)

src=sys.argv[1];MARG=float(sys.argv[2])
html=(ROOT/'mappa.html').read_text(encoding='utf-8')
i=html.index('const MAP=');j=html.index('\n',i);M=json.loads(html[i+10:j].rstrip(';'))
R0=M['R'];R1=[R0[0]-MARG,R0[1]-MARG,R0[2]+MARG,R0[3]+MARG]
# l'anello = 4 strisce che non si sovrappongono
STRIPS=[(R1[0],R1[1],R1[2],R0[1]),(R1[0],R0[3],R1[2],R1[3]),(R1[0],R0[1],R0[0],R0[3]),(R0[2],R0[1],R1[2],R0[3])]
inside0=lambda x,y:R0[0]<=x<=R0[2] and R0[1]<=y<=R0[3]
inR1=lambda x,y:R1[0]<=x<=R1[2] and R1[1]<=y<=R1[3]

nodes={};ways={};rels=[];trees=set()
for f in sorted(glob.glob(src+'/*.osm')):
    t=ET.parse(f).getroot()
    for n in t.iter('node'):
        nid=n.get('id');nodes[nid]=(float(n.get('lat')),float(n.get('lon')))
        if any(x.get('k')=='natural' and x.get('v')=='tree' for x in n.iter('tag')):trees.add(nid)
    for w in t.iter('way'):ways[w.get('id')]=({x.get('k'):x.get('v') for x in w.iter('tag')},[x.get('ref') for x in w.iter('nd')])
    for r in t.iter('relation'):
        tags={x.get('k'):x.get('v') for x in r.iter('tag')}
        if tags.get('type')=='multipolygon':rels.append((r.get('id'),tags,[(m.get('ref'),m.get('role')) for m in r.iter('member') if m.get('type')=='way']))
rels={r[0]:r for r in rels}.values()

def pts(nds):
    if not all(r in nodes for r in nds):return None
    return [P(*nodes[r]) for r in nds]
def area(p):return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
def cen(p):
    A=area(p)
    if abs(A)<1e-9:return sum(q[0] for q in p)/len(p),sum(q[1] for q in p)/len(p)
    X=sum((p[i][0]+p[(i+1)%len(p)][0])*(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1]) for i in range(len(p)))
    Y=sum((p[i][1]+p[(i+1)%len(p)][1])*(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1]) for i in range(len(p)))
    return X/(6*A),Y/(6*A)
def ring(p,cw=True):   # anello chiuso -> senza punto finale ripetuto, verso come la mappa (area con segno negativa)
    if len(p)>1 and p[0]==p[-1]:p=p[:-1]
    if (area(p)>0)==cw:p=p[::-1]
    return p
def clip_poly(p,b):   # Sutherland–Hodgman su un rettangolo
    x0,y0,x1,y1=b
    for inside,inter in [(lambda q:q[0]>=x0,lambda a,c:(x0,a[1]+(c[1]-a[1])*(x0-a[0])/(c[0]-a[0]))),
                         (lambda q:q[0]<=x1,lambda a,c:(x1,a[1]+(c[1]-a[1])*(x1-a[0])/(c[0]-a[0]))),
                         (lambda q:q[1]>=y0,lambda a,c:(a[0]+(c[0]-a[0])*(y0-a[1])/(c[1]-a[1]),y0)),
                         (lambda q:q[1]<=y1,lambda a,c:(a[0]+(c[0]-a[0])*(y1-a[1])/(c[1]-a[1]),y1))]:
        out=[]
        for k in range(len(p)):
            a,c=p[k-1],p[k]
            if inside(c):
                if not inside(a):out.append(inter(a,c))
                out.append(c)
            elif inside(a):out.append(inter(a,c))
        p=out
        if not p:return []
    return p
def clip_line(p,b):   # pezzi di polilinea dentro il rettangolo
    x0,y0,x1,y1=b;res=[];cur=[]
    for k in range(len(p)-1):
        (ax,ay),(cx,cy)=p[k],p[k+1];t0,t1=0.0,1.0;dx,dy=cx-ax,cy-ay;ok=True
        for pp,qq in ((-dx,ax-x0),(dx,x1-ax),(-dy,ay-y0),(dy,y1-ay)):
            if pp==0:
                if qq<0:ok=False;break
            else:
                r=qq/pp
                if pp<0:t0=max(t0,r)
                else:t1=min(t1,r)
        if not ok or t0>t1:
            if len(cur)>1:res.append(cur)
            cur=[];continue
        A=(ax+dx*t0,ay+dy*t0);C=(ax+dx*t1,ay+dy*t1)
        if not cur or abs(cur[-1][0]-A[0])>1e-6 or abs(cur[-1][1]-A[1])>1e-6:
            if len(cur)>1:res.append(cur)
            cur=[A]
        cur.append(C)
        if t1<1:res.append(cur);cur=[]
    if len(cur)>1:res.append(cur)
    return res
r1=lambda v:round(v,1)
flat=lambda p,f=r1:[f(v) for q in p for v in q]

# ---------------- edifici ----------------
OLTRE=M['G'].index('oltre')
old_c=[]
for b in M['B']:
    for mh,ph,rr in b[6]:old_c.append(cen([(rr[0][k],rr[0][k+1]) for k in range(0,len(rr[0]),2)]))
def height(tags,seed):
    h=tags.get('height','').replace(',','.').split(' ')[0]
    try:return round(float(h),1)
    except ValueError:pass
    lv=tags.get('building:levels','').replace(',','.')
    try:return round(float(lv)*3.3+1.5,1)
    except ValueError:return [18,21.3,24.6][seed%3]
SKIP_B={'roof','construction','ruins','no'}
newB=[]
def add_building(tags,outer,inners,seed):
    if tags.get('building') in SKIP_B or tags.get('location')=='underground':return
    c=cen(outer)
    if inside0(*c) or not inR1(*c):return
    if any((o[0]-c[0])**2+(o[1]-c[1])**2<25 for o in old_c):return
    o=clip_poly(ring(outer),R1)
    if len(o)<3 or abs(area(o))<12:return
    rings=[flat(ring(o))]+[flat(ring(h,False)) for h in inners if len(h)>=3 and all(inR1(*q) for q in h)]
    newB.append([OLTRE,1900,0,0,0,0,[[0,height(tags,seed),rings]]])
for wid,(tags,nds) in ways.items():
    if 'building' in tags and len(nds)>=4 and nds[0]==nds[-1]:
        p=pts(nds)
        if p:add_building(tags,p,[],int(wid))
for rid,tags,mem in rels:
    if 'building' not in tags:continue
    outs=[m for m in mem if m[1]=='outer'];ins=[m for m in mem if m[1]=='inner']
    if len(outs)!=1 or outs[0][0] not in ways:continue
    o=pts(ways[outs[0][0]][1])
    if not o:continue
    hs=[pts(ways[m[0]][1]) for m in ins if m[0] in ways];hs=[h for h in hs if h]
    add_building(tags,o,hs,int(rid))

# ---------------- aree ----------------
def acat(t):
    if t.get('leisure') in('park','garden','dog_park','playground','recreation_ground') or t.get('landuse')=='recreation_ground':return 'p'
    if t.get('landuse') in('grass','flowerbed','meadow','village_green') or t.get('natural') in('grassland','scrub'):return 'g'
    if t.get('landuse')=='construction':return 'c'
    if t.get('leisure') in('pitch','sports_centre'):return 's'
    if (t.get('highway')=='pedestrian' and t.get('area')=='yes') or t.get('place')=='square':return 'w'
    if t.get('landuse')=='railway':return 'r'
    return None
newA=[]
def add_area(cat,p):
    for S in STRIPS:
        q=clip_poly(ring(p),S)
        if len(q)>=3 and abs(area(q))>20:newA.append([cat,0,flat(ring(q),round)])
for wid,(tags,nds) in ways.items():
    c=acat(tags)
    if c and len(nds)>=4 and nds[0]==nds[-1]:
        p=pts(nds)
        if p:add_area(c,p)
for rid,tags,mem in rels:
    c=acat(tags)
    if not c:continue
    for ref,role in mem:
        if role=='outer' and ref in ways and ways[ref][1][0]==ways[ref][1][-1]:
            p=pts(ways[ref][1])
            if p:add_area(c,p)

# ---------------- strade, binari, alberi ----------------
HW={'primary':'secondary','primary_link':'secondary_link','trunk':'secondary','trunk_link':'secondary_link','secondary':'secondary','secondary_link':'secondary_link',
    'tertiary':'tertiary','tertiary_link':'tertiary_link','residential':'residential','living_street':'residential','unclassified':'unclassified','service':'service',
    'pedestrian':'pedestrian','footway':'footway','path':'path','cycleway':'footway'}
newW=[];newL=[]
for wid,(tags,nds) in ways.items():
    if tags.get('tunnel') in('yes','building_passage') or tags.get('layer','0').startswith('-'):continue
    cls=HW.get(tags.get('highway'))
    rl={'rail':'r','tram':'t','light_rail':'t'}.get(tags.get('railway'))
    if not cls and not rl:continue
    if cls=='pedestrian' and tags.get('area')=='yes':continue
    p=pts(nds)
    if not p:continue
    for S in STRIPS:
        for seg in clip_line(p,S):
            if sum(math.dist(seg[k],seg[k+1]) for k in range(len(seg)-1))<3:continue
            if cls:newW.append([cls,flat(seg,round)])
            else:newL.append([rl,flat(seg,round)])
newT=[]
for nid in trees:
    x,y=P(*nodes[nid])
    if inR1(x,y) and not inside0(x,y):newT.append([round(x),round(y),0,0])

M['B']+=newB;M['A']+=newA;M['W']+=newW;M['L']+=newL;M['T']+=newT;M['R']=[round(v) for v in R1]
html=html[:i]+'const MAP='+json.dumps(M,separators=(',',':'),ensure_ascii=False)+';'+html[j:]
(ROOT/'mappa.html').write_text(html,encoding='utf-8')
print(f'aggiunti: {len(newB)} edifici, {len(newA)} aree, {len(newW)} strade, {len(newL)} binari, {len(newT)} alberi · nuovo bordo {M["R"]}')
