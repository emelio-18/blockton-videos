import sys,json,time,os; sys.path.insert(0,'/home/claude/work')
from kit import *
FPS=30; tl=json.load(open('/home/claude/work/tl.json')); IT={i['id']:i for i in tl['items']}
def S(i,w=None): return IT[i]['s'] if w is None else IT[i]['words'][w]['s']
def E(i): return IT[i]['e']
def cl(x): return max(0.,min(1.,x))
def sm(t,a,b): x=cl((t-a)/(b-a)); return x*x*(3-2*x)
def mix(a,b,k): return a+(b-a)*k
def vm(a,b,k): return tuple(mix(x,y,k) for x,y in zip(a,b))
def pop(t,a,d=.32):
    x=cl((t-a)/d); c=1.9; return 0 if t<a else 1+(c+1)*(x-1)**3+c*(x-1)**2
def pulse(t,ts,amp=.35,d=.28): return 1+sum(amp*(1-(t-a)/d)**2 for a in ts if a<=t<a+d)
def wob(t,f=1,p=0): return math.sin(t*f*6.283+p)
def shake(t,k): return (k*noise.noise(Vector((t*9,0,0))),k*noise.noise(Vector((0,t*9,5))),k*noise.noise(Vector((3,7,t*9))))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def grow(t,base,ts,d=.3): # floors popping in at given times
    n=base
    for a in ts:
        if t>=a: n+=min(1,max(.04,(t-a)/d))
    return n
reset(); st=Stage(); V=Village(); cam=st.cam
for h in V.houses+V.lines+V.lanterns[-2:]: show(h,False)

hero=Char('hero','#1d4fb0','#4a2a1a',scale=.66); girl=Char('girl','#d8202a','#1d1a20','#f7c948',.96); uncle=Char('uncle','#2a8a57','#2a2430','#f7c948',1.04); gma=Char('grandma','#7a2f9e','#1d1a20','#f7c948',.95); gpa=Char('grandpa','#8a5a34','#2a2430'); v1=Char('v1','#0f9aa0','#2a2430','#f4f0e4',.95,hair='#2b1a12'); v2=Char('v2','#b01820','#2d2a3a','#f7c948',1.28,hair='#33201a')
duck=Duck(); CH=[hero,girl,uncle,gma,gpa,v1,v2]
for o in list(uncle.head.children):
    if o.name.startswith('hair'): bpy.data.objects.remove(o)
bm=bmesh.new(); addbox(bm,(1.62,1.42,.34),(0,.03,1.33),bev=.1); addbox(bm,(1.6,.3,.8),(0,.58,.98),bev=.08)
for x in(-1,1): addbox(bm,(.14,.75,.45),(x*.77,.25,1.08),bev=.05)
obj('uhair',mesh(bm),[mat('#17120f',rough=.55)],uncle.head)
B1=Tower(V,3,'#d8202a'); B2=Tower(V,3,'#0f9aa0'); B3=Tower(V,3,'#e8a21a'); B4=Tower(V,3,'#7a2f9e'); TW=[B1,B2,B3,B4]; ALLT=TW
props={}
def prop(n,o): props[n]=o; return o
rr=random.Random(8)
bm=bmesh.new(); addbox(bm,(1,1,1),bev=.14); cube=mesh(bm,'cube'); PM=mat('#f4f8ff',rough=.9,emit=.12,name='puff'); pr=prop('puffs',empty('puffs')); puff=[(obj('pf',cube,PM,pr),rr.uniform(0,6.283),rr.uniform(0,1),rr.uniform(.4,1),rr.uniform(0,6)) for _ in range(90)]
def burst(t,t0,c,r=3.5,h=2.6,sz=.5,n=40,d=.75):
    u=(t-t0)/d
    for i,(o,a,b,s,p) in enumerate(puff):
        on=0<=u<1 and i<n; o.hide_render=not on
        if on: e=1-(1-u)**2; q=sz*s*(1-u**2); o.location=(c[0]+math.cos(a)*r*e*s,c[1]+math.sin(a)*r*e*s*.8,c[2]+.15+h*b*4*u*(1-u)); o.scale=(max(q,.01),)*3; o.rotation_euler=(p+3*u,a,2*u)

