import sys,json,time,os; sys.path.insert(0,'/home/claude/ep4')
from kit import *
FPS=30; tl=json.load(open('/home/claude/ep4/tl.json')); IT={i['id']:i for i in tl['items']}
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
# ---- coins
GOLD=mat('#ffc42e',rough=.3,metal=.6,emit=.1,name='coin'); GOLD2=mat('#e59a12',rough=.35,metal=.6,name='coin2')
def coinbm(bm,loc=(0,0,0),rot=(0,0,0),r=.34):
    addcyl(bm,r,r,.09,loc,mi=0,seg=18,rot=rot); addcyl(bm,r*.62,r*.62,.1,loc,mi=1,seg=4,rot=(rot[0],rot[1],rot[2]+R(45)))
bm=bmesh.new(); coinbm(bm); COINME=mesh(bm,'coin')
CF=prop('flycoins',empty('flycoins')); FC=[obj('fc',COINME,[GOLD,GOLD2],CF) for _ in range(110)]
cr_=random.Random(4); CD=[(cr_.uniform(0,6.283),cr_.uniform(.35,1),cr_.uniform(.6,1.25),cr_.uniform(0,6.283),cr_.uniform(-1,1)) for _ in FC]
def pilemesh(Rb,H,n,seed):
    q=random.Random(seed); bm=bmesh.new(); addsph(bm,1,(0,0,-.02),(Rb*.97,Rb*.97,H*.96),mi=1,u=32,v=16)
    for i in range(n):
        u=q.random()**.8; z=H*(1-math.sqrt(1-u)) if q.random()<.85 else H*q.random()
        rz=Rb*math.sqrt(max(0,1-(z/H)**2)); a=q.uniform(0,6.283); rr2=rz*(.86+.14*q.random())
        coinbm(bm,(math.cos(a)*rr2,math.sin(a)*rr2,z),(q.uniform(-.9,.9),q.uniform(-.9,.9),q.uniform(0,3)))
    return mesh(bm,'pile')
PME=pilemesh(3.3,2.7,700,1)
gpile=prop('gpile',empty('gpile')); obj('gp',PME,[GOLD,GOLD2],gpile)
dpile=prop('dpile',empty('dpile')); obj('dp',PME,[GOLD,GOLD2],dpile)
PH_=2.7
def fountain(t,t0,c,n=110,dur=2.2,up=9,out=4.5):
    for i,(o,(a,s_,v,p,w)) in enumerate(zip(FC,CD)):
        st_=t0+i*dur/n; u=t-st_; on=i<n and 0<=u<1.6; o.hide_render=not on
        if on: o.location=(c[0]+math.cos(a)*out*s_*u*1.6,c[1]+math.sin(a)*out*s_*u*1.6*.7,c[2]+up*v*u-9.8*u*u); o.rotation_euler=(p+9*u,w*7*u,a); o.scale=(1.15,)*3
def rain(t,t0,c,n=110,dur=1.6,top=16,rad=2.6):
    for i,(o,(a,s_,v,p,w)) in enumerate(zip(FC,CD)):
        st_=t0+i*dur/n; u=t-st_; on=i<n and 0<=u<.75; o.hide_render=not on
        if on: z=top-(top-.5)*(u/.75)**1.6; o.location=(c[0]+math.cos(a)*rad*s_*(1-.5*u),c[1]+math.sin(a)*rad*s_*.6,c[2]+z); o.rotation_euler=(p+12*u,w*9*u,a); o.scale=(1.1,)*3
