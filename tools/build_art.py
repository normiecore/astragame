"""Procedural, editable coastal diorama samples; run with Blender 4.3+."""
import bpy, math, random, os, sys
from mathutils import Vector
from math import sin,cos,pi
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
random.seed(42)
def col(hex):
    h=hex.lstrip("#"); vals=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in vals)+(1,)
def mat(name,c,rough=.7,metal=0,em=0):
    m=bpy.data.materials.new(name);m.diffuse_color=col(c);m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF");b.inputs["Base Color"].default_value=col(c);b.inputs["Roughness"].default_value=rough;b.inputs["Metallic"].default_value=metal
    if em: b.inputs["Emission Color"].default_value=col(c);b.inputs["Emission Strength"].default_value=em
    return m
def setmat(o,m,smooth=False):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def mesh(name,verts,faces,m,smooth=False):
    md=bpy.data.meshes.new(name);md.from_pydata(verts,[],faces);md.update();o=bpy.data.objects.new(name,md);bpy.context.collection.objects.link(o);return setmat(o,m,smooth)
def ell(name,loc,scale,m,seg=20,rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;return setmat(o,m,True)
def cube(name,loc,scale,m,bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);setmat(o,m)
    if bevel:
        mod=o.modifiers.new("Rounded edges","BEVEL");mod.width=bevel;mod.segments=2;mod.affect="EDGES";bpy.ops.object.modifier_apply(modifier=mod.name)
        for p in o.data.polygons:p.use_smooth=True
        mod=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL");bpy.ops.object.modifier_apply(modifier=mod.name)
    return o
def tube(name,points,r,m,res=2):
    c=bpy.data.curves.new(name,"CURVE");c.dimensions="3D";c.resolution_u=5;c.bevel_depth=r;c.bevel_resolution=res
    s=c.splines.new("BEZIER");s.bezier_points.add(len(points)-1)
    for b,p in zip(s.bezier_points,points):b.co=p;b.handle_left_type=b.handle_right_type="AUTO"
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(m)
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target="MESH");o.select_set(False)
    return o
