import bpy,bmesh,math,sys
SEL=sys.argv[1:]
exec(open('/home/claude/topcho/tools/fonove_3d.py').read().split('# ---- камера')[0].replace('OUT=sys.argv[1];ONLY=sys.argv[2:]',''))
R=math.radians
def scene(k=3.2,cz=1.3,px=360,night=0):
    bpy.ops.wm.read_factory_settings(use_empty=True);MATS.clear();random.seed(4)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=px;s.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.45,.5,1,1) if night else (.8,.88,1,1);b.inputs[1].default_value=.4 if night else .7
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=k;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);a=R(76);o.location=(0,-20*math.sin(a),20*math.cos(a)+cz);o.rotation_euler=(a,0,0);s.camera=o
    L=[((-4,-5,7),330 if night else 420,2.5,(.8,.85,1) if night else (1,.97,.9)),((5,-4,3),110,3,(1,1,1))]
    if night:L+=[((4,4,5),700,2,(1,.6,.3))]
    for p,e,z,col in L:
        l=bpy.data.lights.new('l','AREA');l.energy=e*(k/3.2)**2;l.size=z;l.color=col;q=bpy.data.objects.new('l',l);s.collection.objects.link(q);p=Vector(p)*k/3.2;q.location=p;q.rotation_euler=(Vector((0,0,1))-p).to_track_quat('-Z','Y').to_euler()
def face(x,y,z,k,happy,brow='#1c1236',w=.38,teeth=0):
    for q in(-1,1):
        ball((x+q*w*k,y,z),.27*k,'#ffffff',(1,.55,1.12),rough=.15);ball((x+q*(w-.05)*k,y-.13*k,z-(0 if happy else .03)*k),.145*k,'#1c1236',(1,.6,1.1),rough=.1);ball((x+q*(w-.05)*k-.05*k,y-.22*k,z+.07*k),.045*k,'#ffffff',emit=1)
        a,b=(.36,.4) if happy else (.52,.22)
        tube([(x+q*(w+.26-.52*t)*k,y-.12*k,z+(a+(b-a)*t+.08*math.sin(t*math.pi)*(1 if happy else 0))*k) for t in[i/6 for i in range(7)]],.075*k,brow)
    if happy:tube([(x+math.cos(t)*.32*k,y-.1*k,z-.42*k-math.sin(t)*.24*k) for t in[math.pi*(.08+.84*i/12) for i in range(13)]],.06*k,brow)
    else:
        tube([(x+math.cos(t)*.32*k,y-.1*k,z-.72*k+math.sin(t)*.2*k) for t in[math.pi*(.05+.9*i/12) for i in range(13)]],.06*k,brow)
        if teeth:
            for q in(-1,1):cone((x+q*.2*k,y-.13*k,z-.66*k),.01*k,.08*k,.2*k,'#fff6e0',bev=.005)
def horn(q,z,k,c='#ffc04a',x=.62,n=1):
    tube([(q*(x+.5*k*math.sin(t*1.5)),0,z+.75*k*t) for t in[i/10 for i in range(11)]],.22*k,c,taper=True)
def imp(c,belly,happy,n=2,feet='#3a2468'):
    ball((0,0,1.15),1,c,(1.05,.92,1),emit=.18 if happy else 0);ball((0,-.42,.75),.6,belly,(1.1,.75,.85),emit=.15 if happy else 0)
    for q in(-1,1):ball((q*.45,-.25,.16),.27,feet,(1.1,1.35,.65));ball((q*1.08,-.15,.95),.22,c,(.8,1,1.2))
    for q in(-1,1):horn(q,1.8,.75,'#fff0b0' if happy else '#ffb43a')
    if n>2:
        for i in range(5):cone((0,.0+.1*i,2.25-.05*i),.16,.01,.45,'#ff5d8a',bev=.01)
    if n>4:
        cone((0,0,2.2),.5,.62,.3,'#ffcf3a',bev=.03,metal=.3)
        for i in range(7):
            a=i*math.tau/7-math.pi/2;cone((math.cos(a)*.52,math.sin(a)*.52,2.5),.15,.02,.42,'#ffcf3a',bev=.01,metal=.3)
        ball((0,-.62,2.22),.1,'#ff4d7a')
        for q in(-1,1):
            for z in(1.5,.55):cone((q*1.05,.1,z),.17,.02,.45,'#ffb43a',rot=(0,q*R(90),0),bev=.01)
    face(0,-.9,1.35,1,happy,teeth=1)
