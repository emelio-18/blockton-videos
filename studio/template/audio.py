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


def clink(f=2400,d=.18): t=T(d); return sum(np.sin(2*np.pi*f*k*t+k)*a*np.exp(-t*r) for k,a,r in((1,1,28),(1.47,.7,34),(2.09,.5,40),(2.76,.35,50)))*.5
def jingle(d,rate=30,g=1.0):
    x=np.zeros(int((d+.2)*SR)); n=int(d*rate)
    for i in range(n): c=clink(rng.uniform(1900,4200)); j=int(rng.uniform(0,d)*SR); x[j:j+len(c)]+=c*rng.uniform(.3,1)
    return x*g
def vowel(f0a,f0b,F,d,br=.15,curve=1.0):
    t=T(d); f0=f0a+(f0b-f0a)*(t/d)**curve; ph=np.cumsum(f0)/SR; src=(2*(ph%1)-1)+br*rng.normal(size=len(t)); y=sum(bp(src,f*.85,f*1.15)*g for f,g in F); return y/np.abs(y).max()
def gasp(f0a=260,f0b=430,d=.42):
    v=vowel(f0a,f0b,((800,1),(1200,.7),(2700,.25)),d,.5); n=bp(rng.normal(size=len(v)),900,4000)*.5; t=T(d); e=np.clip(t/(d*.75),0,1)**1.5*np.clip((d-t)/.05,0,1); return (v*.8+n)*e
def choo(d=.62):
    ts=bp(rng.normal(size=int(.11*SR)),2500,9000); ts*=np.sin(np.pi*np.linspace(0,1,len(ts)))**.5
    v=vowel(520,230,((320,1),(850,.6),(2250,.2)),d,.35,.6); t=T(d); v*=np.exp(-t*3.2)*np.clip(t/.02,0,1)
    sp=bp(rng.normal(size=len(t)),1200,7000)*np.exp(-t*5); x=np.zeros(int((d+.12)*SR)); x[:len(ts)]+=ts*1.2; o=int(.07*SR); x[o:o+len(v)]+=v*1.1+sp*.6; return x/np.abs(x).max()
def squeak(a=900,b=1500,d=.16): t=T(d); f=a+(b-a)*t/d; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)
def slide(a,b,d): t=T(d); f=a*(b/a)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(t/d,0,1))**.5
def cheer(d): n=int(d*SR); t=np.arange(n)/SR; x=sum(bp(rng.normal(size=n),f*.9,f*1.1)*(.6+.4*np.sin(2*np.pi*(3+i*.7)*t+i)) for i,f in enumerate((500,760,1100,1500,2200))); return x*np.clip(t/.15,0,1)*np.clip((d-t)/.5,0,1)

def splat(d=.3,g=1): t=T(d); x=bp(rng.normal(size=len(t)),150,2400)*np.exp(-t*16)+.6*bp(rng.normal(size=len(t)),2000,7000)*np.exp(-t*30)+.5*np.sin(2*np.pi*(110*t))*np.exp(-t*25); return x/np.abs(x).max()*g
def crunch(d=.45): t=T(d); g=(rng.random(len(t))<.004).astype(float); x=np.convolve(g,np.ones(60)/60,'same')*bp(rng.normal(size=len(t)),900,6000)*8; return x*np.exp(-t*6)
def laugh(f0,n=4,gap=.17):
    x=np.zeros(int((n*gap+.3)*SR))
    for i in range(n): v=vowel(f0*(1-.04*i),f0*(.92-.04*i),((750,1),(1200,.6),(2600,.2)),.13,.35); e=np.sin(np.pi*np.linspace(0,1,len(v))); j=int(i*gap*SR); hh=bp(rng.normal(size=int(.04*SR)),1500,5000)*.3; x[j:j+len(hh)]+=hh; x[j+len(hh):j+len(hh)+len(v)]+=v*e
    return x/np.abs(x).max()