def nocoins(): [setattr(o,'hide_render',True) for o in FC if not o.hide_render]
# ---- feathers
FTH=prop('feathers',empty('feathers')); bm=bmesh.new(); addsph(bm,1,(0,0,0),(.09,.025,.28),u=12,v=8); addbox(bm,(.018,.018,.4),(0,-.02,-.04),mi=1,bev=0); FME=mesh(bm,'feather')
FO=[obj('ft',FME,[mat('#ffffff',rough=.8,emit=.15),mat('#d8d2c4')],FTH) for _ in range(26)]; fr_=random.Random(9); FD_=[(fr_.uniform(0,6.283),fr_.uniform(.4,1),fr_.uniform(0,1),fr_.uniform(.5,1.4)) for _ in FO]
def feathers(t,c,r=2.2,h=3.0,n=26,spread=1.0,on=True):
    for i,(o,(a,s_,z0,f)) in enumerate(zip(FO,FD_)):
        v=on and i<n; o.hide_render=not v
        if v: aa=a+t*.35*f; o.location=(c[0]+math.cos(aa)*r*s_*spread,c[1]+math.sin(aa)*r*s_*.7*spread,c[2]+.3+(h*(z0-t*.12*f))%h); o.rotation_euler=(R(40)*math.sin(t*2*f+a),R(50)*math.sin(t*1.5*f+a*2),aa)
# ---- poses
_op=Char.pose
def _pose(s,*a,pin=None,pk=1.0,**k):
    _op(s,*a,**k)
    for sd,x in (('L',1),('R',-1)): s.arm[sd].location=(x*1.5,0,1.72)
    if pin: x=1 if pin=='L' else -1; s.arm[pin].location=(x*(1.5-.45*pk),-.4*pk,1.72)
Char.pose=_pose
def pinch(t,p=0,side='R',k=1.0):
    """hand on nose"""
    j=3*wob(t,5.5,p)*k; a=(118*k+j,-5*k,66*k); return {('aR' if side=='R' else 'aL'):a,'pin':side,'pk':k}
def sneeze(t,t0,amt=1.0):
    """anticipation then snap. returns pose kwargs + face"""
    if t<t0: u=sm(t,t0-.7,t0-.02); return dict(lean=-14*u*amt,head=(-26*u*amt,0,0),sq=1+.05*u),'shock'
    v=t-t0; k=math.exp(-v*4.5); return dict(lean=30*k*amt,head=(30*k*amt,0,0),sq=1-.12*k),('shout' if v<.35 else 'flat')
def sit(c,x,y,z,ry=0,**k): c.pose(x,y,z=z-1.98*c.scale+.05,ry=ry,lL=88,lR=88,**k)
def town(v=(1,2,1,2)):
    for b,n,p,r in((B1,v[0],(-8.8,11,0),14),(B2,v[1],(9.2,13,0),-14),(B3,v[2],(-11,28,0),8),(B4,v[3],(8,33,0),-5)): b.set(n,p,ry=r)
SH=[]
def shot(name,start,light,vis,snow=1.0):
    def d(f): SH.append(dict(n=name,s=start,light=light,vis=vis,f=f,snow=snow)); return f
    return d


s1=S('L1',4)+.15
@shot('A',0,'day',[v1,girl,gpa,*TW,'puffs','flycoins'],.5)
def A(t):
    town(); k=sm(t,0,3.0); st.look(vm((.3,-11.6,3.4),(.1,-10.2,3.5),k),(0,0,4.3),28); p,f=sneeze(t,s1,.9); v1.pose(0,0,**p); v1.expr(f if t>s1-.75 else 'shock'); burst(t,s1,(0,-1.6,3.6),2.2,1.2,.32,26,.55)
    d=S('L1',6); hit=pop(t,d,.3); above(v1,500 if t<d else 400,sc=1.25*pulse(t,[d],.35),dz=1.0); v1.num.set(yen(500 if t<d else 400),v1.top(1.0),cam,1.25*pulse(t,[d],.35),col='#ff4a2a' if d<=t<d+.5 else None)
    for i,(o,(a,s_,v,p_,w)) in enumerate(zip(FC,CD)):
        u=t-d; on=i<1 and 0<=u<.9; o.hide_render=not on
        if on: o.location=(1.0*u,-1.0,v1.top(1.0).z-.2+3.2*u-6*u*u); o.rotation_euler=(9*u,0,0); o.scale=(1.3,)*3
    for c,x,y,r,i in((girl,-3.3,2.3,30,0),(gpa,3.4,2.4,-30,1)): c.pose(x,y,ry=r,head=(0,(-18 if x<0 else 18)*sm(t,s1,s1+.3),0),aL=(6,6),aR=(6,6),**idle(t,i)); c.expr('shock' if t>s1 else 'smile')