def cloudboss(c,c2,happy):
    for x,y,z,r in((0,0,1.35,1.15),(-1.15,.1,.95,.8),(1.15,.1,.95,.8),(-.62,.15,1.95,.72),(.6,.15,2.05,.8),(0,0,.75,.85),(-1.75,.2,.72,.5),(1.75,.2,.72,.5)):ball((x,y,z),r,c if z>.9 else c2,rough=.75)
    face(0,-1.1,1.45,1.25,happy)
    if happy:
        for q in(-1,1):ball((q*.95,-.98,1.05),.2,'#ff9ab8',(1.2,.4,.7))
    else:
        for q in(-1,1):
            p=[(q*1.2,-.3,.45),(q*1.42,-.3,.02),(q*1.18,-.3,.05),(q*1.4,-.3,-.45)];tube(p,.09,'#ffd23f',emit=1.5)
def garch(cs):
    n=21;raw=[(-1.3,.18+1.4*i/60) for i in range(60)]+[(1.3*math.cos(math.pi*(1-i/200)),1.58+.72*math.sin(math.pi*i/200)) for i in range(201)]+[(1.3,1.58-1.4*(i+1)/60) for i in range(60)]
    P=[];ac=0
    for u,v in zip(raw,raw[1:]):
        ac+=math.dist(u,v)
        if ac>=len(P)*.02:P.append(v)
    for i in range(n):
        q=P[round(i*(len(P)-1)/(n-1))];x,z=q
        for j,(dx,dy) in enumerate(((-.12,0),(.13,-.12))):ball((x+dx,dy,z+(j*.08)),.215,cs[(i+j)%len(cs)],(1,1,1.08),rough=.12)
def island(tree):
    ball((0,0,1),1.3,'#7fdc6a',(1,.8,.22),rough=.8);cone((0,0,.42),.1,1.2,1.15,'#c98a5a',bev=.1,seg=9)
    if tree:
        cone((-.35,0,1.5),.1,.08,.6,'#8a5a2e');[ball((-.35+x,0,2+z),r,'#ff8fc0',rough=.8) for x,z,r in((0,.1,.45),(-.35,-.1,.32),(.35,-.08,.34))];ball((.6,-.3,1.28),.17,'#ffd23f')
    else:
        for x,h,c in((-.5,.7,'#ff7f7f'),(.35,.95,'#8a7bff')):box((x,0,1.2+h/2),(.62,.6,h),'#fff4e0');cone((x,0,1.2+h+.25),.52,.02,.55,c,seg=4,rot=(0,0,R(45)));box((x,-.32,1.2+h*.5),(.2,.06,.26),'#6ac8ff')
def hotair(a,b):
    for i in range(12):
        m=[a,b][i%2];t0=i*math.tau/12
        ball((math.sin(t0)*.42,-math.cos(t0)*.42,1.95),.78,m,(1,1,1.12),rough=.3)
    cone((0,0,1.05),.3,.62,.5,b);box((0,0,.38),(.5,.5,.42),'#b9783a')
    for x in(-.2,.2):tube([(x,-.2,.55),(x*1.5,-.25,.95)],.02,'#6a4320')
