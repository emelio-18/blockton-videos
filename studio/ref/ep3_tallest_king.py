import sys,json,time,os; sys.path.insert(0,'/home/claude/ep3')
from kit import *
FPS=30; tl=json.load(open('/home/claude/ep3/tl.json')); IT={i['id']:i for i in tl['items']}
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
B1=Tower(V,3,'#d8202a'); B2=Tower(V,3,'#0f9aa0'); B3=Tower(V,3,'#e8a21a'); B4=Tower(V,3,'#7a2f9e'); TW=[B1,B2,B3,B4]
props={}
def prop(n,o): props[n]=o; return o
rr=random.Random(8)
bm=bmesh.new(); addbox(bm,(1,1,1),bev=.14); cube=mesh(bm,'cube'); PM=mat('#f4f8ff',rough=.9,emit=.12,name='puff'); pr=prop('puffs',empty('puffs')); puff=[(obj('pf',cube,PM,pr),rr.uniform(0,6.283),rr.uniform(0,1),rr.uniform(.4,1),rr.uniform(0,6)) for _ in range(90)]
def burst(t,t0,c,r=3.5,h=2.6,sz=.5,n=40,d=.75):
    u=(t-t0)/d
    for i,(o,a,b,s,p) in enumerate(puff):
        on=0<=u<1 and i<n; o.hide_render=not on
        if on: e=1-(1-u)**2; q=sz*s*(1-u**2); o.location=(c[0]+math.cos(a)*r*e*s,c[1]+math.sin(a)*r*e*s*.8,c[2]+.15+h*b*4*u*(1-u)); o.scale=(max(q,.01),)*3; o.rotation_euler=(p+3*u,a,2*u)

# crown
GD=mat('#ffc32b',rough=.28,metal=.55,emit=.12,name='gold'); crown=prop('crown',empty('crown')); bm=bmesh.new()
for sx,sy,w,d in((0,-.74,1.72,.14),(0,.74,1.72,.14),(-.79,0,.14,1.4),(.79,0,.14,1.4)): addbox(bm,(w,d,.42),(sx,sy,.21),bev=.03); addbox(bm,(w+.06,d+.06,.12),(sx,sy,.06),bev=.03)
for x,y in((-.79,-.74),(0,-.74),(.79,-.74),(-.79,.74),(0,.74),(.79,.74),(-.79,0),(.79,0)):
    h=.62 if x==0 else .5; addcyl(bm,.21,.02,h,(x,y,.42+h/2-.04),seg=4,rot=(0,0,R(45))); addsph(bm,.11,(x,y,.42+h),mi=2,u=12,v=8)
for x,m in((-.48,2),(0,1),(.48,2)): addsph(bm,.13 if m==1 else .1,(x,-.82,.24),(1,.5,1),mi=m,u=12,v=8)
obj('cr',mesh(bm),[GD,mat('#e0162b',rough=.15,emit=.2),mat('#fff3d0',rough=.2,emit=.2)],crown)
def crownon(par,z,sc,tilt=(0,0,0),off=(0,0,0)):
    bpy.context.view_layer.update(); m=par.matrix_world; crown.location=m@Vector((off[0],off[1],z+off[2])); q=m.to_quaternion()@Euler(tuple(R(a) for a in tilt)).to_quaternion(); crown.rotation_euler=q.to_euler(); crown.scale=(sc,)*3
crownhero=lambda **k: crownon(hero.head,1.70,.70,**k)
crownduck=lambda sc,**k: crownon(duck.neck,.93,.56*sc,**k)
# ten hats
hats=prop('hats',empty('hats')); HT=[]; HC=['#2c3846','#d8a84a','#b5231d','#1d4fb0','#d8a84a','#7a2f9e','#2a8a57','#d8a84a','#e8731a','#e0246a']; HTOP=[]
for i,c in enumerate(HC):
    bm=bmesh.new()
    if c=='#d8a84a': addcyl(bm,1.28,.06,.72,(0,0,.36),seg=40); addcyl(bm,1.3,1.28,.06,(0,0,0),mi=1,seg=40); HTOP.append(.36)
    else: addcyl(bm,1.16,1.16,.11,(0,0,.05),seg=40); addcyl(bm,.84,.76,.48,(0,0,.32),seg=36); addcyl(bm,.865,.85,.13,(0,0,.17),mi=1,seg=36); HTOP.append(.5)
    e=empty('h',hats); obj('h',mesh(bm),[mat(c,rough=.75),mat('#f7c948' if c!='#d8a84a' else '#a8742a',rough=.6)],e); HT.append(e)
def sethats(t,n=10,drop=None,w=0,f=1.0):
    """stack on uncle's head; drop=list of landing times"""
    bpy.context.view_layer.update(); m=uncle.head.matrix_world; q=m.to_quaternion(); z=1.40; x=0; s=uncle.scale
    for i,e in enumerate(HT):
        on=i<n and (drop is None or t>=drop[i]-.16); show(e,on)
        a=w*(i/9)**1.2*math.sin(t*6.283*f-i*.22)
        if on:
            d=0 if drop is None else max(0,(drop[i]-t)/.16); e.location=m@Vector((x,0,z+5*d*d)); e.rotation_euler=(q@Euler((0,a*.22,R(i*23)*0)).to_quaternion()).to_euler(); e.scale=(s,)*3
        x+=a*.16; z+=HTOP[i]*.985
    return (m@Vector((x,0,z+.2)))