@shot('B',S('L2')-.1,'day',[girl,gpa,v1,v2,*TW],.5)
def B(t):
    town(); k=sm(t,S('L2')-.1,E('L2')+.2); st.look(vm((-2.0,-21.5,4.6),(1.4,-20.5,4.7),k),vm((-.6,0,5.0),(.5,0,5.2),k),25)
    for i,(c,x,y,v) in enumerate(((girl,-4.4,.2,300),(v1,-1.5,.4,450),(v2,1.6,1.0,1200),(gpa,4.4,.3,800))):
        sd='R' if i%2 else 'L'; c.pose(x,y,ry=(8,4,-4,-8)[i],head=(0,4*wob(t,1.3,i),3*wob(t,.9,i)),**pinch(t,i,sd),**idle(t,i)); c.expr('mute'); above(c,v,sc=1.0,dz=.9)
@shot('C',S('L3')-.1,'day',[uncle,*TW],1.6)
def C(t):
    town((1,2,1,1)); k=sm(t,S('L3'),E('L3')+.2); st.look(vm((.5,-12.4,4.4),(.2,-11.0,4.5),k),(0,0,5.2),29); w=wob(t,6.5)*sm(t,S('L3',3),S('L3',4)); uncle.pose(0,0,side=1.2*w,head=(0,4*w,3*w),**pinch(t,0,'R'),sq=1+.03*abs(w)); uncle.expr('mute' if int(t*3)%4 else 'blink'); above(uncle,2300,sc=1.0,dz=.8)
g0=S('L4'); g5=S('L5')
@shot('D',g0-.1,'day',[gma,v1,girl,hero,*TW,'gpile'],.4)
def D(t):
    town((2,1,2,1)); gpile.location=(0,0,0); gpile.scale=(1,1,1); k=sm(t,g0,S('L4',5)); j=sm(t,g5-.15,S('L5',5))
    pos=vm(vm((0,-15.5,3.4),(0,-14.0,5.6),k),(0,-21.5,3.0),j); tg=vm(vm((0,0,4.6),(0,0,6.3),k),(0,0,5.4),j); st.look(pos,tg,mix(27,24,j)); st.fill((-3,-8,6),(0,0,3),mix(250,120,j),5,'#ffe2a0')
    gma.pose(0,-.2,z=PH_-.1,head=(-6,0,0),aL=(0,34),aR=(0,34),**idle(t)); gma.expr('blink' if (t%2.4)<.12 else 'happy'); above(gma,99999,sc=mix(1.0,1.4,j)*pulse(t,[S('L5',4)],.3),dz=1.0)
    for c,x,y,r,i in((hero,-3.9,-2.2,20,0),(girl,3.9,-1.8,-25,1),(v1,4.8,1.2,-40,2)): c.pose(x,y,ry=r,head=(-30,0,0),aL=(0,12),aR=(0,12),**idle(t,i)); c.expr('shock'); c.vis(j>0) if False else None
e0=S('L6')
@shot('E',e0-.1,'day',[duck,uncle,hero,gma,*TW,'feathers'],.4)
def E1(t):
    town((2,2,1,1)); k=sm(t,e0-.1,E('L6')); st.look(vm((0,-12.6,1.5),(0,-9.6,1.3),k),vm((0,0,2.3),(0,-1.5,1.6),k),26); u=cl((t-e0+.1)/1.3); y=mix(6.5,-1.4,u); fl=S('L6',7)
    sh=max(0,1-abs(t-fl-.15)/.25); duck.pose(5*sh*wob(t,9)*0,y,ry=18*sh*wob(t,8),bob=.09*abs(wob(t,3.2))*(u<1),sc=1.0,nod=-6); duck.root.scale=(1+.25*sh,1+.25*sh,1-.1*sh)
    feathers(t,(0,y,0),1.6+2.5*sm(t,fl,fl+.6),2.6,n=int(10+16*sm(t,fl-.1,fl+.2)))
    for c,x,yy,r,i in((uncle,-3.9,.9,40,0),(gma,3.9,1.1,-40,1),(hero,-3.4,-2.4,40,2)): tw=sm(t,fl,fl+.3); c.pose(x,yy,ry=r,head=(10,0,8*tw*wob(t,7,i)),aL=(6,6),aR=(6,6),**idle(t,i)); c.expr('shock' if tw>.5 else 'smile')