def spin():
    cone((0,0,1.2),.72,.72,.35,'#ff5d6c',rot=(R(90),0,0),bev=.1);cone((0,-.2,1.2),.5,.5,.12,'#ffffff',rot=(R(90),0,0),bev=.05);cone((0,-.28,1.2),.3,.3,.12,'#ff5d6c',rot=(R(90),0,0),bev=.05)
    for i in range(10):
        a=i*math.tau/10;cone((math.cos(a)*.95,0,1.2+math.sin(a)*.95),.2,.02,.5,['#ffd23f','#ffffff'][i%2],rot=(0,math.pi/2-a,0),bev=.02)
def lantern(on):
    tube([(0,0,0),(0,0,2.1),(.12,0,2.35),(.45,0,2.4)],.08,'#4a3426');cone((0,0,.08),.28,.2,.16,'#4a3426')
    c='#ffcf5a' if on else '#3b4468'
    ball((.45,0,1.85),.3,c,(1,1,1.15),emit=3 if on else 0);cone((.45,0,2.22),.22,.1,.14,'#5a3b22');cone((.45,0,1.5),.14,.2,.1,'#5a3b22')
def cart(c,c2,kind):
    box((0,0,.62),(1.7,.8,.5),'#9a6236',bev=.08);[box((0,-.42,.5+i*.24),(1.74,.06,.1),'#c08548') for i in range(2)]
    for q in(-1,1):
        o=cone((q*.95,-.1,.45),.45,.45,.18,'#6b4122',rot=(0,R(90),0));ball((q*1.06,-.1,.45),.14,c)
        cone((q*.62,-.55,.45),.42,.42,.14,'#7d4e28',rot=(R(90),0,0));cone((q*.62,-.64,.45),.3,.3,.06,'#c08548',rot=(R(90),0,0));ball((q*.62,-.7,.45),.11,c)
    ball((0,-.5,.72),.2,c,(1.2,.5,1),emit=.6)
def crate():
    box((0,0,.8),(1.5,1.2,1.5),'#b87a3e',bev=.06)
    for z in(.14,1.46):box((0,-.62,z),(1.6,.12,.22),'#8a5526')
    for x in(-.7,.7):box((x*.93,-.6,.8),(.22,.1,1.12),'#9a6230')
def ntree(c,k):
    cone((0,0,.3),.2,.16,.7,'#3a2a3a')
    for i in range(4):cone((0,0,.85+i*.5),1.05-i*.23,.05,.95,c,seg=9,bev=.03,rough=.8)
def shroom(c):
    cone((0,0,.35),.2,.14,.7,'#d9e6ff',emit=.3);ball((0,0,.78),.6,c,(1,1,.62),emit=1.1);[ball((x,y,z),.09,'#ffffff',emit=1) for x,y,z in((-.3,-.42,.9),(.15,-.52,.88),(.4,-.3,.98))]
def house(on):
    box((0,0,.62),(1.5,1.1,1.25),'#d9b48a' if on else '#8a84a0',bev=.05);cone((0,0,1.65),1.25,.05,.95,'#b5486a',seg=4,rot=(0,0,R(45)),bev=.03);box((.45,-.1,1.95),(.24,.24,.6),'#8a5a4a')
    for x in(-.42,.42):box((x,-.57,.75),(.36,.06,.42),'#ffd45e' if on else '#2a2c50',emit=2.2 if on else 0);box((x,-.61,.75),(.05,.04,.44),'#6b4122');box((x,-.61,.75),(.38,.04,.05),'#6b4122')
    box((0,-.57,.38),(.3,.07,.72),'#7d4426')

def snail():
    tube([(-1.5+.3*i,0,.28+(.55*max(0,i-7)**1.5*.35)) for i in range(11)],.3,'#f3cf8e');ball((1.62,0,1.55),.42,'#f3cf8e')
    for q in(-.18,.22):tube([(1.62+q,0,1.75),(1.62+q*1.9,0,2.3)],.06,'#f3cf8e');ball((1.62+q*1.9,0,2.35),.13,'#2a2030')
    ball((1.8,-.38,1.6),.07,'#2a2030');tube([(1.62+.1*math.cos(t),-.4,1.42-.1*math.sin(t)) for t in[math.pi*i/8 for i in range(9)]],.035,'#8a4a2a')
    ball((-.35,0,1.35),1.08,'#e0488c',(1,.62,1));tube([(-.35+math.cos(a)*(.9-a*.062),-.66+a*.0,1.35+math.sin(a)*(.9-a*.062)) for a in[i*.25 for i in range(50)]],.075,'#ffb3d0')