# pots
pots=prop('pots',empty('pots')); PT=[]
for c in('#3a3f48','#c4242a','#2f6fb5','#e0a02a','#3a3f48'):
    bm=bmesh.new(); addcyl(bm,1.02,1.2,.86,(0,0,.45),seg=44); addcyl(bm,1.27,1.27,.1,(0,0,.88),mi=1,seg=44); addcyl(bm,1.2,1.1,.1,(0,0,.97),mi=1,seg=44)
    for x in(-1,1): addbox(bm,(.42,.16,.14),(x*1.36,-.2,.66),mi=1,bev=.04); addbox(bm,(.42,.16,.14),(x*1.36,.2,.66),mi=1,bev=.04); addbox(bm,(.14,.56,.14),(x*1.54,0,.66),mi=1,bev=.04)
    e=empty('p',pots); obj('p',mesh(bm),[mat(c,rough=.35),mat('#20242b' if c!='#3a3f48' else '#8b929c',rough=.4)],e); PT.append(e)
PH=1.0
# open pot for hiding in
bp=prop('bigpot',empty('bigpot')); bm=bmesh.new(); addcyl(bm,2.05,2.45,1.9,(0,0,.95),seg=56); addcyl(bm,2.56,2.56,.2,(0,0,1.9),mi=1,seg=56); addcyl(bm,2.25,2.25,.06,(0,0,2.0),mi=2,seg=56)
for x in(-1,1): addbox(bm,(.6,.24,.2),(x*2.65,-.4,1.35),mi=1,bev=.05); addbox(bm,(.6,.24,.2),(x*2.65,.4,1.35),mi=1,bev=.05); addbox(bm,(.22,1.05,.2),(x*2.95,0,1.35),mi=1,bev=.05)
obj('bp',mesh(bm),[mat('#c4242a',rough=.35),mat('#20242b',rough=.4),mat('#0c0d10',rough=.9)],bp)
# crates, carpet, throne, hole, snow heap
def crate(n):
    e=prop(n,empty(n)); bm=bmesh.new(); addbox(bm,(2.3,1.9,1.5),(0,0,.75),bev=.05)
    for z in(.14,1.36): addbox(bm,(2.42,2.02,.24),(0,0,z),mi=1,bev=.04)
    for x in(-1.04,1.04): addbox(bm,(.24,2.04,1.4),(x,0,.75),mi=1,bev=.04)
    obj('c',mesh(bm),[mat('#b57a42',rough=.8),mat('#8a5528',rough=.8)],e); return e
CR=[crate(f'cr{i}') for i in range(6)]
carpet=prop('carpet',empty('carpet')); box('cp',(5.2,60,.06),(0,8,.03),mat('#c3141f',rough=.9),carpet,.01); [box('cg',(.22,60,.07),(x,8,.035),GD,carpet,.01) for x in(-2.3,2.3)]
thr=prop('throne',empty('throne')); bm=bmesh.new(); addbox(bm,(5.6,4.4,.4),(0,0,.2),mi=1,bev=.05); addbox(bm,(4.4,3.4,.4),(0,0,.6),mi=0,bev=.05); addbox(bm,(3.2,2.4,1.5),(0,.2,1.5),mi=0,bev=.08); addbox(bm,(2.6,2.2,.35),(0,0,2.38),mi=2,bev=.14); addbox(bm,(3.2,.5,5.2),(0,1.25,4.0),mi=0,bev=.1); addbox(bm,(2.5,.2,3.6),(0,.95,4.3),mi=2,bev=.08)
for x in(-1.6,1.6): addbox(bm,(.42,2.5,.42),(x,.1,3.1),mi=1,bev=.08); addbox(bm,(.42,.42,1.0),(x,-.95,2.6),mi=1,bev=.06); addbox(bm,(.46,.62,5.6),(x,1.25,4.2),mi=1,bev=.07); addsph(bm,.36,(x,1.25,7.2),mi=1)
addbox(bm,(3.4,.6,.4),(0,1.25,6.7),mi=1,bev=.08); addsph(bm,.5,(0,1.2,7.2),mi=1); obj('th',mesh(bm),[mat('#7d1216',rough=.45),GD,mat('#d81f2c',rough=.85)],thr)
HR_=.86; hole=prop('hole',empty('hole')); bm=bmesh.new(); addcyl(bm,HR_+.08,HR_+.08,.02,(0,0,.03),seg=48); BK=bpy.data.materials.new('void'); BK.use_nodes=True; b_=BK.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value=(0,0,0,1); b_.inputs['Roughness'].default_value=1; b_.inputs['Specular IOR Level'].default_value=0; obj('v',mesh(bm),BK,hole); bm=bmesh.new()
for i in range(12): a=i*R(30); addbox(bm,(.34,.48,.3+.04*(i%3)),(math.cos(a)*(HR_+.17),math.sin(a)*(HR_+.17),.13),(0,0,a),bev=.06)
obj('rim',mesh(bm),mat('#9aa1ab',rough=.9),hole)
heap=prop('heap',empty('heap')); bm=bmesh.new(); addsph(bm,1.5,(0,0,-.1),(1.25,1.05,.62),u=28,v=14); addsph(bm,.7,(1.5,-.3,-.05),(1.2,1,.6)); addsph(bm,.6,(-1.5,-.2,-.05),(1.2,1,.6)); obj('s',mesh(bm),mat('#eef4ff',rough=.85),heap)
cards={}
for c in 'AB':
    e=prop('card'+c,empty('card'+c)); box('bk',(1.9,.16,1.9),(0,0,0),mat('#f4f0e4'),e,.06); plane('fc',1.72,1.72,mat(tex='card'+c,rough=.5,emit=.25),e,(0,-.085,0)); box('st',(.16,.14,1.2),(0,.02,-1.4),mat('#8a5a34'),e,.03); cards[c]=e

# hero's secret legs: T is the local leg length (2 = normal)
LP={sd:{k.name.split('.')[0]:k for k in hero.leg[sd].children} for sd in 'LR'}; HS=hero.scale
def legs(T):
    for sd in 'LR': n=T-.38; LP[sd]['lg'].scale.z=n/1.62; LP[sd]['lg'].location.z=-(n/2+.03); LP[sd]['shoe'].location.z=-(T-.19)