cards={}
for c in 'AB':
    e=prop('card'+c,empty('card'+c)); box('bk',(1.9,.16,1.9),(0,0,0),mat('#f4f0e4'),e,.06); plane('fc',1.72,1.72,mat(tex='card'+c,rough=.5,emit=.25),e,(0,-.085,0)); box('st',(.16,.14,1.2),(0,.02,-1.4),mat('#8a5a34'),e,.03); cards[c]=e

def idle(t,p=0): return dict(sq=1+.012*wob(t,.6,p))
def talk(t,f=7): return 'talk' if int(t*f)%2==0 else 'smile'
def nonum(*c): [show(x.num.root,False) for x in c]

def above(c,v,t=0,sc=1,dz=1.0,off=0): p=c.top(dz); c.num.set(yen(v),p+Vector((0,0,off)),cam,sc)
def town(v=(1,2,1,2)):
    for b,n,p,r in((B1,v[0],(-8.8,11,0),14),(B2,v[1],(9.2,13,0),-14),(B3,v[2],(-11,28,0),8),(B4,v[3],(8,33,0),-5)): b.set(n,p,ry=r)

yen=lambda v: "¥"+f"{int(round(v)):,}"

SNOW=mat('#f6f9ff',rough=.8,name='snowball'); SNS=mat('#dfe8f7',rough=.85)
bm=bmesh.new(); addsph(bm,.36,(0,0,0),mi=0,u=14,v=10); addsph(bm,.12,(.2,-.18,.16),mi=1,u=8,v=6); addsph(bm,.1,(-.2,-.1,-.2),mi=1,u=8,v=6); SBME=mesh(bm,'sb')
SBP=prop('balls',empty('balls')); SB=[obj('sb',SBME,[SNOW,SNS],SBP) for _ in range(90)]
def hideballs(a=0): [setattr(o,'hide_render',True) for o in SB[a:] if not o.hide_render]
def hand(c,sd='R',off=(0,-.5,-1.55)): bpy.context.view_layer.update(); return c.arm[sd].matrix_world@Vector(off)
def ball(i,p,sc=1.0): o=SB[i]; o.hide_render=False; o.location=p; o.scale=(sc,)*3; return o
def fly(i,t,t0,p0,p1,dur=.5,h=1.5,sc=1.0):
    u=(t-t0)/dur
    if 0<=u<=1: p=Vector(p0).lerp(Vector(p1),u)+Vector((0,0,4*h*u*(1-u))); o=ball(i,p,sc); o.rotation_euler=(9*u,4*u,0); return True
    SB[i].hide_render=True; return False
def throwpose(t,t0,sd='R'):
    if t<t0: u=sm(t,t0-.5,t0-.05); a=(-55*u,10*u); lean=-8*u
    else: v=t-t0; a=(mix(165,70,sm(v,.12,.6)) if v>.0 else -55,10); lean=12*math.exp(-v*4)
    return {('aR' if sd=='R' else 'aL'):a,'lean':lean}
# uncle face splat
splat=empty('splat',uncle.head,(0,-.68,.62)); bm=bmesh.new(); addsph(bm,.5,(0,0,0),(1.2,.35,1),u=16,v=10); addsph(bm,.22,(.5,-.04,.35),(1,.4,1)); addsph(bm,.2,(-.45,-.02,-.3),(1,.4,1)); obj('sp',mesh(bm),SNOW,splat); props['splat']=splat
# shed
shed=prop('shed',empty('shed')); WD=mat('#8a5a34',rough=.8); WD2=mat('#6b4426',rough=.85); RF=mat('#2c3a5c',rough=.6); RD=mat('#c0232a',rough=.6)
for sz,lc in(((4.8,.3,3.6),(0,1.95,1.8)),((.3,4.2,3.6),(-2.25,0,1.8)),((.3,4.2,3.6),(2.25,0,1.8)),((1.5,.3,3.6),(-1.65,-1.95,1.8)),((1.5,.3,3.6),(1.65,-1.95,1.8)),((2.0,.3,.8),(0,-1.95,3.2)),((4.8,4.2,.2),(0,0,.1))):
    box('w',sz,lc,WD,shed,.04)
