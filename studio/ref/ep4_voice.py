import json,re,subprocess,sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
from asrlib import hear
K=Kokoro("/home/claude/tts/kokoro-v1.0.onnx","/home/claude/tts/voices-v1.0.bin"); SR=24000
Z=K.get_voice_style("zm_yunxi"); Er=K.get_voice_style("am_eric")
L=[("L1","In this village, every sneeze costs 100 coins.",.2),
("L2","So nobody sneezes. Ever.",.3),
("L3","Uncle holds his nose all winter.",.5),
("L4","Grandma has not sneezed in 40 years.",.2),
("L5","So she is the richest one in the village.",.6),
("L6","Then a duck walked in. A very fluffy duck.",.45),
("L7","I held it. Uncle held it.",.35),
("L8","But Grandma.",2.3),
("L10","40 years of sneezes. All at once.",.9),
("L11","Every coin flew out. And they all landed on the duck.",.5),
("L12","Now the duck is the richest one in the village.",.35),
("L13","And Grandma? She feels amazing.",.55),
("D1","Bless you.",.6),
("L15","Comment A if you sneeze loud. B if you hold it in.",.55)]
def trim(a): i=np.where(np.abs(a)>.012)[0]; return a[max(0,i[0]-240):i[-1]+800]
norm=lambda s: re.sub(r"[^a-z0-9 ]","",s.lower().replace("ten ","10 ")).split()
def score(h,t):
    import difflib; return difflib.SequenceMatcher(None,norm(h),norm(t)).ratio()
buf=np.zeros(SR*90); t=.1; items=[]
def beats():
    out=np.zeros(int(2.12*SR))
    for n,(p,_) in enumerate((("Push!",0),("Help!",0),("Push!",0),("Help!",0))):
        b=None
        for w in(1,.8,.6,.4):
            for sp in(.8,.7,.9):
                a,_=K.create(p,voice=Z*w+Er*(1-w),speed=sp,lang="en-us"); a=resample_poly(trim(a),1000,1070); h=norm(hear(a,SR))
                if h==norm(p) and len(a)/SR<.5: b=a; break
                if b is None and len(a)/SR<.52: b0=a
            if b is not None: break
        print("   beat",p,"ok" if b is not None else "fallback"); b=b if b is not None else b0; b=b/np.abs(b).max(); b=b[:int(.5*SR)]; i=int(n*.53*SR); out[i:i+len(b)]+=b[:len(out)-i]
    return out
for id_,tx,gap in L:
    best=None
    for w in(1,.9,.8):
        for sp in(.93,.98,.88):
            if id_ in("G1","G2"): a,_=K.create(tx,voice=K.get_voice_style(("zf_xiaoxiao","zf_xiaobei","zf_xiaoni")[int(round((1-w)*10))]),speed=sp*(.8 if id_=="G1" else 1.0),lang="en-us"); a=resample_poly(trim(a),1000,1060)
            elif id_=="D1": a,_=K.create(tx,voice=("bm_lewis","am_michael","am_onyx")[int(round((1-w)*10))],speed=sp,lang="en-us"); a=resample_poly(trim(a),1000,920)
            elif id_=="L15":
                ph=K.tokenizer.phonemize(tx,"en-us"); ph=re.sub(r"(kˈɑːmɛnt)\s+\S+",r"\1 ˈeɪ,",ph,count=1); a,_=K.create(ph,voice=Z*w+Er*(1-w),speed=sp,lang="en-us",is_phonemes=True); a=resample_poly(trim(a),1000,1070)
            else: a,_=K.create(tx,voice=Z*w+Er*(1-w),speed=sp,lang="en-us"); a=resample_poly(trim(a),1000,1070)
            h=hear(a,SR); s=score(h,tx) if id_ not in("G1","G2") else 1.0
            if best is None or s>best[0]+.001: best=(s,a,h,w,sp)
            if s>.999: break
        if best[0]>.999: break
    s,a,h,w,sp=best; a=a/np.abs(a).max()*.85; i=int(t*SR); buf[i:i+len(a)]+=a; d=len(a)/SR; words=tx.split()
    ph=[max(1.5,len(re.sub(r"[^\w]","",K.tokenizer.phonemize(x,"en-us")))) for x in words]; hp=240
    env=np.array([np.sqrt(np.mean(a[j:j+hp]**2)) for j in range(0,len(a)-hp,hp)]); q=env<.02; runs=[]; j=0
    while j<len(q):
        if q[j]:
            k=j
            while k<len(q) and q[k]: k+=1
            if k-j>7 and j>5 and k<len(q)-4: runs.append((j*.01,k*.01))
            j=k
        else: j+=1
    brk=[k for k,x in enumerate(words[:-1]) if x[-1] in ".,!"]; ok=len(runs)>=len(brk)
    if brk and ok:
        runs=sorted(sorted(runs,key=lambda r:r[0]-r[1])[:len(brk)]); seg=[0]+[k+1 for k in brk]+[len(words)]; st=[0]+[r[1] for r in runs]; en=[r[0] for r in runs]+[d]
    else: seg=[0,len(words)]; st=[0]; en=[d]
    ws=[]
    for g in range(len(seg)-1):
        p=ph[seg[g]:seg[g+1]]; cc=np.concatenate([[0],np.cumsum(p)])/sum(p)*(en[g]-st[g])+st[g]
        for m,k in enumerate(range(seg[g],seg[g+1])): ws.append({"w":words[k],"s":round(t+cc[m],3),"e":round(t+cc[m+1],3)})
    items.append({"id":id_,"sp":"duck" if id_=="D1" else ("gma" if id_[0]=="G" else "n"),"s":round(t,3),"e":round(t+d,3),"words":ws}); print(id_,round(t,2),round(t+d,2),f"match {s:.2f} w{w} sp{sp} {'pinned' if ok or not brk else 'EST'}",h); t+=d+gap
buf=buf[:int(t*SR)]; sf.write("vo.wav",buf,SR); json.dump({"dur":round(t,3),"items":items},open("tl.json","w"),indent=1); print("TOTAL",round(t,2))