def hz(T): return HS*(T-2) # root height so the shoes stay on the ground
cm=lambda v: f"{int(round(v))} cm"
def idle(t,p=0): return dict(sq=1+.012*wob(t,.6,p))
def talk(t,f=7): return 'talk' if int(t*f)%2==0 else 'smile'
def nonum(*c): [show(x.num.root,False) for x in c]

def above(c,v,t=0,sc=1,dz=1.0,off=0): p=c.top(dz); c.num.set(cm(v),p+Vector((0,0,off)),cam,sc)
def town(v=(1,2,1,2)):
    for b,n,p,r in((B1,v[0],(-8.8,11,0),14),(B2,v[1],(9.2,13,0),-14),(B3,v[2],(-11,28,0),8),(B4,v[3],(8,33,0),-5)): b.set(n,p,ry=r)
ALLT=[B1,B2,B3,B4]
SH=[]
def shot(name,start,light,vis,snow=1.0):
    def d(f): SH.append(dict(n=name,s=start,light=light,vis=vis,f=f,snow=snow)); return f
    return d

@shot('A',0,'day',[v2,hero,girl,gpa,*ALLT,'crown','carpet'],.5)
def A(t):
    town(); k=sm(t,0,2.2); st.look(vm((.6,-18.2,2.7),(.1,-16.6,2.9),k),(-.9,0,5.5),27); v2.pose(.5,1.2,ry=-8,aL=(14,30,0),aR=(14,30,0),head=(10+10*sm(t,.25,.6),-4-26*sm(t,.25,.6),2*wob(t,.6)),lean=5*sm(t,.25,.6),**idle(t)); v2.expr('happy' if t>.75 else 'smile'); crownon(v2.head,1.5,1.28); above(v2,210,sc=1.35*pulse(t,[S('L1',4)],.3)*pop(t,-.3,.3),dz=1.35)
    hj=abs(wob(t,1.05,.5)); hero.pose(-2.3,-1.5,z=1.0*hj,ry=140,head=(-30,-6,0),aL=(120+40*hj,6),aR=(120+40*hj,6),lL=-14*hj,lR=12*hj,sq=1-.09*max(0,1-hj*5)); hero.expr('smile'); above(hero,100,sc=.7,dz=1.15); hero.num.root.location.z+=-.45*hj
    b=35+25*abs(wob(t,.9)); girl.pose(4.3,3.4,ry=-60,lean=b*.7,aL=(b+30,0),aR=(b+30,0),head=(10,0,0)); girl.expr('smile'); gpa.pose(-3.4,4.0,ry=50,lean=b*.6,aL=(b+30,0),aR=(b+30,0),head=(10,0,0)); gpa.expr('smile')
cb0=S('L2')+.1
@shot('B',S('L2')-.1,'day',[girl,gpa,v1,*ALLT,'cr0','cr1','cr2','cr3','cr4','cr5'],.5)
def B(t):
    town(); k=sm(t,S('L2'),E('L2')); st.look(vm((-1.4,-20.6,4.6),(1.0,-20.6,5.2),k),vm((-.3,0,5.6),(.2,0,6.1),k),26)
    lv={girl:(-3.15,-.2,[0,1,2],[cb0,cb0+.16,cb0+.32],158),gpa:(0,1.9,[3],[cb0+.1],168),v1:(3.15,-.2,[4,5],[cb0+.22,cb0+.44],156)}
    for j,(c,(x,y,ix,ts,h)) in enumerate(lv.items()):
        z=0
        for i,a in zip(ix,ts): p=min(pop(t,a,.22),1.15); CR[i].location=(x,y,z); CR[i].scale=(1,1,max(.01,p)); CR[i].rotation_euler=(0,0,R((6,-5,4,-6,5,-4)[i])); show(CR[i],t>=a); z+=1.5*p*(t>=a)
        up=z>.1; c.pose(x,y,z=z+(.0 if not up else .02),ry=(10,0,-10)[j],aL=(0,(26 if up else 8)+10*wob(t,2.6,j)),aR=(0,(26 if up else 8)-10*wob(t,2.6,j)),head=(0,(16,(-22 if t<3 else 20),-16)[j],3*wob(t,1.6,j))); c.expr('sly' if 'sly' in c.faces else ('happy' if up else 'smile')); above(c,h+z*30,sc=.82,dz=.95)
HD=[0]+[S('L3')+.16+.125*i for i in range(9)]
@shot('C',S('L3')-.1,'day',[uncle,*ALLT,'hats'],.4)
def C(t):
    town((1,2,1,1)); e=E('L3'); k=sm(t,S('L3'),e-.1); st.look(vm((.6,-10.6,4.4),(.4,-18.2,4.6),k),vm((0,0,5.2),(0,0,6.7),k),mix(29,26,k)); w=wob(t,1.5); sw=sm(t,e-.2,e+.2); last=max([a for a in HD if a<=t],default=0); hit=max(0,1-(t-last)/.1) if last>0 else 0
    uncle.pose(0,0,aL=(0,14+50*sw+16*w*sw),aR=(0,14+50*sw-16*w*sw),side=2.2*w*sw,head=(0,0,-3*w*sw),sq=1-.035*hit,crouch=0); uncle.expr('shock' if sw>.35 else 'proud'); p=sethats(t,10,HD,1.1*sw+.15,1.5); n=sum(a<=t for a in HD); uncle.num.set(cm(165+15*n),Vector((p.x*.6,-1.7,uncle.head.matrix_world.translation.z+1.4+ .49*n+1.3)),cam,mix(.85,1.2,k)*(1+.2*hit))
