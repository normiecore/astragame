from PIL import Image, ImageDraw
import random, math, numpy as np, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
W,H=720,1440
rng=random.Random(172)
S=2
im=Image.new('RGB',(W*S,H*S),'#ed593d')
d=ImageDraw.Draw(im)
INK='#18366f'; NAVY='#123267'; CREAM='#ffdfad'; DARK='#294475'; WHITE='#fff0d0'
C=(175,650); R=[142,280,462,645,830,1040,1260]
def p(a,r,j=0):
    # gently uneven eccentric contours, consistent shared edges
    return (C[0]+(r+12*math.sin(3*a+.85)+8*math.sin(5*a+.15))*math.cos(a), C[1]+(r+12*math.sin(3*a+.85)+8*math.sin(5*a+.15))*math.sin(a)*.965)
def scale(pts): return [(round(x*S),round(y*S)) for x,y in pts]
def poly(pts,c):d.polygon(scale(pts),fill=c)
def line(pts,c,w=1):d.line(scale(pts),fill=c,width=max(1,round(w*S)),joint='curve')
def ellipse(x,y,rx,ry,c):d.ellipse((int((x-rx)*S),int((y-ry)*S),int((x+rx)*S),int((y+ry)*S)),fill=c)
def arc(a,b,r,n=34):return [p(a+(b-a)*k/n,r) for k in range(n+1)]
def ring(a,b,r1,r2):return arc(a,b,r2)+list(reversed(arc(a,b,r1)))
base=[.05,.80,1.55,2.29,3.00,3.77,4.48,5.22,5.86,6.33318530718]
colors=[['#f79e81','#ff9977','#fc7976','#f8b095','#fda28a'],['#f05279','#df4874','#f1628c','#f56c83','#fb9289'],['#f34e34','#f54b37','#fb603b','#ee3450','#ec6681'],['#ff4744','#f65b38','#e23e45','#fa8a71'],['#f44336','#ee473b','#f04b48']]
meta=[]
for j in range(len(R)-1):
    angles=base if j==0 else [x+(.16*math.sin(i*1.8+j) if i not in [0,len(base)-1] else .04*j) for i,x in enumerate(base)]
    if j>0:angles=sorted(angles+[.25+j*.14, 1.9+j*.11, 4.9+j*.12])
    angles[-1]=angles[0]+math.tau
    pal=colors[min(j,len(colors)-1)]
    for k,(a,b) in enumerate(zip(angles,angles[1:])):
        pts=ring(a,b,R[j],R[j+1])
        c=rng.choice(pal)
        # selected chalk-white harvesting beds
        if (j,k) in [(2,1),(3,4),(2,5)]:c='#ffeacb'
        poly(pts,c)
        # rake textures, clipped to shape using localized polar marks
        if rng.random()<.50:
            for q in range(14):
                rr=R[j]+16+q*(R[j+1]-R[j]-32)/13
                start=a+.055;end=b-.055
                if end>start:line(arc(start,end,rr,22),'#f9c3ad' if c!='#ffeacb' else '#c1a7ae',.6)
        # individual stippled ink accents within bed
        for q in range(35):
            aa=rng.uniform(a+.02,b-.02);rr=rng.uniform(R[j]+6,R[j+1]-6)
            x,y=p(aa,rr)
            if -4<x<W+4 and -4<y<H+4:
                ellipse(x,y,.65,.65,'#e76a65' if c!='#ffeacb' else '#ad9ead')
        line(pts+[pts[0]],INK,10)
        line(pts+[pts[0]],CREAM,8)
        if j==0:
            gate=p((a+b)*.5,R[0]+1)
            meta.append({'a':a,'b':b,'gate':[round(gate[0],3),round(gate[1],3)],'points':pts})
# reservoir in front, dark ink outline and bright berm
circle=arc(0,math.tau,R[0],128)
poly(circle,NAVY);line(circle+[circle[0]],INK,14);line(circle+[circle[0]],CREAM,11)
# stippled berms, tiny dark gravel marks
for j,r in enumerate(R):
    for i in range(int(r*3.3)):
        a=rng.uniform(0,math.tau);x,y=p(a,r)
        if 0<=x<W and 0<=y<H:
            dx=rng.uniform(-2.4,2.4);dy=rng.uniform(-2.4,2.4)
            ellipse(x+dx,y+dy,rng.choice([.35,.55,.8]),.55,DARK)