def bee():
    ball((0,0,1.1),.95,'#ffc928',(1.2,.9,.9))
    for x in(-.45,.1):cone((x,0,1.1),.83,.83,.24,'#3a2a18',rot=(0,R(90),0),bev=.08)
    for q in(-1,1):ball((-.2+q*.32,.2,2.05),.42,'#e8f6ff',(.75,.35,1.15),rot=(0,q*.35,0))
    face(.62,-.72,1.25,.62,1);cone((-1.2,0,1.1),.16,.02,.4,'#3a2a18',rot=(0,R(-90),0),bev=.01)
    for q in(0,.4):tube([(.6+q,-.1,1.8),(.75+q*1.3,-.1,2.25)],.04,'#3a2a18');ball((.75+q*1.3,-.1,2.28),.09,'#3a2a18')
def palmt():
    P=[(math.sin(i/8*1.2)*.5,0,.05+2.1*i/8) for i in range(9)];tube(P,.15,'#9a6a3a');tx=P[-1][0]
    for a in range(7):
        an=a*math.tau/7;tube([(tx+math.cos(an)*1.15*t,math.sin(an)*.6*t,2.15+.5*math.sin(t*math.pi)-.45*t*t) for t in[i/8 for i in range(9)]],.17,'#2f8f62',taper=True)
    for x in(-.15,.18):ball((tx+x,-.2,2.0),.15,'#7a4a24')
def cactus(c):
    tube([(0,0,0),(0,0,2.2)],.36,c);ball((0,0,2.2),.36,c);tube([(0,0,.9),(.75,0,.95),(.82,0,1.6)],.21,c);ball((.82,0,1.6),.21,c);tube([(0,0,1.2),(-.7,0,1.25),(-.76,0,1.8)],.19,c);ball((-.76,0,1.8),.19,c);ball((0,-.1,2.55),.2,'#ff7ab0')
def snowtree():
    cone((0,0,.3),.2,.16,.7,'#4a3a46')
    for i in range(4):cone((0,0,.85+i*.5),1.05-i*.23,.05,.95,'#3f7f9a',seg=9,bev=.03,rough=.8);cone((0,-.02,1.05+i*.5),.78-i*.18,.04,.62,'#eef8ff',seg=9,bev=.04,rough=.8)
def crystal(c):
    for x,h,r,a in((0,2.1,.42,0),(-.5,1.35,.3,-.32),(.52,1.5,.32,.3),(.2,.9,.26,.6)):
        cone((x+math.sin(a)*h*.3,-abs(x)*.3,h*.42),r,r*.9,h*.8,c,rot=(0,a,0),seg=6,bev=.02,emit=.35,rough=.1);cone((x+math.sin(a)*h*.86,-abs(x)*.3,h*.42+math.cos(a)*h*.55),r*.9,.02,h*.32,c,rot=(0,a,0),seg=6,bev=.02,emit=.5,rough=.1)
def lolly(a,b):
    tube([(0,0,0),(0,0,1.4)],.08,'#ffffff');cone((0,0,2),.8,.8,.3,a,rot=(R(90),0,0),bev=.12)
    tube([(math.cos(t)*(.68-t*.04),-.18,2+math.sin(t)*(.68-t*.04)) for t in[i*.25 for i in range(62)]],.07,b)