PD=[S('L4',1)-.1,S('L4',2)-.06,S('L4',4)-.04,S('L4',4)+.16,S('L4',5)]
@shot('D',S('L4')-.1,'day',[gma,*ALLT,'pots'],.4)
def D(t):
    town((2,1,1,1)); k=sm(t,PD[0],PD[4]+.1); st.look(vm((-.6,-13.4,4.0),(-.4,-19.2,3.6),k),vm((0,0,4.6),(0,0,6.6),k),26); z=0; w=wob(t,1.7)*sm(t,PD[4],PD[4]+.4)
    for i,a in enumerate(PD): p=0 if t<a-.1 else min(1.12,pop(t,a-.1,.2)); PT[i].location=(.07*w*i,0,z); PT[i].rotation_euler=(0,R(1.1*w*i*.6),R(i*31)); PT[i].scale=(1,1,max(.01,p)); show(PT[i],p>0); z+=PH*p
    h=max([max(0,1-(t-a)/.12) for a in PD if t>=a],default=0); gma.pose(.42*w,0,z=z+.02,aL=(0,40+26*h+14*w),aR=(0,40+26*h-14*w),side=3*w,head=(6,0,-3*w),sq=1-.05*h); gma.expr('happy' if t<PD[4]+.25 or w<.4 else 'shock'); above(gma,155+26*z,sc=1.15*(1+.18*h),dz=1.15)
@shot('E',S('L5')-.1,'day',[hero,uncle,gma,*ALLT,'pots','hats'],.4)
def E1(t):
    town((2,1,1,1)); k=sm(t,S('L5'),S('L5',4)); st.look(vm((0,-11.5,1.7),(0,-9.6,1.9),k),vm((0,0,3.9),(0,0,3.5),k),25)
    for i in range(5): PT[i].location=(2.75,1.2,i*PH); PT[i].rotation_euler=(0,0,R(i*31)); PT[i].scale=(1,)*3; show(PT[i],True)
    gma.pose(2.75,1.2,z=5.02,ry=-20,aR=(0,20),aL=(0,20)); gma.expr('happy'); uncle.pose(-3.0,1.3,ry=18,aL=(6,8),aR=(6,8),**idle(t)); uncle.expr('smile'); sethats(t,10,None,.1); a=sm(t,S('L5',3),S('L5',4)); legs(2); hero.pose(0,-.8,head=(-16*(1-a),22*math.sin(cl((t-7.65)/.75)*6.283),0),aL=(6,6),aR=(6,6),**idle(t)); hero.expr('sad' if a>.4 else 'smile'); above(hero,100,sc=.8*pulse(t,[S('L5',3)],.3),dz=1.15)
gl0=S('L5',7)+.12; gl1=E('L5')+.42; TT=19.2
def Tleg(t): u=cl((t-gl0)/(gl1-gl0)); return 2+(TT-2)*(u*u*(3-2*u)+.05*math.sin(u*3.14159))
@shot('E2',S('L5',4)-.06,'day',[hero,*ALLT],.4)
def E2(t):
    town((2,2,1,1)); T=Tleg(t); z=hz(T); legs(T); k=sm(t,gl0,gl1); st.look(vm((.4,-8.2,2.6),(3.2,-21.5,2.2),k),vm((0,0,2.75),(0,0,8.3),k),mix(31,26.5,k)); w=wob(t,1.4)*k
    g=sm(t,gl0-.35,gl0-.1)*(1-sm(t,gl0,gl0+.2)); hero.pose(0,0,z=z,aL=(0,12+70*k+12*w),aR=(0,12+70*k-12*w),head=(0,10*(1-k),4*w),side=1.2*w,sq=1-.2*g); hero.expr('sly' if t<gl0+.1 else 'happy'); above(hero,100+400*(T-2)/(TT-2),sc=mix(.8,1.55,k),dz=mix(1.15,1.9,k))
def stride(t,f=.9,a=8): w=wob(t,f); return dict(lL=a*w,lR=-a*w)
@shot('F',S('L6')-.1,'day',[hero,uncle,girl,v1,*ALLT,'hats'],.4)
def F(t):
    for b,n,p,r in((B1,2,(-6.6,6,0),10),(B2,2,(6.9,7,0),-10),(B3,1,(-11,26,0),8),(B4,2,(6,30,0),-5)): b.set(n,p,ry=r)
    k=sm(t,S('L6')-.1,S('L6',6)+.4); legs(TT); y=mix(6.5,0,k); s=stride(t,1.1,9); st.look(vm((-2.6,-25,2.0),(-1.6,-23,2.2),k),(0,1,8.8),23.5); hero.pose(0,y,z=hz(TT)-.12*abs(wob(t,1.1)),aL=(0,60+12*wob(t,1.1)),aR=(0,60-12*wob(t,1.1)),side=2*wob(t,1.1),**s); hero.expr('happy'); above(hero,500,sc=1.7,dz=1.9)
    for c,x,yy,r,i in((uncle,-3.6,-1.6,150,0),(girl,3.3,-1.0,205,1),(v1,5.2,1.4,220,2)): c.pose(x,yy,ry=r,head=(-32,0,0),aL=(0,14+10*wob(t,2,i)),aR=(0,14+10*wob(t,2,i)),z=.15*abs(wob(t,1.5,i))); c.expr('shock')
    sethats(t,10,None,.3)