def cylinder(name,loc,r,depth,m,v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=name;return setmat(o,m,True)
def ringmesh(name,loc,r,zs,rs,m,n=48):
    vs=[];fs=[]
    for j,(z,rr) in enumerate(zip(zs,rs)):
        for i in range(n):
            a=2*pi*i/n; wob=1+.055*sin(3*a)+.035*cos(5*a)
            vs.append((loc[0]+r*rr*wob*cos(a),loc[1]+r*rr*wob*sin(a),loc[2]+z))
    for j in range(len(zs)-1):
        for i in range(n):
            q=j*n+i; p=j*n+(i+1)%n; fs.append((q,p,p+n,q+n))
    fs.append(tuple(reversed(range(n))));fs.append(tuple(range((len(zs)-1)*n,len(zs)*n)))
    return mesh(name,vs,fs,m,True)
def leaf(name,p,angle,len_,m):
    x,y,z=p; dx,dy=cos(angle),sin(angle); w=.075; v=[(x,y,z),(x+dx*.18-dy*w,y+dy*.18+dx*w,z+len_*.42),(x+dx*.46,y+dy*.46,z+len_), (x+dx*.18+dy*w,y+dy*.18-dx*w,z+len_*.42)]
    return mesh(name,v,[(0,1,2),(0,2,3)],m)
STYLES={
 "01_porcelain":dict(bg="D2DDD5",sea="315D62",water="CAE4D9",base="536A63",sand="EEE1C4",grass="879F82",wall="F2E9D8",roof="226D74",wood="8C674C",accent="D19857",window="FFDE9D",rocks="849C95",mist="B9DAD5",rough=.29,night=False),
 "02_woodblock":dict(bg="E7D8BB",sea="263C50",water="A4B4A3",base="2D4550",sand="D0BA92",grass="788469",wall="E6D5AC",roof="AD5038",wood="553C31",accent="B54735",window="F9D998",rocks="63766D",mist="D3C2A0",rough=.92,night=False),
 "03_nocturne":dict(bg="18263D",sea="183548",water="4F8990",base="294252",sand="C6B49F",grass="466C66",wall="7D8B8F",roof="393A58",wood="4D4549",accent="CB8158",window="FFD292",rocks="43586B",mist="536F83",rough=.68,night=True)}
def generate(key,S):
    bpy.ops.wm.read_factory_settings(use_empty=True);random.seed(42)
    M={k:mat(k,S[k],S["rough"] if k in ("wall","roof","sand","water","sea") else .75,em=.9 if k=="window" and S["night"] else 0) for k in ["sea","water","base","sand","grass","wall","roof","wood","accent","window","rocks","mist"]}
    # Sculpted slab: stepped irregular shores, not a polygonal cube.
    ringmesh("Basalt foundation",(0,0,0),2.45,[-.40,-.23,.06,.29],[.76,.98,1,.88],M["base"])
    ringmesh("Sand shelf",(0,0,0),2.39,[.26,.36,.47],[.89,1,.92],M["sand"])
    ringmesh("Garden mound",(-.22,.2,0),1.91,[.46,.54,.66],[.98,1,.91],M["grass"])
    # Layered natural stepping stones, narrow winding path.
    for i in range(11):
        t=i/10; x=-1.14+2.05*t;y=-1.45+1.62*t+.24*sin(t*pi*2);z=.51+.16*t
        ell("Path stone",(x,y,z),(.22,.16,.045),M["sand"],14,7)
    # Rounded asymmetrical cottage, tower cap and timber opening.
    cube("Cottage body",(.48,.48,1.18),(1.24,.92,1.02),M["wall"],.1)
    # Swept, exaggerated roof profile.
    vs=[]; fs=[]; n=14
    for j in range(2):
        for i in range(n):
            t=i/(n-1); x=-.24+1.49*t; z=1.71+.47*sin(pi*t)**.72
            vs.append((x,.48+(-.59 if j==0 else .59),z))
    for i in range(n-1):fs.append((i,i+1,i+1+n,i+n))
    roof=mesh("Swept roof",vs,fs,M["roof"],True)
    bpy.context.view_layer.objects.active=roof;mod=roof.modifiers.new("Roof thickness","SOLIDIFY");mod.thickness=.09;bpy.ops.object.modifier_apply(modifier=mod.name)
    for j in range(5):
        yy=.48-.53+j*.265
        tube("Glaze roof ribs",[(-.22+1.45*i/10,yy,1.76+.47*sin(pi*i/10)**.72) for i in range(11)],.023,M["water"],1)
    cube("Door",(0.47,-.01,1.02),(.32,.10,.64),M["wood"],.08)
    cube("Door amber pane",(.47,-.07,1.16),(.19,.03,.26),M["window"],.04)
    for x in [.04,.91]:
        cube("Window casing",(x,-.006,1.40),(.24,.09,.32),M["wood"],.035)
        cube("Warm glass",(x,-.057,1.4),(.17,.025,.24),M["window"],.015)
        cube("Window mullion",(x,-.074,1.4),(.02,.02,.24),M["wood"],.005)
    cylinder("Chimney",(.93,.74,2.14),.10,.50,M["wall"],16)
    cylinder("Chimney cap",(.93,.74,2.40),.15,.08,M["wood"],16)
    # Lantern tower with stacked ceramic cap; distinct silhouette.
    bx,by=-1.08,.65
    cylinder("Lantern plinth",(bx,by,.77),.30,.25,M["base"])
    ringmesh("Lantern tower",(bx,by,0),.25,[.87,1.16,1.44,1.65],[1,.87,.72,.70],M["wall"],24)
    cylinder("Lantern band",(bx,by,1.62),.25,.11,M["wood"],24)
    cylinder("Lantern glass",(bx,by,1.77),.19,.21,M["window"],24)
    for i in range(4):
        a=i*pi/2; cylinder("Lantern upright",(bx+.19*cos(a),by+.19*sin(a),1.78),.025,.25,M["wood"],8)
    ringmesh("Lantern pagoda cap",(bx,by,0),.36,[1.88,1.98,2.15,2.30],[1,.8,.36,.03],M["roof"],24)
    ell("Finial",(bx,by,2.32),(.07,.07,.07),M["accent"],12,6)
    # Small leaning tree with sculpted trunk; asymmetric cloud-like crown.
    tree=(-.58,1.28,.64)
    tube("Wind-bent trunk",[tree,(-.64,1.31,.97),(-.92,1.35,1.52),(-1.26,1.34,1.92)],.105,M["wood"],2)
    for k,(x,y,z,sx,sy,sz) in enumerate([(-1.28,1.34,2.02,.65,.42,.26),(-.75,1.4,1.83,.47,.34,.23),(-1.69,1.30,1.81,.34,.25,.18)]):
        ell("Wind-shaped canopy",(x,y,z),(sx,sy,sz),M["grass"],24,10)
    # Small pier on right, timber planks and posts.
    for i in range(7):
        x=1.7+i*.18;y=-.8
        cube("Pier plank",(x,y,.47),(.16,.61,.09),M["wood"],.02)
        if i%3==0:
            for yy in [-1.05,-.55]:cylinder("Pier piling",(x,yy,.15),.055,.66,M["wood"],12)
    # A single skiff with a curved hull and narrow interior.
    boat=(2.92,-1.25,.15)
    ell("Skiff hull",boat,(.56,.23,.13),M["roof"],24,10)
    ell("Skiff interior",(boat[0],boat[1],boat[2]+.09),(.44,.15,.045),M["wood"],20,8)
    cube("Skiff seat",(boat[0],boat[1],boat[2]+.14),(.10,.30,.03),M["sand"],.01)
    for i in range(32):
        a=random.random()*2*pi;r=random.uniform(1.55,2.05);x=r*cos(a);y=r*sin(a)
        if x>.9 and y<.15:continue
        if i%3==0:
            ell("Shore stone",(x,y,.53),(random.uniform(.13,.24),.13,random.uniform(.07,.15)),M["rocks"],12,6)
        else:
            for k in range(4):leaf("Coastal reed",(x+random.uniform(-.08,.08),y+random.uniform(-.08,.08),.53),random.random()*2*pi,random.uniform(.19,.37),M["grass"])
    # Decorative ripples as curved, inexpensive mesh geometry.
    for j in range(4):
        radius=2.56+j*.24; pts=[(radius*cos(a),radius*.90*sin(a),.055) for a in [(-2.7+i*.11) for i in range(26)]]
        tube("Foam ribbon",pts,.018 if j%2 else .026,M["water"],1)
    for j in range(5):
        x=2.05+j*.35;y=1.15+.16*sin(j)
        tube("Current mark",[(x-.25,y,.052),(x,y+.07,.054),(x+.23,y,.05)],.012,M["water"],1)
    # Sea plane with a small finite footprint in the actual game.
    cylinder("Sea disc",(0,0,-.08),3.93,.10,M["sea"],72)
    # Art-direction-specific details are real geometry, not post-processing.
    if key == "01_porcelain":
        # Cobalt inlay around the edge, and subtle glazed decorative swirls.
        for j in range(24):
            a=2*pi*j/24; r=2.03
            ell("Cobalt inlay",(r*cos(a),r*sin(a),.484),(.06,.039,.012),M["roof"],10,5)
        for i in range(5):
            x=-.02+i*.255
            tube("Ceramic painted motif",[(x,-.055,.81),(x+.04,-.058,.85),(x+.09,-.055,.81)],.008,M["roof"],1)
    elif key == "02_woodblock":
        ink=mat("Iron ink","26363C",.95)
        cream=mat("Cream impression","F8E6B9",.95)
        # Dark keyline follows the shoreline; etched patterns emulate a print.
        for r,z in [(2.16,.479),(2.06,.485)]:
            pts=[(r*(1+.055*sin(3*a)+.035*cos(5*a))*cos(a),r*(1+.055*sin(3*a)+.035*cos(5*a))*sin(a),z) for a in [2*pi*j/48 for j in range(49)]]
            tube("Printed shore keyline",pts,.014,ink,1)
        for j in range(14):
            x=-.03+j*.078
            for z in [.76,1.58]:
                tube("Facade hatching",[(x,-.035,z),(x+.045,-.042,z+.055)],.007,ink,1)
        for j in range(5):
            x=-1.28+j*.14
            tube("Tree etched bough",[(x,1.0,2.03),(x+.20,1.10,2.17),(x+.33,1.24,2.21)],.012,ink,1)
        for j in range(6):
            a=-2.8+j*.38; r=2.80
            x,y=r*cos(a),r*sin(a)
            tube("Print wave crest",[(x-.18,y,.058),(x,y+.12,.059),(x+.16,y+.05,.058),(x+.21,y-.04,.056)],.018,cream,1)
    else:
        glow=mat("Sea-glass bioluminescence","69D5DB",.5,em=.8)
        for j in range(12):
            t=j/11; x=-1.16+2.07*t;y=-1.44+1.6*t+.24*sin(t*pi*2)
            if j%2:
                cylinder("Path lantern base",(x+.17,y-.13,.75),.05,.15,M["wood"],10)
                ell("Little lantern",(x+.17,y-.13,.86),(.075,.075,.10),M["window"],12,6)
            a=-2.8+j*.31;r=2.72+.15*sin(j)
            ell("Soft sea glow",(r*cos(a),r*sin(a),.054),(.055,.025,.010),glow,10,5)
        tube("Hanging lantern cord",[(-1.08,.65,1.91),(-.37,.24,1.74),(.40,-.04,1.87)],.012,M["wood"],1)
        for j in range(4):
            t=(j+1)/5; x=-1.08+1.48*t; y=.65-.69*t; z=1.91-.15*sin(pi*t)
            ell("Festival lantern",(x,y,z-.10),(.075,.075,.10),M["window"],12,6)
    # Merge static opaque geometry by material. Keep the generator as the editable source.
    grouped={}
    for obj in list(bpy.context.scene.objects):
        if obj.type=="MESH" and len(obj.data.materials)==1:
            grouped.setdefault(obj.data.materials[0].name,[]).append(obj)
    for name,group in grouped.items():
        bpy.ops.object.select_all(action="DESELECT")
        for obj in group:obj.select_set(True)
        bpy.context.view_layer.objects.active=group[0]
        if len(group)>1:bpy.ops.object.join()
        bpy.context.object.name="Batch_"+name
    # Export a material/geometry-only, portable GLB.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,"assets",key+".glb"),export_format="GLB",use_selection=True,export_cameras=False,export_lights=False)
    verts=sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type=="MESH")
    tris=0
    for o in bpy.context.scene.objects:
        if o.type=="MESH":o.data.calc_loop_triangles();tris+=len(o.data.loop_triangles)
    print("GEOMETRY",key,"vertices",verts,"triangles",tris,"batches",len(grouped),flush=True)
    if "--assets-only" in sys.argv: return
    # Offline reference only: camera and studio lighting not included in mobile GLB.
    bg=mat("Backdrop",S["bg"],.94)
    cube("Backdrop",(0,0,-.55),(200,200,.1),bg,0)
    def aim(obj,p):obj.rotation_euler=(Vector(p)-obj.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add(location=(7.6,-10.7,8.2));cam=bpy.context.object;aim(cam,(0,0,.60));cam.data.type="ORTHO";cam.data.ortho_scale=9.0;bpy.context.scene.camera=cam
    def light(name,loc,power,size,color):
        bpy.ops.object.light_add(type="AREA",location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape="DISK";o.data.size=size;o.data.color=color;aim(o,(0,0,.4))
    if S["night"]:
        light("Moon",(-3,0,7),850,5,(.37,.58,1));light("Warm bounce",(4,-3,4),480,5,(1,.54,.27));light("Rim",(1,5,7),650,4,(.28,.72,1))
    else:
        light("Key",(-4,-5,8),1250,4,(1,.88,.73));light("Fill",(5,-1,5),620,5,(.78,.91,1));light("Rim",(1,6,7),1000,4,(1,.92,.77))
    scene=bpy.context.scene;scene.world=bpy.data.worlds.new("Sky");scene.world.use_nodes=True;scene.world.node_tree.nodes["Background"].inputs[0].default_value=col(S["mist"]);scene.world.node_tree.nodes["Background"].inputs[1].default_value=.2 if S["night"] else .48
    scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=80;scene.cycles.use_denoising=False;scene.render.resolution_x=768;scene.render.resolution_y=768;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG"
    scene.view_settings.view_transform="AgX";scene.render.filepath=os.path.join(ROOT,"previews",key+".png")
    bpy.ops.render.render(write_still=True)
    print("SAMPLE",key,"vertices",verts,"triangles",tris,flush=True)
if __name__=="__main__":
    for key,s in STYLES.items():generate(key,s)