h0=S('L7'); h3=S('L7',3)
@shot('F',h0-.1,'day',[hero,uncle,duck,*TW,'feathers'],.4)
def F(t):
    town((2,2,1,1)); k=sm(t,h3-.25,h3+.25); st.look(vm((-1.6,-7.8,2.6),(1.6,-9.2,3.9),k),vm((-1.4,0,2.5),(1.6,0,4.0),k),30)
    w=wob(t,7.5); hero.pose(-1.5,-.6,ry=10,side=1.5*w,head=(0,3*w,4*w),**pinch(t,0,'R'),sq=1-.03*abs(w)); hero.expr('brave' if int(t*4)%3 else 'mute'); above(hero,300,sc=.85,dz=.95)
    w2=wob(t,6.5,1)*sm(t,h3-.2,h3); uncle.pose(1.7,.4,ry=-10,side=1.6*w2,head=(0,3*w2,-4*w2),**pinch(t,1,'L'),sq=1+.04*abs(w2)); uncle.expr('mute'); above(uncle,2300,sc=.95,dz=.9)
    duck.pose(5.5,3.5,ry=-30,sc=.9,bob=.05*abs(wob(t,2))); feathers(t,(0,0,0),3.2,4.2,n=18)
g1=E('L8')+.18; g2=E('L8')+.7; ch=E('L8')+1.32
@shot('G',S('L8')-.1,'day',[gma,*TW,'gpile','feathers'],.4)
def G(t):
    town((2,2,1,1)); gpile.location=(0,0,0); gpile.scale=(1,1,1); k=sm(t,S('L8'),ch); st.look(vm((0,-10.5,7.6),(0,-7.8,7.5),k),(0,0,6.8),30)
    a1=sm(t,g1-.15,g1+.1)*(1-.5*sm(t,g1+.15,g2-.15)); a2=sm(t,g2-.15,g2+.1); u=.55*a1+a2*1.0
    gma.pose(0,-.2,z=PH_-.1,lean=-10*u,head=(-32*u,0,4*wob(t,9)*u),aL=(14+20*u,8+10*u),aR=(14+20*u,8+10*u),sq=1+.05*u); gma.expr('shock' if u>.3 else 'happy'); above(gma,99999,sc=1.1*(1+.08*u*abs(wob(t,9))),dz=1.0)
    feathers(t,(1.9,-1.2,PH_+3.0),.9,2.4,n=4)
