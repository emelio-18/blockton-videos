"""Voice for a long episode. Reads WORK/story.json lines, writes WORK/vo.wav + WORK/tl.json.
Takes are cached in WORK/takes/<id>.npz so a rerun only redoes changed or failed lines.
story.json: "voices": {"n": {"mix": ["zm_yunxi", "am_eric"], "rs": 1070}, "x": {"voice": "bm_lewis", "rs": 920}}
"lines": [{"id": "L1", "sp": "n", "text": "...", "gap": .4}, ...]"""
import json, re, os, sys, hashlib, difflib, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'template'))
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
from asrlib import hear
W = os.environ.get('WORK', '/home/claude/work'); ST = json.load(open(f'{W}/story.json'))
K = Kokoro("/home/claude/models/tts/kokoro-v1.0.onnx", "/home/claude/models/tts/voices-v1.0.bin"); SR = 24000
VO = ST.get('voices', {}); VO.setdefault('n', {"mix": ["zm_yunxi", "am_eric"], "rs": 1070})
os.makedirs(f'{W}/takes', exist_ok=True)
def trim(a): i = np.where(np.abs(a) > .012)[0]; return a[max(0, i[0] - 240):i[-1] + 800]
NUM = {'10,000': 'ten thousand', '1,000': 'one thousand', '100': 'one hundred', '12': 'twelve', '10': 'ten', '1': 'one'}
def norm(s):
    s = s.lower()
    for k, v in NUM.items(): s = s.replace(k, v)
    return re.sub(r"[^a-z0-9 ]", " ", s).split()
def score(h, t): return difflib.SequenceMatcher(None, norm(h), norm(t)).ratio()
def take(L):
    v = VO[L.get('sp', 'n')]; tx = L['text']; best = None
    key = hashlib.md5(json.dumps([tx, v, L.get('speed', 1)]).encode()).hexdigest()[:10]; cp = f'{W}/takes/{L["id"]}.npz'
    if os.path.exists(cp):
        z = np.load(cp, allow_pickle=True)
        if str(z['key']) == key: return z['a'], float(z['s']), str(z['h'])
    for w in (1, .9, .8):
        for sp in (.95, 1.0, .9):
            if 'voice' in v and w < 1: continue
            sp2 = sp * L.get('speed', 1)
            if 'mix' in v: a, _ = K.create(tx, voice=K.get_voice_style(v['mix'][0]) * w + K.get_voice_style(v['mix'][1]) * (1 - w), speed=sp2, lang="en-us")
            else: a, _ = K.create(tx, voice=K.get_voice_style(v['voice']), speed=sp2, lang="en-us")
            a = resample_poly(trim(a), 1000, v.get('rs', 1000)); h = hear(a, SR); s = score(h, tx)
            if best is None or s > best[0] + .001: best = (s, a, h)
            if s > .97: break
        if best[0] > .97: break
    s, a, h = best; np.savez(cp, a=a, s=s, h=h, key=key); return a, s, h
def words_of(a, t, tx):
    d = len(a) / SR; words = tx.split()
    ph = [max(1.5, len(re.sub(r"[^\w]", "", K.tokenizer.phonemize(x, "en-us")))) for x in words]; hp = 240
    env = np.array([np.sqrt(np.mean(a[j:j + hp] ** 2)) for j in range(0, len(a) - hp, hp)]); q = env < .02; runs = []; j = 0
    while j < len(q):
        if q[j]:
            k = j
            while k < len(q) and q[k]: k += 1
            if k - j > 7 and j > 5 and k < len(q) - 4: runs.append((j * .01, k * .01))
            j = k
        else: j += 1
    brk = [k for k, x in enumerate(words[:-1]) if x[-1] in ".,!?;:"]; ok = len(runs) >= len(brk)
    if brk and ok:
        runs = sorted(sorted(runs, key=lambda r: r[0] - r[1])[:len(brk)]); seg = [0] + [k + 1 for k in brk] + [len(words)]; st = [0] + [r[1] for r in runs]; en = [r[0] for r in runs] + [d]
    else: seg = [0, len(words)]; st = [0]; en = [d]
    ws = []
    for g in range(len(seg) - 1):
        p = ph[seg[g]:seg[g + 1]]; cc = np.concatenate([[0], np.cumsum(p)]) / sum(p) * (en[g] - st[g]) + st[g]
        for m, k in enumerate(range(seg[g], seg[g + 1])): ws.append({"w": words[k], "s": round(t + cc[m], 3), "e": round(t + cc[m + 1], 3)})
    return ws
TK = [take(L) for L in ST['lines']]; gs = 1.0
if ST.get('target'):  # stretch / squeeze the pauses so the episode lands on exactly this length
    sp_ = sum(len(a) / SR for a, _, _ in TK); g0 = sum(L.get('gap', .35) for L in ST['lines']); free = ST['target'] - sp_ - ST.get('lead', .4) - ST.get('tail', 1.5)
    gs = free / g0; print('speech', round(sp_, 1), 'gap scale', round(gs, 3))
t = ST.get('lead', .4); items = []; parts = []; bad = []
for L, (a, s, h) in zip(ST['lines'], TK):
    a = a / np.abs(a).max() * .85; d = len(a) / SR
    parts.append((int(t * SR), a)); items.append({"id": L['id'], "sp": L.get('sp', 'n'), "s": round(t, 3), "e": round(t + d, 3), "words": words_of(a, t, L['text'])})
    if s < .9: bad.append((L['id'], round(s, 2), h))
    print(L['id'], round(t, 1), f'{s:.2f}', flush=True); t += d + max(.12, L.get('gap', .35) * gs)
t = (ST['target'] - .02) if ST.get('target') else t + ST.get('tail', 1.5); buf = np.zeros(int(t * SR) + SR)
for i, a in parts: buf[i:i + len(a)] += a
sf.write(f'{W}/vo.wav', buf[:int(t * SR)], SR); json.dump({"dur": round(t, 3), "items": items}, open(f'{W}/tl.json', 'w'), indent=0)
print('TOTAL', round(t, 1), 's =', round(t / 60, 2), 'min'); print('LOW MATCH', bad)