for x in(-1,1): box('rf',(3.0,5.2,.3),(x*1.25,0,4.15),RF,shed,.06).rotation_euler=(0,R(x*28),0)
box('ridge',(.4,5.4,.4),(0,0,4.85),RD,shed,.08); [box('post',(.36,.36,3.7),(x*2.45,-2.15,1.85),RD,shed,.05) for x in(-1,1)]
bm=bmesh.new(); q=random.Random(5)
for i in range(130):
    z=q.random()**1.4*2.3; rz=1.75*(1-z/2.5)*math.sqrt(q.random()); a=q.uniform(0,6.283); addsph(bm,.36,(math.cos(a)*rz,math.sin(a)*rz*.8,.36+z),mi=0,u=12,v=8)
pile=obj('pile',mesh(bm),[SNOW],shed,(0,.5,.2)); door=empty('door',shed,(-1.0,-2.05,0)); box('dr',(2.0,.14,2.8),(1.0,0,1.4),WD2,door,.04); box('dk',(.18,.18,.18),(1.75,-.12,1.4),mat('#ffc42e',metal=.6,rough=.3),door,.03)
lamp=bpy.data.lights.new('shedlamp','POINT'); lamp.energy=0; lamp.shadow_soft_size=1; lamp.color=lin('#ffd9a0')[:3]; lo=bpy.data.objects.new('shedlamp',lamp); bpy.context.scene.collection.objects.link(lo); lo.parent=shed; lo.location=(0,-.6,2.8)
heaps=[]
for i in range(6):
    e=prop(f'heap{i}',empty(f'heap{i}')); bm=bmesh.new(); addsph(bm,1.5,(0,0,-.1),(1.1,1.0,1.05),u=24,v=12); addsph(bm,.7,(1.2,-.3,-.05),(1.2,1,.8)); addsph(bm,.6,(-1.2,-.2,-.05),(1.2,1,.8)); obj('s',mesh(bm),mat('#eef4ff',rough=.85),e); heaps.append(e)
def town(v=(1,2,1,2)):
    for b,n,p,r in((B1,v[0],(-8.8,11,0),14),(B2,v[1],(9.2,13,0),-14),(B3,v[2],(-11,28,0),8),(B4,v[3],(8,33,0),-5)): b.set(n,p,ry=r)
def wings0(): duck.w[0].rotation_euler=(0,0,0); duck.w[1].rotation_euler=(0,0,0)
def num(c,v,sc=1,dz=1.0,col=None): c.num.set(v,c.top(dz),cam,sc,col=col)
_op=Char.pose
def _pose(s,*a,pin=None,pk=1.0,**k):
    _op(s,*a,**k)
    for sd,x in (('L',1),('R',-1)): s.arm[sd].location=(x*1.5,0,1.72)
    if pin: x=1 if pin=='L' else -1; s.arm[pin].location=(x*(1.5-.45*pk),-.4*pk,1.72)
Char.pose=_pose
def pinch(t,p=0,side='R',k=1.0):
    """hand on nose"""
    j=3*wob(t,5.5,p)*k; a=(118*k+j,-5*k,66*k); return {('aR' if side=='R' else 'aL'):a,'pin':side,'pk':k}
SH=[]
def shot(name,start,light,vis,snow=1.0):
    def d(f): SH.append(dict(n=name,s=start,light=light,vis=vis,f=f,snow=snow)); return f
    return d



