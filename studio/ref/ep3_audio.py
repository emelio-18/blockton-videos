# original score and sound effects, all synthesised; mixed under the narration
import numpy as np, soundfile as sf, json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000; tl=json.load(open('tl.json')); D=tl['dur']+.25; N=int(D*SR); IT={i['id']:i for i in tl['items']}; rng=np.random.default_rng(3)
S=lambda i,w=None: IT[i]['s'] if w is None else IT[i]['words'][w]['s']; E=lambda i: IT[i]['e']
def bp(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
T=lambda d: np.arange(int(d*SR))/SR
def put(b,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i>=N or i<0: return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
mf=lambda m: 440*2**((m-69)/12)
def pluck(m,d=1.1,br=.5): # string pluck
    f=mf(m); p=SR/f; n=int(d*SR); L=int(p); ex=bp(rng.uniform(-1,1,L*4),hi=2500+5000*br)[-L:]; y=np.zeros(n); buf=ex.copy(); k=0; out=[]
    while k<n: out.append(buf.copy()); buf=.996*(.5*buf+.5*np.roll(buf,1)); k+=L
    y=np.concatenate(out)[:n]; r=f/(SR/L); idx=np.arange(0,n-1,r); y=np.interp(idx,np.arange(n),y); t=np.arange(len(y))/SR; y*=np.exp(-t*2.2); return y/np.abs(y).max()
def flute(m,d,vib=1):
    t=T(d); f=mf(m)*(1+.006*vib*np.sin(2*np.pi*5.2*t)*np.clip(t/.3,0,1)); ph=2*np.pi*np.cumsum(f)/SR; y=np.sin(ph)+.28*np.sin(2*ph)+.1*np.sin(3*ph)+.03*bp(rng.normal(size=len(t)),1500,6000); e=np.clip(t/.06,0,1)*np.clip((d-t)/.12,0,1); return y*e*.6
def pad(ms,d):
    t=T(d); y=sum(np.sin(2*np.pi*mf(m)*k*t+m+k)/k**1.7 for m in ms for k in(1,2,3)); return bp(y,hi=1400)*np.clip(t/.5,0,1)*np.clip((d-t)/.5,0,1)/len(ms)
def drum(f0=70,d=.7,n=.25): t=T(d); return np.sin(2*np.pi*(f0*t+f0*.9*(1-np.exp(-t*24))/24*1.6))*np.exp(-t*6.5)+n*bp(rng.normal(size=len(t)),200,1800)*np.exp(-t*38)
def wood(f=1100): t=T(.12); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.6*t))*np.exp(-t*55)
def shk(): t=T(.09); return bp(rng.normal(size=len(t)),6000)*np.exp(-t*45)
def gong(d=3.2): t=T(d); y=sum(a*np.sin(2*np.pi*f*(1+.004*np.exp(-t*2))*t+f) *np.exp(-t*r) for f,a,r in((98,1,1.0),(147,.7,1.2),(211,.6,1.5),(287,.5,1.9),(402,.45,2.6),(561,.3,3.4),(823,.25,4.6))); return y*np.clip(t/.01,0,1)/3
def whoosh(d=.4,a=400,b=4000): t=T(d); x=rng.normal(size=len(t)); u=t/d; lo=bp(x,a,a*2.6); hi=bp(x,b*.5,b); return (lo*(1-u)+hi*u)*np.sin(np.pi*u)**1.6
def popn(f=520,d=.13): t=T(d); return np.sin(2*np.pi*(f*t+f*3.2*t*t))*np.exp(-t*24)*np.clip(t/.002,0,1)
def bell(f=1320,d=.6): t=T(d); return sum(np.sin(2*np.pi*f*k*t)*a*np.exp(-t*r) for k,a,r in((1,1,6),(2.01,.5,9),(3.02,.25,14)))*.6
def buzz(d=.34): t=T(d); f=150*np.exp(-t*1.2); ph=np.cumsum(f)/SR; return bp(np.sign(np.sin(2*np.pi*ph)),90,1500)*np.exp(-t*5)
def rumble(d): x=bp(rng.normal(size=int(d*SR)),28,130,3); return x/np.abs(x).max()
def quack(p=1): t=T(.2); f=(360+120*np.sin(np.pi*t/.2))*p; ph=np.cumsum(f)/SR; return bp(2*(ph%1)-1,500,2600)*np.sin(np.pi*t/.2)**.5
mus=np.zeros((N,2)); fx=np.zeros((N,2))

