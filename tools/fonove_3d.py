# Фонове за игрите: blender (pip install bpy). Ползване: python3 worlds.py ИЗХОДНА_ПАПКА [имена...]
import bpy,bmesh,math,random,sys,os
from mathutils import Vector
OUT=sys.argv[1];ONLY=sys.argv[2:]
W,H,LENS,CZ=720,1584,50.0,0.0
def lin(h,a=1):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(a,)
MATS={}
def mat(col,rough=.38,emit=0,metal=0):
    k=(col,rough,emit,metal)
    if k not in MATS:
        m=bpy.data.materials.new(col);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=lin(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
        if emit:b.inputs['Emission Color'].default_value=lin(col);b.inputs['Emission Strength'].default_value=emit
        MATS[k]=m
    return MATS[k]
def finish(o,m,bev=0,smooth=True):
    o.data.materials.append(m)
    if bev:
        md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=4
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def obj(name,me):
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
def mesh(fn,m,loc=(0,0,0),s=(1,1,1),rot=(0,0,0),bev=0,smooth=True):
    me=bpy.data.meshes.new('m');bm=bmesh.new();fn(bm);bm.to_mesh(me);bm.free()
    o=obj('o',me);o.location=loc;o.scale=s;o.rotation_euler=rot;return finish(o,m,bev,smooth)
def ball(p,r,c,s=(1,1,1),rot=(0,0,0),**kw):
    return mesh(lambda b:bmesh.ops.create_icosphere(b,subdivisions=4,radius=r),mat(c,**kw),p,s,rot)
def box(p,sz,c,rot=(0,0,0),bev=None,**kw):
    def f(b):
        bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=sz,verts=b.verts)
    return mesh(f,mat(c,**kw),p,(1,1,1),rot,min(sz)*.18 if bev is None else bev,False)
def cone(p,r1,r2,d,c,rot=(0,0,0),seg=40,bev=.05,**kw):
    return mesh(lambda b:bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=d),mat(c,**kw),p,(1,1,1),rot,bev,False)
def tube(pts,r,c,taper=False,**kw):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;cu.use_fill_caps=True
    sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for i,q in enumerate(pts):
        sp.points[i].co=(*q,1);sp.points[i].radius=1-.85*i/len(pts) if taper else 1
    cu.materials.append(mat(c,**kw));return obj('t',cu)
def text(t,p,size,c,depth=.12,rot=(math.pi/2,0,0),**kw):
    cu=bpy.data.curves.new('f','FONT');cu.body=t;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=size*depth/2;cu.bevel_depth=size*.02;cu.offset=size*.015
    cu.materials.append(mat(c,**kw));o=obj('f',cu);o.location=p;o.rotation_euler=rot;return o
# ---- камера: at(u,v,d) = точка, която на картинката стои на (u от ляво, v отгоре), на дълбочина d ----
HOR=.46
def vis(d):
    hh=d*36/LENS;return hh*W/H,hh
def at(u,v,d):
    ww,hh=vis(d);return Vector(((u-.5)*ww,d,CZ+(HOR-v)*hh))