@shot('A',0,'day',[hero,girl,v1,*TW,'balls'],.8)
def A(t):
    town(); k=sm(t,0,2.3); st.look(vm((.2,-11.8,3.3),(.1,-10.2,3.2),k),(0,1,4.1),27); hideballs()
    hero.pose(0,-1.4,aR=(168,8),aL=(6,8),head=(-12,0,4*wob(t,.6)),**idle(t)); hero.expr('happy'); ball(0,hand(hero,'R',(0,0,-2.05)),.95); num(hero,1,1.25*pulse(t,[S('L1',5)],.3),1.0)
    for i,(c,x,y,r) in enumerate(((girl,-2.9,2.6,15),(v1,2.9,2.8,-15))): c.pose(x,y,ry=r,aR=(68,-4,34),aL=(68,-4,34),**idle(t,i)); c.expr('smile'); p=(hand(c,'R',(0,-.2,-1.6))+hand(c,'L',(0,-.2,-1.6)))/2; ball(1+i,p+Vector((0,-.1,.5)),1.1*c.scale); num(c,1,.85,.9)
@shot('B',S('L2')-.1,'day',[hero,*TW,'balls'],.8)
def B(t):
    town(); k=sm(t,S('L2')-.1,E('L2')+.3); st.look(vm((.8,-6.0,3.6),(.5,-5.0,3.7),k),(.1,0,3.7),30); hideballs()
    hero.pose(0,0,aR=(120,-8,30),aL=(6,8),head=(8,-8,0),**idle(t)); hero.expr('sad' if t>S('L2',1) else 'flat'); ball(0,hand(hero,'R',(0,-.2,-2.0)),.95); num(hero,1,.9*pulse(t,[S('L2',1)],.4),1.0)
@shot('C',S('L3')-.1,'day',[uncle,*TW,'balls','puffs'],.8)
def C(t):
    town((1,2,1,1)); k=sm(t,S('L3')-.1,E('L3')+.3); st.look(vm((-2.8,-10.6,4.2),(2.4,-10.4,4.4),k),(0,0,4.5),29); hideballs()
    uncle.pose(0,0,aR=(68,-4,34),aL=(68,-4,34),head=(14,0,3*wob(t,.5)),**idle(t)); uncle.expr('proud'); p=(hand(uncle,'R',(0,-.2,-1.6))+hand(uncle,'L',(0,-.2,-1.6)))/2; ball(0,p+Vector((0,-.1,.5)),1.15); num(uncle,1,1.1,.9)
    burst(t,S('L3',1),(0,-1.8,5.0),1.4,.8,.16,14,.8)
t4=S('L4',2)
@shot('D',S('L4')-.1,'day',[hero,*TW,'balls'],.8)
def D(t):
    town((1,2,1,1)); k=sm(t,S('L4'),E('L4')); st.look(vm((-1.5,-9.6,2.8),(-.8,-8.8,2.9),k),(.8,0,3.0),28); hideballs()
    p=throwpose(t,t4); hero.pose(-.6,0,ry=-28,head=(0,-12,0),aL=(30,20),**p); hero.expr('sly' if t<t4 else 'shout' if t<t4+.4 else 'happy')
    if t<t4+.02: ball(0,hand(hero,'R',(0,0,-1.95)),.95)
    else: fly(0,t,t4+.02,hand(hero,'R',(0,0,-1.95)) if False else (0,-.5,4.4),(14,4,5),.8,1.2,.95)
    num(hero,1 if t<t4+.05 else 0,1.1*pulse(t,[t4+.05],.4),1.0)