def swind(d,lo=250,hi=1400):
    n=int(d*SR); t=np.arange(n)/SR; x=rng.normal(size=n); a=bp(x,lo,lo*2.4); b=bp(x,hi*.6,hi); m=.5+.5*np.sin(2*np.pi*.55*t+1)*np.sin(2*np.pi*.23*t); return (a*(1-m)+b*m*.8)*(.55+.45*np.sin(2*np.pi*.8*t))
def stomp(f=70): t=T(.28); return np.sin(2*np.pi*(f*t+f*(1-np.exp(-t*30))/30*1.5))*np.exp(-t*15)+.5*bp(rng.normal(size=len(t)),300,2600)*np.exp(-t*40)
def floorpop(i=0): x=np.zeros(int(.34*SR)); a=wood(620*2**(i/12)); b=stomp(95); c=popn(330*2**(i/12),.16); x[:len(b)]+=b*.8; x[:len(a)]+=a*.6; x[:len(c)]+=c*.5; return x
def shiver(d): n=int(d*SR); t=np.arange(n)/SR; g=(np.sin(2*np.pi*11*t)>.6).astype(float); return bp(rng.normal(size=n),2500,6000)*np.convolve(g,np.ones(200)/200,'same')
B=60/116; pent=[62,64,66,69,71,74,76,78,81]
A1=[0,2,4,6,4,5,4,2,1,3,5,6,5,4,2,3]; A2=[4,5,6,8,6,5,4,2,4,6,7,8,7,6,5,4]
def daysec(a,b,mel=A1,br=.55,g=1):
    n=0;t=a
    while t<b-.05:
        put(mus,pluck(pent[mel[n%16]%9],1.0,br),t,.30*g,-.25+.5*(n%2))
        if n%4==0: put(mus,pluck(pent[mel[n%16]%9]-24,1.3,.3),t,.36*g); put(mus,drum(80,.4,.1),t,.24*g)
        if n%4==2: put(mus,wood(980),t,.10*g,.3); put(mus,pluck(pent[(mel[n%16]+2)%9],.9,.4),t,.14*g,.4)
        put(mus,shk(),t,.05*g,.5); t+=B/2; n+=1