cf=S('L6',12)
@shot('F2',S('L6',7)-.08,'day',[hero,*ALLT,'crown'],.4)
def F2(t):
    for b,n,p,r in((B1,2,(-6.4,8,0),10),(B2,2,(6.6,9,0),-10),(B3,1,(-11,30,0),8),(B4,2,(6,34,0),-5)): b.set(n,p,ry=r)
    legs(TT); Z=hz(TT); w=wob(t,.6); u=cl((t-(cf-.5))/.5); hit=max(0,1-abs(t-cf-.03)/.1) if t>=cf else 0; k=sm(t,S('L6',7),cf+.3); st.look(vm((1.4,-9.2,Z+3.2),(.5,-8.4,Z+2.5),k),(0,0,Z+2.75),30); hero.pose(.12*w,0,z=Z,aL=(0,70+70*sm(t,cf,cf+.2)+10*w),aR=(0,70+70*sm(t,cf,cf+.2)-10*w),side=1.5*w,head=(-12*(1-sm(t,cf-.1,cf)),0,0),sq=1-.07*hit); hero.expr('happy' if t>cf else 'smile')
    if u<1:
        bpy.context.view_layer.update(); q=hero.head.matrix_world@Vector((0,0,1.7)); p=Vector((-1.6,-1.2,Z-3.5)); crown.location=p.lerp(q,u)+Vector((0,0,5.6*u*(1-u)*1.5)); crown.rotation_euler=(R(-360*(1-u)),R(30*(1-u)),0); crown.scale=(.70,)*3
    else: crownhero()
fa=S('L7',2)+.02; 
@shot('G',S('L7')-.1,'day',[hero,*ALLT,'crown'],.4)
def G(t):
    for b,n,p,r in((B1,2,(-6.4,8,0),10),(B2,2,(6.6,9,0),-10),(B3,1,(-11,30,0),8),(B4,2,(6,34,0),-5)): b.set(n,p,ry=r)
    legs(TT); Z=hz(TT); v=max(0,t-fa-.16); s=sm(t,fa-.14,fa+.16); fz=-9.8*v*v*1.5; f=sm(t,fa+.2,fa+.62); st.look(vm((.3,-9.0,Z+2.9),(1.6,-11.5,Z+1.5),f),(0,-.6*f,Z+2.6-5.0*f),mix(29,27,f)); hero.pose(0,0,z=Z,lean=14*sm(t,fa,fa+.3),aL=(90*sm(t,fa+.1,fa+.3),20),aR=(90*sm(t,fa+.1,fa+.3),20),head=(22*s,0,-6*s)); hero.expr('shock' if t>fa-.05 else 'happy')
    crownhero(tilt=(34*s,0,8*s),off=(0,-.5*s,.1*s)) if v<=0 else None
    if v>0: crown.location=(.15*v,-1.15-1.0*v,Z+3.95*.9+fz); crown.rotation_euler=(R(34+300*v),R(60*v),R(8)); crown.scale=(.70,)*3
HO=(0,-1.0,0); dn=S('L7',4); bn=dn+.2; inn=S('L7',7)+.02
@shot('G2',dn-.1,'day',[hero,*ALLT,'crown','hole'],.4)
def G2(t):
    town((2,2,1,1)); hole.location=HO; legs(TT); hero.pose(0,2.6,z=hz(TT)); k=sm(t,dn,inn+.1); st.look(vm((1.2,-9.6,5.6),(.5,-6.9,5.2),k),(0,-.9,.9),31)
    if t<bn: u=cl((t-dn+.1)/(bn-dn+.1)); p=(mix(-1.0,-1.15,u),-1.5,mix(7,.15,u*u))
    elif t<inn: u=(t-bn)/(inn-bn); p=(mix(-1.15,0,u),mix(-1.5,-1.0,u),.25+4*2.0*u*(1-u))
    else: v=t-inn; p=(0,-1.0,.25-9*v*v-4.2*v)
    crown.location=p; crown.rotation_euler=(R(220*(t-dn))if t<inn else R(220*(inn-dn)+30*(t-inn)),R(140*(t-dn)),0) if t<inn-.15 else (R(mix(220*(inn-.15-dn)%360,360 if 220*(inn-.15-dn)%360>120 else 0,sm(t,inn-.15,inn))),R(mix(140*(inn-.15-dn),0,sm(t,inn-.15,inn))),0); crown.scale=(.70,)*3; show(crown,t<inn+.25)
bt=S('L8',3)
@shot('H',S('L8')-.1,'day',[uncle,girl,v1,*ALLT,'hole','hats'],.4)
def H(t):
    town((2,2,1,1)); hole.location=HO; a=S('L8'); L1_=a+.3; st.look((.4,-15.4,4.6),(0,-.5,4.3),25); s=uncle.scale; seat=2.0*s-.42
    if t<L1_: u=cl((t-a+.1)/(L1_-a+.1)); j=2.2*4*u*(1-u)*.9+.0; zz=mix(0,-seat,u)+j; lg=88*sm(u,.15,.9); sq=1
    else: v=t-L1_; j=1.3*abs(math.sin(v*6.283*1.25))*math.exp(-v*2.2); zz=-seat+j; lg=88; sq=1-.12*max(0,1-v/.12)-.08*max(0,1-abs(v-.4)/.1)
    uncle.pose(0,mix(2.2,-.9,sm(t,a-.1,L1_)),z=zz,lL=lg,lR=lg,aL=(0,50+40*wob(t,2.5)),aR=(0,50-40*wob(t,2.5)),sq=sq,head=(0,0,5*wob(t,1.4))); uncle.expr('brave' if 'brave' in uncle.faces and t<L1_ else ('shock' if t<bt else 'flat')); sethats(t,10,None,.8,2)
    for c,x,y,r in((girl,-3.4,2.6,30),(v1,3.6,2.8,-30)): c.pose(x,y,ry=r,head=(12,0,0),aL=(6,8),aR=(6,8),**idle(t,x)); c.expr('smile' if t<L1_ else 'shock')