th=S('L5',1)+.04; dr=S('L5',5)+.1
@shot('E',S('L5')-.1,'day',[uncle,*TW,'balls','puffs','splat'],.8)
def E1(t):
    town((1,2,1,1)); k=sm(t,S('L5'),E('L5')); st.look(add(vm((.4,-10.4,4.2),(.2,-9.6,4.0),k),shake(t,.25*max(0,1-(t-th)/.3) if t>th else 0)),(0,0,4.1),29); hideballs()
    h=max(0,1-(t-th)/.25) if t>=th else 0; uncle.pose(0,0,lean=-14*h,head=(-14*h,0,0),aR=(68*(1-sm(t,dr-.15,dr+.1)),-4,34),aL=(68*(1-sm(t,dr-.15,dr+.1)),-4,34),**idle(t)); uncle.expr('proud' if t<th else ('shock' if t<dr+.2 else 'sad'))
    show(splat,t>=th); splat.scale=(min(1,pop(t,th,.2)),)*3 if t>=th else (1,1,1)
    if t<th: fly(1,t,th-.38,(-9,-4,5.5),uncle.head.matrix_world@Vector((0,-.6,.65)),.38,.6,.95)
    if t<dr: p=(hand(uncle,'R',(0,-.2,-1.6))+hand(uncle,'L',(0,-.2,-1.6)))/2; p.z+=.5; ball(0,p,1.15)
    else:
        v=t-dr; z=max(.36,6.0-9.8*v*v*1.5-0) if False else None; p0=Vector((0,-1.6,3.9)); zz=p0.z-9.8*v*v*1.4
        if zz>.4: ball(0,(p0.x,p0.y,zz),1.15)
    gnd=dr+math.sqrt(3.5/(9.8*1.4)); burst(t,gnd,(0,-1.6,0),2.2,1.2,.35,30,.6) if t>=gnd else burst(t,th,(0,-1.4,6.0),1.4,1.0,.25,22,.45)
    num(uncle,1 if t<gnd else 0,1.05*pulse(t,[gnd],.4),.9)
@shot('F',S('L6')-.1,'day',[gma,*TW,'shed'],.8)
def F(t):
    town((2,1,1,2)); shed.location=(2.9,3.2,0); shed.rotation_euler=(0,0,R(-18)); door.rotation_euler=(0,0,0); lamp.energy=0; k=sm(t,S('L6'),E('L6')+.3); st.look(vm((-1.4,-13.4,3.6),(-1.1,-11.0,3.8),k),(.3,0,4.2),27)
    gma.pose(-1.3,-.6,ry=10,aL=(-18,6),aR=(-18,6),head=(-4,6*wob(t,.4),0),**idle(t)); gma.expr('blink' if (t%2.6)<.12 else 'smile'); num(gma,80,1.2*pulse(t,[S('L6',7)],.4),1.0)
@shot('G',S('L7')-.1,'day',[girl,v1,v2,gpa,*TW],.8)
def G(t):
    town((1,2,2,1)); k=sm(t,S('L7')-.1,E('L7')+.3); st.look(vm((-1.2,-17.0,4.8),(.8,-16.0,4.8),k),(0,0,5.0),27)
    for i,(c,x,y,r) in enumerate(((girl,-4.2,.2,-25),(v1,-1.4,.8,-12),(v2,1.6,1.4,-8),(gpa,4.3,.4,-20))):
        b=abs(wob(t,2.4,i)); c.pose(x,y,z=.18*b,ry=r,lean=-10+12*b,aR=(85,0,10),aL=(0,20+20*b),head=(-8+10*b,0,4*wob(t,1.2,i)),sq=1-.04*b); c.expr('happy'); num(c,0,1.0,.9)
op=S('L8',2)
@shot('H',S('L8')-.1,'dusk',[gma,*TW,'shed','puffs'],.5)
def H(t):
    town((2,1,1,2)); shed.location=(0,3.0,0); shed.rotation_euler=(0,0,0); u=sm(t,op-.05,op+.45); door.rotation_euler=(0,0,R(-115*u)); lamp.energy=900*u; k=sm(t,S('L8'),E('L8')+.7); st.look(vm((-.8,-17.0,4.2),(-.5,-13.0,3.2),k),(-.6,1,2.8),27); st.fill((0,-6,5),(0,1,2),120)
    gma.pose(-2.9,-.6,ry=40-30*u,aL=(0,10),aR=(70*(1-u)+10,8),head=(0,-20*u,0),**idle(t)); gma.expr('brave' if u>.5 else 'smile'); burst(t,op+.1,(0,-1.0,1.2),2.6,1.2,.22,26,.8)
    num(gma,80,1.0,1.0)