def donut():
    for c,r,z in(('#d99a5a',.42,0),('#ff8fc0',.4,-.12)):tube([(math.cos(t)*.75,z,1.2+math.sin(t)*.75) for t in[math.tau*i/40 for i in range(42)]],r,c)
    for i in range(16):
        t=i*math.tau/16;q=.75+.18*(-1)**i;ball((math.cos(t)*q,-.5,1.2+math.sin(t)*q),.06,['#ffffff','#ffd23f','#6fd3ff'][i%3],(1.6,1,1))
def gtree(c,c2):
    cone((0,0,.55),.24,.17,1.1,'#8a5a2e');[ball((x,y,z),r,k,rough=.8) for x,y,z,r,k in((0,0,1.75,.85,c),(-.6,.1,1.45,.55,c),(.62,.1,1.5,.58,c2),(.1,-.2,2.25,.55,c2))];[ball((x,-.72,z),.13,'#ff5d6c') for x,z in((-.3,1.7),(.35,1.45),(.15,2.2))]
def planet(c,c2):
    ball((0,0,1.3),.85,c);[ball((x,-.72,z),r,c2,(1,.3,1)) for x,z,r in((-.3,1.5,.18),(.25,1.1,.24),(.1,1.75,.1))]
    tube([(math.cos(t)*1.4,math.sin(t)*1.1,1.3+math.cos(t)*.35) for t in[math.tau*i/48 for i in range(50)]],.09,'#ffe27a')
def rocket():
    cone((0,0,1.35),.5,.42,1.5,'#ffffff',bev=.1);cone((0,0,2.45),.44,.03,.75,'#ff5d6c',bev=.03);ball((0,-.45,1.6),.2,'#5ab8ff');[cone((q*.5,0,.75),.3,.05,.8,'#ff5d6c',bev=.03) for q in(-1,1)];cone((0,0,.35),.12,.3,.5,'#ffb03a',emit=1.5)
def imp2(c,belly,feet,kind):
    imp(c,belly,0,2,feet)
    if kind==4:
        cone((0,0,1.78),1.06,.62,.55,'#b8c4d8',bev=.1,metal=.6);ball((0,0,2.05),.62,'#cfd9ea',(1,1,.6),metal=.6);cone((0,0,1.55),1.16,1.16,.14,'#8f9cb8',bev=.05,metal=.6)
    if kind==5:tube([(math.cos(t)*(.42-t*.028),math.sin(t)*(.42-t*.028)*.6,2.05+t*.055) for t in[i*.3 for i in range(48)]],.09,'#e9fffb')
    if kind==2:
        for i in range(3):cone((-.0,.3+.1*i,2.2-.0*i),.13,.01,.5,'#ffe27a',bev=.01,rot=(R(-35),0,(i-1)*.4))
def twins():
    for q in(-1,1):
        x=q*.62;ball((x,0,1.0),.72,'#3fae7a',(1,.92,1));ball((x,-.32,.72),.42,'#a8f0c8',(1.05,.7,.8));horn(0,1.0,.0)
        tube([(x+q*.3+q*.12*t,0,1.55+.45*t) for t in(0,.5,1)],.12,'#ffb43a',taper=True);face(x,-.62,1.15,.68,0,teeth=0)
        ball((x-.25,-.2,.2),.18,'#1f5a44',(1,1.3,.7));ball((x+.25,-.2,.2),.18,'#1f5a44',(1,1.3,.7))
def wreath():
    tube([(math.cos(t)*1.0,math.sin(t)*.9,.3) for t in[math.tau*i/40 for i in range(42)]],.13,'#4caf50')
    for i in range(11):
        t=math.pi+math.pi*i/10;x,y=math.cos(t)*1.05,math.sin(t)*.95;c=['#ff86c8','#ffd23f','#ffffff','#b79af0'][i%4]
        for a in range(5):ball((x+.17*math.cos(a*math.tau/5),y-.1,.38+.17*math.sin(a*math.tau/5)),.13,c)
        ball((x,y-.2,.38),.1,'#ffb03a')