# winding tidal creek branches at upper right, a continuous carved graphic ribbon
def bez(ctrl,n=170):
    # interpolate using cubic Bezier each leg
    pts=[]
    for i in range(0,len(ctrl)-1,3):
        p0,p1,p2,p3=ctrl[i:i+4]
        for k in range(n//max(1,(len(ctrl)-1)//3)):
            t=k/(n//max(1,(len(ctrl)-1)//3));u=1-t
            pts.append(tuple(u**3*p0[z]+3*u*u*t*p1[z]+3*u*t*t*p2[z]+t**3*p3[z] for z in (0,1)))
    pts.append(ctrl[-1]);return pts
for path in [
[(760,22),(590,140),(696,310),(582,382),(435,489),(667,463),(634,637),(612,831),(785,839),(744,1005)],
[(623,570),(723,499),(761,485),(793,473)],
[(642,796),(527,863),(593,1008),(785,1068)]]:
    pts=bez(path)
    line(pts,INK,39);line(pts,CREAM,34);line(pts,INK,24)
    for q in range(8,len(pts)-8,9):
        v=pts[q];vv=pts[q+2];dx=vv[0]-v[0];dy=vv[1]-v[1];l=max(.1,math.hypot(dx,dy));ox=rng.uniform(-7,7)
        line([(v[0]-dy/l*ox,v[1]+dx/l*ox),(vv[0]-dy/l*ox,vv[1]+dx/l*ox)],WHITE,.65)
# water ripples, staggered broken arcs
for rad in [111,117,125,79]:
    for start in [-2.8,-1.5,.35,1.35,2.3]:
        line(arc(start,start+rng.uniform(.22,.56),rad,10),WHITE,1.0)
# white gull marks
def gull(x,y,a):
    pts=[(-12,0),(-5,-3),(0,0),(6,-4),(13,-5),(6,1),(1,3),(-3,2)]
    xy=[(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in pts]
    poly(xy,WHITE)
for x,y,a in [(132,592,.2),(218,693,-.3),(111,731,-.4),(254,605,.6),(69,1061,-.5)]:gull(x,y,a)
# workers: graphic printed silhouettes, tiny broad hats and salt rake
def worker(x,y,ang=0):
    def tr(v):u,w=v;return(x+u*math.cos(ang)-w*math.sin(ang),y+u*math.sin(ang)+w*math.cos(ang))
    def L(pts,c,w=1):line([tr(x) for x in pts],c,w)
    def P(pts,c):poly([tr(x) for x in pts],c)
    L([(-2,2),(-5,11),(-8,15)],INK,3);L([(1,3),(5,12),(9,15)],INK,3)
    P([(-4,-7),(4,-7),(5,4),(-3,5)],'#f85b3a')
    L([(3,-4),(12,0),(17,7)],INK,1.9)
    L([(10,0),(22,23)],INK,1.6);L([(15,27),(29,19)],INK,2)
    for t in range(4):L([(16+t*4,26-t*2),(17+t*4,29-t*2)],INK,1)
    u,v=tr((0,-9));ellipse(u,v,5.8,3.1,INK);ellipse(u,v-.8,5.3,2.4,WHITE)
for j in range(20):
    a=rng.uniform(0,math.tau);r=rng.choice([215,365,540,730,915])
    x,y=p(a,r)
    if 18<x<W-18 and 80<y<H-100 and abs(x-640)>45:worker(x,y,rng.uniform(-.65,.65))
# flamingos in loose cluster at upper right
def flamingo(x,y):
    line([(x-3,y+2),(x-4,y+16),(x-1,y+17)],INK,1);line([(x+1,y+3),(x+1,y+13)],INK,1)
    ellipse(x,y,7,4,WHITE)
    line([(x+4,y),(x+9,y-7),(x+8,y-12),(x+5,y-14),(x+3,y-10)],WHITE,2.6)
    line([(x+3,y-10),(x+1,y-9)],INK,1.1)
for k in range(8):flamingo(356+(k%4)*23+rng.randrange(-5,6),207+(k//4)*29+rng.randrange(-7,8))
# stylized sluice gate markers at reservoir rim
for gate in meta:
    x,y=gate['gate'];a=(gate['a']+gate['b'])/2
    def tr(v):
        u,w=v
        return (x+u*math.sin(a)+w*math.cos(a),y-u*math.cos(a)+w*math.sin(a))
    poly([tr(v) for v in [(-11,-13),(11,-13),(11,13),(-11,13)]],INK)
    poly([tr(v) for v in [(-8,-10),(8,-10),(8,10),(-8,10)]],'#ea684e')
    for z in [-5,0,5]:line([tr((z,-9)),tr((z,9))],CREAM,1.2)
    line([tr((-12,12)),tr((12,12))],WHITE,3)
    ellipse(x,y,4,4,CREAM);ellipse(x,y,2,2,INK)
# downsample, then microprint grain on every color with sparse ink voids
im=im.resize((W,H),Image.Resampling.LANCZOS)
a=np.array(im).astype(np.float32);gen=np.random.default_rng(313);noise=gen.normal(0,5,(H,W,1))
a+=noise
paper=np.array([255,230,188],dtype=np.float32)
m=gen.random((H,W))<.053
a[m]=a[m]*.44+paper*.56
m=gen.random((H,W))<.019
a[m]=a[m]*.61+np.array([28,49,97],dtype=np.float32)*.39
a=np.clip(a,0,255).astype('uint8')
Image.fromarray(a).quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(ROOT/'assets'/'salt.png',optimize=True)
(ROOT/'assets'/'salt.json').write_text(json.dumps(meta,separators=(',',':')))