b0=S('L9',2); b1=S('L9',6)+.35
VL=[(girl,-3.0,9.4,8),(v1,-.9,11.6,4),(v2,1.6,13.0,-4),(gpa,3.4,10.2,-8),(uncle,.6,8.4,0)]
@shot('I',S('L9')-.1,'day',[gma,girl,v1,v2,gpa,uncle,*TW,'balls','puffs','heap0','heap1','heap2','heap3','heap4'],.6)
def I1(t):
    for b_,n,p,rr in((B1,2,(-9,20,0),14),(B2,1,(9.5,22,0),-14),(B3,2,(-11,36,0),8),(B4,1,(8,40,0),-5)): b_.set(n,p,ry=rr)
    k=sm(t,S('L9'),b1); st.look(add(vm((2.0,-14.5,8.0),(1.6,-16.0,8.6),k),shake(t,.15*sm(t,b0,b0+.3)*(1-sm(t,b1,b1+.5)))),(.4,9,1.8),26)
    w=sm(t,b0-.2,b0); sp=t*1100; gma.pose(-.7,-4.6,ry=180,aR=((sp%360)*w if w>.5 else 30*w,10),aL=(((sp+180)%360)*w if w>.5 else 30*w,10),lean=10*w,**idle(t)); gma.expr('shout'); n=int(round(80*(1-sm(t,b0,b1)))); num(gma,n,1.1,1.0)
    hideballs(); hits=[]
    for i in range(60):
        t0=b0+i*(b1-b0)/60; c,x,y,_=VL[i%5]; q=random.Random(i); tgt=(x+q.uniform(-.6,.6),y-.6,q.uniform(.8,4.4)); fly(i,t,t0,(-.7,-3.8,3.6),tgt,.42,1.4,1.0); hits.append((t0+.42,i%5))
    for i,(c,x,y,r) in enumerate(VL):
        hs=[h_ for h_,j in hits if j==i and h_<=t]; hh=len(hs); b=min(1,hh/9); jit=wob(t,8,i)*(1 if 0<hh<12 and t<b1 else 0)
        c.pose(x,y,z=-1.9*b*c.scale,ry=r,lean=-18*b+6*jit,aL=(0,40+60*b),aR=(0,40+60*b),head=(-10*b,0,0)); c.expr('scream' if hh>0 else 'happy'); heaps[i].location=(x,y,0); heaps[i].scale=(max(.01,b*c.scale),)*3; show(heaps[i],b>0); num(c,0,.8,.8) if hh==0 else nonum(c)
    lh=[h_ for h_,j in hits if h_<=t]
    if lh: c,x,y,_=VL[(len(lh)-1)%5]; burst(t,lh[-1],(x,y-.8,2.4),1.6,1.2,.32,30,.3)
@shot('J',S('L10')-.12,'day',[gma,girl,v1,v2,gpa,uncle,*TW,'heap0','heap1','heap2','heap3','heap4'],.6)
def J(t):
    town((2,1,1,2)); k=sm(t,S('L10')-.1,E('L10')+.3); st.look(vm((0,-18.0,8.6),(0,-16.6,8.2),k),(0,3,2.2),26)
    for i,(c,x,y) in enumerate(((girl,-4.4,3.2),(v1,-1.8,5.6),(v2,2.0,6.0),(gpa,4.4,3.4),(uncle,.1,2.6))):
        c.pose(x,y,z=-1.95*c.scale-.2,ry=0,head=(0,10*wob(t,.5,i),0)); c.expr('flat' if i%2 else 'mute'); heaps[i].location=(x,y,0); heaps[i].scale=(c.scale,)*3; num(c,0,.75,.8)
    cl_=abs(wob(t,2.2)); gma.pose(0,-3.4,aL=(70,0,30+30*cl_),aR=(70,0,30+30*cl_),head=(-6,0,0),**idle(t)); gma.expr('happy'); num(gma,0,1.0,1.0,col='#ff4a2a'); burst(t,S('L10',2),(0,-2.8,2.0),.9,.6,.14,10,.6)
