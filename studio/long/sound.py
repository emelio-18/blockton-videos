"""Music + sound effects + voice for a long episode -> WORK/mixn.wav (-14 LUFS).
Moods come from story.json "music": [{"at": "L1", "mood": "tense"}, ...]  (calm, sad, tense, epic, silent).
Sound effects are added from keywords in each line, plus anything in a shot's "sfx" list."""
import json, os, sys, re, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import synth as S
from synth import bp
from scipy.signal import oaconvolve
from story import load, at_time, W
from scipy.signal import resample_poly
SR = 48000; S.mf = lambda m: 440 * 2 ** ((m - 69) / 12); mf = S.mf; rng = np.random.default_rng(7)
ST, TL = load(); DUR = TL['dur']; N = int(DUR * SR) + SR; S.N = N
mus = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)
def verb(x, d=1.6, g=0.2, hi=5000):
    n = int(d * SR); ir = np.stack([bp(rng.normal(size=n), 250, hi) * np.exp(-np.arange(n) / SR * 5.2 / d) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    out = x.copy()
    for c in (0, 1): out[:, c] += (g * oaconvolve(x[:, c].astype(np.float32), ir[:, c].astype(np.float32))[:len(x)]).astype(np.float32)
    return out
put = S.put
def tone(m, d, harm=(1, .5, .25), at=.4, rel=1.2, vib=0):
    t = np.arange(int(d * SR)) / SR; f = mf(m) * (1 + vib * .004 * np.sin(2 * np.pi * 5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(a * np.sin(ph * (k + 1)) for k, a in enumerate(harm))
    return y * np.clip(t / at, 0, 1) * np.clip((d - t) / rel, 0, 1)
def strings(ms, d):  # detuned saw-ish pad
    t = np.arange(int(d * SR)) / SR; y = 0
    for m in ms:
        for det in (-.07, 0, .06):
            ph = (mf(m + det) * t) % 1; y = y + (2 * ph - 1)
    y = bp(y, 120, 1800) / (len(ms) * 3); return y * np.clip(t / 1.2, 0, 1) * np.clip((d - t) / 1.2, 0, 1)
def heartbeat():
    return S.drum(52, .35, .05) * .9, S.drum(48, .4, .04) * .7
def chainclank(n=6, spread=.6):
    y = np.zeros(int((spread + .4) * SR))
    for i in range(n):
        c = S.clink(rng.uniform(1600, 3400), .25); j = int(rng.uniform(0, spread) * SR); y[j:j + len(c)] += c[:len(y) - j] * rng.uniform(.4, 1)
    return bp(y, 400, 9000)
def roar(d=2.2):
    t = np.arange(int(d * SR)) / SR; f = 70 + 25 * np.sin(np.pi * t / d); ph = np.cumsum(f) / SR
    y = bp((2 * (ph % 1) - 1) + .8 * rng.normal(size=len(t)), 60, 900, 2) * np.sin(np.pi * t / d) ** .6
    return y / np.abs(y).max()
def snap():
    y = S.crunch(.35) * .8; c = chainclank(14, .5); y = np.concatenate([y, np.zeros(len(c))])[:max(len(y), len(c))]; y[:len(c)] += c
    return y
def punch():
    a = S.drum(60, .5, .9); b = S.crunch(.4) * .7; y = np.zeros(max(len(a), len(b))); y[:len(a)] += a; y[:len(b)] += b; return y
def taiko(): return S.drum(58, .9, .35)
# ------------------------------------------------------------------ music
CH = {  # chord roots/notes (midi) per mood, 4 chords cycling
 'calm': [[57, 64, 69, 72], [53, 60, 65, 69], [48, 55, 64, 67], [55, 62, 67, 71]],
 'sad': [[57, 64, 69, 72], [50, 57, 62, 65], [53, 60, 65, 69], [52, 59, 64, 68]],
 'tense': [[45, 52, 57, 60], [46, 53, 58, 61], [45, 52, 57, 60], [44, 51, 56, 59]],
 'epic': [[45, 52, 57, 64], [41, 48, 53, 60], [43, 50, 55, 62], [40, 47, 52, 59]],
}
secs = ST.get('music', [{"at": "L1", "mood": "tense"}])
bounds = [at_time(TL, s['at']) for s in secs] + [DUR]
def section(mood, a, b):
    d = b - a
    if mood == 'silent' or d < .5: return
    L0 = int((d + 3) * SR); out = np.zeros((L0, 2), np.float32); S.N = L0; b0 = b; a0 = a; b = d; a = 0.0
    cl = {'calm': 8, 'sad': 8, 'tense': 6, 'epic': 4}[mood]; t = a; k = 0
    while t < b:
        dd = min(cl + 1.5, b - t + 1.5); ch = CH[mood][k % 4]
        p = S.pad(ch, dd) * (.5 if mood != 'epic' else .6)
        if mood in ('sad', 'epic', 'tense'): p = p + strings(ch[1:], dd) * (.35 if mood == 'sad' else .5 if mood == 'epic' else .22)
        put(out, p, t, .55); put(out, tone(ch[0] - 12, dd, (1, .3), 1, 1.5), t, .35)
        if mood == 'calm':
            for j, m in enumerate(ch * 2):
                if t + j * cl / 8 < b: put(out, S.pluck(m + 12, 1.6, .3) * .18, t + j * cl / 8, 1, pan=(-.4 if j % 2 else .4))
        if mood == 'sad' and k % 2 == 0:
            mel = [ch[-1] + 12, ch[-2] + 12, ch[-1] + 14, ch[-1] + 12]
            for j, m in enumerate(mel): put(out, S.flute(m, 1.6) * .22, t + j * 2, 1, pan=.2)
        if mood == 'tense':
            for j in range(int(cl / 1.2)):
                h1, h2 = heartbeat(); tt = t + j * 1.2
                if tt < b: put(out, h1 * .35, tt); put(out, h2 * .28, tt + .24)
        if mood == 'epic':
            for j in range(int(cl / .5)):
                tt = t + j * .5
                if tt < b and j % 8 in (0, 3, 4, 6): put(out, taiko() * (.55 if j % 8 == 0 else .35), tt, 1, pan=(-.2 if j % 2 else .2))
            put(out, S.shk() * .1, t + .25)
        t += cl; k += 1
    # fade the section edges, then add it into the score
    f = int(1.5 * SR); i1 = min(L0, int((d + 1.5) * SR)); out[i1:] = 0; ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None]
    out[:f] *= ramp; out[i1 - f:i1] *= ramp[::-1]
    j = int(a0 * SR); k = min(N, j + L0); mus[j:k] += out[:k - j]; S.N = N
for s, a, b in zip(secs, bounds[:-1], bounds[1:]):
    section(s['mood'], a, b); print('music', s['mood'], round(a), round(b), flush=True)
w_ = S.swind(DUR + 1)[:N].astype(np.float32) * .05; mus[:len(w_), 0] += w_; mus[:len(w_), 1] += w_; del w_  # wind bed
# ------------------------------------------------------------------ sound effects from keywords
it = {i['id']: i for i in TL['items']}
def word_t(item, pat):
    return [w['s'] for w in item['words'] if re.search(pat, w['w'].lower())]
for x in TL['items']:
    tx = ' '.join(w['w'] for w in x['words']).lower(); s0 = x['s']
    for t in word_t(x, r'^thump'): h1, h2 = heartbeat(); put(fx, h1 * .9, t - .05); put(fx, h2 * .7, t + .2)
    if re.search(r'\broar', tx): put(fx, roar(2.6) * .8, word_t(x, 'roar')[0])
    if re.search(r'chains?\b.*\b(broke|snapping)|snapping', tx): put(fx, snap() * .9, s0 + .2); put(fx, S.rumble(3) * .6, s0)
    if re.search(r'rattled|pulled tight|went tight|hammering', tx): put(fx, chainclank(10, 1.2) * .6, s0 + .3)
    if re.search(r'cracked|snapped', tx): put(fx, S.crunch(.45) * .8, word_t(x, r'crack|snapp')[0])
    if re.search(r'shook|shake|scraped', tx): put(fx, S.rumble(2.5) * .7, s0)
    if re.search(r'\bhit\b|swung', tx) and 'floor' not in tx: put(fx, punch() * .9, word_t(x, r'^hit|^swung')[0])
    if re.search(r'stood up|took one step', tx): put(fx, S.rumble(3) * .8, s0); put(fx, S.gong(4) * .5, s0 + .4)
    if re.search(r'bell (hit|rang)', tx): put(fx, S.bell(2100, .8) * .4, s0 + .4)
    if re.search(r'\bran\b|\brun\b', tx):
        for j in range(5): put(fx, S.wood(300 + j * 9) * .15, s0 + .2 + j * .28)
for sh in ST['shots']:
    t0 = at_time(TL, sh['at'])
    if sh.get('anim', {}).get('shake'): put(fx, S.rumble(2.2) * .5 * sh['anim']['shake'], t0)
    for name in sh.get('sfx', []): put(fx, {'gong': S.gong(3), 'rumble': S.rumble(2), 'whoosh': S.whoosh(.5), 'clank': chainclank(), 'roar': roar()}[name] * .7, t0)
fx = verb(fx, 1.4, .25)
# ------------------------------------------------------------------ voice + ducking
vo, vsr = sf.read(f'{W}/vo.wav'); vo = resample_poly(vo, SR, vsr); v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
env = np.sqrt(np.convolve(v ** 2, np.ones(int(.3 * SR)) / (.3 * SR), 'same')); env = np.clip(env / .08, 0, 1)
mus *= (1 - .4 * env)[:, None].astype(np.float32)
vs = verb(np.stack([v, v], 1).astype(np.float32), 1.1, .07, 4500)
mix = vs * 1.0 + mus * .2 + fx * .5
mix[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]
mix = mix[:int(DUR * SR)]; mix /= max(1e-6, np.abs(mix).max()) / .9
sf.write(f'{W}/mix.wav', mix, SR, subtype='PCM_24')
cmd = f'''cd {W}; ffmpeg -y -v error -i mix.wav -af "acompressor=threshold=-16dB:ratio=2:attack=8:release=160:makeup=1" -ar 48000 c2.wav
L=$(ffmpeg -hide_banner -i c2.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | grep -oE "\\-[0-9.]+"); G=$(python3 -c "print(round(-14-($L),2))")
ffmpeg -y -v error -i c2.wav -af "volume=${{G}}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled" -ar 48000 mixn.wav
ffmpeg -hide_banner -i mixn.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +I:|Peak:" | tail -2'''
print(subprocess.run(cmd, shell=True, capture_output=True, text=True, executable='/bin/bash').stdout)