@shot('H',ch-.06,'day',[gma,uncle,hero,girl,v1,*TW,'gpile','puffs','flycoins'],.4)
def H(t):
    town((2,2,1,1)); v=t-ch; s_=max(0,1-v/.6); st.look(add(vm((0,-17.0,3.8),(0,-19.5,5.0),sm(v,0,.5)),shake(t,1.3*s_+.15*sm(v,0,1.2)*(1-sm(v,1.5,2.5)))),(0,0,4.4),mix(27,24,sm(v,0,.5)))
    gs=1-sm(v,.25,2.4); gpile.location=(0,0,0); gpile.scale=(max(gs,.001),)*3; show(gpile,gs>.01)
    p,f=sneeze(t,ch,1.4); gma.pose(0,-.2,z=max(0,PH_*gs-.1),**p,aL=(30,40),aR=(30,40)); gma.expr(f if v<.5 else 'happy'); burst(t,ch,(0,-2.2,PH_+4.3),7.0,1.0,.75,90,.8)
    n=99999*(1-sm(v,.25,2.35)); gma.num.set(yen(n),gma.top(1.0),cam,1.25,col='#ff4a2a' if n<1 else None)
    fountain(t,ch+.05,(0,0,1.6),110,2.2,10,4.5)
    for c,x,y,r,i in((uncle,-4.6,-2.0,30,0),(hero,-2.6,-3.6,10,1),(girl,3.0,-3.2,-15,2),(v1,4.8,-1.4,-30,3)):
        b=sm(v,.0,.25); c.pose(x+(-1.6 if x<0 else 1.6)*b,y-2.0*b,z=.6*math.sin(cl(v/.5)*3.14)*b,ry=r,lean=-35*b*(1-sm(v,1.2,2)),aL=(0,30+90*b),aR=(0,30+90*b),head=(-15*b,0,0)); c.expr('scream' if v>0 else 'shock')
r0=S('L11'); ld=S('L11',4)-.05
@shot('I',r0-.12,'dusk',[*TW,'flycoins'],.0)
def I1(t):
    town((2,2,1,1)); u=t-r0+.12; st.look((0,-10,2),(0,6,14+1.5*u),22,3*wob(t,.3))
    for i,(o,(a,s_,v,p,w)) in enumerate(zip(FC,CD)):
        x=(-14+(t-r0+.12)*9*v+((i*7)%22)-6); on=i<70; o.hide_render=not on
        if on: o.location=(x,8+((i*5)%9),12+((i*11)%10)+2*math.sin(t*2+p)); o.rotation_euler=(p+6*t,w*4*t,a); o.scale=(1.6,)*3
@shot('J',ld,'day',[duck,*TW,'dpile','flycoins'],.3)
def J(t):
    town((2,2,1,1)); v=t-ld; g=sm(v,.15,1.9); dpile.location=(0,0,0); dpile.scale=(max(g*.82,.001),)*3; show(dpile,g>.01); st.look(add(vm((0,-8.6,2.4),(0,-11.6,4.6),sm(v,0,2.2)),shake(t,.12*(1-sm(v,1.6,2.2)))),vm((0,0,2.2),(0,0,3.6),sm(v,0,2.2)),26)
    z=PH_*.82*g; duck.pose(0,0,z=z-.05,sc=1.0,nod=-14+10*sm(v,1.5,2),ry=8*wob(t,5)*(1-sm(v,1.5,2))); duck.w[0].rotation_euler=(0,R(40*(1-sm(v,1.6,2))*abs(wob(t,3))),0); duck.w[1].rotation_euler=(0,R(-40*(1-sm(v,1.6,2))*abs(wob(t,3))),0)
    rain(t,ld-.2,(0,0,0),110,1.7,16,2.4); n=99999*sm(v,.1,1.95); duck.num.set(yen(n),duck.top(.75),cam,1.05*pulse(t,[ld+1.95],.35))
k0=S('L12')
GB=[(uncle,-4.6,-1.2,0),(gma,4.6,-1.0,1),(girl,-6.2,1.6,2),(v1,6.2,1.8,3),(hero,-3.0,-3.0,4)]
def wings0(): duck.w[0].rotation_euler=(0,0,0); duck.w[1].rotation_euler=(0,0,0)
@shot('K',k0-.1,'day',[duck,uncle,gma,girl,v1,hero,*TW,'dpile','crown'],.4)
def K(t):
    wings0(); town((2,2,1,1)); dpile.location=(0,0,0); dpile.scale=(.82,)*3; k=sm(t,k0,E('L12')); st.look(vm((0,-16.0,8.4),(0,-14.4,7.8),k),(0,0,3.6),26); duck.pose(0,0,z=PH_*.82-.05,sc=1.0,turn=14*wob(t,.5)); cd=S('L12',5); u=cl((t-cd+.45)/.45)
    if u<1: crownon(duck.neck,.93+5*(1-u)**2,.56)
    else: crownduck(1.0)
    above(duck,99999,dz=.0) if False else duck.num.set(yen(99999),duck.top(.95),cam,1.1)
    for c,x,y,i in GB: b=sm(t,k0+.1+i*.08,k0+.5+i*.08); c.pose(x,y,ry=180+(18 if x<0 else -18)*-1,lean=60*b,aL=(60+90*b,0),aR=(60+90*b,0),head=(20*b,0,0)); c.expr('smile')
