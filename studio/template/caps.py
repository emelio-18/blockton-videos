import json
h=open('cap_header.ass').read()+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
tl=json.load(open('tl.json')); KEY={'one','snowball','just','saves','threw','first','hit','dropped','never','80','laughed','shed','once','nobody','laughs','duck','caught','saving','turn','save','throw'}
def Y(i,k):
    return {'L2':1110,'L3':1090,'L5':1100,'L11':1110,'L12':1110,'D1':1150,'L15':155}.get(i,905)
f=lambda t:f"{int(t//3600)}:{int(t//60%60):02d}:{t%60:05.2f}"; G=[]
for it in tl['items']:
    cur=[]
    for k,w in enumerate(it['words']):
        if cur and (len(cur)>=3 or sum(len(x['w'])+1 for _,x in cur)+len(w['w'])>11): G.append((it['id'],cur)); cur=[]
        cur.append((k,w))
        if w['w'][-1] in '.,!': G.append((it['id'],cur)); cur=[]
    if cur: G.append((it['id'],cur))
out=h
for n,(i,g) in enumerate(G):
    s=g[0][1]['s']; e=g[-1][1]['e']; nx=G[n+1][1][0][1]['s'] if n+1<len(G) else tl['dur']; e=nx if nx-e<.25 else e+.22; tx=''
    for k,w in g:
        x=w['w'].strip('.,!'); c='FFFFFF'
        if i=='L15' and x in 'AB': c={'A':'FF9E3D','B':'4A5CFF'}[x]
        elif x.lower() in KEY: c='2FD4FF'; x=x.upper()
        elif i=='D1': x=x.upper()
        tx+=f"{{\\c&H{c}&}}{x} "
    out+=f"Dialogue: 0,{f(max(0,s-.03))},{f(e-.03)},C,,0,0,0,,{{\\pos(360,{Y(i,g[0][0])})\\fscx78\\fscy78\\t(0,90,\\fscx106\\fscy106)\\t(90,150,\\fscx100\\fscy100)}}{tx.strip()}\n"
open('cap.ass','w').write(out)