cg=S('L11',4)-.1
@shot('K',S('L11')-.1,'day',[duck,*TW,'balls','heap0','heap1'],.6)
def K(t):
    wings0(); town((2,1,1,2)); k=sm(t,S('L11')-.1,E('L11')+.4); st.look(vm((0,-9.2,1.8),(0,-8.0,1.9),k),(0,0,1.9),28); hideballs()
    for i,(x,y) in enumerate(((-3.6,3.6),(3.8,4.2))): heaps[i].location=(x,y,0); heaps[i].scale=(1,)*3
    h=max(0,1-(t-cg)/.18) if t>=cg else 0; duck.pose(0,0,sc=1.0,nod=-6,sq=1) if False else duck.pose(0,0,sc=1.0,nod=-8+6*h,turn=10*wob(t,.6)); duck.root.scale=(1+.12*h,1+.12*h,1-.18*h)
    top=duck.neck.matrix_world@Vector((0,0,1.32)) if True else None; bpy.context.view_layer.update(); top=duck.neck.matrix_world@Vector((0,0,1.25))
    if t<cg: ball(0,top+Vector((0,0,12*(cg-t)**1.2*3)),.95)
    else: ball(0,top+Vector((0,0,.5*abs(math.sin((t-cg)*9))*math.exp(-(t-cg)*6))),.95)
    if t>=cg: duck.num.set(1,duck.top(1.35),cam,.95*pop(t,cg+.05,.3))
@shot('L',S('L12')-.1,'night',[duck,*TW,'balls'],.3)
def L_(t):
    wings0(); town((2,1,1,2)); k=sm(t,S('L12')-.1,E('L12')+.5); st.look(vm((-.6,-8.6,2.6),(-.2,-5.6,2.5),k),(0,0,2.3),mix(28,30,k)); st.fill((-3,-6,4),(0,0,2),160,4,'#dfe8ff'); hideballs()
    tn=sm(t,S('L12')+.2,S('L12',4)); duck.pose(0,0,ry=-120*(1-tn),sc=1.0,nod=-4-6*tn,turn=0); bpy.context.view_layer.update(); ball(0,duck.neck.matrix_world@Vector((0,0,1.25)),.95); duck.num.set(1,duck.top(1.35),cam,.95)
fl=E('D1')+.08
@shot('N',S('D1')-.14,'night',[duck,*TW,'balls'],.3)
def N_(t):
    wings0(); town((2,1,1,2)); z=0; st.look(vm((0,-4.9,2.0),(0,-4.3,2.0),sm(t,S('D1')-.1,fl)),(0,0,1.95),31); st.fill((-3,-5,4),(0,0,1.8),160,4,'#dfe8ff'); hideballs()
    tk=(S('D1')<=t<S('D1')+.3) or (S('D1',1)<=t<E('D1')-.06); n_=sm(t,fl-.25,fl-.05)*(1-sm(t,fl,fl+.1)); duck.pose(0,0,nod=8-30*n_+25*sm(t,fl,fl+.08),open_=abs(wob(t,4.2)) if tk else 0,sc=1.0)
    bpy.context.view_layer.update(); hp=duck.neck.matrix_world@Vector((0,0,1.25))
    if t<fl: ball(0,hp,.95)
    else: v=t-fl; u=min(1,v/.3); ball(0,hp.lerp(Vector(cam.location)+Vector((0,.6,0)),u**1.5),.95)