m0=S('L13')
@shot('M',m0-.1,'morning',[gma,*TW,'puffs'],.4)
def M(t):
    town((2,1,1,2)); k=sm(t,m0,E('L13')+.3); st.look(vm((0,-11.0,3.6),(0,-9.4,3.7),k),(0,0,3.6),27); a=sm(t,S('L13',2)-.1,S('L13',3)+.1); gma.pose(0,0,aL=(0,40+120*a+8*wob(t,1.2)),aR=(0,40+120*a-8*wob(t,1.2)),head=(-10*a,0,6*wob(t,.6)),sq=1+.05*a+.015*wob(t,1.1),z=.25*abs(wob(t,.9))*a); gma.expr('happy'); gma.num.set(yen(0),gma.top(1.0),cam,1.05,col='#ff4a2a')
n0=S('D1')
@shot('N',n0-.14,'day',[duck,*TW,'dpile','crown'],.0)
def N_(t):
    wings0(); town((2,2,1,1)); dpile.location=(0,0,0); dpile.scale=(.82,)*3; z=PH_*.82-.05; st.look(vm((0,-4.6,z+1.6),(0,-3.9,z+1.65),sm(t,n0-.1,E('D1'))),(0,0,z+1.62),31); st.fill((-3,-5,z+5),(0,0,z+1.5),260)
    tk=(n0<=t<n0+.35) or (S('D1',1)<=t<E('D1')-.06); duck.pose(0,0,z=z,nod=6,open_=abs(wob(t,4.2)) if tk else 0,sc=1.0); crownduck(1.0)
ca,cb=S('L15',1),S('L15',6)
@shot('O',S('L15')-.12,'morning',[uncle,gma,duck,*TW,'cardA','cardB','crown','dpile'],.3)
def O(t):
    wings0(); town((2,2,1,1)); k=sm(t,S('L15'),tl['dur']); st.look(vm((0,-16.2,4.4),(0,-15.2,4.4),k),(0,1,4.3),26); a=pop(t,ca-.12,.4); b=pop(t,cb-.12,.4)
    dpile.location=(0,5.5,0); dpile.scale=(.62,)*3; duck.pose(0,5.5,z=PH_*.62-.05,sc=.9,turn=12*wob(t,.45)); crownduck(.9)
    p,f=sneeze(t,ca+.55,.6) if t<cb-.1 else (dict(),'happy'); gma.pose(-2.6,0,ry=8,aR=(58*a+4,0,12*a),aL=(6,8),**p); gma.expr(f if ca<t<cb-.1 else 'smile'); burst(t,ca+.55,(-2.6,-1.6,3.4),1.6,.8,.25,20,.5)
    uncle.pose(2.6,0,ry=-8,aL=(58*b+4,0,12*b),**pinch(t,0,'R',k=sm(t,cb,cb+.3)),sq=1+.012*wob(t,1.6,1)); uncle.expr('mute' if b>.3 else 'smile')
    for o,q,x,y,z,on in((cards['A'],a,-2.6,-2.2,3.0,ca<t<cb-.2),(cards['B'],b,2.6,-2.2,3.2,t>cb)): o.location=(x,y,mix(-3,z,q)+.06*wob(t,1.2,x)); o.rotation_euler=(0,R(3*wob(t,.9,x)),0); o.scale=(.92*(1.12 if on else 1),)*3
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
    mode=sys.argv[1]; sc=bpy.context.scene; D='/home/claude/ep4/'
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