def propel():
    def dome(b):
        bmesh.ops.create_uvsphere(b,u_segments=64,v_segments=32,radius=1);bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<-.02],context='VERTS')
    mesh(dome,mat('#ff5d6c',.4),(0,0,.1),(1.02,1.02,.85))
    for i,c in enumerate(['#ffd23f','#5ab8ff','#ffd23f']):mesh(dome,mat(c,.4),((i-1)*.52,-.02,.1),(.2,1.03-abs(i-1)*.12,.87-abs(i-1)*.1))
    cone((0,-.45,.1),.95,.9,.1,'#5ab8ff',bev=.04);tube([(0,0,.9),(0,0,1.25)],.06,'#dfe6f5')
    for q in(-1,1):ball((q*.45,0,1.28),.42,['#6fdc8c','#ffb347'][q>0],(1,.35,.16))
    ball((0,0,1.3),.12,'#ffffff')
def knight():
    def dome(b):
        bmesh.ops.create_uvsphere(b,u_segments=64,v_segments=32,radius=1);bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<-.02],context='VERTS')
    mesh(dome,mat('#c3cee2',.25,0,.55),(0,0,.1),(1.04,1.04,.92));cone((0,0,.1),1.12,1.1,.2,'#ffcf3a',bev=.06,metal=.4)
    mesh(dome,mat('#aab6cf',.25,0,.55),(0,-.02,.1),(.12,1.07,.98));ball((0,-1.06,.2),.13,'#ff4d6a')
    tube([(.0,-.1,1.0),(.05,0,1.3),(-.2,.1,1.52),(-.6,.2,1.5),(-.95,.25,1.2)],.24,'#ff4d6a',taper=True)
def sheep(w,sk):
    for q in((-.6,-.25),(-.25,-.4),(.35,-.4),(.65,-.25)):cone((q[0],q[1],.3),.13,.11,.6,sk)
    random.seed(3);ball((0,0,1.15),.8,w,(1.25,.9,.9),rough=.9)
    for i in range(34):
        a=random.random()*math.tau;b=random.uniform(-.7,1.4);ball((math.cos(a)*math.cos(b)*.95,math.sin(a)*math.cos(b)*.66,1.15+math.sin(b)*.68),random.uniform(.27,.36),w,rough=.9)
    ball((1.05,-.45,1.45),.46,sk,(1,.9,1.05));[ball((1.05+x,-.42,1.88+z),.2,w,rough=.9) for x,z in((-.2,0),(.08,.08),(.3,-.02))]
    for q in(-1,1):
        ball((1.05+q*.5,-.35,1.55),.17,sk,(1.5,.6,.7));ball((1.08+q*.18,-.83,1.5),.12,'#ffffff',(1,.5,1.1));ball((1.1+q*.18,-.9,1.49),.065,'#1c1236',(1,.5,1.1))
    ball((1.1,-.9,1.3),.06,'#ff9ab8')
def duck(c,c2):
    ball((-.1,0,.62),.82,c,(1.3,.95,.75));ball((-1.0,0,.95),.36,c,(1.2,.8,.8));ball((.72,-.1,1.35),.56,c);ball((-.15,-.62,.72),.5,c2,(1.25,.35,.7));ball((1.3,-.25,1.25),.24,'#ff9a2e',(1.35,.9,.45))
    for q in(-.05,.36):ball((.72+q,-.58,1.48),.13,'#ffffff',(1,.5,1.1));ball((.75+q,-.65,1.47),.07,'#1c1236',(1,.5,1.1))
    tube([(.6,0,1.85),(.5,0,2.1),(.7,0,2.15)],.09,c,taper=True)
def bucket():
    cone((0,0,.62),1.02,.78,1.05,'#ff6b6b',bev=.05);cone((0,0,.12),1.14,1.1,.18,'#ffd23f',bev=.06);cone((0,0,1.16),.8,.8,.1,'#ffd23f',bev=.04)
    for a in range(5):
        t=a*math.tau/5+math.pi/2;ball((math.cos(t)*.2,-.93,.62+math.sin(t)*.2),.15,'#ffffff',(1,.4,1))
    ball((0,-.96,.62),.14,'#ffffff',(1,.4,1))