ca,cb=S('L15',1),S('L15',6)
@shot('O',S('L15')-.12,'morning',[uncle,hero,duck,*TW,'cardA','cardB','balls'],.6)
def O(t):
    wings0(); town((2,1,1,2)); k=sm(t,S('L15'),tl['dur']); st.look(vm((0,-16.2,4.2),(0,-15.2,4.2),k),(0,1,3.9),26); a=pop(t,ca-.12,.4); b=pop(t,cb-.12,.4); hideballs()
    uncle.pose(-2.6,0,ry=8,aR=(68,-4,34),aL=(68,-4,34),head=(10,0,0),**idle(t)); uncle.expr('proud'); p=(hand(uncle,'R',(0,-.2,-1.6))+hand(uncle,'L',(0,-.2,-1.6)))/2; ball(0,p+Vector((0,-.1,.5)),1.15)
    tw=cb+.7; pp=throwpose(t,tw) if t>cb else {'aR':(6,8)}; hero.pose(2.4,-.6,ry=-8,aL=(6,8),**pp); hero.expr('sly' if t<tw else 'happy')
    if t<tw+.02: ball(1,hand(hero,'R',(0,0,-1.95)),.95)
    else: fly(1,t,tw+.02,(2.4,-1.4,3.4),(-6,-8,6),.5,1,.95)
    duck.pose(.1,3.4,sc=.9,turn=12*wob(t,.45)); bpy.context.view_layer.update(); ball(2,duck.neck.matrix_world@Vector((0,0,1.25)),.85)
    for o,q,x,y,z,on in((cards['A'],a,-2.6,-2.2,1.5,ca<t<cb-.2),(cards['B'],b,2.6,-2.4,1.4,t>cb)): o.location=(x,y,mix(-3,z,q)+.06*wob(t,1.2,x)); o.rotation_euler=(0,R(3*wob(t,.9,x)),0); o.scale=(.92*(1.12 if on else 1),)*3
SH.sort(key=lambda s:s['s']); cur=None
def frame(t):
    global cur
    s=[x for x in SH if x['s']<=t+1e-6][-1]
    if s is not cur:
        cur=s; st.light(s['light'],V); st.fill((0,0,20),(0,0,0),0)
        for c in CH: c.vis(c in s['vis'])
        duck.vis(duck in s['vis'])
        for w in TW: w.vis(w in s['vis'])
        for n,o in props.items(): show(o,n in s['vis'])
    s['f'](t); V.snow(t,(0,0,0),s['snow'])
    for c in CH+[duck]:
        pass
    bpy.context.view_layer.update(); return s['n']
NF=int(round(tl['dur']*FPS))
if __name__=='__main__':
    mode=sys.argv[1]; sc=bpy.context.scene; D='/home/claude/work/'
    if mode=='prev':
        setup(1,234,416); d=D+'prev'; os.makedirs(d,exist_ok=True); sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=85
        for f in range(0,NF,3): frame(f/FPS); sc.render.filepath=f'{d}/{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
        print('ALLDONE')
    elif mode=='stills':
        W=int(os.environ.get('W','360')); setup(int(os.environ.get('SPP','4')),W,int(W*16/9)); d=sys.argv[2]; os.makedirs(D+d,exist_ok=True)
        for a in sys.argv[3:]:
            f=int(round(float(a)*FPS)); n=frame(f/FPS); sc.render.filepath=f'{D}{d}/{f:04d}.png'; q=time.time(); bpy.ops.render.render(write_still=True); print('STILL',a,n,round(time.time()-q,1),flush=True)
    else:
        setup(int(os.environ.get('SPP','5'))); d=D+'frames'; os.makedirs(d,exist_ok=True); a,b=int(sys.argv[2]),min(NF,int(sys.argv[3])); t0=time.time(); c=0
        for f in range(a,b):
            p=f'{d}/{f:04d}.png'
            if os.path.exists(p): continue
            n=frame(f/FPS); sc.render.filepath=d+'/tmp.png'; bpy.ops.render.render(write_still=True); os.replace(d+'/tmp.png',p); c+=1
            if c%10==0: print('FRAME',f,n,round((time.time()-t0)/c,2),'s/frame',flush=True)
        print('ALLDONE',flush=True)
