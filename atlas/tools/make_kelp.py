"""Deterministic hand-printed marine chart artwork. No external source assets."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import math, random

W,H=720,1440
S=2
ROOT=Path(__file__).resolve().parents[1]
random.seed(607)
rng=np.random.default_rng(607)
NAVY=(14,65,110); INK=(8,49,88); CREAM=(239,225,175); CORAL=(238,104,66)
SEAFOAM=(67,151,150)
def coords(points): return [(int(x*S),int(y*S)) for x,y in points]
def line(draw, points, color, width=1): draw.line(coords(points),fill=color,width=max(1,int(width*S)),joint="curve")
def poly(draw, points, color): draw.polygon(coords(points),fill=color)
def ellipse(draw,x,y,rx,ry,color): draw.ellipse((int((x-rx)*S),int((y-ry)*S),int((x+rx)*S),int((y+ry)*S)),fill=color)

def rock(draw,cx,cy,rx,ry):
    r=random.Random(int(cx*17+cy*39))
    pts=[]
    for j in range(29):
        a=j/29*2*math.pi
        z=r.uniform(.76,1.12)
        pts.append((cx+math.cos(a)*rx*z,cy+math.sin(a)*ry*z))
    poly(draw,[(cx+(x-cx)*1.6,cy+(y-cy)*1.5) for x,y in pts],(49,120,130))
    poly(draw,[(cx+(x-cx)*1.24,cy+(y-cy)*1.25) for x,y in pts],(95,165,153))
    poly(draw,pts,(193,91,69))
    poly(draw,[(cx+(x-cx)*.88-4,cy+(y-cy)*.75-4) for x,y in pts],(243,149,96))
    for _ in range(140):
        x=cx+r.uniform(-rx,rx);y=cy+r.uniform(-ry,ry)
        if ((x-cx)/rx)**2+((y-cy)/ry)**2<.72:
            line(draw,[(x,y),(x+r.uniform(-5,5),y-r.uniform(1,7))],r.choice([(245,202,140),(162,70,63),(133,71,59)]),r.uniform(.35,1.2))
    line(draw,pts[4:16],(241,210,153),1.15)
def water():
    im=Image.new("RGB",(W*S,H*S),NAVY);d=ImageDraw.Draw(im)
    # Meandering currents: curved editorial white ink hatch, weighted in upper water.
    for i in range(23):
        y0=28+i*13
        pts=[(x,y0+86*math.sin(x/240+.7)+15*math.sin(x/101+i*.15)) for x in range(-10,740,4)]
        # line broken irregularly into brush passages
        for j in range(0,len(pts)-3,random.randint(9,15)):
            if random.random()<.80:
                line(d,pts[j:j+random.randint(3,9)],random.choice([CREAM,(151,203,193),(67,132,160)]),random.uniform(.45,1.6))
    for i in range(12):
        pts=[(x,220+i*10+41*math.sin(x/180+i*.06)) for x in range(-10,740,5)]
        for j in range(0,len(pts)-4,12):
            if random.random()<.68: line(d,pts[j:j+random.randint(4,10)],(143,187,181),random.uniform(.5,1.4))
    # Reef outcrops and shoal, off upper right corner rather than filling composition.
    for x,y,rx,ry in [(698,25,112,53),(592,92,45,22),(695,144,62,40),(533,31,29,17),(655,223,32,15),(468,170,18,11)]:
        rock(d,x,y,rx,ry)
    # Small shoaling fish, each with diamond body and tail, in the eddy.
    for i in range(42):
        a=random.uniform(0,2*math.pi)
        x=350+math.cos(a)*120+random.uniform(-22,22)
        y=142+math.sin(a)*60+random.uniform(-22,22)
        angle=a+math.pi/2
        dx,dy=math.cos(angle),math.sin(angle); nx,ny=-dy,dx
        L=random.uniform(4,8)
        poly(d,[(x+dx*L,y+dy*L),(x+nx*2,y+ny*2),(x-dx*L*.7,y-dy*L*.7),(x-nx*2,y-ny*2)],(179,204,197))
        poly(d,[(x-dx*L*.5,y-dy*L*.5),(x-dx*L*1.25+nx*2,y-dy*L*1.25+ny*2),(x-dx*L*1.25-nx*2,y-dy*L*1.25-ny*2)],(217,217,184))
    # Sparse streaks align with the tidal sheet.
    for _ in range(1800):
        x=random.uniform(0,W);y=random.uniform(290,H)
        z=random.uniform(1,5)
        line(d,[(x,y),(x+z,y-z*.35)],random.choice([(19,79,125),(29,88,129),(11,56,95)]),.55)
    # Ropes exactly match dynamic Godot clump locations.
    for row,b in enumerate(range(420,2041,105)):
        start=max(0,(b-1440)/.62)
        end=min(720,(b-320)/.62)
        if end<start:continue
        pts=[(start,b-start*.62),(end,b-end*.62)]
        line(d,[(x+1.4,y+2.0)for x,y in pts],INK,3.8)
        line(d,pts,(208,188,133),2.7);line(d,[(x,y-.8)for x,y in pts],CREAM,.85)
        for n in range(0,12):
            x=22+126*n+(row%2)*25;y=b-.62*x
            if x<start or x>end or x<0 or x>W:continue
            ellipse(d,x+1.5,y+2,8.2,7.7,INK)
            ellipse(d,x,y,7.5,7.2,CORAL)
            ellipse(d,x-2.2,y-2.2,2.5,2.3,(255,177,104))
            line(d,[(x-4,y+4),(x+1,y+6)],(164,69,53),.8)
    im=im.resize((W,H),Image.Resampling.LANCZOS)
    # Print grain: correlated fibres, ink mottling and occasional paper fleck.
    arr=np.asarray(im,dtype=np.float32)
    noise=rng.normal(0,3.7,(H,W,1))
    coarse=rng.integers(0,256,(90,45),dtype=np.uint8)
    coarse=np.asarray(Image.fromarray(coarse).resize((W,H),Image.Resampling.BILINEAR),dtype=np.float32)
    arr+=noise+(coarse[:,:,None]-127)*.055
    fleck=rng.random((H,W))<.014
    arr[fleck]=arr[fleck]*.79+np.array([233,220,178])*.21
    Image.fromarray(np.uint8(np.clip(arr,0,255))).save(ROOT/'assets/kelp.png',optimize=True)

def bez(p0,p1,p2,p3,t):
    return tuple((1-t)**3*p0[i]+3*(1-t)**2*t*p1[i]+3*(1-t)*t*t*p2[i]+t**3*p3[i] for i in range(2))
def blade(d,start,angle,length,width,color,curve):
    x,y=start; dx,dy=math.cos(angle),math.sin(angle);nx,ny=-dy,dx
    end=(x+dx*length,y+dy*length)
    pts=[bez(start,(x+dx*length*.27+nx*curve,y+dy*length*.27+ny*curve),(x+dx*length*.84-nx*curve*.6,y+dy*length*.84-ny*curve*.6),end,t/20) for t in range(21)]
    upper=[];lower=[]
    for i,(xx,yy) in enumerate(pts):
        t=i/20; w=width*math.sin(math.pi*t)**.8
        upper.append((xx+nx*w,yy+ny*w));lower.append((xx-nx*w,yy-ny*w))
    poly(d,upper+lower[::-1],color)
    line(d,pts,tuple(int(c*.62+195*.38) for c in color),.48)
def kelp_sprite(n):
    # Anchor (34, 4), trailing fronds sweep down and slightly left.
    im=Image.new("RGBA",(74*S,113*S),(0,0,0,0));d=ImageDraw.Draw(im)
    r=random.Random(233+n*9)
    shades=[(105,171,68),(175,196,72),(201,208,91),(59,137,84),(74,154,102)] if n%2==0 else [(45,138,111),(70,154,96),(104,180,89),(38,124,102)]
    for j in range(8):
        x=34+r.uniform(-3,3);y=7+r.uniform(-2,3)
        ang=math.pi*.59+r.uniform(-.36,.38);ln=r.uniform(37,87)
        blade(d,(x,y),ang,ln,r.uniform(1.25,2.7),r.choice(shades),r.uniform(-12,11))
        for k in range(2):
            t=r.uniform(.25,.72);xx=x+math.cos(ang)*ln*t;yy=y+math.sin(ang)*ln*t
            blade(d,(xx,yy),ang+r.choice([-.55,.6]),r.uniform(10,26),r.uniform(.7,1.8),r.choice(shades),r.uniform(-4,4))
    ellipse(d,34,5,2.6,2.7,(212,207,148))
    im=im.resize((74,113),Image.Resampling.LANCZOS)
    arr=np.asarray(im).copy(); mask=(arr[:,:,3]>0)&(rng.random((113,74))<.1)
    arr[mask,3]=np.uint8(arr[mask,3]*.68);Image.fromarray(arr).save(ROOT/f'assets/kelp_frond{n}.png',optimize=True)

if __name__=='__main__':
    water()
    for n in range(4):kelp_sprite(n)