def nightcap():
    cone((0,0,.12),1.1,1.06,.3,'#ffffff',bev=.12,rough=.9);P=[(0,0,.3),(.02,0,.75),(.15,0,1.12),(.38,0,1.34),(.68,0,1.28),(.86,0,.98)]
    for i in range(len(P)-1):
        for u in range(6):
            t=u/6;q=(i+t)/(len(P)-1);x=P[i][0]+(P[i+1][0]-P[i][0])*t;z=P[i][2]+(P[i+1][2]-P[i][2])*t;ball((x,0,z),.98*(1-q)**.8+.1,'#5a6ad8' if int(q*9)%2 else '#8fa0ff',(1,1,.6 if q<.3 else .9),rough=.8)
    ball((.92,0,.8),.25,'#ffffff',rough=.9)
N='#3a2468'
J={'sn':(snail,4.7,1.25,260,0),'be':(bee,3.2,1.4,200,0),
'm2':(lambda:imp2('#f0713a','#ffd0a0','#7a2a10',2),3.3,1.4,240,1),'m3':(twins,3.1,1.1,260,1),'m4':(lambda:imp2('#4a6ad0','#a9c0f5','#1f2f70',4),3.3,1.35,280,1),'m5':(lambda:imp2('#1f9aa8','#a0f0ea','#0d4a55',5),3.5,1.5,280,1),
'b2':(lambda:imp('#1f7a8a','#8fe0d8',0,5,feet='#0d3a48'),3.5,1.45,380,1),'b3':(lambda:imp('#c2702a','#ffd59a',0,5,feet='#5a2a10'),3.5,1.45,380,1),'b4':(lambda:imp('#4a78d8','#d0e6ff',0,5,feet='#1f3a80'),3.5,1.45,380,1),'b5':(lambda:imp('#6a2ac0','#e0a0ff',0,5,feet='#2a0f5a'),3.5,1.45,380,1),
'pa':(palmt,3.4,1.5,280,1),'ka':(lambda:cactus('#3f8f5a'),3.2,1.35,240,1),'ts':(snowtree,3.4,1.55,280,1),'cy':(lambda:crystal('#5fd8ff'),2.9,1.15,220,1),'cp':(lambda:crystal('#d070ff'),2.9,1.15,220,1),
'lo':(lambda:lolly('#ff6fa8','#ffffff'),3.1,1.4,220,0),'do':(donut,2.9,1.2,220,0),'tg':(lambda:gtree('#4cbf5a','#6fdc6a'),3.2,1.45,260,0),'pl':(lambda:planet('#ff8a5c','#ffc39a'),3.4,1.3,240,0),'pq':(lambda:planet('#6a8bff','#b9c8ff'),3.4,1.3,240,0),'ro':(rocket,3.2,1.5,220,0),'H1':(wreath,3,.55,480,0),'H2':(propel,3,.55,480,0),'H3':(knight,3,.55,480,0)}
J.update({'o1':(lambda:sheep('#ffffff','#4a4258'),3.6,1.15,220,0),'o2':(lambda:sheep('#5a5078','#2a2440'),3.6,1.15,220,0),'d1':(lambda:duck('#ffd84a','#ffc02e'),3.6,1.1,220,0),'d2':(lambda:duck('#7ac8f0','#4fa8dc'),3.6,1.1,220,0),'H4':(bucket,3,.55,480,0),'H5':(nightcap,3,.55,480,0)})
for n,(f,k,cz,px,ni) in J.items():
    if SEL and n not in SEL:continue
    scene(k,cz,px,ni);f();bpy.context.scene.render.filepath=f'/home/claude/build/art/{n}.png';bpy.ops.render.render(write_still=True)