pre=S('L1')
daysec(0,S('L3')-.1,A1,.6)
put(mus,gong(),0,.30)
# cheating with hats and pots: climbing plucks
t=S('L3')-.05;k=0
while t<S('L4')-.1: put(mus,pluck(50+[0,2,4,7,9,12][k%6],.6,.5),t,.28); put(mus,wood(900),t+B/4,.06); t+=B/2;k+=1
t=S('L4')-.05;k=0
while t<S('L5')-.1: put(mus,pluck([45,50,52,57][k%4],.6,.45),t,.32); put(mus,wood(620),t+B/4,.07); t+=B/2;k+=1
# shortest: sad, then sneaky
for m,o in((69,0),(65,.35),(62,.7)): put(mus,flute(m,.34),S('L5')+o,.10)
t=S('L5',4)-.05;k=0
gl0=S('L5',7)+.12; gl1=E('L5')+.42
while t<gl0: put(mus,pluck([50,53,55,56][k%4],.4,.5),t,.3); t+=B/2;k+=1
for i in range(14): put(mus,pluck(50+[0,2,4,7,9,12,14,16,19,21,24,26,28,31][i],.6,.7),gl0+i*.058,.26)
# taller than the houses: triumphant
daysec(S('L6')-.1,S('L6',12),A2,.7); put(mus,pad([50,57,62,66],S('L7',2)-S('L6')),S('L6')-.1,.2)
cf=S('L6',12)
for m,o in((74,.1),(78,.2),(81,.3)): put(mus,flute(m,.5),cf+o,.10)
fa=S('L7',2)+.02; daysec(cf+.45,fa,A2,.6,.8)
# the hole
inn=S('L7',7)+.02
t=S('L8')-.05;k=0
while t<S('L9')-.15: put(mus,pluck([38,45,41,45][k%4],.6,.3),t,.42); put(mus,wood(520),t+B/2,.09); t+=B; k+=1
ta=S('L9',4)+.22; tb=ta+.78; t=S('L9')-.05;k=0
while t<ta: put(mus,pluck([50,53,56,59][k%4],.4,.4),t,.28); t+=B/2;k+=1
t=ta;k=0
while t<tb-.03: put(mus,pluck(74-k*2,.3,.5),t,.2); put(mus,drum(90,.2,.3),t,.15+.02*k); t+=.065;k+=1
# the duck walks in
j0=S('L10')-.12; w1=E('L11')+.12; put(mus,gong(),j0,.35); put(mus,pad([38,45,50,57],S('L11',4)-j0),j0,.3); t=j0+.05;k=0
while t<S('L11',2)-.05: put(mus,drum(62,.6,.1),t,.36 if k%2==0 else .2); put(mus,pluck([38,38,41,43][k%4],.6,.4),t,.3); t+=B/2*1.0; k+=1
for i in range(4): put(mus,wood(1000 if i%2 else 800),S('L11',4)+.05+i*.55,.12)
pu=E('L11')+.62
put(mus,gong(),pu,.5); put(mus,pad([50,57,62,66,69,74],1.5),pu,.42)
for i in range(14): put(mus,pluck(62+[0,2,4,7,9][i%5]+12*(i//7),.7,.8),pu+.05+i*.055,.2)
for m,d,o in((74,.16,.5),(78,.16,.66),(81,.4,.82)): put(mus,flute(m,d),pu+o,.14)
# new king
daysec(S('L12')-.08,S('D1')-.4,A2,.65); put(mus,pad([50,57,62,66],S('L13')-S('L12')),S('L12'),.22)
daysec(S('L15')-.1,tl['dur']-.55,A2,.65); put(mus,pluck(62,1.6),tl['dur']-.5,.4); put(mus,pluck(74,1.6),tl['dur']-.5,.35); put(mus,drum(78,.6,.1),tl['dur']-.5,.35)
# ---- effects
def slide(a,b,d): t=T(d); f=a*(b/a)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(t/d,0,1))**.5
def clang(f=700,d=.5): t=T(d); return sum(np.sin(2*np.pi*f*k*t+k)*a*np.exp(-t*r) for k,a,r in((1,1,9),(1.52,.8,11),(2.31,.6,14),(3.17,.5,18),(4.6,.3,26)))*.4
for k_ in range(3): 
    tt=(k_+1-.16)/2.1; put(fx,stomp(120),tt,.12,-.4)
cb=S('L2')+.1
for i,o in enumerate((0,.1,.16,.22,.32,.44)): put(fx,floorpop(i*2),cb+o,.26)
HD=[S('L3')+.16+.125*i for i in range(9)]
for i,t in enumerate(HD): put(fx,popn(330*2**(i*2/12),.14),t-.01,.13); put(fx,stomp(150),t,.05)
put(fx,slide(500,700,.5),E('L3')+.05,.05); put(fx,slide(700,480,.4),E('L3')+.4,.05)
PD=[S('L4',1)-.1,S('L4',2)-.06,S('L4',4)-.04,S('L4',4)+.16,S('L4',5)]
for i,t in enumerate(PD): put(fx,clang(420*2**(i*2/12),.45),t-.02,.10); put(fx,stomp(90),t,.1)
put(fx,buzz(.3),S('L5',3)+.3,.0)
put(fx,slide(180,1500,gl1-gl0),gl0,.16); put(fx,whoosh(gl1-gl0+.1,200,4200),gl0,.32); put(fx,bell(1760,1.0),gl1,.22)
t=S('L6')-.1
while t<S('L6',7)-.1: put(fx,stomp(52),t,.4); t+=.4545
put(fx,whoosh(.5,400,3600),cf-.5,.28); put(fx,bell(1568,.9),cf+.04,.28); put(fx,clang(980,.4),cf+.03,.12)
put(fx,slide(900,220,.5),fa+.16,.12); put(fx,whoosh(.5,3000,500),fa+.1,.2)
dn=S('L7',4); bn=dn+.2; put(fx,clang(1150,.6),bn,.36); put(fx,bell(2093,.4),bn,.2)
for i in range(5): put(fx,clang(1000-120*i,.4)*(.75**i),inn+.16+i*(.10+.006*i),.26); 
L1_=S('L8')+.3; put(fx,stomp(62),L1_,.6); put(fx,stomp(80),L1_+.4,.35); put(fx,popn(240,.2),L1_+.02,.2)
hg=S('L8',4); put(fx,whoosh(.35,2500,400),hg-.1,.25); put(fx,stomp(70),hg+.2,.5)
for i in range(6): put(fx,stomp(160),hg+.35+i*.16,.10)
put(fx,slide(300,380,.5),S('L9')+.05,.05)
put(fx,slide(1300,160,tb-ta),ta,.15); put(fx,whoosh(tb-ta,300,2500),ta,.34)
t=T(1.6); boom=np.sin(2*np.pi*(40*t+30*(1-np.exp(-t*9))/9*2))*np.exp(-t*3.6)+.8*bp(rng.normal(size=len(t)),60,900)*np.exp(-t*5.0)+.3*bp(rng.normal(size=len(t)),900,6000)*np.exp(-t*7); boom=np.tanh(boom*1.6); put(fx,boom[:int(1.2*SR)]*np.linspace(1,0,int(1.2*SR)),tb,.95)
for i in range(4): put(fx,wood(1500),j0+.1+i*.31,.10)
put(fx,bell(1318,.7),S('L10',3)+.02,.06); put(fx,quack(1.0),E('L10')+.1,.18)
dj=S('L11',2)-.02; di=S('L11',3)+.12; put(fx,whoosh(di-dj+.05,500,3000),dj,.28); put(fx,slide(900,250,.45),di-.02,.10)
put(fx,swind(1.9),S('L11',4)-.1,.10)
r=rumble(.5); put(fx,r*np.linspace(0,1,len(r))**2,pu-.5,.8); put(fx,boom,pu,.55); put(fx,whoosh(.8,300,5200),pu,.4); put(fx,bell(1568,1.2),pu+.12,.28); put(fx,quack(1.2),pu+.42,.45); put(fx,quack(1.35),pu+.62,.4); put(fx,stomp(120),pu+.95,.3)
def cheer(d): n=int(d*SR); t=np.arange(n)/SR; x=sum(bp(rng.normal(size=n),f*.9,f*1.1)*(.6+.4*np.sin(2*np.pi*(3+i*.7)*t+i)) for i,f in enumerate((500,760,1100,1500,2200))); return x*np.clip(t/.15,0,1)*np.clip((d-t)/.5,0,1)
put(fx,cheer(1.3),pu+.5,.42)
put(fx,whoosh(.4,300,1500),S('L12')+.1,.12); put(fx,popn(500,.16),S('L12',8)-.03,.14); put(fx,bell(1760,.8),S('L12',8)+.04,.10)
m0=S('L13')+.25; ms=S('L13',2)+.2
put(fx,slide(800,260,ms-m0),m0,.12)
for i in range(4): put(fx,popn(420-60*i,.14),m0+.1+i*.1,.14)
for i in range(4): put(fx,wood(700),ms+.1+i*.24,.10)
put(fx,clang(1400,.35),E('D1')+.22,.26); put(fx,bell(1976,.4),E('D1')+.24,.12)
for q in(1,6): t=S('L15',q); put(fx,whoosh(.25),t-.22,.14); put(fx,popn(420,.16),t-.08,.2)
for s_ in('L2','L3','L4','L5','L10','L13','L15'): put(fx,whoosh(.2,500,3000),S(s_)-.19,.09)
def verb(x,d=1.6,g=.2,hi=5000):
    n=int(d*SR); ir=np.stack([bp(rng.normal(size=n),250,hi)*np.exp(-np.arange(n)/SR*5.2/d) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); return x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
mus=verb(mus,1.8,.28); fx=verb(fx,1.2,.12)
vo,_=sf.read('vo.wav'); vo=resample_poly(vo,2,1); v=np.zeros(N); v[:min(N,len(vo))]=vo[:N]; v=bp(v,85)
k=int(.12*SR); env=np.convolve(np.abs(v),np.ones(k)/k,'same'); duck=1-.58*np.clip(env/.06,0,1); duck=np.convolve(duck,np.ones(k)/k,'same'); q0=int((S('L15',6)+.05)*SR); v[q0:]*=np.interp(np.arange(len(v)-q0)/SR,[0,.15,.7,.9],[1,1.3,1.3,1]); e0=int((S('L13')-.2)*SR); tail=np.ones(N); tail[e0:]=.68; duck=duck*tail; 
for i_,w_,g_ in(('L3',3,1.25),('L4',5,1.35),('L10',3,1.15),('L10',4,1.5)):
    x_=IT[i_]['words'][w_]; aa=int((x_['s']-.03)*SR); bb=int((x_['e']+.06)*SR); v[aa:bb]*=1+(g_-1)*np.sin(np.pi*np.linspace(0,1,bb-aa))**.4
V2=np.stack([v,v],1)
mix=V2*1.05+mus*.5*duck[:,None]+fx*.5*np.clip(1-1.25*(1-duck),.24,1)[:,None]
f=int(.18*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]; mix=np.tanh(mix*.9); sf.write('mix.wav',mix/np.abs(mix).max()*.92,SR)