def U(u,d):return vis(d)[0]*u   # ширина в части от екрана
def scene(top,bot,ground,gz=-6.0,ceil=None,stars=0,night=False,seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True);MATS.clear();random.seed(seed)
    S=bpy.context.scene;cam=bpy.data.cameras.new('c');cam.lens=LENS;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.shift_y=(HOR-.5)
    co=obj('c',cam);co.location=(0,0,CZ);co.rotation_euler=(math.pi/2,0,0);S.camera=co
    wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;nt=wd.node_tree;n=nt.nodes;n.clear()
    tc=n.new('ShaderNodeTexCoord');sx=n.new('ShaderNodeSeparateXYZ');mr=n.new('ShaderNodeMapRange');rp=n.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs['Z'],mr.inputs['Value'])
    mr.inputs['From Min'].default_value=-.05;mr.inputs['From Max'].default_value=.33
    nt.links.new(mr.outputs[0],rp.inputs['Fac'])
    e=rp.color_ramp.elements;e[0].position=0;e[0].color=lin(bot);e[1].position=1;e[1].color=lin(top)
    bg=n.new('ShaderNodeBackground');out=n.new('ShaderNodeOutputWorld');nt.links.new(rp.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=1.0;nt.links.new(bg.outputs[0],out.inputs[0])
    sun=bpy.data.lights.new('s','SUN');sun.energy=2.0 if night else 3.0;sun.angle=math.radians(25);so=obj('s',sun);so.rotation_euler=(math.radians(45),math.radians(-30),0)
    if ground:box((0,60,gz-1),(160,140,2),ground,bev=0,rough=.7)
    if ceil:box((0,60,ceil+1),(160,140,2),ground,bev=0,rough=.7)
    for _ in range(stars):
        ball(at(random.random(),random.random()*HOR,70),random.uniform(.05,.12),'#ffffff',emit=2)
def render(name):
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True;S.cycles.max_bounces=4
    S.view_settings.view_transform='Standard';S.render.resolution_x=W;S.render.resolution_y=H
    S.render.image_settings.file_format='PNG';S.render.filepath=os.path.join(OUT,name+'.png');bpy.ops.render.render(write_still=True)
# ---- общи предмети ----
def cloud(u,v,d,k,c='#ffffff'):
    p=at(u,v,d)
    for dx,dz,r in ((0,0,1),(-1,-.2,.7),(1,-.25,.75),(.45,.35,.7)):ball(p+Vector((dx*k,0,dz*k)),r*k,c,rough=.8)
def hill(u,d,r,c,gz=-6):ball((at(u,0,d).x,d,gz-r*.55),r,c,s=(1.3,1,1),rough=.7)
def palm(x,y,z,h,leaf='#2f9e58'):
    tube([(x+math.sin(i/8*1.3)*h*.18,y,z+h*i/8) for i in range(9)],h*.045,'#8a5a2e')
    tx=x+math.sin(1.3)*h*.18
    for a in range(7):
        an=a*math.tau/7
        tube([(tx+math.cos(an)*h*.45*t,y+math.sin(an)*h*.2*t,z+h+h*.22*math.sin(t*math.pi)-h*.18*t*t) for t in [i/8 for i in range(9)]],h*.07,leaf,taper=True)
def plant(x,y,z,k,c):
    for a in range(5):
        an=(a-2)*.55
        tube([(x+math.sin(an)*k*t,y,z+math.cos(an)*k*t-k*.35*t*t) for t in [i/6 for i in range(7)]],k*.11,c,taper=True)
def chameleon(p,k,body,belly,spot):
    p=Vector(p);q=lambda x,y,z:p+Vector((x,y,z))*k
    ball(q(0,0,0),1.0*k,body,s=(1.35,.75,.95));ball(q(.05,-.25,-.3),.75*k,belly,s=(1.35,.7,.7))
    ball(q(1.35,-.05,.55),.72*k,body,s=(1.15,.85,.95));ball(q(1.95,-.05,.35),.38*k,body,s=(1.2,.8,.7))
    cone(q(1.05,0,1.2),.42*k,.05*k,.9*k,body,rot=(0,math.radians(-28),0))
    ball(q(1.45,-.6,.72),.36*k,spot);ball(q(1.47,-.86,.73),.24*k,'#ffffff',rough=.2);ball(q(1.53,-1.06,.74),.12*k,'#1c1440',rough=.1)
    tube([q(-1.05-math.sin(t)*(1.5-t*.19),0,-.55+math.cos(t)*(1.5-t*.19)-1.35) for t in [i*.14 for i in range(0,46)]],.3*k,body,taper=True)
    for x in (-.6,.65):
        tube([q(x,-.5,-.45),q(x+.15,-.65,-1.05),q(x+.35,-.6,-1.3)],.17*k,body)
    for x,z,r in ((-.7,.35,.17),(-.15,.6,.2),(.45,.45,.15),(-.35,.0,.12)):ball(q(x,-.68,z),r*k,spot,s=(1,.5,1))
def arch(u,v,d,r,cols,th=.28,**kw):
    p=at(u,v,d)
    for i,c in enumerate(cols):
        rr=r-i*th*2.05
        tube([(p.x+rr*math.cos(t),p.y,p.z+rr*math.sin(t)) for t in [math.pi*j/36 for j in range(37)]],th,c,**kw)
RAIN=['#ff5d6c','#ff9d3c','#ffd23f','#5fd67a','#35d0ff','#9a6cf0']
def arrow(p,k,c,ang,**kw):
    pts=[(-1.3,-.34),(.15,-.34),(.15,-.85),(1.35,0),(.15,.85),(.15,.34),(-1.3,.34)]
    def f(b):
        a=[b.verts.new((x*k,-.28*k,z*k)) for x,z in pts];bk=[b.verts.new((x*k,.28*k,z*k)) for x,z in pts]
        b.faces.new(a);b.faces.new(bk[::-1])
        for i in range(7):b.faces.new((a[i],bk[i],bk[(i+1)%7],a[(i+1)%7]))
        bmesh.ops.recalc_face_normals(b,faces=b.faces)
    return mesh(f,mat(c,**kw),p,rot=(0,-math.radians(ang),random.uniform(-.25,.25)),bev=.13*k,smooth=False)
SHAPES=[[(0,0),(1,0),(2,0),(1,1)],[(0,0),(0,1),(0,2),(1,0)],[(0,0),(1,0),(1,1),(2,1)],[(0,0),(1,0),(0,1),(1,1)],[(0,0),(1,0),(2,0),(3,0)]]
def piece(p,k,c,shape,ang=0,**kw):
    p=Vector(p);ca,sa=math.cos(ang),math.sin(ang);cells=SHAPES[shape]
    mx=sum(x for x,z in cells)/4;mz=sum(z for x,z in cells)/4
    for x,z in cells:
        x,z=(x-mx)*k,(z-mz)*k
        box(p+Vector((x*ca-z*sa,0,x*sa+z*ca)),(k*.96,k*.9,k*.96),c,rot=(0,-ang,0),**kw)
def cube(p,k,c,label,tc='#ffffff',yaw=0,tilt=0,**kw):
    p=Vector(p);box(p,(k,k,k),c,rot=(0,tilt,yaw),**kw)
    off=Vector((math.sin(yaw)*(k*.53),-math.cos(yaw)*(k*.53),0))
    text(label,p+off,k*min(.68,1.5/max(1,len(label))),tc,rot=(math.pi/2,tilt,yaw))
def stack(u,d,gz,k,items):
    x=at(u,0,d).x;z=gz
    for i,(c,l) in enumerate(items):
        s=k*(1-.1*i);z+=s/2;cube((x+random.uniform(-.08,.08)*k,d,z),s,c,l,yaw=random.uniform(-.35,.35));z+=s/2
def twin(fn,u,d,*a):
    for s in (u,1-u):fn(at(s,0,d).x,*a)
# ================= Хамелеон =================
def leaves_side(cols,gz=-6):
    for u,d in ((-.02,24),(1.02,26),(.06,30),(.93,32),(-.05,19),(1.06,20)):
        plant(at(u,0,d).x,d,gz,random.uniform(2.2,3.6),random.choice(cols))
def colors_0():
    scene('#0e5a5e','#7fd8c4','#3f9a6a',seed=3)
    cloud(.16,.13,60,1.6);cloud(.86,.19,62,1.4)
    arch(.5,.45,48,U(.56,48),RAIN,th=.62)
    for u,c in ((.08,'#ff5d6c'),(.24,'#ffd23f'),(.78,'#35d0ff'),(.93,'#9a6cf0')):
        d=24;x=at(u,0,d).x;cone((x,d,-5.1),.75,.95,1.8,'#e8eef8');ball((x,d,-4.2),.9,c,s=(1,1,.35),rough=.2);ball((x-.3,d-1.2,-5.9),.9,c,s=(1.2,1,.12),rough=.15)
    chameleon((at(.43,0,22).x,22,-3.0),1.25,'#5fd67a','#d9f57a','#ffb03c')
    leaves_side(['#2f9e58','#5fd67a'])
def colors_1():
    scene('#2f6b2a','#b7d97a','#2f6b33',seed=5)
    for u,v,d in ((-.03,.17,34),(1.03,.19,36),(.1,.11,42),(.9,.12,44)):
        for i in range(9):ball(at(u+random.uniform(-.12,.12),v+random.uniform(-.05,.05),d),random.uniform(1.2,2.1),random.choice(['#2f8a3f','#4fae4a','#1f6a34']),rough=.7)
    arch(.5,.46,46,U(.5,46),RAIN[:4],th=.55)
    for u in (.02,.98):
        d=34;x=at(u,0,d).x;cone((x,d,3),.8,.6,20,'#6a4526')
    tube([(at(.0,0,24).x+i*.55,24,-3.7-math.sin(i/20*math.pi)*.45) for i in range(21)],.42,'#7a5030')
    chameleon((at(.55,0,23).x,23,-2.05),1.2,'#8ed84a','#fff08a','#35b8d0')
    for u,c in ((.1,'#ff5d8f'),(.9,'#ffd23f'),(.82,'#ff7a2f')):
        d=22;x=at(u,0,d).x;ball((x,d,-5.3),.35,'#ffd23f')
        for a in range(6):ball((x+math.cos(a*1.047)*.55,d,-5.3+math.sin(a*1.047)*.55),.33,c,s=(1,.5,1))
    leaves_side(['#1f7a3a','#4fae4a','#6fc04a'])
def colors_2():
    scene('#3a1466','#7a2fa8','#1a0a3a',night=True,stars=90,seed=7)
    for i,(r,c) in enumerate(((.62,'#ff4fd8'),(.47,'#35e0ff'),(.33,'#ffd23f'))):
        p=at(.5,.3,44+i*3);rr=U(r,44)
        tube([(p.x+rr*math.cos(t),p.y,p.z+rr*math.sin(t)) for t in [math.tau*j/64 for j in range(65)]],.22,c,emit=2.2)
    for k in range(9):
        u=.03+k*.118;d=38;h=random.uniform(3,8);x=at(u,0,d).x
        box((x,d,-6+h/2),(1.5,1.2,h),'#2a1458')
        for j in range(int(h)):box((x,d-.65,-5.5+j),(.9,.1,.18),random.choice(['#ff4fd8','#35e0ff','#ffd23f']),bev=0,emit=2.5)
    chameleon((at(.46,0,21).x,21,-3.3),1.2,'#35e0c0','#c9a0ff','#ff4fd8')
    for u in (.04,.96):
        for j in range(3):
            d=20+j*5;tube([(at(u,0,d).x,d,-6),(at(u,0,d).x,d,-2.5+j)],.13,RAIN[(j*2+int(u*3))%6],emit=2)
# ================= Наопаки: светът има под и таван, отразени =================
def mirrored(fn,u,d,*a):
    fn(at(u,0,d).x,d,1,*a)
def flip_scene(top,bot,ground,**kw):
    scene(top,bot,ground,gz=-6.6,**kw)
    d0=18
    box((0,60,at(0,.075,30).z+1.0),(160,66,2),ground,bev=0,rough=.7)
def Z(sgn,h,d):   # височина над пода (sgn=1) или под тавана (sgn=-1)
    return -6.6+h if sgn>0 else at(0,.075,30).z-h
def gravity_0():
    flip_scene('#14123a','#5a46a0','#2a2560',night=True,stars=110,seed=11)
    ball(at(.5,.385,70),2.3,'#fff2c0',emit=1.4)
    for s in (1,-1):
        for u in (-.02,.1,.22,.36,.66,.79,.91,1.03):
            d=random.uniform(34,42);x=at(u,0,d).x;h=random.uniform(2,6 if abs(u-.5)>.3 else 3.5)
            box((x,d,Z(s,h/2,d)),(1.7,1.4,h),random.choice(['#3a3490','#4f46a8','#2f2a70']))
            for j in range(int(h*1.4)):
                if random.random()<.7:box((x+random.choice((-.4,.4)),d-.75,Z(s,.5+j*.65,d)),(.35,.1,.3),'#ffd86a',bev=0,emit=2)
    arrow(at(.14,.62,24),1.0,'#7ff0ff',90,emit=.7);arrow(at(.86,.3,24),1.0,'#ff7eb6',-90,emit=.7)
def gravity_1():
    flip_scene('#3a0f1f','#f08a3c','#7a3420',seed=13)
    ball(at(.5,.43,75),3.6,'#ffe08a',emit=1.3)
    for s in (1,-1):
        for u,d,h,r in ((.0,40,7,2.2),(.13,48,4,1.8),(.9,46,5,2),(1.03,38,8,2.3),(.32,60,3,2.5),(.72,58,3.5,2.3)):
            x=at(u,0,d).x
            cone((x,d,Z(s,h*.5,d)),r*(1 if s>0 else .75),r*(.75 if s>0 else 1),h,'#a2452b',seg=9,bev=.3)
        for u in (.2,.82):
            d=28;x=at(u,0,d).x
            tube([(x,d,Z(s,0,d)),(x,d,Z(s,2.6,d))],.36,'#3f7a3a');tube([(x,d,Z(s,1.2,d)),(x+.9,d,Z(s,1.3,d)),(x+.9,d,Z(s,2.2,d))],.24,'#3f7a3a')
    arrow(at(.13,.56,24),1.05,'#ffd23f',90);arrow(at(.87,.34,24),1.05,'#ffd23f',-90)
def gravity_2():
    flip_scene('#041f2a','#13908a','#0f5856',seed=17)
    for s in (1,-1):
        for u,d in ((.02,28),(.13,36),(.88,34),(.99,27),(.3,48),(.72,50)):
            x=at(u,0,d).x;c=random.choice(['#ff6f8d','#ffa94d','#8a6cf0','#3fd0b0'])
            for i in range(4):
                tx=x+random.uniform(-1.2,1.2);h=random.uniform(1.5,3.6)
                tube([(tx+math.sin(t*4+i)*.25,d,Z(s,h*t,d)) for t in [j/8 for j in range(9)]],.3,c,taper=True)
    for i in range(30):ball(at(random.random(),random.uniform(.12,.85),random.uniform(30,50)),random.uniform(.08,.3),'#bff6ff',rough=.05)
    for u,v,c,f in ((.16,.24,'#ffd23f',1),(.83,.62,'#ff8a80',-1),(.78,.2,'#b6f27a',-1),(.2,.68,'#6ab8ff',1)):
        p=at(u,v,32);ball(p,.8,c,s=(1.4,.7,.95));cone(p+Vector((-f*1.45,0,0)),.6,.05,.8,c,rot=(0,f*math.pi/2,0));ball(p+Vector((f*.65,-.6,.2)),.17,'#1c1440')
# ================= Близнаци: всичко по двойки =================
def card(p,k,back,sym,ang):
    p=Vector(p);box(p,(1.5*k,.18*k,2.1*k),'#f4f0ff',rot=(0,ang,0),bev=.09*k);box(p+Vector((0,-.11*k,0)),(1.22*k,.08*k,1.8*k),back,rot=(0,ang,0),bev=.03*k)
    text(sym,p+Vector((0,-.2*k,0)),1.0*k,'#ffd23f',rot=(math.pi/2,ang,0))
def cardpairs(cols):
    for (v,c,s),a in zip(((.14,cols[0],'★'),(.27,cols[1],'♥')),(.22,.16)):
        card(at(.14,v,30),1.15,c,s,-a);card(at(.86,v,30),1.15,c,s,a)
def bear(x,y,z,k,c):
    q=lambda a,b,cc:Vector((x+a*k,y+b*k,z+cc*k))
    ball(q(0,0,.9),.95*k,c,s=(1,.9,1.05),rough=.8);ball(q(0,0,2.35),.75*k,c,rough=.8)
    for s in (-1,1):
        ball(q(s*.58,0,2.95),.3*k,c,rough=.8);ball(q(s*.85,-.3,1.05),.36*k,c,s=(1,1,1.4),rough=.8);ball(q(s*.55,-.6,.25),.42*k,c,rough=.8);ball(q(s*.25,-.68,2.5),.09*k,'#1c1440')
    ball(q(0,-.62,2.15),.3*k,'#f4d9a8',rough=.8);ball(q(0,-.92,2.22),.1*k,'#3a1f10')
def balloon(u,v,d,k,c):
    p=at(u,v,d);ball(p,k,c,s=(1,1,1.2),rough=.15);cone(p+Vector((0,0,-k*1.25)),k*.18,.01,k*.3,c);tube([p+Vector((math.sin(t*6)*.12,0,-k*1.3-t*k*2.6)) for t in [i/10 for i in range(11)]],.03,'#ffffff')
def pairs_0():
    scene('#1f5a8a','#8fc4e8','#c99a62',seed=19)
    cardpairs(['#ff6f8d','#3fa9f5'])
    balloon(.33,.19,40,1.4,'#ffd23f');balloon(.67,.19,40,1.4,'#ffd23f')
    twin(lambda x:bear(x,27,-6,1.35,'#b9772f'),.2,27)
    twin(lambda x:ball((x,21,-5.25),.75,'#ff5d6c',rough=.2),.36,21)
    for s in (.06,.94):
        for i,c in enumerate(RAIN[:4]):box((at(s,0,23).x,23,-5.6+i*.75),(1.3-i*.22,1.1,.7),c)
def pairs_1():
    scene('#0f7a86','#a8e4ea','#e8cf94',seed=23)
    box((0,75,-5.9),(160,66,.12),'#1fa3c0',bev=0,rough=.15)
    cardpairs(['#ff9d3c','#35b8a8'])
    cloud(.34,.2,60,1.3);cloud(.66,.2,60,1.3)
    for u,c in ((.17,'#ff5d6c'),(.83,'#ff5d6c')):
        d=30;x=at(u,0,d).x;tube([(x,d,-6),(x,d,-2.4)],.14,'#f4f0ff');cone((x,d,-2.0),2.1,.05,1.1,c,seg=10);ball((x,d,-1.4),.18,'#ffd23f')
    for u,f in ((.06,1),(.94,-1)):palm(at(u,0,40).x,40,-6,6.5)
    for u in (.27,.73):
        d=21;x=at(u,0,d).x
        for a in range(5):
            an=a*math.tau/5+math.pi/2;tube([(x,d,-5.75),(x+math.cos(an)*1.0,d+math.sin(an)*1.0,-5.85)],.3,'#ff8a3c',taper=True)
    twin(lambda x:ball((x,24,-5.1),.9,'#35b8f0',rough=.2),.38,24)
def tower(x,y,z,k,wall,roof):
    cone((x,y,z+2*k),1.0*k,1.0*k,4*k,wall);cone((x,y,z+4.2*k),1.3*k,1.3*k,.45*k,wall);cone((x,y,z+5.6*k),1.35*k,.02,2.4*k,roof)
    tube([(x,y,z+6.7*k),(x,y,z+7.7*k)],.06*k,'#f4f0ff');box((x+.45*k,y,z+7.4*k),(.85*k,.08*k,.5*k),'#ffd23f')
    for i in (1.4,2.9):box((x,y-1.0*k,z+i*k),(.36*k,.14*k,.6*k),'#ffd86a',emit=1.6)
def pairs_2():
    scene('#4a2a78','#c98ad8','#4a3478',night=True,stars=60,seed=29)
    cardpairs(['#7a52e0','#d0509a'])
    twin(lambda x:tower(x,36,-6,1.15,'#8a6cc8','#ff5fa8'),.15,36)
    twin(lambda x:tower(x,46,-6,.85,'#6a4aa8','#ff5fa8'),.34,46)
    for u in (.3,.7):
        d=24;x=at(u,0,d).x;box((x,d,-5.3),(1.1,1.1,1.4),'#6a4aa8');cone((x,d,-4.1),.75,.55,.6,'#ffd23f',metal=.8,rough=.25);ball((x,d,-3.55),.35,'#ff5fa8',rough=.1)
# ================= Сливане: кубчета с числа =================
def merge(u,v,d,k,c,l,lc='#ffffff'):
    cube(at(u,v,d),k,c,l,lc,yaw=random.uniform(-.4,.4),tilt=random.uniform(-.25,.25))
def numbers_world(cols,floats):
    for (u,v,l,c,k) in floats:merge(u,v,30,k,c,l)
    stack(.13,28,-6,2.3,[(cols[3],'16'),(cols[2],'8'),(cols[1],'4'),(cols[0],'2')])
    stack(.88,28,-6,2.3,[(cols[2],'8'),(cols[1],'4'),(cols[0],'2')])
    stack(.33,23,-6,1.35,[(cols[0],'2'),(cols[0],'2')]);stack(.7,22,-6,1.45,[(cols[1],'4')])
NC=['#f2a93a','#f07c2a','#e8542f','#d8324f']
def numbers_0():
    scene('#8a5410','#f7d582','#a8821f',seed=31)
    cloud(.16,.11,60,1.3);cloud(.85,.14,62,1.2)
    numbers_world(NC,[(.2,.24,'32',NC[2],2.0),(.8,.22,'64',NC[3],2.2),(.5,.15,'128','#c9771c',2.1)])
    for u,d in ((.01,38),(.99,36),(.25,46),(.76,48)):
        x=at(u,0,d).x
        for i,r in enumerate((1.7,2.0,1.9,1.45,.9)):ball((x,d,-5.3+i*.95),r,'#d99a2b',s=(1,1,.42),rough=.5)
        ball((x,d-1.9,-4.6),.45,'#3a2008',s=(1,.4,1))
    for u,v in ((.34,.29),(.68,.33),(.88,.4)):
        p=at(u,v,32);ball(p,.45,'#ffd23f',s=(1.25,1,1));ball(p+Vector((.1,0,0)),.46,'#3a2008',s=(.3,1,1));ball(p+Vector((-.1,0,.5)),.3,'#ffffff',s=(.8,.3,1.2))
CR=['#35b8f0','#6a78f0','#9a5ce8','#d050c0']
def numbers_1():
    scene('#130f33','#4a358a','#2a2060',night=True,stars=30,seed=37)
    numbers_world(CR,[(.2,.24,'32',CR[1],2.0),(.8,.22,'64',CR[2],2.2),(.5,.15,'128',CR[3],2.1)])
    for u,d in ((.02,34),(.98,32),(.22,44),(.8,46),(.5,58)):
        x=at(u,0,d).x
        for i in range(5):
            c=random.choice(['#5de8ff','#c98aff','#ff8ae0']);h=random.uniform(2,5);t=random.uniform(-.5,.5)
            cone((x+random.uniform(-1.5,1.5),d,-6+h/2),.55,.02,h,c,rot=(0,t,0),seg=6,emit=.45,rough=.08)
    for i in range(16):
        d=40;p=at(random.random(),.0,d);h=random.uniform(1.5,4.5);cone((p.x,d,at(0,.02,d).z-h/2),.02,.8,h,'#221a50',seg=8)
def numbers_2():
    scene('#05060f','#26347a','#3a3f66',night=True,stars=140,seed=41)
    numbers_world(['#4a86e8','#6a68e0','#8a50d8','#b040c0'],[(.2,.24,'32','#6a68e0',2.0),(.8,.21,'64','#8a50d8',2.2),(.5,.14,'2048','#e8a030',2.3)])
    p=at(.84,.35,60);ball(p,2.6,'#e8a060');tube([(p.x+4.4*math.cos(t),p.y+1.6*math.sin(t),p.z+1.4*math.cos(t)) for t in [math.tau*j/48 for j in range(49)]],.2,'#ffe0b0')
    ball(at(.14,.36,55),1.3,'#5fc8e8')
    d=34;x=at(.52,0,d).x
    cone((x,d,-3.7),.8,.8,2.6,'#f4f0ff');cone((x,d,-1.75),.8,.02,1.3,'#ff5d6c');ball((x,d-.75,-3.3),.32,'#35d0ff',rough=.1)
    for s in (-1,1):box((x+s*.95,d,-5),(.5,.3,1.2),'#ff5d6c',rot=(0,-s*.35,0))
    cone((x,d,-5.55),.02,.55,.9,'#ffd23f',emit=2.5)
    for i in range(12):ball((at(random.random(),0,random.uniform(30,55)).x,random.uniform(30,55),-6.1),random.uniform(.5,1.4),'#50567f',s=(1,1,.4))
# ================= Пъзелиум: фигури от блокчета =================
def tower_blocks(u,d,cols,k=1.05):
    x=at(u,0,d).x
    piece((x,d,-6+k),k,cols[0],3);piece((x,d,-6+k*2.5),k,cols[1],0);piece((x+k*.3,d,-6+k*4.5),k,cols[2],2)
def floating(cols,extra):
    for u,v,s,a,c in ((.16,.14,0,.3,0),(.82,.12,1,-.4,1),(.5,.1,4,.15,2),(.14,.3,2,-.25,3),(.87,.29,3,.35,4)):
        piece(at(u,v,34),1.05,cols[c%len(cols)],s,a,**extra)
    tower_blocks(.13,30,cols[0:3]);tower_blocks(.86,31,cols[2:5])
    piece((at(.38,0,23).x,23,-5.5),.9,cols[3],1,math.pi/2);piece((at(.66,0,22).x,22,-5.45),.95,cols[1],3)
def blocks_0():
    scene('#1f5c46','#a8dcb0','#3f8f4f',seed=43)
    floating(['#ff6f8d','#ffd23f','#6ab8ff','#c98aff','#ff9d3c'],{})
    hill(.02,50,4,'#4fae5a');hill(.98,52,4.5,'#4fae5a');hill(.5,70,6,'#3f9a54')
    for i in range(46):
        d=random.uniform(20,40);u=random.random();x=at(u,0,d).x
        if .28<u<.72 and d<30:continue
        ball((x,d,-5.75),.32,random.choice(['#ff6f8d','#ffd23f','#ffffff','#c98aff']),s=(1,1,.6))
def blocks_1():
    scene('#0f5f8a','#a0e0e8','#1f9ac0',seed=47)
    floating(['#ff8a5c','#ffd23f','#3fd0b0','#ff6f8d','#8a9cff'],{})
    for u,d in ((.03,42),(.97,40)):
        x=at(u,0,d).x;ball((x,d,-6.4),3.2,'#e8cf94',s=(1.2,1,.4),rough=.9);palm(x,d,-5.5,5.5)
    for j in range(9):
        d=20+j*5;tube([(at(i/30,0,d).x*1.25-0,d,-5.95+math.sin(i*1.3+j)*.18) for i in range(-3,34)],.13,'#d8f8ff')
    cloud(.3,.2,62,1.3);cloud(.72,.22,64,1.1)
def blocks_2():
    scene('#26090f','#c04a24','#3a1410',night=True,seed=53)
    floating(['#ff6b3d','#ffc531','#ff4f7b','#ff9d2e','#c86bff'],{'emit':.18})
    d=58;x=at(.5,0,d).x;cone((x,d,-2.4),9,2.4,8.4,'#4a1c14',seg=14,bev=.5);cone((x,d,1.9),2.3,2.3,.3,'#ffb030',emit=2.5)
    tube([(x+math.sin(i*.9)*.8,d-2.5-i*.95,1.8-i*1.02) for i in range(8)],.55,'#ff8a20',emit=1.8)
    for i in range(14):ball((x+random.uniform(-2,2),d,3+i*.55),random.uniform(.6,1.5),'#4a2a2a',rough=1)
    for u,d in ((.28,26),(.75,28),(.05,22)):
        x=at(u,0,d).x;ball((x,d,-5.95),1.5,'#ff8a20',s=(1.5,1,.1),emit=1.8)
# ================= Стрелки =================
def post(u,d,k,arrows):
    x=at(u,0,d).x;h=len(arrows)*1.25*k+1.6
    cone((x,d,-6+h/2),.22*k,.22*k,h,'#8a5a2e')
    for i,(c,a) in enumerate(arrows):arrow((x,d-.4,-6+h-.5-i*1.3*k),k,c,a)
    ball((x,d,-6+h+.2),.34*k,'#ffd23f')
def arrows_0():
    scene('#2f6b45','#bfe4b0','#4f9a4a',seed=59)
    cloud(.2,.34,62,1.3)
    for u,v,c,a,k in ((.15,.14,'#ff6f5c',45,1.5),(.5,.1,'#ffd23f',90,1.2),(.84,.16,'#35b8f0',135,1.5),(.12,.29,'#9a6cf0',0,1.1),(.89,.31,'#ff9d3c',180,1.1)):arrow(at(u,v,32),k,c,a)
    post(.14,28,1.25,[('#ff6f5c',0),('#ffd23f',180),('#35b8f0',0)]);post(.87,29,1.25,[('#9a6cf0',180),('#ff9d3c',0),('#5fd67a',180)])
    hill(.02,52,4,'#4fae5a');hill(.98,56,5,'#4fae5a');hill(.45,72,6,'#5fbc60')
    for i,(u,d) in enumerate(((.4,22),(.62,25),(.5,33),(.3,20))):arrow((at(u,0,d).x,d,-5.8),.7,['#ffffff','#ffd23f'][i%2],90+i*40)
def arrows_1():
    scene('#08262f','#1a8a96','#c8b070',seed=61)
    for u,v,c,f in ((.16,.14,'#ff9d3c',1),(.76,.11,'#ff6f8d',-1),(.84,.27,'#ffd23f',-1),(.14,.3,'#7ff0c0',1),(.5,.17,'#8a9cff',1)):
        p=at(u,v,32);arrow(p,1.25,c,0 if f>0 else 180);ball(p+Vector((f*.35,-.45,.12)),.3,'#ffffff');ball(p+Vector((f*.42,-.72,.12)),.15,'#1c1440')
    for u,d in ((.03,28),(.17,38),(.85,36),(.98,27)):
        x=at(u,0,d).x
        for i in range(5):
            c=random.choice(['#ff6f8d','#ffa94d','#c98aff']);tx=x+random.uniform(-1.3,1.3);h=random.uniform(2,4.5)
            tube([(tx+math.sin(t*4+i)*.3,d,-6+h*t) for t in [j/8 for j in range(9)]],.32,c,taper=True)
    for i in range(34):ball(at(random.random(),random.uniform(.08,.75),random.uniform(32,52)),random.uniform(.08,.28),'#bff6ff',rough=.05)
    for i,u in enumerate((.36,.64)):arrow((at(u,0,23).x,23,-5.7),.8,'#ff8a3c',90+i*180)
def arrows_2():
    scene('#0b0a1f','#3a2f80','#17143a',night=True,stars=150,seed=67)
    cols=['#ff4fd8','#35e0ff','#ffd23f','#7dff8a','#b08aff']
    for u,v,c,a,k in ((.15,.14,0,45,1.5),(.5,.09,2,90,1.2),(.85,.17,1,135,1.5),(.11,.3,3,0,1.15),(.89,.32,4,180,1.15)):arrow(at(u,v,32),k,cols[c],a,emit=1.1)
    ball(at(.66,.25,70),2.0,'#fff2c0',emit=1.2)
    post(.13,28,1.2,[('#ff4fd8',0),('#35e0ff',180),('#ffd23f',0)]);post(.87,29,1.2,[('#7dff8a',180),('#b08aff',0),('#ff4fd8',180)])
    for j in range(8):
        d=19+j*4.5;arrow((at(.5,0,d).x,d+1,-5.95),.001 if j>5 else .75,cols[j%5],90,emit=1.6)
# ================= Тайната дума =================
def letters(items,d=30,**kw):
    for u,v,l,c,k in items:cube(at(u,v,d),k,c,l,yaw=random.uniform(-.45,.45),tilt=random.uniform(-.3,.3),**kw)
def books(u,d,n,cols,k=1.0):
    x=at(u,0,d).x;z=-6
    for i in range(n):
        h=.55*k;yaw=random.uniform(-.3,.3);c=cols[i%len(cols)]
        box((x,d,z+h/2),(3*k,2*k,h),c,rot=(0,0,yaw));box((x+.12*k,d-.12*k,z+h/2),(2.85*k,1.95*k,h*.62),'#f4ecd8',rot=(0,0,yaw),bev=.02);z+=h
    return x,z
def words_0():
    scene('#13261f','#4f8a62','#5a3a24',seed=71)
    bc=['#c0473f','#3f7ab8','#d8a030','#4f9d52','#8a5ab8']
    for s in (.0,1.0):
        d=36;x=at(s,0,d).x
        box((x,d+.8,2),(5.2,.4,17),'#4a2f1c')
        for r in range(9):
            z=-6+r*1.9;box((x,d,z),(5.2,1.8,.22),'#6a4428');xx=x-2.4
            while xx<x+2.3:
                w=random.uniform(.28,.55);h=random.uniform(1.1,1.6);box((xx+w/2,d,z+h/2+.1),(w*.92,1.3,h),random.choice(bc));xx+=w
    letters([(.3,.13,'А',bc[0],1.9),(.52,.09,'Б',bc[1],1.7),(.72,.15,'В',bc[2],1.9),(.33,.28,'Е',bc[3],1.4),(.68,.3,'К',bc[4],1.4)])
    books(.2,26,5,bc);x,z=books(.8,27,3,bc[2:]+bc[:2]);cube((x,27,z+.9),1.8,'#3f7ab8','М',yaw=-.25)
    for u,l,c in ((.3,'О',bc[2]),(.5,'Т',bc[0]),(.7,'А',bc[3])):cube((at(u,0,21).x,21,-5.3),1.4,c,l,yaw=random.uniform(-.3,.3))
    ball(at(.5,.34,44),.9,'#ffe08a',emit=3)
def words_1():
    scene('#0c1c33','#7ab4d8','#4f9a5a',seed=73)
    cloud(.13,.12,60,1.4);cloud(.88,.22,62,1.2)
    for u,d,h in ((.05,70,11),(.95,74,12),(.5,95,10),(.27,85,8)):
        x=at(u,0,d).x;cone((x,d,-6+h/2),h*.75,.02,h,'#4a6a98',seg=7,bev=0);cone((x,d,-6+h*.84),h*.75*.16+.05,.02,h*.32,'#f4f8ff',seg=7,bev=0)
    for (u,v,d,c),l in zip(((.2,.18,36,'#e8553f'),(.51,.11,40,'#f2a93a'),(.8,.17,36,'#8a5ab8')),('А','В','С')):
        p=at(u,v,d);ball(p,1.8,c,s=(1,1,1.1),rough=.3);text(l,p+Vector((0,-1.9,0)),1.9,'#ffffff')
        for s in (-1,1):tube([p+Vector((s*.9,0,-1.6)),p+Vector((s*.45,0,-3.1))],.05,'#f4f0ff')
        box(p+Vector((0,0,-3.5)),(1.1,1.0,.8),'#8a5a2e')
    d=28;x=at(.16,0,d).x;cone((x,d,-5),.2,.2,2,'#c9901c',metal=.6);ball((x,d,-2.6),1.7,'#3f9ad8',rough=.3)
    for a,b,r in ((-.5,.4,.75),(.6,-.2,.65),(.15,.8,.5)):ball((x+a,d-1.35,-2.6+b),r,'#5fc06a',s=(1,.45,1),rough=.6)
    x,z=books(.82,27,4,['#c0473f','#3f7ab8','#d8a030']);cube((x,27,z+.95),1.9,'#4f9d52','Е',yaw=.3)
    for i,(u,l) in enumerate(((.34,'М'),(.63,'О'))):cube((at(u,0,21).x,21,-5.3),1.4,['#3f7ab8','#e8553f'][i],l,yaw=random.uniform(-.3,.3))
def words_2():
    scene('#150c2a','#66509a','#2a2050',night=True,stars=130,seed=79)
    letters([(.16,.16,'А','#7a52b5',1.7),(.4,.09,'К','#3f7ab8',1.4),(.65,.12,'О','#d050a0',1.6),(.86,.24,'С','#c9901c',1.7),(.2,.31,'М','#2f9a8a',1.3)],34,emit=.22)
    ball(at(.55,.26,75),2.4,'#e8b070');p=at(.55,.26,75);tube([(p.x+4*math.cos(t),p.y+1.5*math.sin(t),p.z+1.2*math.cos(t)) for t in [math.tau*j/48 for j in range(49)]],.17,'#ffe0b0')
    d=34;x=at(.17,0,d).x;cone((x,d,-4.6),2.3,2.3,2.8,'#8a86b0');ball((x,d,-3.2),2.35,'#6a66a0',rough=.3,metal=.4);tube([(x,d-1,-2.2),(x+1.9,d-2,.1)],.5,'#e8c060');box((x,d-2.35,-5.1),(.8,.2,1.6),'#ffd86a',emit=1.8)
    x=at(.82,0,26).x
    for a in (-.8,0,.8):tube([(x,26,-3.6),(x+a,26-abs(a)*.3+.4,-6)],.12,'#c9901c',metal=.7)
    tube([(x-1.0,26,-3.9),(x+1.1,25.6,-2.5)],.42,'#f4f0ff');tube([(x+1.05,25.6,-2.53),(x+1.5,25.5,-2.23)],.55,'#3f7ab8')
    books(.5,23,3,['#7a52b5','#3f7ab8','#d050a0'],.8)
# ================= Поляната на Топчо =================
def bloom(x,d,z,k,c):
    tube([(x,d,z),(x+.05*k,d,z+1.0*k)],.07*k,'#3f9a4a');q=Vector((x+.05*k,d,z+1.15*k))
    for a in range(6):ball(q+Vector((math.cos(a*math.tau/6)*.34*k,-.05,math.sin(a*math.tau/6)*.34*k)),.24*k,c,s=(1,.5,1))
    ball(q+Vector((0,-.16*k,0)),.2*k,'#ffc02e' if c!='#ffd23f' else '#ff8a3c')
def field(cols,n=60,gz=-6):
    for i in range(n):
        d=random.uniform(17,46);u=random.random()
        if .3<u<.7 and d<26:continue
        bloom(at(u,0,d).x,d,gz,random.uniform(.55,1.15),random.choice(cols))
def rtree(u,d,k,c,trunk='#8a5a2e'):
    x=at(u,0,d).x;cone((x,d,-6+1.2*k),.42*k,.3*k,2.6*k,trunk)
    for a,b,r in ((0,3.6,1.7),(-1.1,2.9,1.15),(1.1,3,1.2),(.3,4.7,1.15)):ball((x+a*k,d,-6+b*k),r*k,c,rough=.8)
def meadow_0():
    scene('#3fa9f0','#d8f4d0','#5fc25a',seed=83)
    cloud(.2,.13,62,1.6);cloud(.78,.2,60,1.3);cloud(.5,.07,66,1.1);hill(.05,58,8,'#6fd068');hill(.95,62,9,'#5fc05c');hill(.5,80,8,'#8adb84')
    rtree(.08,34,1.25,'#4fb85a');rtree(.93,36,1.3,'#ff9ac0');field(['#ff86c8','#ffd23f','#ffffff','#a98af0'])
def meadow_1():
    scene('#2a9ad0','#c8f0f0','#4fb878',seed=89)
    cloud(.7,.12,62,1.5);cloud(.2,.2,62,1.2);hill(.0,60,8,'#5cc48a');hill(1,64,9,'#4fb47c');rtree(.06,36,1.2,'#3fae7a');rtree(.95,33,1.1,'#5cc48a')
    ball((0,34,-5.95),6.5,'#3fb0ee',s=(1,.9,.02),rough=.1)
    for i in range(7):x=random.uniform(-4,4);d=random.uniform(30,38);ball((x,d,-5.8),.7,'#3f9a54',s=(1,.8,.12));(i%2) or ball((x,d-.1,-5.55),.26,'#ff9ac8')
    field(['#7fd8ff','#ffffff','#ffd23f','#ff86c8'],46)
def meadow_2():
    scene('#f0a83a','#fff0c0','#9ac24a',seed=97)
    ball(at(.72,.14,75),3,'#fff6d0',emit=1.6);hill(.02,56,8,'#b0d058');hill(.98,60,9,'#a4c84e')
    for u,d,k in ((.13,30,1.3),(.88,32,1.35)):
        x=at(u,0,d).x
        for i in range(5):cone((x,d,-5.6+i*.75*k),(1.35-abs(i-1.3)*.22)*k,(1.35-abs(i-1.3)*.22)*k,.78*k,'#f0b040' if i%2 else '#ffc860',bev=.3)
        ball((x,d-1.3*k,-5.0),.42*k,'#4a2f18',s=(1,.4,1.2))
    field(['#ffd23f','#ff8a3c','#ffffff','#ffd23f'],64)
def meadow_3():
    scene('#5f9ad8','#eaf6ff','#dcecf8',seed=101)
    cloud(.25,.14,62,1.5,'#f4faff');cloud(.8,.22,62,1.3,'#f4faff')
    for u,d,h in ((.05,72,14),(.95,76,15),(.42,95,12)):
        x=at(u,0,d).x;cone((x,d,-6+h/2),h*.7,.02,h,'#8ab0d8',seg=7,bev=0);cone((x,d,-6+h*.8),h*.7*.21,.02,h*.41,'#ffffff',seg=7,bev=0)
    for u,d,k in ((.1,30,1.3),(.9,31,1.35),(.24,42,1.2),(.77,43,1.2)):
        x=at(u,0,d).x
        for i in range(4):cone((x,d,-5+i*1.15*k),(1.7-i*.36)*k,.05,1.7*k,'#4f9ab0');cone((x,d-.03,-4.65+i*1.15*k),(1.25-i*.28)*k,.05,1.15*k,'#ffffff')
    for i in range(60):ball(at(random.random(),random.random()*.5,random.uniform(25,50)),random.uniform(.05,.13),'#ffffff')
    field(['#b8dcff','#ffffff','#c8b0ff'],22)
def meadow_4():
    scene('#0a0d30','#3f3a80','#1a3a3a',night=True,stars=150,seed=103)
    ball(at(.74,.13,75),2.6,'#fff4d0',emit=1.3);hill(.03,56,8,'#1f4a48');hill(.97,60,9,'#1c4442');rtree(.08,34,1.25,'#24605a','#3a2a3a');rtree(.93,36,1.3,'#2a5078','#3a2a3a')
    for i in range(40):ball(at(random.random(),random.uniform(.2,.8),random.uniform(22,45)),random.uniform(.06,.14),'#e8ff80',emit=4)
    for i in range(30):
        d=random.uniform(18,42);u=random.random();x=at(u,0,d).x;c=random.choice(['#4affd2','#ff7ae0','#8ab0ff']);k=random.uniform(.5,1);tube([(x,d,-6),(x,d,-6+.8*k)],.12*k,'#cfe0ff');ball((x,d,-6+.95*k),.5*k,c,s=(1,1,.6),emit=1.2)
def cactus(x,y,z,k,c='#3fa864'):
    tube([(x,y,z),(x,y,z+3.4*k)],.52*k,c);ball((x,y,z+3.4*k),.52*k,c)
    for sx,h in ((-1,1.3),(1,1.8)):tube([(x,y,z+h*k),(x+sx*.7*k,y,z+h*k),(x+sx*1.05*k,y,z+(h+.25)*k),(x+sx*1.1*k,y,z+(h+1.1)*k)],.32*k,c);ball((x+sx*1.1*k,y,z+(h+1.1)*k),.32*k,c)
    ball((x,y-.1,z+3.95*k),.3*k,'#ff86b8')
def crystal(x,y,z,k,c):
    for a,h in ((-.35,1.6),(0,2.5),(.4,1.8)):
        o=cone((x+a*1.6*k,y,z+h*.45*k),.38*k,.3*k,h*k,c,rot=(0,a,0),seg=6,bev=.03,emit=.35,rough=.15);cone((x+a*1.6*k+math.sin(a)*h*.68*k,y,z+h*.45*k+math.cos(a)*h*.68*k),.3*k,.01,h*.36*k,c,rot=(0,a,0),seg=6,bev=.02,emit=.35,rough=.15)
def sand_0():
    global HOR;HOR=0.33;scene('#2f9fe0','#d8f4ff','#ffce7a',seed=111)
    ball(at(.76,.17,75),2.7,'#fff0a0',emit=1.5);cloud(.2,.16,62,1.5);cloud(.6,.22,64,1.0);box((0,96,-5.9),(170,62,.2),'#2fa8d8',bev=0,rough=.15);box((0,64.6,-5.85),(170,1.2,.2),'#f4fcff',bev=0)
    palm(at(.08,0,34).x,34,-6,8.5);palm(at(.95,0,44).x,44,-6,8)
    x=at(.7,0,40).x
    for dx,h,r in ((-2.2,2.6,.95),(0,3.8,1.15),(2.2,2.6,.95)):cone((x+dx,40,-6+h/2),r*1.08,r,h,'#e8b45c',rough=.8);cone((x+dx,40,-6+h+.75),r*1.25,.02,1.5,'#ff6b6b' if dx else '#ffcf4a')
    box((x,39.6,-5.2),(4.4,1.2,1.6),'#e0a850',rough=.8);ball((x,38.95,-5.4),.5,'#8a5a2a',s=(1,.2,1.2))
    for u,d,c in ((.06,17,'#ff8a5c'),(.93,16,'#ff86c8')):
        q=at(u,0,d)
        for a in range(5):an=a*math.tau/5+.3;tube([(q.x,d,-5.75),(q.x+math.cos(an)*.62,d+math.sin(an)*.62,-5.8)],.2,c,taper=True)
def sand_1():
    global HOR;HOR=0.33;scene('#ff9a4a','#fff0c8','#eebc72',seed=113)
    ball(at(.3,.19,78),3.4,'#fff4c8',emit=1.5);hill(.05,60,13,'#e8a860');hill(.95,64,15,'#dc9850');hill(.45,80,14,'#f0b870')
    for u,d,h in ((.68,72,9),(.86,82,7)):cone((at(u,0,d).x,d,-6+h/2),h*.78,.02,h,'#e8b060',rot=(0,0,.6),seg=4,bev=.05,rough=.8)
    cactus(at(.12,0,34).x,34,-6,1.5);cactus(at(.92,0,38).x,38,-6,1.25)
    for u,d,r in ((.3,40,.8),(.05,17,.6),(.95,18,.75)):ball((at(u,0,d).x,d,-5.8),r,'#b8794a',s=(1.3,1,.8),rough=.8)
def sand_2():
    global HOR;HOR=0.33;scene('#241850','#7a5ac0','#5a4a90',night=True,seed=117)
    for i in range(11):
        u=i/10;d=random.uniform(34,44);h=random.uniform(4,8)*(1.25-abs(u-.5)*-.6);p=at(u,.04,d);cone((p.x,d,p.z-h/2+3),1.5,.05,h,'#4c3c86',rot=(math.pi,0,0),rough=.7)
    for u in (-.02,1.02):cone((at(u,0,36).x,36,1),3.4,2.4,16,'#46387c',rough=.7)
    for u,d,k,c in ((.13,30,1.25,'#5fe0ff'),(.88,32,1.3,'#ff8ad8'),(.33,46,1.1,'#a88aff'),(.68,48,1.2,'#5fffc8'),(.06,17,.5,'#ffcf4a'),(.95,17,.5,'#5fe0ff')):crystal(at(u,0,d).x,d,-6,k,c)
    for i in range(22):ball(at(random.random(),random.uniform(.12,.45),random.uniform(25,33)),random.uniform(.04,.09),'#ffe8a0',emit=4)
def sand_3():
    global HOR;HOR=0.39;scene('#4a1838','#ff9a4a','#6a3a3a',seed=119)
    d=66;cone((at(.5,0,d).x,d,.6),12,4,14,'#7a4038',seg=48,rough=.8);cone((at(.5,0,d).x,d,7.4),4.05,3.7,.7,'#ffb03a',emit=2,seg=48)
    for x0,l in ((-2.6,7),(.4,10),(2.9,5.5)):tube([(x0+math.sin(i*.9)*.35+(x0*.55)*(i*l/10/7),d-3.9-(i*l/10)*.62,7.2-i*l/10) for i in range(11)],.42,'#ff8a2a',emit=1.8)
    for dx,dz,r in ((0,10,2),(1.8,12,2.4),(-.8,13.6,2.2),(1.2,15.6,1.9)):ball((dx,d,dz),r,'#8a6a80',rough=.9)
    for i in range(16):a=random.uniform(.4,2.7);r=random.uniform(3,7);ball((math.cos(a)*r,d-3,8+math.sin(a)*r*.8),random.uniform(.12,.3),'#ffc84a',emit=3)
    for u,dd,r in ((.06,34,1.9),(.95,36,2.2),(.17,42,1.4),(.05,17,.6),(.95,17,.7)):ball((at(u,0,dd).x,dd,-5.7),r,'#54303a',s=(1.2,1,.9),rough=.8)
def sand_4():
    global HOR;HOR=0.33;scene('#0c0a34','#5a3aa8','#8f98cc',night=True,stars=170,seed=123)
    p=at(.76,.2,70);ball(p,3.2,'#ff9a6a');o=mesh(lambda b:bmesh.ops.create_cone(b,cap_ends=False,segments=64,radius1=5.4,radius2=4.2,depth=.02),mat('#ffd890'),p,rot=(math.radians(70),math.radians(18),0),smooth=False)
    ball(at(.2,.15,75),1.9,'#5fd0e8');ball(at(.42,.3,80),1.1,'#d08aff')
    x=at(.12,0,36).x;cone((x,36,-3),.95,.95,3.6,'#f4f6ff');cone((x,36,-.4),.97,.02,1.7,'#ff6b6b');ball((x,35.1,-2.5),.42,'#5fd0ff',s=(1,.4,1),rough=.1)
    for s in (-1,1):box((x+s*1.05,36,-4.5),(.5,.9,1.4),'#ff6b6b')
    for u,d,r in ((.9,40,2),(.72,52,2.4),(.33,50,1.6),(.05,17,.55),(.95,17,.65)):q=at(u,0,d);cone((q.x,d,-5.95),r,r*.72,.7,'#a8b0e0',rough=.8);ball((q.x,d,-5.62),r*.66,'#6a72ac',s=(1,1,.1),rough=.8)
ALL={f.__name__:f for f in [colors_0,colors_1,colors_2,gravity_0,gravity_1,gravity_2,pairs_0,pairs_1,pairs_2,numbers_0,numbers_1,numbers_2,blocks_0,blocks_1,blocks_2,arrows_0,arrows_1,arrows_2,words_0,words_1,words_2,meadow_0,meadow_1,meadow_2,meadow_3,meadow_4,sand_0,sand_1,sand_2,sand_3,sand_4]}
for n,f in ALL.items():
    if ONLY and n not in ONLY:continue
    f();render(n);print('OK',n,flush=True)