hg=S('L8',4)
@shot('H2',hg-.1,'day',[uncle,gma,girl,*ALLT,'hole','hats'],.4)
def H2(t):
    town((2,2,1,1)); hole.location=HO; k=sm(t,hg,E('L8')); st.look(vm((-.5,-13.8,3.6),(-.3,-12.8,3.6),k),(0,-.5,3.9),26); s=gma.scale; w=wob(t,3.1); d=1-sm(t,hg-.1,hg+.22); j=.12*abs(wob(t,3.1))
    gma.pose(0,-1.0,z=4.22*s+.12+3.2*d+j,pitch=180,ry=180,aL=(0,96+10*w),aR=(0,96-10*w),lL=34*w,lR=-34*w,side=0); gma.expr('mute')
    uncle.pose(-2.9,3.4,ry=28,aL=(58,0,52),aR=(66,0,52),head=(10,0,0),**idle(t)); uncle.expr('flat'); sethats(t,10,None,.12); girl.pose(3.3,2.6,ry=-32,aL=(120*sm(t,hg+.2,hg+.4),0,30),aR=(120*sm(t,hg+.2,hg+.4),0,30),head=(8,0,0)); girl.expr('shock')
i0=S('L9'); ta=S('L9',4)+.22; tb=ta+.78
@shot('I',i0-.1,'day',[hero,gma,uncle,*ALLT,'hole','hats','puffs'],.4)
def I(t):
    for b,n,p,r in((B1,2,(-7.0,8,0),10),(B2,2,(7.2,9,0),-10),(B3,1,(-11,30,0),8),(B4,2,(6,34,0),-5)): b.set(n,p,ry=r)
    hole.location=(0,-2.2,0); legs(TT); bnd=sm(t,i0,S('L9',3)); u=cl((t-ta)/(tb-ta)); th=88*u**2.1; w=wob(t,1.9)*sm(t,S('L9',2),ta)*(1-u); h=hz(TT); FY=2.2; fl=sm(t,ta-.3,ta+.06); sh=max(0,1-(t-tb)/.35) if t>=tb else 0
    y=FY-math.sin(R(th))*h; z=math.cos(R(th))*h; st.look(add(vm((1.6,-21.4,1.7),(.5,-20.4,1.7),sm(t,i0,tb)),shake(t,1.0*sh)),vm((0,0,7.6),(0,-4,3.4),sm(t,ta+.15,tb)),21.5); hero.pose(.0,y,z=z+.55*sm(u,.7,1),pitch=th,side=2.5*w,ry=-62*(1-sm(t,ta-.32,ta-.04)),lean=mix(128*bnd,-6,fl),aL=(mix(60*bnd,12,fl),(96+18*wob(t,3.5))*fl),aR=(mix(60*bnd,12,fl),(96-18*wob(t,3.5))*fl),head=(mix(-10,-62*sm(u,.1,.8),fl),0,0)); hero.expr('scream' if fl>.5 else 'sad')
    for c,x,yy,r,i in((uncle,-3.9,-.4,150-110*fl,0),(gma,3.8,-.2,210+110*fl,1)): c.pose(x+(-1.5 if x<0 else 1.5)*sm(t,ta+.15,ta+.6),yy,ry=r,head=(-26*(1-fl),0,0),aL=(0,10+80*fl+20*wob(t,3)*fl),aR=(0,10+80*fl-20*wob(t,3)*fl),z=.3*fl*abs(wob(t,2.4))); c.expr('shock')
    sethats(t,10,None,.3+.5*fl,2); burst(t,tb-.02,(0,-12.2,0),6.5,2.6,.5,90,.8)
j0=S('L10')
@shot('J',j0-.12,'dusk',[duck,uncle,gma,girl,v1,*ALLT],.3)
def J(t):
    [b.set(n,p,ry=q) for b,n,p,q in((B1,1,(-13.5,15,0),14),(B2,1,(13.5,15,0),-14),(B3,1,(-17,34,0),8),(B4,1,(17,36,0),-5))]; k=sm(t,j0-.1,E('L10')); st.look(vm((.0,-12.6,.75),(0,-10.0,1.0),k),vm((0,0,2.5),(0,0,2.55),k),25); op=sm(t,j0-.1,j0+.55); st.fill((-4,-12,5),(0,-1,1.5),420); u=cl((t-j0+.1)/1.25); y=mix(6.0,-2.6,u); wk=(u<1)
    for c,x,yy,r in((uncle,-1.75,1.0,0),(gma,1.75,1.2,0),(girl,-3.0,4.2,0),(v1,3.0,4.4,0)): sx=1 if x>0 else -1; c.pose(x+sx*.95*op,yy,ry=-sx*50*op,head=(26*op,0,0),aL=(6,6),aR=(6,6),lL=10*math.sin(op*6.28),lR=-10*math.sin(op*6.28)); c.expr('smile')
    duck.pose(0,y,bob=.1*abs(wob(t,3.2))*wk,ry=5*wob(t,1.6)*wk,nod=-4,sc=1.0); n=pop(t,S('L10',3)-.05,.3); duck.num.set(cm(40),duck.top(.75),cam,.8*max(n,.01)) if n>0 else None
d0=S('L11'); dj=S('L11',2)-.02; di=S('L11',3)+.12
@shot('K',d0-.1,'dusk',[duck,uncle,gma,girl,*ALLT,'hole'],.3)
def K1(t):
    town((2,2,1,1)); hole.location=HO; st.fill((-4,-12,6),(0,-1,1.5),420); k=sm(t,d0,di); st.look(vm((.3,-11.4,3.0),(.4,-9.6,3.6),k),vm((-.55,-.7,2.6),(0,-.9,2.1),k),28); u=cl((t-dj)/(di-dj)); q=sm(t,d0,dj)*(1-sm(t,dj,dj+.06))
    x,y0=-2.1,-.9; r=math.sin(u*3.14159); duck.pose(0,0,ry=0,sc=.88); duck.root.location=(mix(x,0,u),-1.0,mix(0,-1.7,sm(u,.55,1))+3.0*r+.25); duck.root.rotation_mode='XYZ'
    # facing +x, dives beak-first
    duck.root.rotation_euler=Euler((R(mix(-18*q,128,u)) if u<1 else R(128),0,R(88)),'XYZ'); duck.root.scale=(.88,.88,.88*(1-.16*q)); 
    if u<=0: duck.root.location=(x,-1.0,0)
    if u>=1: duck.root.location=(0,-1,-3)
    for c,xx,yy,rr_ in((uncle,-3.0,5.4,22),(gma,0.2,6.6,0),(girl,3.2,5.2,-24)): c.pose(xx,yy,ry=rr_,head=(16,0,0),aL=(0,8+26*sm(u,0,.3)),aR=(0,8+26*sm(u,0,.3))); c.expr('shock' if u>0 else 'smile')