def creak(d=.6): t=T(d); f=70+40*np.sin(2*np.pi*1.3*t); ph=np.cumsum(f)/SR; return bp(np.sign(np.sin(2*np.pi*ph))*(1+.5*rng.normal(size=len(t))),300,2500)*np.sin(np.pi*t/d)*.5
t4=S('L4',2); th=S('L5',1)+.04; dr=S('L5',5)+.1; gnd=dr+np.sqrt(3.5/(9.8*1.4)); op=S('L8',2); b0=S('L9',2); b1=S('L9',6)+.35; cg=S('L11',4)-.1; fl=E('D1')+.08
# ---- music
daysec(0,S('L4')-.1,A1,.55,.75); put(mus,gong(),0,.3)
t=S('L4')-.05;k=0
while t<S('L6')-.15: put(mus,pluck([50,53,55,57,55,53][k%6],.4,.5),t,.16); put(mus,wood(800),t+B/4,.06); t+=B/2;k+=1
daysec(S('L6')-.1,S('L8')-.15,A1,.5,.75)
put(mus,pad([38,45,50,57],2.4),S('L8')-.05,.3); put(mus,gong(),op,.42)
for m,o in((62,0),(66,.18),(69,.36),(74,.54),(78,.72)): put(mus,flute(m,.3),op+.25+o,.1)
t=b0-.15;k=0
while t<b1+.3: put(mus,drum(70,.4,.2),t,.34 if k%2==0 else .22); put(mus,pluck(pent[(k*2)%9],.4,.7),t,.2); t+=B/4; k+=1
daysec(S('L10')-.1,S('L12')-.15,A2,.65); put(mus,pad([50,57,62,66],S('L12')-S('L10')),S('L10'),.18)
put(mus,pad([38,41,45,50],E('D1')-S('L12')+.4),S('L12')-.1,.2); t=S('L12',2); k=0
while t<fl-.1: put(mus,drum(52,.9,.05),t,.3); t+=B; k+=1
daysec(S('L15')-.1,tl['dur']-.55,A2,.65); put(mus,pluck(62,1.6),tl['dur']-.5,.4); put(mus,pluck(74,1.6),tl['dur']-.5,.35); put(mus,drum(78,.6,.1),tl['dur']-.5,.35)
# ---- effects
put(fx,bell(1760,.6),S('L1',5),.025); put(fx,crunch(.4),S('L2')-.2,.12)
put(fx,bell(1976,.8),S('L3',1),.06)
put(fx,whoosh(.35,500,3500),t4-.08,.3); put(fx,whoosh(.7,800,2600),t4+.05,.12)
put(fx,whoosh(.38,600,3000),th-.38,.2); put(fx,splat(.25),th,.22); put(fx,slide(600,250,.4),th+.2,.06)
put(fx,whoosh(.3,1500,400),dr+.05,.08); put(fx,splat(.3),gnd,.4); put(fx,crunch(.4),gnd+.03,.3)
L7=S('L7'); put(fx,laugh(300,5,.16),L7+.05,.05,-.4); put(fx,laugh(210,3,.17),E('L7')-.05,.22,.4); put(fx,laugh(360,3,.15),E('L7')+.02,.18,0)
put(fx,creak(.7),op-.05,.35); put(fx,stomp(70),op+.5,.2); put(fx,bell(2349,1.2),op+.3,.16)
for i in range(60):
    t0=b0+i*(b1-b0)/60
    if i%2==0: put(fx,whoosh(.2,700,3500),t0,.06,rng.uniform(-.5,.5))
    put(fx,splat(.2,.7),t0+.42,.16,rng.uniform(-.6,.6))
put(fx,crunch(.8),b1+.3,.25); put(fx,stomp(60),b1+.4,.3)
put(fx,bell(1568,.6),S('L10',2),.06)
put(fx,whoosh(.4,2000,600),cg-.4,.04); put(fx,splat(.2,.5),cg,.06); put(fx,quack(1.2),E('L11')+.08,.2)
put(fx,whoosh(.35,300,5000),fl,.45); put(fx,splat(.5),fl+.3,.9); put(fx,crunch(.5),fl+.33,.5)
for q in(1,6): t=S('L15',q); put(fx,whoosh(.25),t-.22,.14); put(fx,popn(420,.16),t-.08,.2)
put(fx,whoosh(.3,500,3000),S('L15',6)+.7,.12)
for s_ in('L3','L4','L6','L10','L11'): put(fx,whoosh(.2,500,3000),S(s_)-.19,.08)
def verb(x,d=1.6,g=.2,hi=5000):
    n=int(d*SR); ir=np.stack([bp(rng.normal(size=n),250,hi)*np.exp(-np.arange(n)/SR*5.2/d) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); return x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
mus=verb(mus,1.8,.28); fx=verb(fx,1.2,.12)
vo,_=sf.read('vo.wav'); vo=resample_poly(vo,2,1); v=np.zeros(N); v[:min(N,len(vo))]=vo[:N]; v=bp(v,85)
k=int(.12*SR); env=np.convolve(np.abs(v),np.ones(k)/k,'same'); duck=1-.58*np.clip(env/.06,0,1); duck=np.convolve(duck,np.ones(k)/k,'same'); q0=int((S('L15',6)+.05)*SR); v[q0:]*=np.interp(np.arange(len(v)-q0)/SR,[0,.15,.7,.9],[1,1.3,1.3,1]); e0=int((S('L12')-.3)*SR); tail=np.ones(N); tail[e0:]=.68; duck=duck*tail; 


for i_,w_,g_ in(('L3',1,1.3),('L5',2,1.25),('L5',4,1.25),('L11',4,1.4),('L12',0,1.5),('L1',7,1.3),('L1',8,1.3)):
    x_=IT[i_]['words'][w_]; aa=int((x_['s']-.03)*SR); bb=int((x_['e']+.06)*SR); v[aa:bb]*=1+(g_-1)*np.sin(np.pi*np.linspace(0,1,bb-aa))**.4
V2=np.stack([v,v],1)
mix=V2*1.05+mus*.5*duck[:,None]+fx*.5*np.clip(1-1.25*(1-duck),.24,1)[:,None]
f=int(.18*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]; mix=np.tanh(mix*.9); sf.write('mix.wav',mix/np.abs(mix).max()*.92,SR)
