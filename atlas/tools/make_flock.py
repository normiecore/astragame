"""Build original printed tidal-flat artwork and tiny shorebird sprite."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import random, math

OUT=Path(__file__).resolve().parent.parent/'assets'
OUT.mkdir(exist_ok=True)
W,H=720,1440
S=2
random.seed(196)
rng=np.random.default_rng(196)
PAPER=(247,203,183)
INK=(44,65,108)
BLUE=(77,102,148)
WATER=(83,110,153)
CREAM=(255,233,199)
CORAL=(204,83,56)
RUST=(175,63,46)
image=Image.new('RGB',(W*S,H*S),PAPER)
d=ImageDraw.Draw(image)
def poly(coords,color):
    d.polygon([(round(x*S),round(y*S)) for x,y in coords],fill=color)
def line(coords,color,width=1):
    d.line([(round(x*S),round(y*S)) for x,y in coords], fill=color,width=max(1,round(width*S)),joint="curve")
def dot(x,y,r,c):
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
def smooth(points, steps=16):
    pts=[points[0]]+list(points)+[points[-1]]
    result=[]
    for i in range(1,len(pts)-2):
        p0,p1,p2,p3=[np.array(p) for p in pts[i-1:i+3]]
        for t in np.arange(steps)/steps:
            v=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
            result.append(tuple(v))
    return result+[points[-1]]
def pool(pts):
    p=smooth(pts+[pts[0]],15)
    poly(p,WATER)
    # horizontal print-cut sparkles, clipped to pool footprint
    mask=Image.new('1',image.size)
    ImageDraw.Draw(mask).polygon([(int(x*S),int(y*S)) for x,y in p],fill=1)
    hatch=Image.new('RGB',image.size,WATER)
    hd=ImageDraw.Draw(hatch)
    for yy in range(0,H,5):
        for _ in range(35):
            xx=random.uniform(0,W); length=random.uniform(3,21)
            hd.line((xx*S,yy*S,(xx+length)*S,yy*S),fill=(181,173,177),width=S)
    image.paste(hatch,(0,0),mask)
def branch(x,y,angle,length,depth,width):
    # naturally bifurcating ebb-water drainage lines
    n=max(5,int(length/8)); pts=[(x,y)]
    a=angle
    for k in range(n):
        a += random.uniform(-.25,.25)
        x+=math.cos(a)*length/n;y+=math.sin(a)*length/n
        pts.append((x,y))
    for i in range(len(pts)-1):
        line(pts[i:i+2], BLUE if depth<=1 else INK, max(.35,width*(1-.78*i/len(pts))))
    if depth:
        for k in [int(n*.42),int(n*.72),n]:
            px,py=pts[k]
            side=random.choice([-1,1])
            branch(px,py,a+side*random.uniform(.45,1.22), length*random.uniform(.42,.67),depth-1,width*.48)
        branch(x,y,a+random.uniform(-.35,.35),length*.47,depth-1,width*.55)
# Drying pools across upper boundary; shallow ripple flecks around the edge.
pool([(-70,-30),(140,-30),(182,15),(154,40),(37,48),(-10,66),(-45,52)])
pool([(232,-10),(288,-36),(473,-14),(465,14),(404,30),(337,22),(290,39),(240,20)])
pool([(-40,99),(15,75),(62,89),(85,116),(42,145),(-10,138)])
pool([(83,65),(126,60),(180,76),(179,98),(147,107),(102,90)])
for _ in range(1500):
    x=random.gauss(120,105);y=random.gauss(170,65)
    if 0<=x<W and 60<y<295:
        dot(x,y,random.uniform(.35,.95),random.choice([(114,104,132),(224,144,131),(239,169,150)]))
# Delicate tide-ripple arcs trace the fading pool shapes.
for r in range(8,78,5):
    coords=[(165+math.cos(a)*r*1.5,50+math.sin(a)*r) for a in np.linspace(.14,1.34,65)]
    line(coords,(248,224,201),.55)
# Multiple tributaries reaching toward but never crowding the flock's open space.
for args in [(487,-20,2.02,188,3,3.4),(722,249,2.42,170,3,2.3),(-21,450,-.52,91,3,2.3),(730,835,3.24,102,3,2.1),(-20,1058,-.55,131,3,2.8),(560,1137,-2.52,154,3,2.5),(734,1126,-2.18,141,2,1.8)]:
    branch(*args)
# Sinuous wet channel at bottom, under banks of reeds.
pool([(-30,1292),(51,1251),(170,1272),(225,1317),(317,1313),(389,1269),(490,1237),(608,1245),(748,1219),(768,1346),(625,1353),(495,1332),(340,1378),(220,1370),(97,1335),(-30,1362)])
# Dense reed banks, individual ink strokes and awns; leave channel visible.
def reeds(cx,cy,rx,ry,n):
    for _ in range(n):
        a=random.random()*math.tau
        r=math.sqrt(random.random())
        x=cx+math.cos(a)*rx*r; y=cy+math.sin(a)*ry*r
        h=random.uniform(12,57); lean=random.uniform(4,18)
        c=random.choice([CORAL,RUST,(221,116,73),(232,144,92)])
        pts=[(x,y),(x+lean*.4,y-h*.52),(x+lean,y-h)]
        line(smooth(pts,6),c,random.uniform(.7,1.7))
        for t in (.48,.67,.82):
            px=x+lean*t;py=y-h*t
            side=random.choice([-1,1])
            line([(px,py),(px+side*random.uniform(2,7),py-random.uniform(5,13))],c,.65)
        line([(x+lean,y-h),(x+lean+2,y-h-4)],RUST,1.7)
reeds(42,1292,104,43,270); reeds(157,1288,102,27,205)
reeds(463,1255,123,34,280); reeds(687,1221,100,40,205)
reeds(160,1410,205,80,390); reeds(570,1402,280,83,510)
# Observation shelter on stilts and tiny two people, printed storybook perspective.
sx,sy=542,1236
# boardwalk pier posts and deck
for x in range(604,752,17):
    line([(x,1295+(x-604)*.33),(x,1335+(x-604)*.33)],INK,3.5)
poly([(598,1274),(735,1318),(735,1331),(598,1287)],CREAM)
for x in range(601,739,8):
    y=1275+(x-598)*.321
    line([(x,y),(x,y+12)],(184,104,78),.8)
line([(598,1265),(734,1308)],INK,3); line([(598,1278),(734,1321)],INK,1.3)
for x in range(602,743,21):
    y=1265+(x-598)*.32
    line([(x,y),(x,y+17)],INK,1.6)
# hut walls, planks and hatching
for x,y in [(536,1286),(584,1316),(642,1293)]:
    line([(x,y),(x,y+45)],INK,5)
poly([(530,1213),(590,1230),(590,1307),(530,1286)],(227,148,104))
poly([(590,1230),(647,1203),(647,1281),(590,1307)],(192,98,67))
for x in range(534,590,5):
    line([(x,1213+(x-530)*.28),(x,1286+(x-530)*.35)],RUST,.7)
for x in range(593,647,5):
    line([(x,1230-(x-590)*.48),(x,1307-(x-590)*.46)],INK,.7)
poly([(539,1235),(581,1247),(581,1258),(539,1245)],INK)
poly([(523,1209),(583,1188),(655,1202),(592,1228)],BLUE)
line([(523,1209),(592,1228),(655,1202)],CREAM,2.4)
for _ in range(272):
    t=random.random();u=random.random()
    x=523+60*t+72*u;y=1209-21*t+14*u
    dot(x,y,random.uniform(.25,.58),CREAM)
# walking observers
for x,y,c in [(660,1280,CORAL),(675,1285,INK)]:
    line([(x,y+4),(x-2,y+11)],INK,1.3);line([(x,y+4),(x+3,y+11)],INK,1.2)
    poly([(x-3,y-6),(x+3,y-6),(x+4,y+4),(x-4,y+4)],c)
    dot(x,y-8,2.9,CREAM);line([(x-4,y-9),(x+4,y-9)],INK,.9)
# Subtle paper and ink grain: fibrous multi-scale texture and local print speckles.
arr=np.array(image).astype(np.float32)
hh,ww=arr.shape[:2]
fine=rng.normal(0,4.1,(hh,ww))
coarse=Image.fromarray(np.uint8(rng.uniform(65,191,(90,45))),"L").resize((ww,hh),Image.Resampling.BICUBIC)
mottled=(np.array(coarse,dtype=np.float32)-128)*.11
grain=(fine+mottled)[...,None]
arr=np.clip(arr+grain,0,255)
image=Image.fromarray(arr.astype(np.uint8))
image=image.resize((W,H),Image.Resampling.LANCZOS)
image.save(OUT/'flock.png',optimize=True)
# A tiny original bird stamp, navy wings and cream body with an ink-offset feel.
bird=Image.new('RGBA',(40,32),(0,0,0,0));bd=ImageDraw.Draw(bird)
bd.polygon([(3,16),(10,9),(19,12),(24,3),(29,5),(25,14),(36,20),(23,19),(19,23),(14,18)],fill=INK+(255,))
bd.polygon([(7,15),(17,13),(25,8),(22,15),(27,19),(19,18),(15,21)],fill=CREAM+(255,))
bd.ellipse((25,12,31,16),fill=CREAM+(255,))
bd.line((30,14,36,12),fill=INK+(255,),width=2)
bird.save(OUT/'flock_bird.png')