RING=[(uncle,90),(girl,30),(gpa,-32),(gma,-90),(v1,-148),(v2,150)]
lid=prop('lid',empty('lid')); bm=bmesh.new(); N=64; ro=[bm.verts.new((14*math.cos(i*6.2832/N),14*math.sin(i*6.2832/N),0)) for i in range(N)]; ri=[bm.verts.new((2.45*math.cos(i*6.2832/N),2.45*math.sin(i*6.2832/N),0)) for i in range(N)]
for i in range(N): bm.faces.new((ro[i],ro[(i+1)%N],ri[(i+1)%N],ri[i]))
obj('l',mesh(bm),BK,lid); bm=bmesh.new()
for i in range(16): a=i*R(22.5); addbox(bm,(.5,.96,.5+.05*(i%3)),(math.cos(a)*2.62,math.sin(a)*2.62,.1),(0,0,a),bev=.1)
obj('lr',mesh(bm),mat('#4a4f58',rough=.95),lid)
w0=S('L11',4)
@shot('K2',w0-.08,'dusk',[uncle,girl,gma,gpa,v1,v2,'lid'],.0)
def K2(t):
    k=sm(t,w0,E('L11')+.2); ZZ=3.5; st.look((0,.001,.1),(0,0,10),mix(14,15.2,k),0); st.cam.rotation_euler=(R(180),0,R(4*wob(t,.3))); bpy.context.view_layer.update(); st.fill((0,0,1.2),(0,0,8),430,2.5); lid.location=(0,0,ZZ)
    for i,(c,a) in enumerate(RING):
        s=c.scale if c is not v2 else 1.28; r=4.55*s+(.35 if i in(0,3) else .1)-(.45 if c is v2 else 0); n=i*.35; ln=sm(t,w0-.1+n*.15,w0+.2+n*.15); c.pose(r*math.cos(R(a)),r*math.sin(R(a)),z=ZZ,ry=a-90,lean=mix(25,58,ln)+2*wob(t,.5,i),aL=(6,4),aR=(6,4),head=(24+3*wob(t,.6,i),9*wob(t,.45,i*1.7),6*wob(t,.35,i))); c.expr('blink' if ((t*1.0+i*.37)%1.3)<.09 else ('mute' if i%2 else 'flat'))
pu=E('L11')+.62
@shot('K3',E('L11')+.12,'dusk',[duck,uncle,gma,girl,v1,hero,*ALLT,'hole','crown','puffs'],.3)
def K3(t):
    town((2,2,1,1)); hole.location=HO; legs(2); v=t-pu; st.fill((-4,-13,8),(0,-1,3),520); up=v>0; k=sm(t,E('L11'),pu); e=1-(1-cl(v/.5))**3; st.look(add(vm(vm((0,-12.4,2.4),(0,-11.6,2.3),k),(0,-15.0,3.0),e*(v>0)),shake(t,.35*max(0,1-v/.4) if up else 0)),vm((0,-.8,2.4),(0,-.8,4.6),e*(v>0)),27)
    if up: u=min(1,v/.95); z=.3+6.4*4*u*(1-u)*.62*(1) if u<1 else .0; x=0; sp=360*sm(u,.1,.85); duck.pose(0,mix(-1.0,-2.5,u),z=z if u<1 else 0,ry=sp,nod=-10,sc=1.0,bob=.06*abs(wob(t,3))*(u>=1)); crownduck(1.0)
    show(duck.root,up); show(crown,up); burst(t,pu-.02,(0,-1,.2),3.4,4.2,.55,70,.7); duck.w[0].rotation_euler=(0,R(50*up*(v<.95)),0); duck.w[1].rotation_euler=(0,R(-50*up*(v<.95)),0)
    for i,(c,x,y,r) in enumerate(((uncle,-3.3,1.6,32),(gma,3.3,1.4,-32),(girl,-1.7,4.0,12),(v1,1.9,4.2,-12),(hero,-1.75,.35,24))): j=max(0,math.sin(cl(v/.4)*3.14)) if up else 0; hp=abs(wob(t,1.9,i*.7))*.35*sm(v,.45,.6); c.pose(x,y,z=.5*j+hp,ry=r,lean=-10*j,head=(mix(24,-18*cl(1-v/.9),1 if up else 0),0,0),aL=(0,10+(125 if x>0 else 22)*(sm(v,0,.15)if up else 0)),aR=(0,10+(125 if x<0 else 22)*(sm(v,0,.15)if up else 0))); c.expr(('shock' if v<.5 else 'happy') if up else ('mute' if i%2 else 'flat'))
l0=S('L12'); l1=S('L12',6)
GB=[(uncle,-3.0,-2.6,0),(gma,3.0,-2.4,1),(girl,-3.9,.4,2),(v1,3.9,.6,3)]
def wings0(): duck.w[0].rotation_euler=(0,0,0); duck.w[1].rotation_euler=(0,0,0)
@shot('L',l0-.1,'day',[duck,uncle,gma,girl,v1,*ALLT,'throne','crown','carpet'],.4)
def L_(t):
    wings0(); town((2,2,1,1)); thr.location=(0,3.2,0); k=sm(t,l0,l1); st.look(vm((0,-17.5,6.2),(0,-15.6,5.6),k),(0,1,4.6),26); duck.pose(0,2.9,z=2.55,turn=14*wob(t,.5),sc=1.0); crownduck(1.0)
    for c,x,y,i in GB: b=sm(t,l0+.1+i*.07,l0+.55+i*.07); c.pose(x,y,ry=180+(18 if x<0 else -18)*-1,lean=62*b,aL=(60+90*b,0),aR=(60+90*b,0),head=(20*b,0,0)); c.expr('smile')
@shot('L2',l1-.08,'day',[duck,*ALLT,'throne','crown','carpet'],.4)
def L2_(t):
    town((2,2,1,1)); thr.location=(0,3.2,0); k=sm(t,l1,E('L12')); st.look(vm((1.3,-7.8,2.7),(.3,-6.4,3.2),k),(0,2.6,4.6),29); st.fill((-3,-6,7),(0,3,3.5),300); n=pop(t,S('L12',8)-.05,.3); duck.pose(0,2.75,z=2.55,nod=-7,turn=0,sc=1.12); crownduck(1.12)
    if n>0: duck.num.set(cm(40),duck.top(1.95)+Vector((0,-.9,0)),cam,.95*n)
m0=S('L13'); ms=S('L13',2)-.06
@shot('M',m0-.1,'day',[uncle,gma,girl,hero,v2,*ALLT,'bigpot','heap','carpet'],.4)
def M(t):
    town((2,2,1,1)); d=sm(t,m0+.25,ms+.25); k=sm(t,m0,E('L13')+.2); st.look(vm((.3,-18.8,6.2),(0,-15.8,5.2),k),vm((0,0,4.4),(0,0,3.0),k),26); legs(2); w=wob(t,2.1)
    bp.location=(-2.75,2.2,0); uncle.pose(-2.75,2.2,z=mix(.4,-2.36,d),ry=10,head=(0,14*wob(t,.8),0),aL=(4,0),aR=(4,0)); uncle.expr('sly' if 'sly' in uncle.faces else ('shy' if d>.5 else 'smile')); above(uncle,165-95*d,sc=.85,dz=.9)
    v2.pose(.35,6.2,z=-2.45*d*1.0+.1*abs(w)*d,ry=-3,side=5*w*d,aL=(0,10+12*d),aR=(0,10+12*d)); v2.expr('smile'); above(v2,210-75*d,sc=.85,dz=.9)
    gma.pose(2.0,-.4,z=-1.72*d+.1*abs(wob(t,2.1,1))*d,ry=-8,side=5*wob(t,2.1,1)*d,aL=(0,10+14*d),aR=(0,10+14*d)); gma.expr('happy'); above(gma,155-60*d,sc=.82,dz=.9)
    heap.location=(-.75,-3.6,0); heap.scale=(.95,.95,.85); hero.pose(-.75,-3.6,z=-1.98*d,ry=6,head=(0,10*wob(t,.9,1),0),aL=(4,0),aR=(4,0)); hero.expr('sly'); above(hero,100-45*d,sc=.66,dz=.62); girl.pose(20,0); show(girl.root,False); girl.vis(False)
e0,e1=S('D1',0),S('D1',1)
@shot('N',e0-.14,'day',[duck,*ALLT,'throne','crown'],.0)
def N_(t):
    town((2,2,1,1)); thr.location=(0,3.2,0); k=sm(t,e0-.1,E('D1')); st.look(vm((0,-4.6,4.0),(0,-3.8,4.05),k),(0,2.6,4.05),31); st.fill((-3,-5,7),(0,3,3.5),260); tk=(e0<=t<e0+.3) or (e1<=t<E('D1')-.06); duck.pose(0,2.5,z=2.55,nod=8,open_=abs(wob(t,4.2)) if tk else 0,sc=1.12); cs=sm(t,E('D1')+.1,E('D1')+.28); crownduck(1.12,tilt=(6*cs,15*cs,0),off=(.06*cs,-.05*cs,-.06*cs))
ca,cb=S('L15',1),S('L15',6)
@shot('O',S('L15')-.12,'morning',[uncle,hero,duck,*ALLT,'cardA','cardB','crown','hats'],.3)
def O(t):
    town((2,2,1,1)); legs(2); k=sm(t,S('L15'),tl['dur']); st.look(vm((0,-19.4,5.4),(0,-18.2,5.4),k),(0,1,6.0),26); a=pop(t,ca-.12,.4); b=pop(t,cb-.12,.4)
    uncle.pose(-2.0,0,ry=6,aR=(58*a+4,0,12*a),aL=(6,8),head=(0,0,3*wob(t,.8)),sq=1+.012*wob(t,1.6)); uncle.expr('happy' if .5<a and t<cb-.1 else 'smile'); sethats(t,10,None,.45,.8); hero.pose(2.1,-.6,ry=-6,aL=(58*b+4,0,12*b),aR=(6,8),head=(0,0,-4*wob(t,.8)),sq=1+.015*wob(t,1.6,1)); hero.expr('happy' if b>.3 else 'smile'); above(hero,100,sc=.85,dz=1.1)
    uncle.num.set(cm(315),Vector((-2.0,0,uncle.head.matrix_world.translation.z+7.0)),cam,1.1)
    for o,q,x,y,z,on in((cards['A'],a,-2.0,-2.2,3.1,ca<t<cb-.2),(cards['B'],b,2.25,-2.4,1.2,t>cb)): o.location=(x,y,mix(-3,z,q)+.06*wob(t,1.2,x)); o.rotation_euler=(0,R(3*wob(t,.9,x)),0); o.scale=((.92 if x<0 else .74)*(1.12 if on else 1),)*3
    duck.pose(.3,-3.2,bob=.1*abs(wob(t,1.4)),turn=12*wob(t,.45),sc=.9); nonum(duck); crownduck(.9)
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
    mode=sys.argv[1]; sc=bpy.context.scene; D='/home/claude/ep3/'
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
