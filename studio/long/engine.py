"""Long-form story engine: renders the shots of WORK/story.json.
  python3 engine.py stills            -> WORK/stills/<shot>.png (1472x828, for slow pans/zooms)
  python3 engine.py anim              -> WORK/anim/<shot>/0001.png ... (1280x720, 30 fps) for shots with "anim"
  python3 engine.py preview [ids..]   -> WORK/preview/<shot>.jpg small and fast (checking)
  python3 engine.py thumb <shot>      -> WORK/thumb_raw.png 1280x720, high quality
Env: SPP (samples), WORK (folder with story.json + tl.json)."""
import sys, os, math, random, json, time, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'template'))
from kit import *
from story import load, shot_times, W
ST, TL = load()
SPEAKER = {'gran': 'gran', 'old': 'old', 'gor': 'gorrak', 'dad': 'dad', 'lord': 'lord', 'beast': 'beast'}
LINE_SP = {l['id']: l.get('sp', 'n') for l in ST['lines']}
LINE_DUR = {i['id']: i['e'] - i['s'] for i in TL['items']} if TL else {}
MODE = sys.argv[1] if len(sys.argv) > 1 else 'preview'
ARGS = sys.argv[2:]

def ease(k): k = max(0., min(1., k)); return k * k * (3 - 2 * k)
def lerp(a, b, k):
    if isinstance(a, (tuple, list)):
        n = max(len(a), len(b)); a = list(a) + [0] * (n - len(a)); b = list(b) + [0] * (n - len(b))
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k

# ------------------------------------------------------------------ materials / small builders
_M = {}
def M(col, rough=.7, emit=0, metal=0):
    k = (col, rough, emit, metal)
    if k not in _M: _M[k] = mat(col, rough=rough, emit=emit, metal=metal)
    return _M[k]
def dirrot(d, roll=0):
    q = Vector(d).to_track_quat('X', 'Z')
    if roll: q = q @ Quaternion((1, 0, 0), R(roll))
    return tuple(q.to_euler())
from mathutils import Quaternion
import time as _t
def chain_bm(bm, p0, p1, sag=0., link=.34, mi=0, th=1.0):
    p0 = Vector(p0); p1 = Vector(p1); L = (p1 - p0).length; n = max(2, int(L / (link * .82)))
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        a = p0.lerp(p1, u0) - Vector((0, 0, sag * math.sin(math.pi * u0))); b = p0.lerp(p1, u1) - Vector((0, 0, sag * math.sin(math.pi * u1)))
        c = (a + b) / 2; d = b - a
        if d.length < 1e-4: continue
        addbox(bm, (d.length * 1.15, .2 * th, .07 * th), tuple(c), dirrot(d, 90 * (i % 2)), mi=mi)
def stars(n=320, r=260, seed=5):
    q = random.Random(seed); bm = bmesh.new()
    for _ in range(n):
        a = q.uniform(0, 6.283); e = q.uniform(.12, 1.2); s = q.uniform(.25, .7)
        addbox(bm, (s, s, s), (math.cos(a) * math.cos(e) * r, math.sin(a) * math.cos(e) * r, math.sin(e) * r))
    return obj('stars', mesh(bm), M('#fff6e0', emit=6))
def moon(pos=(-60, 160, 70), r=9):
    bm = bmesh.new(); addsph(bm, r, pos, u=32, v=16); return obj('moon', mesh(bm), M('#fff1d0', emit=4))
def torch(par, p, rot=0, energy=260):
    e = empty('torch', par, p); bm = bmesh.new(); addbox(bm, (.24, .24, 1.3), (0, 0, -.55), bev=.04); addcyl(bm, .32, .22, .34, (0, 0, .2), mi=1, seg=10)
    obj('tp', mesh(bm), [M('#3a2a20', .9), M('#2a2a2e', .5, metal=.6)], e)
    bm = bmesh.new(); addsph(bm, .32, (0, 0, .58), (1, 1, 1.5), u=10, v=8); addsph(bm, .18, (0, 0, .85), (1, 1, 1.6), mi=1, u=8, v=6)
    obj('fl', mesh(bm), [M('#ff9a2e', .5, emit=14), M('#ffe08a', .5, emit=18)], e)
    l = bpy.data.lights.new('tl', 'POINT'); l.energy = energy; l.color = lin('#ff9a4a')[:3]; l.shadow_soft_size = .4
    lo = bpy.data.objects.new('tl', l); bpy.context.scene.collection.objects.link(lo); lo.parent = e; lo.location = (0, 0, .7)
    return e
def flagstones(bm, R, step=1.9, seed=2, mi0=0, square=None):
    q = random.Random(seed); n = int((square or R) / step) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = i * step + q.uniform(-.1, .1), j * step + q.uniform(-.1, .1)
            if square is None and x * x + y * y > R * R: continue
            addbox(bm, (step - .14, step - .14, .16 + q.uniform(0, .06)), (x, y, .08), (0, 0, R_(q.uniform(-2, 2))), mi=mi0 + q.randrange(3), bev=.04)
R_ = R
def sky(st, cols=('#e0703f', '#4a2a6a', '#110b26'), strength=.8):
    e = st.rp.color_ramp.elements
    for k in range(3): e[k].color = lin(cols[k])
    st.bg.inputs[1].default_value = strength

# ------------------------------------------------------------------ sets
def set_pit(st, o):
    Rr = o.get('r', 21); root = empty('pit')
    bm = bmesh.new(); addcyl(bm, Rr + 3, Rr + 3, .3, (0, 0, -.15), seg=64); flagstones(bm, Rr + .5, mi0=1)
    obj('floor', mesh(bm), [M('#6e6864', .95), M('#8d8780', .9), M('#7b756f', .9), M('#9a948c', .9)], root)
    q = random.Random(1); bm = bmesh.new(); rows = 8; Hh = o.get('h', 14); n = int(2 * math.pi * Rr / 2.3)
    for j in range(rows):
        h = Hh / rows
        for i in range(n):
            a = (i + .5 * (j % 2)) / n * 6.2832; w = 2 * math.pi * Rr / n - .14
            addbox(bm, (w, 1.8, h - .14), (math.cos(a) * Rr, math.sin(a) * Rr, j * h + h / 2), (0, 0, a + 1.5708), mi=q.randrange(3), bev=.07)
    for i in range(int(n * 1.3)):  # upper tiers
        a = i / (n * 1.3) * 6.2832
        if o.get('balcony', True) and abs(math.degrees(a) - 90) < 22: continue
        addbox(bm, (2.4, 3, 3), (math.cos(a) * (Rr + 4), math.sin(a) * (Rr + 4), Hh + 1.5 + 2 * (i % 2)), (0, 0, a + 1.5708), mi=q.randrange(3), bev=.1)
    obj('wall', mesh(bm), [M('#a4543a', .9), M('#8f472f', .9), M('#b8674a', .9)], root)
    bm = bmesh.new()  # stairs climbing the wall
    for k in range(22):
        a = R(110 + k * 4.2); addbox(bm, (2.2, 2.4, .5), (math.cos(a) * (Rr - 1.9), math.sin(a) * (Rr - 1.9), .25 + k * Hh / 22), (0, 0, a + 1.5708), bev=.05)
    obj('stairs', mesh(bm), M('#8a8078', .9), root)
    bm = bmesh.new()
    for i in range(o.get('chains', 26)):
        a = q.uniform(0, 6.283); r2 = q.uniform(.3, .95) * Rr; p0 = (math.cos(a) * Rr * .97, math.sin(a) * Rr * .97, Hh); p1 = (math.cos(a + q.uniform(-.4, .4)) * r2, math.sin(a + q.uniform(-.4, .4)) * r2, 0.1)
        chain_bm(bm, p0, p1, sag=q.uniform(.5, 2.5))
    obj('chains', mesh(bm), M('#2b2a2f', .45, metal=.7), root)
    for i in range(6): a = R(i * 60 + 30); torch(root, (math.cos(a) * (Rr - 1.1), math.sin(a) * (Rr - 1.1), 4.6))
    bm = bmesh.new(); addbox(bm, (2.6, 2.4, 1.6), (0, 0, .8), bev=.12); obj('seat', mesh(bm), M('#9a8f84', .9), empty('seatE', root, o.get('seat', (0, 4, 0))))
    q2 = random.Random(9); bm = bmesh.new()
    for i in range(14): a = q2.uniform(0, 6.283); r2 = q2.uniform(.6, .9) * Rr; s = q2.uniform(.6, 1.6); addbox(bm, (s * 1.3, s, s * .9), (math.cos(a) * r2, math.sin(a) * r2, s * .4), (0, 0, a), bev=.15)
    obj('rocks', mesh(bm), M('#2a2628', .8), root)
    stars(); moon(); sky(st)
def set_throne(st, o):
    root = empty('hall'); bm = bmesh.new(); flagstones(bm, 0, 2.4, 4, 1, square=30)
    obj('floor', mesh(bm), [M('#2c2730', .6), M('#38323c', .6), M('#24202a', .6), M('#3e3744', .6)], root)
    bm = bmesh.new()
    for y in range(-4, 9):
        for x in (-9, 9): addbox(bm, (2.2, 2.2, 22), (x, y * 4.5, 11), bev=.1); addbox(bm, (3, 3, 1), (x, y * 4.5, .5), mi=1, bev=.1); addbox(bm, (3, 3, 1), (x, y * 4.5, 21.5), mi=1, bev=.1)
    addbox(bm, (60, 2, 40), (0, 38, 20), mi=2); obj('pillars', mesh(bm), [M('#4a3f4c', .8), M('#c29a3a', .4, metal=.7), M('#231d26', .9)], root)
    th = empty('throneE', root, (0, 26, 0)); bm = bmesh.new()
    for k in range(4): addbox(bm, (16 - k * 2.6, 9 - k * 1.2, .8), (0, 0, .4 + k * .8), mi=0, bev=.08)
    addbox(bm, (9, 6, 2.2), (0, .6, 4.3), mi=1, bev=.15); addbox(bm, (9, 1.6, 14), (0, 3.2, 10), mi=1, bev=.2); addbox(bm, (7, .4, 11), (0, 2.4, 10.5), mi=2, bev=.1)
    for x in (-1, 1): addbox(bm, (1.4, 6, 2.2), (x * 4.6, .4, 6.2), mi=1, bev=.15); addsph(bm, 1.1, (x * 4.6, 3.2, 17.6), mi=3)
    obj('throne', mesh(bm), [M('#2e2630', .7), M('#5a1a1e', .6), M('#9e1d24', .85), M('#d8a83a', .3, metal=.8)], th)
    car = empty('carpet', root); box('cp', (6, 40, .06), (0, 2, .2), M('#8e141c', .9), car, .01)
    for x in (-1, 1):
        b = empty('braz', root, (x * 6, 18, 0)); bm = bmesh.new(); addcyl(bm, .35, .35, 3, (0, 0, 1.5), seg=10); addcyl(bm, 1.3, .8, .9, (0, 0, 3.3), seg=16, mi=1)
        obj('bz', mesh(bm), [M('#2a2a2e', .5, metal=.6), M('#3a3036', .5, metal=.6)], b); torch(b, (0, 0, 3.4), energy=900)
        for y in range(0, 4): box('ban', (2.4, .1, 7), (x * 9, y * 9, 14), M('#7a1018', .8), root, .02)
    l = bpy.data.lights.new('hallfill', 'AREA'); l.size = 30; l.energy = 9000; l.color = lin('#8a6aff')[:3]; lo = bpy.data.objects.new('hf', l); bpy.context.scene.collection.objects.link(lo); lo.location = (0, 0, 30)
    sky(st, ('#1a1024', '#140d1e', '#0b0812'), .3)
def set_village(st, o):
    st.V = Village(o.get('seed', 3))
def set_forest(st, o):
    q = random.Random(o.get('seed', 6)); root = empty('forest'); bm = bmesh.new(); addbox(bm, (300, 300, .4), (0, 0, -.2)); obj('gr', mesh(bm), M(o.get('ground', '#2f4a2a'), .95), root)
    bm = bmesh.new(); bm2 = bmesh.new()
    for i in range(140):
        x, y = q.uniform(-45, 45), q.uniform(-8, 80)
        if abs(x) < 6 and y < 22: continue
        s = q.uniform(.8, 1.8); addbox(bm, (.9 * s, .9 * s, 6 * s), (x, y, 3 * s), bev=.05)
        for k in range(3): w = (4.2 - k * 1.2) * s; addbox(bm2, (w, w, 1.8 * s), (x, y, (5 + k * 1.6) * s), (0, 0, R(q.uniform(0, 90))), mi=q.randrange(3), bev=.15)
    obj('trunks', mesh(bm), M('#4a3022', .9), root); obj('leaves', mesh(bm2), [M('#1f4a2c', .85), M('#285a34', .85), M('#18402a', .85)], root)
    stars(); moon(); sky(st, ('#3a4a6a', '#1c2648', '#080c20'), .6)
def set_cliff(st, o):
    q = random.Random(7); root = empty('cliff'); bm = bmesh.new()
    for i in range(70):
        x, y = q.uniform(-30, 30), q.uniform(-10, 60); s = q.uniform(2, 7) * (1 + y / 60)
        if abs(x) < 7 and y < 18: continue
        addbox(bm, (s * 1.4, s, s * q.uniform(.6, 2.4)), (x, y, 0), (0, 0, R(q.uniform(0, 90))), mi=q.randrange(2), bev=.3)
    addbox(bm, (80, 80, .6), (0, 20, -.3), mi=2); obj('rocks', mesh(bm), [M('#4a4148', .9), M('#5b5058', .9), M('#3a3338', .95)], root)
    stars(); moon((20, 140, 50), 14); sky(st)
def set_cell(st, o):
    root = empty('cell'); q = random.Random(3); bm = bmesh.new()
    for x in range(-4, 5):
        for z in range(0, 6):
            addbox(bm, (1.9, .9, .9), (x * 2 + (z % 2), 6, z * 1 + .5), mi=q.randrange(3), bev=.06)
            addbox(bm, (.9, 1.9, .9), (-8.5, x * 2 + (z % 2), z * 1 + .5), mi=q.randrange(3), bev=.06); addbox(bm, (.9, 1.9, .9), (8.5, x * 2 + (z % 2), z * 1 + .5), mi=q.randrange(3), bev=.06)
    flagstones(bm, 0, 1.6, 8, 0, square=9); obj('walls', mesh(bm), [M('#5a5450', .9), M('#6a625c', .9), M('#4c4744', .9)], root)
    bm = bmesh.new()
    for x in range(-2, 3): addbox(bm, (.14, .14, 2), (x * .5, 5.5, 4), bev=.02)
    obj('bars', mesh(bm), M('#2a2a2e', .4, metal=.7), root)
    l = bpy.data.lights.new('moonbeam', 'SPOT'); l.energy = 6000; l.spot_size = R(30); l.color = lin('#a9c4ff')[:3]; lo = bpy.data.objects.new('mb', l); bpy.context.scene.collection.objects.link(lo); lo.location = (0, 9, 6); lo.rotation_euler = (R(-60), 0, R(180))
    torch(root, (6.5, 5.2, 3.2), energy=180); sky(st, ('#0e0c14', '#0b0a10', '#060508'), .2)
def set_battle(st, o):
    root = empty('battle'); bm = bmesh.new(); addbox(bm, (400, 400, .4), (0, 0, -.2)); obj('gr', mesh(bm), M(o.get('ground', '#6a564c'), .95), root)
    q = random.Random(4); bm = bmesh.new()
    for i in range(60): x, y = q.uniform(-90, 90), q.uniform(40, 160); s = q.uniform(6, 22); addbox(bm, (s * 1.6, s, s * 1.6), (x, y, s * .5), (0, 0, R(q.uniform(0, 90))), bev=.4)
    obj('mount', mesh(bm), M('#3a2a30', .9), root)
    stars(); moon(); sky(st, ('#e8603a', '#5a2a5a', '#160d28'), .9)
    l = bpy.data.lights.new('bfill', 'SUN'); l.energy = 5; l.color = lin('#ffb08a')[:3]; lo = bpy.data.objects.new('bf', l); bpy.context.scene.collection.objects.link(lo); lo.rotation_euler = (R(70), 0, R(200))
SETS = {'pit': set_pit, 'throne': set_throne, 'village': set_village, 'forest': set_forest, 'cliff': set_cliff, 'cell': set_cell, 'battle': set_battle}

# ------------------------------------------------------------------ characters
POSES = {
 'stand': {}, 'idle': {'aL': (4, 6), 'aR': (4, 6)},
 'walk': {'lL': 22, 'lR': -22, 'aL': (-20, 6), 'aR': (20, 6)}, 'run': {'lL': 40, 'lR': -40, 'aL': (-45, 8), 'aR': (45, 8), 'lean': 12},
 'carry': {'aL': (75, 4, 12), 'aR': (75, 4, 12)}, 'kneel': {'lL': 88, 'lean': 6, 'head': (10, 0, 0)},
 'sit': {'lL': 88, 'lR': 88}, 'chained': {'aL': (10, 70), 'aR': (10, 70), 'head': (22, 0, 0)},
 'point': {'aR': (90, 0, 0)}, 'raise': {'aL': (170, 10), 'aR': (170, 10)}, 'shield': {'aL': (80, 0, 40), 'aR': (80, 0, 40)},
 'fight': {'aR': (130, 10), 'aL': (40, 30), 'lean': 10, 'lL': 15, 'lR': -15}, 'punch': {'aR': (90, 0, 0), 'aL': (30, 20), 'lean': 14},
 'fall': {'pitch': -35, 'aL': (120, 30), 'aR': (120, 30)}, 'lie': {'pitch': -90, 'aL': (170, 10), 'aR': (170, 10)},
 'facedown': {'pitch': 90, 'aL': (170, 10), 'aR': (170, 10)}, 'lifted': {'aL': (160, 10), 'aR': (160, 10), 'lL': 10, 'lR': -10},
 'hug': {'aL': (85, 0, 40), 'aR': (85, 0, 40), 'lean': 5}, 'sad': {'head': (25, 0, 0), 'aL': (4, 4), 'aR': (4, 4)},
 'lookup': {'head': (-30, 0, 0)}, 'bow': {'lean': 45, 'head': (15, 0, 0)}, 'cower': {'aL': (150, 0, 50), 'aR': (150, 0, 50), 'lean': 20},
 'reach': {'aR': (100, 0, 0), 'lean': 15}, 'throw': {'aR': (165, 10), 'lean': -8}, 'armsout': {'aL': (0, 85), 'aR': (0, 85)},
}
PKEYS = ('lean', 'side', 'aL', 'aR', 'lL', 'lR', 'head', 'sq', 'pitch', 'ry')
def headbox(c): return c.head
def strip_hair(c):
    for o in list(c.head.children):
        if o.name.split('.')[0] in ('hat', 'wang', 'hair', 'beard', 'uhair'): bpy.data.objects.remove(o)
def make_char(name, sp):
    base = sp.get('base', 'v1'); c = Char(base, sp.get('jacket', '#3a3440'), sp.get('pants', '#2a2430'), sp.get('clasp', '#d8c8a0'), sp.get('scale', 1.0), sp.get('hair', '#17120f'))
    c.name = name; ex = set(sp.get('extra', [])); H = sp.get('hair', '#17120f'); hd = c.head
    if sp.get('skin'):
        m = M(sp['skin'], .6)
        for o in kids(c.root):
            if o.type == 'MESH' and o.name.split('.')[0] in ('hd', 'hand'): o.data.materials.clear(); o.data.materials.append(m)
    style = sp.get('hairstyle')
    if style:
        strip_hair(c); bm = bmesh.new()
        if style in ('short', 'long', 'spiky', 'bun'):
            addbox(bm, (1.64, 1.44, .36), (0, .03, 1.34), bev=.1); addbox(bm, (1.62, .32, .9 if style != 'long' else 2.9), (0, .6, .9 if style != 'long' else -.1), bev=.08)
            for x in (-1, 1): addbox(bm, (.16, .8, .7 if style != 'long' else 2.4), (x * .78, .24, .95 if style != 'long' else .1), bev=.05)
            addbox(bm, (1.5, .14, .32), (0, -.66, 1.24), bev=.05)
        if style == 'spiky':
            for i, (x, y, a) in enumerate(((-.5, -.1, -20), (0, -.2, 0), (.5, -.1, 20), (-.3, .4, -10), (.3, .4, 12))): addbox(bm, (.5, .5, .7), (x, y, 1.6), (R(-15), R(a), 0), bev=.08)
        if style == 'bun': addbox(bm, (.8, .8, .55), (0, .1, 1.78), bev=.18)
        if style != 'bald': obj('hair', mesh(bm), M(H, .55), hd)
    if 'demonface' in ex or 'mask' in ex:
        for p in c.faces.values(): p.hide_render = True
        c.faces = {}; c.expr = lambda e: None
    if 'demonface' in ex:
        bm = bmesh.new(); addbox(bm, (1.3, .1, .26), (0, -.68, .98), bev=.03); addbox(bm, (.9, .08, .2), (0, -.68, .36), mi=1, bev=.03)
        for x in (-.32, -.12, .12, .32): addbox(bm, (.1, .1, .22), (x, -.71, .3 if abs(x) < .2 else .26), mi=2, bev=.02)
        obj('df', mesh(bm), [M(sp.get('skin', '#5a1418'), .5), M('#120808', .9), M('#f4ecd8', .4)], hd)
        bm = bmesh.new(); [addbox(bm, (.34, .06, .14), (x * .34, -.71, .78), bev=.02) for x in (-1, 1)]; obj('eyes', mesh(bm), M(sp.get('eyes', '#ff3a1a'), .4, emit=9), hd)
    elif sp.get('eyes') and 'mask' not in ex:
        bm = bmesh.new(); [addbox(bm, (.3, .06, .12), (x * .33, -.72, .8), bev=.02) for x in (-1, 1)]; obj('eyes', mesh(bm), M(sp['eyes'], .4, emit=9), hd)
    if 'horns' in ex:
        bm = bmesh.new()
        for x in (-1, 1):
            for k in range(5): r = .26 - k * .045; addbox(bm, (r * 2, r * 2, .34), (x * (.58 + k * .12), 0, 1.4 + k * .3), (0, R(-x * (20 + k * 9)), 0), bev=.04)
        obj('horns', mesh(bm), M(sp.get('horn', '#e8dcc0'), .5), hd)
    if 'mask' in ex:
        bm = bmesh.new(); addbox(bm, (1.66, 1.46, 1.5), (0, 0, .7), bev=.1)
        for z in (.25, .7, 1.15): addbox(bm, (1.72, 1.52, .14), (0, 0, z), mi=1, bev=.03)
        for x in (-.4, .4): addbox(bm, (.5, .06, .1), (x, -.75, .82), mi=2)
        if 'helmhorns' in ex:
            for x in (-1, 1):
                for k in range(6): r = .24 - k * .035; addbox(bm, (r * 2, r * 2, .36), (x * (.75 + k * .16), 0, 1.25 + k * .3), (0, R(-x * (35 + k * 10)), 0), mi=1, bev=.03)
        obj('mask', mesh(bm), [M('#3c3a3e', .45, metal=.7), M('#2a282c', .4, metal=.8), M(sp.get('eyes', '#050505'), .9, emit=9 if sp.get('eyes') else 0)], hd)
    for sd in ('L', 'R'):
        if f'wrap{sd}' in ex:
            bm = bmesh.new(); [addbox(bm, (1.04, 1.04, .2), (0, 0, -.15 - k * .27), (0, 0, R(4 * (k % 2) - 2)), bev=.03) for k in range(6)]; addbox(bm, (.92, .92, .55), (0, 0, -1.5), bev=.09)
            obj('wrap', mesh(bm), M('#e6dcc6', .9), c.arm[sd])
        if 'cuffs' in ex: bm = bmesh.new(); addbox(bm, (1.08, 1.08, .26), (0, 0, -1.22), bev=.03); obj('cuff', mesh(bm), M('#3a383c', .45, metal=.7), c.arm[sd])
    if 'armor' in ex:
        A = M(sp.get('armorcol', '#3a3540'), .4, metal=.7)
        for sd in ('L', 'R'): bm = bmesh.new(); addbox(bm, (1.3, 1.3, .5), (0, 0, .1), bev=.1); addbox(bm, (.3, .3, .5), (0, 0, .5), bev=.05); obj('pad', mesh(bm), A, c.arm[sd])
        bm = bmesh.new(); addbox(bm, (2.14, .22, 1.7), (0, -.56, 1.1), bev=.06); addbox(bm, (2.2, 1.14, .3), (0, 0, .3), bev=.05); obj('plate', mesh(bm), A, c.body)
    if 'cape' in ex: box('cape', (2.3, .12, 3.7), (0, .62, .2), M(sp.get('capecol', '#6a0f16'), .85), c.body, .03)
    if 'robe' in ex: box('robe', (2.12, 1.12, 1.9), (0, 0, 1.0), M(sp.get('jacket', '#3a3440'), .75), c.root, .06)
    if 'crown' in ex:
        bm = bmesh.new()
        for x, y, w, d in ((0, -.76, 1.74, .14), (0, .76, 1.74, .14), (-.82, 0, .14, 1.5), (.82, 0, .14, 1.5)): addbox(bm, (w, d, .4), (x, y, 1.55), bev=.03)
        for x in (-.7, 0, .7): addbox(bm, (.22, .14, .4), (x, -.76, 1.9), (0, R(45), 0), bev=.03)
        obj('crown', mesh(bm), M('#ffc32b', .3, metal=.6, emit=.1), hd)
    if 'bell' in ex:
        bm = bmesh.new(); addbox(bm, (1.5, 1.08, .1), (0, 0, 2.02)); addcyl(bm, .2, .27, .34, (0, -.66, 1.62), mi=1, seg=14); addsph(bm, .07, (0, -.66, 1.43), mi=1, u=8, v=6)
        obj('bell', mesh(bm), [M('#7a3a1e', .8), M('#ffc32b', .25, metal=.8, emit=.15)], c.body)
    if 'aura' in ex:
        l = bpy.data.lights.new('aura', 'POINT'); l.energy = 600 * c.scale; l.color = lin(sp.get('eyes', '#c050ff'))[:3]; l.shadow_soft_size = 2
        lo = bpy.data.objects.new('aura', l); bpy.context.scene.collection.objects.link(lo); lo.parent = c.body; lo.location = (0, -4, 3)
    if 'onearm' in ex: show(c.arm['L'], False)
    c.spec = sp; c.vis(False); return c

def resolve_pose(c, e):
    kw = dict(POSES.get(e.get('pose', 'idle'), {})); kw.update(e.get('p', {})); s = c.scale
    x, y, z = e.get('x', 0), e.get('y', 0), e.get('z', 0); pz = e.get('pose', '')
    if pz == 'sit': z = z - 1.98 * s + .05
    if pz == 'kneel': z = z - 1.0 * s
    if pz in ('lie', 'facedown'): z = z + .52 * s
    kw.setdefault('ry', e.get('ry', 0)); kw['x'], kw['y'], kw['z'] = x, y, z
    return kw
def apply_pose(c, kw):
    k = dict(kw); c.pose(**{a: k[a] for a in k if a in ('x', 'y', 'z', 'ry', 'lean', 'side', 'aL', 'aR', 'lL', 'lR', 'head', 'sq', 'crouch', 'pitch')})
    if 'onearm' in c.spec.get('extra', []): show(c.arm['L'], False)
def headpos(c):
    bpy.context.view_layer.update(); return c.head.matrix_world @ Vector((0, 0, .7))

# ------------------------------------------------------------------ props
PROPS = {}
def make_prop(kind, key, sp):
    e = empty(key); bm = bmesh.new()
    if kind == 'tray':
        addbox(bm, (1.8, 1.2, .1), (0, 0, 0), bev=.03); addcyl(bm, .36, .28, .3, (-.4, 0, .2), mi=1, seg=16); addcyl(bm, .2, .18, .36, (.45, .1, .23), mi=1, seg=12); addsph(bm, .28, (-.4, 0, .36), (1, 1, .5), mi=2)
        obj('t', mesh(bm), [M('#7a4a28', .8), M('#d8d2c4', .4), M('#f4f0e0', .7)], e)
    elif kind == 'sword':
        addbox(bm, (.16, .06, 3.2), (0, 0, 1.9), bev=.02); addbox(bm, (.9, .2, .16), (0, 0, .28), mi=1, bev=.03); addbox(bm, (.18, .18, .6), (0, 0, -.05), mi=2, bev=.03)
        obj('s', mesh(bm), [M(sp.get('col', '#d8dde4'), .25, metal=.9, emit=sp.get('glow', 0)), M('#c29a3a', .3, metal=.8), M('#3a2416', .8)], e)
    elif kind == 'lantern':
        addcyl(bm, .5, .5, .9, (0, 0, 0), seg=16); addcyl(bm, .3, .3, .12, (0, 0, .5), mi=1, seg=12); obj('l', mesh(bm), [M('#e8302a', .6, emit=4), M('#2a2a2e', .4)], e)
        l = bpy.data.lights.new('ll', 'POINT'); l.energy = 120; l.color = lin('#ffb070')[:3]; lo = bpy.data.objects.new('ll', l); bpy.context.scene.collection.objects.link(lo); lo.parent = e
    elif kind in ('box', 'chest'):
        addbox(bm, (1.6, 1.1, 1.0), (0, 0, .5), bev=.06); addbox(bm, (1.66, 1.16, .16), (0, 0, .9), mi=1, bev=.03); addbox(bm, (.26, .1, .3), (0, -.58, .7), mi=1)
        obj('b', mesh(bm), [M('#6a3a1e', .8), M('#c29a3a', .3, metal=.8)], e)
    elif kind == 'key': addbox(bm, (.5, .1, .5), (0, 0, .25), bev=.08); addbox(bm, (1.1, .1, .14), (.75, 0, .25)); addbox(bm, (.14, .1, .3), (1.2, 0, .1)); obj('k', mesh(bm), M('#ffc32b', .3, metal=.7, emit=.5), e)
    elif kind == 'scroll': addcyl(bm, .22, .22, 1.4, (0, 0, 0), seg=12, rot=(0, R(90), 0)); obj('sc', mesh(bm), M('#e8d8b0', .8), e)
    elif kind == 'bowl': addcyl(bm, .5, .32, .4, (0, 0, .2), seg=18); addsph(bm, .4, (0, 0, .38), (1, 1, .35), mi=1); obj('bw', mesh(bm), [M('#d8d2c4', .4), M('#f4f0e0', .7)], e)
    elif kind == 'rock': addbox(bm, (1.4, 1.1, 1.0), (0, 0, .5), bev=.25); obj('r', mesh(bm), M('#5a5450', .9), e)
    elif kind == 'egg': addsph(bm, .5, (0, 0, .6), (1, 1, 1.3), u=24, v=16); obj('eg', mesh(bm), M(sp.get('col', '#f0e6d0'), .4, emit=sp.get('glow', 0)), e)
    elif kind == 'orb': addsph(bm, .5, (0, 0, 0), u=24, v=16); obj('ob', mesh(bm), M(sp.get('col', '#b050ff'), .2, emit=sp.get('glow', 8)), e)
    elif kind == 'mask_item':
        addbox(bm, (1.66, 1.46, 1.5), (0, 0, .75), bev=.1); obj('mi', mesh(bm), M('#3c3a3e', .45, metal=.7), e)
    elif kind == 'throne':
        addbox(bm, (14, 10, 1.2), (0, 0, -.6), bev=.1); addbox(bm, (9, 6, 3.6), (0, 1, 1.8), mi=1, bev=.2); addbox(bm, (9, 1.8, 16), (0, 3.6, 8), mi=1, bev=.25)
        for x in (-1, 1): addbox(bm, (1.6, 6, 2.6), (x * 4.9, 1, 4.6), mi=1, bev=.15); addbox(bm, (1.4, 1.4, 3), (x * 4, 3.6, 17), (0, R(x * 20), 0), mi=2, bev=.1)
        obj('th', mesh(bm), [M('#3a3438', .8), M('#2a2228', .6, metal=.4), M('#d8a83a', .3, metal=.8)], e)
    elif kind == 'bellitem':
        addcyl(bm, .2, .27, .34, (0, 0, .17), seg=14); addbox(bm, (.05, .3, .3), (.06, -.17, .2), (0, 0, R(-25)), mi=1); obj('bi', mesh(bm), [M('#ffc32b', .3, metal=.8, emit=.1), M('#ff2a1a' if sp.get('glow') else '#2a1408', .9, emit=3 * sp.get('glow', 0))], e)
        if sp.get('glow'):
            l = bpy.data.lights.new('hg', 'POINT'); l.energy = 6 * sp['glow']; l.color = lin('#ff3a2a')[:3]; l.shadow_soft_size = .2; lo = bpy.data.objects.new('hg', l); bpy.context.scene.collection.objects.link(lo); lo.parent = e; lo.location = (.1, -.45, .25)
    elif kind == 'hook':
        addbox(bm, (.18, .18, 2.4), (0, 0, .9), mi=1, bev=.03); addbox(bm, (.14, .14, 1.0), (0, 0, 2.4), bev=.02); addbox(bm, (.14, .14, .8), (.3, 0, 2.95), (0, R(-50), 0), bev=.02); addbox(bm, (.14, .14, .5), (.55, 0, 2.6), (0, R(20), 0), bev=.02)
        obj('hk', mesh(bm), [M('#8a8c90', .35, metal=.9), M('#3a2416', .8)], e)
    elif kind == 'tally':
        q = random.Random(4)
        for g in range(sp.get('n', 70)):
            x0 = (g % 14) * 1.0 - 7 + q.uniform(-.1, .1); z0 = 1.2 + (g // 14) * 1.25 + q.uniform(-.08, .08)
            for k in range(4): addbox(bm, (.05, .05, .7), (x0 + k * .16, 0, z0), (0, R(q.uniform(-4, 4)), 0))
            addbox(bm, (.05, .05, .85), (x0 + .24, -.02, z0), (0, R(62), 0))
        obj('ty', mesh(bm), M('#f0e0c8', .9, emit=.6), e)
    elif kind == 'cage':
        for i in range(12): a = i * R(30); addbox(bm, (.14, .14, 5), (math.cos(a) * 2, math.sin(a) * 2, 2.5))
        addcyl(bm, 2.2, 2.2, .3, (0, 0, 5), seg=24); addcyl(bm, 2.2, 2.2, .3, (0, 0, .15), seg=24); obj('cg', mesh(bm), M('#2a2a2e', .4, metal=.7), e)
    elif kind == 'chainweb':  # many chains from a centre point out to a wall circle
        q = random.Random(sp.get('seed', 3)); n = sp.get('n', 40); r = sp.get('r', 12)
        for i in range(n):
            a = i / n * 6.283 + q.uniform(-.1, .1); chain_bm(bm, (q.uniform(-.4, .4), q.uniform(-.4, .4), q.uniform(1, 2.6)), (math.cos(a) * r, math.sin(a) * r, q.uniform(0, 9)), sag=q.uniform(.3, 1.6), th=1.2)
        obj('cw', mesh(bm), M('#2b2a2f', .45, metal=.7), e)
    elif kind == 'army':  # rows x cols soldiers, one shared mesh
        b2 = bmesh.new(); addbox(b2, (1.6, 1.0, 1.8), (0, 0, 2.0), bev=.08); addbox(b2, (1.2, 1.1, 1.1), (0, 0, 3.5), bev=.1); addbox(b2, (.6, .7, 1.7), (-.5, 0, .85), bev=.05); addbox(b2, (.6, .7, 1.7), (.5, 0, .85), bev=.05)
        addbox(b2, (.12, .12, 4.6), (1.05, -.2, 2.6), mi=1); [addbox(b2, (.22, .05, .1), (x * .26, -.56, 3.62), mi=2) for x in (-1, 1)]
        if sp.get('horns', True): [addbox(b2, (.18, .18, .6), (x * .45, 0, 4.25), (0, R(-x * 25), 0), mi=1) for x in (-1, 1)]
        me = mesh(b2, 'soldier'); mats = [M(sp.get('col', '#7a2026'), .8), M('#1a1416', .6), M(sp.get('eyes', '#ff3a1a'), .4, emit=8)]
        q = random.Random(2); rows, cols, d = sp.get('rows', 12), sp.get('cols', 30), sp.get('sp', 2.4)
        for i in range(rows):
            for j in range(cols):
                o = obj('sd', me, mats, e, ((j - cols / 2) * d + q.uniform(-.5, .5), i * d + q.uniform(-.5, .5), 0), (0, 0, R(q.uniform(-12, 12) + sp.get('face', 0))))
                s = sp.get('size', 1.0) * q.uniform(.9, 1.1); o.scale = (s, s, s); o['rz0'] = o.rotation_euler.z - R(sp.get('face', 0))
    elif kind == 'embers':
        q = random.Random(5)
        for i in range(sp.get('n', 160)): addbox(bm, (.07, .07, .07), (q.uniform(-14, 14), q.uniform(-6, 20), q.uniform(0, 12)))
        obj('em', mesh(bm), M(sp.get('col', '#ff8a2a'), .5, emit=14), e)
    elif kind == 'fire':
        for i in range(9): addsph(bm, .5 - i * .03, (random.Random(i).uniform(-.4, .4), random.Random(i + 3).uniform(-.4, .4), .3 + i * .18), (1, 1, 1.4), u=10, v=8)
        obj('f', mesh(bm), M('#ff8a2a', .5, emit=16), e); l = bpy.data.lights.new('fl', 'POINT'); l.energy = 700; l.color = lin('#ff9a4a')[:3]; lo = bpy.data.objects.new('fl', l); bpy.context.scene.collection.objects.link(lo); lo.parent = e; lo.location = (0, 0, 1.4)
    else: raise SystemExit(f'unknown prop {kind}')
    e.hide_render = True; return e
def prop_key(p): return p['p'] + ':' + json.dumps({k: v for k, v in p.items() if k in ('col', 'glow', 'n', 'r', 'seed', 'rows', 'cols', 'sp', 'face', 'size', 'eyes', 'horns')}, sort_keys=True)
def set_vis_tree(o, v):
    o.hide_render = not v
    for k in o.children_recursive: k.hide_render = not v

# ------------------------------------------------------------------ camera
SHOTS = {'ots': (2.9, .05, 35), 'wide': (6.0, .35, 26), 'med': (2.9, .05, 35), 'close': (1.25, 0, 50), 'xclose': (.75, 0, 70), 'low': (2.2, -.9, 22), 'high': (2.6, 2.0, 28), 'top': (.2, 4.5, 24)}
def resolve_cam(cam, chars):
    if 'pos' in cam: return Vector(cam['pos']), Vector(cam['look']), cam.get('lens', 32)
    on = cam.get('on'); tgt = headpos(chars[on]) if isinstance(on, str) else Vector(on or (0, 0, 2)); s = chars[on].scale if isinstance(on, str) else 1
    Hh = 4.05 * s + 1.4 * s; d0, h0, lens = SHOTS[cam.get('shot', 'med')]
    if cam.get('shot') == 'ots' or 'from' in cam:
        f = headpos(chars[cam['from']]); dv = (tgt - f); dv.z = 0; dv.normalize(); side = Vector((-dv.y, dv.x, 0)) * cam.get('side', 1.4) * chars[cam['from']].scale
        pos = f - dv * 2.2 * chars[cam['from']].scale + side + Vector((0, 0, .5 * chars[cam['from']].scale)); return pos, tgt + Vector((0, 0, cam.get('dz', 0))), cam.get('lens', 35)
    d = cam.get('dist', d0 * Hh) * cam.get('zoom', 1); h = cam.get('h', h0 * Hh) * cam.get('zoom', 1); az = R(cam.get('az', 0))
    tgt = tgt + Vector((cam.get('dx', 0), 0, cam.get('dz', 0)))
    if cam.get('shot') == 'low': pos = tgt + Vector((math.sin(az) * d, -math.cos(az) * d, 0)); pos.z = cam.get('z', .7)
    else: pos = tgt + Vector((math.sin(az) * d, -math.cos(az) * d, h))
    return pos, tgt, cam.get('lens', lens)

# ------------------------------------------------------------------ render a group of shots that share a set
LIGHT = {'night': 'night', 'dusk': 'dusk', 'day': 'day', 'morning': 'morning', 'fire': 'night', 'dark': 'night'}
def build(set_name, setopt, cast_names):
    reset(); _M.clear()
    import kit
    kit.IMG.clear(); kit._M.clear(); kit.FONT.clear()
    st = Stage(); st.V = None
    SETS[set_name](st, setopt or {})
    st.cam.data.sensor_fit = 'HORIZONTAL'; st.cam.data.sensor_width = 36
    chars = {n: make_char(n, ST['cast'][n]) for n in cast_names}
    return st, chars
def stage_shot(st, chars, s, k=None, t=0.):
    """pose everything for shot s; k=None for a still, else 0..1 through its anim"""
    an = s.get('anim') or {}; to = an.get('to', {})
    mode = s.get('light', 'night'); st.light(LIGHT[mode], st.V)
    if s['set'] in ('pit', 'battle', 'forest', 'cliff'): sky(st, {'pit': ('#e0703f', '#4a2a6a', '#110b26'), 'battle': ('#e8603a', '#5a2a5a', '#160d28'), 'forest': ('#3a4a6a', '#1c2648', '#080c20'), 'cliff': ('#e0703f', '#4a2a6a', '#110b26')}[s['set']], .8 if mode != 'day' else 1.2)
    if mode == 'fire':
        for o in st.pts: o.data.energy = 1600; o.data.color = lin('#ff7a2a')[:3]
    if mode == 'dark': st.sun.data.energy = .3
    if st.V:
        for h in st.V.houses + st.V.lines + st.V.lanterns: show(h, True)
    for c in chars.values(): c.vis(False)
    for e in sorted(s.get('cast', []), key=lambda e: 'held_by' in e):
        c = chars[e['c']]; c.vis(True); c.scale = e.get('scale', c.spec.get('scale', 1.0)); kw = resolve_pose(c, e)
        if k is not None and e['c'] in to.get('cast', {}):
            e2 = dict(e); e2.update(to['cast'][e['c']]); kw2 = resolve_pose(c, e2); kw = {a: lerp(kw.get(a, 0 if a not in ('aL', 'aR', 'head') else (0, 0, 0)), kw2.get(a, kw.get(a, 0)), ease(k)) if a in kw2 or a in kw else kw[a] for a in set(kw) | set(kw2)}
            if 'face' in to['cast'][e['c']] and k > .5: e = dict(e, face=to['cast'][e['c']]['face'])
        moving = e.get('pose') in ('walk', 'run') and 'held_by' not in e and e['c'] not in to.get('cast', {})
        if k is not None and ((an.get('walk') and e['c'] in an.get('walk')) or (an.get('auto') and moving)):
            fast = e.get('pose') == 'run'; w = math.sin(t * 6.283 * (2.2 if fast else 1.4)); A = 40 if fast else 24
            kw['lL'] = A * w; kw['lR'] = -A * w; kw['aL'] = (-A * w, 8 if fast else 6); kw['aR'] = (A * w, 8 if fast else 6)
            if an.get('auto') and moving:
                sp_ = (3.2 if fast else 1.5) * c.scale; x0, y0 = e.get('x', 0), e.get('y', 0); rr = math.hypot(x0, y0)
                if s['set'] == 'pit' and abs(rr - 19.1) < .6 and e.get('z', 0) > .3:  # on the wall stairs: follow them
                    ang = math.degrees(math.atan2(y0, x0)) % 360; up = abs(((e.get('ry', 0) - ang + 180) % 360) - 180) > 90
                    ang2 = ang + (1 if up else -1) * math.degrees(sp_ * t / 19.1); ang2 = min(max(ang2, 110), 110 + 4.2 * 21.5)
                    kw['x'], kw['y'] = math.cos(math.radians(ang2)) * 19.1, math.sin(math.radians(ang2)) * 19.1
                    kw['z'] = .5 + (ang2 - 110) / 4.2 * 14 / 22; kw['ry'] = ang2 + (180 if up else 0)
                else:
                    ry_ = math.radians(e.get('ry', 0)); kw['x'] = x0 + math.sin(ry_) * sp_ * t; kw['y'] = y0 - math.cos(ry_) * sp_ * t
        elif k is not None and an.get('auto') and 'held_by' not in e and e['c'] not in to.get('cast', {}):
            br = math.sin(t * 2.1 + zlib.crc32(e["c"].encode()) % 7) * 3; hd = tuple(kw.get('head', (0, 0, 0))) + (0, 0, 0)
            kw['head'] = (hd[0] + br * .6, hd[1] + 7 * (ease(k) - .5) * (1 if zlib.crc32((s["id"] + e["c"]).encode()) % 2 else -1), hd[2])
            for side in ('aL', 'aR'):
                a0 = tuple(kw.get(side, (0, 0, 0))) + (0, 0, 0); kw[side] = (a0[0] + br, a0[1], a0[2])
        if 'held_by' in e:
            bpy.context.view_layer.update(); hp = chars[e['held_by']].arm['R'].matrix_world @ Vector((0, -.2, -1.75))
            kw['x'], kw['y'], kw['z'] = hp.x, hp.y + .7 * c.scale, hp.z - 3.9 * c.scale
        apply_pose(c, kw)
        f = e.get('face', 'flat')
        if k is not None and e['c'] in an.get('blink', []) and any(abs(k - b) < .025 for b in an.get('blinks', [.45])): f = 'blink'
        if k is not None and an.get('auto'):
            D = s.get('_dur', 4); tb = .4 + (zlib.crc32((s["id"] + e["c"]).encode()) % 100) / 100 * max(.1, D - 1.0)
            if abs(t - tb) < .07 and f in ('flat', 'smile', 'sad', 'talk', 'happy', 'angry', 'brave', 'sly'): f = 'blink'
            sp2 = SPEAKER.get(LINE_SP.get(s.get('at'), 'n'))
            if sp2 == e['c'] and t < LINE_DUR.get(s.get('at'), 0) and f != 'blink': f = 'talk' if int(t * 8) % 2 == 0 else 'flat'
        c.expr(f if f in c.faces else 'flat')
    for p in PROPS.values(): set_vis_tree(p, False)
    for p in s.get('props', []):
        key = prop_key(p)
        if key not in PROPS: PROPS[key] = make_prop(p['p'], key, p)
        o = PROPS[key]; set_vis_tree(o, True); sc = p.get('s', 1)
        if 'on' in p:
            bpy.context.view_layer.update(); arm = chars[p['on']].arm[p.get('hand', 'R')]
            o.matrix_world = arm.matrix_world @ Matrix.Translation((0, -.1, -1.75)) @ Euler(tuple(R(a) for a in p.get('rot', (90, 0, 0)))).to_matrix().to_4x4() @ Matrix.Scale(sc, 4)
        else:
            pp = dict(p)
            if k is not None and 'props' in to:
                for q in to['props']:
                    if q.get('p') == p['p']: pp.update({a: lerp(p.get(a, 0), q[a], ease(k)) for a in ('x', 'y', 'z', 'rz', 's') if a in q})
            if p['p'] == 'army' and k is not None and 'props' in to:
                for q in to['props']:
                    if q.get('p') == 'army' and 'face' in q:
                        fz = lerp(p.get('face', 0), q['face'], ease(min(1, max(0, (k - .1) / .8))))
                        for i2, sd in enumerate(o.children):
                            kk2 = ease(min(1, max(0, (k - .05 - (i2 % 17) * .02) / .6))); sd.rotation_euler.z = sd['rz0'] + R(lerp(p.get('face', 0), q['face'], kk2))
            o.location = (pp.get('x', 0), pp.get('y', 0), pp.get('z', 0)); o.rotation_euler = (R(pp.get('rx', 0)), R(pp.get('ry', 0)), R(pp.get('rz', 0))); o.scale = (pp.get('s', 1),) * 3
    pos, tgt, lens = bound(s, *resolve_cam(s['cam'], chars))
    if 'pos' not in s['cam'] and s['set'] in ('pit', 'cell', 'throne'):
        p0, t0, l0 = resolve_cam(s['cam'], chars); want = (p0 - t0).length
        if (pos - tgt).length < .6 * want:
            best = (pos - tgt).length, s['cam'].get('az', 0)
            for da in (25, -25, 50, -50, 80, -80, 115, -115, 150, -150, 180):
                c2 = dict(s['cam']); c2['az'] = c2.get('az', 0) + da; q = bound(s, *resolve_cam(c2, chars)); dd = (q[0] - q[1]).length
                if dd > best[0] + .01: best = dd, c2['az']
                if dd >= .85 * want: break
            s['cam'] = dict(s['cam'], az=best[1]); pos, tgt, lens = bound(s, *resolve_cam(s['cam'], chars))
    if k is not None and 'cam' in to:
        c2 = dict(s['cam']); c2.update(to['cam']); p2, t2, l2 = bound(s, *resolve_cam(c2, chars)); kk = ease(k); pos, tgt, lens = pos.lerp(p2, kk), tgt.lerp(t2, kk), lerp(lens, l2, kk)
    if k is not None and an.get('shake'):
        a = an['shake'] * max(0, 1 - k * 1.5); pos = pos + Vector((a * noise.noise(Vector((t * 9, 0, 0))), 0, a * noise.noise(Vector((0, t * 9, 4)))))
    st.look(tuple(pos), tuple(tgt), lens, s['cam'].get('roll', 0))
    kl = s.get('key')
    if kl: st.fill(tuple(kl.get('pos', (pos.x - 4, pos.y, pos.z + 6))), tuple(tgt), kl.get('e', 600), 8, kl.get('col', '#ffd8b0'))

def inside(s, p):
    o = s.get('setopt', {})
    if s['set'] == 'pit': return math.hypot(p.x, p.y) < o.get('r', 21) - 1.6 and p.z < o.get('h', 14) + 10
    if s['set'] == 'cell': return abs(p.x) < 7.6 and -9 < p.y < 5.2 and p.z < 5.6
    if s['set'] == 'throne': return abs(p.x) < 7.6 and p.y < 36 and p.z < 21
    return True
def bound(s, pos, tgt, lens):
    if inside(s, pos) or not inside(s, tgt): return pos, tgt, lens
    lo, hi = 0., 1.
    for _ in range(25):
        m = (lo + hi) / 2
        if inside(s, tgt.lerp(pos, m)): lo = m
        else: hi = m
    p2 = tgt.lerp(pos, lo * .98); f = (p2 - tgt).length / max(1e-3, (pos - tgt).length)
    return p2, tgt, max(12, lens * f)
def groups(shots):
    out = []
    for s in shots:
        key = (s['set'], json.dumps(s.get('setopt', {}), sort_keys=True))
        if out and out[-1][0] == key: out[-1][1].append(s)
        else: out.append((key, [s]))
    # merge non-adjacent groups with the same set so each set is built once
    merged = {}
    for key, ss in out: merged.setdefault(key, []).extend(ss)
    return merged
def render_to(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

def main():
    shots = ST['shots']; times = {s['id']: (a, b) for s, a, b in shot_times(ST, TL)} if TL else {}
    if MODE == 'preview' and ARGS: shots = [s for s in shots if s['id'] in ARGS]
    if MODE == 'thumb': shots = [dict(ST['thumb'], id='thumb')] if ST.get('thumb') and not ARGS else [s for s in shots if s['id'] == ARGS[0]]
    if MODE == 'anim': shots = [s for s in shots if s.get('anim') and (not ARGS or s['id'] in ARGS)]
    out = {'stills': 'stills', 'preview': 'preview', 'anim': 'anim', 'thumb': '.'}[MODE]; os.makedirs(f'{W}/{out}', exist_ok=True)
    for (sn, so), ss in groups(shots).items():
        todo = []
        for s in ss:
            if MODE == 'stills' and os.path.exists(f'{W}/stills/{s["id"]}.png'): continue
            if MODE == 'anim':
                n = max(1, round(min(s['anim'].get('dur', 99), times[s['id']][1] - times[s['id']][0]) * 30))
                if os.path.exists(f'{W}/anim/{s["id"]}/{n:04d}.png'): continue
            todo.append(s)
        if not todo: continue
        names = sorted({e['c'] for s in todo for e in s.get('cast', [])})
        PROPS.clear(); st, chars = build(sn, json.loads(so), names); t0 = time.time()
        if MODE == 'preview': setup(int(os.environ.get('SPP', 3)), 480, 270)
        elif MODE == 'stills': setup(int(os.environ.get('SPP', 10)), 1472, 828)
        elif MODE == 'thumb': setup(int(os.environ.get('SPP', 40)), int(os.environ.get('TW', 1280)), int(os.environ.get('TW', 1280)) * 9 // 16)
        else: setup(int(os.environ.get('SPP', 6)), int(os.environ.get('AW', 1280)), int(os.environ.get('AW', 1280)) * 9 // 16)
        for s in todo:
            if MODE == 'anim':
                a, b = times[s['id']]; n = max(1, round(min(s['anim'].get('dur', 99), b - a) * 30)); os.makedirs(f'{W}/anim/{s["id"]}', exist_ok=True)
                s['_dur'] = n / 30
                for f in range(1, n + 1):
                    p = f'{W}/anim/{s["id"]}/{f:04d}.png'
                    if os.path.exists(p): continue
                    stage_shot(st, chars, s, (f - 1) / max(1, n - 1), (f - 1) / 30); render_to(p)
                print('ANIM', s['id'], n, 'frames', flush=True)
            else:
                stage_shot(st, chars, s)
                p = {'stills': f'{W}/stills/{s["id"]}.png', 'preview': f'{W}/preview/{s["id"]}.jpg', 'thumb': f'{W}/thumb_raw.png'}[MODE]
                if MODE == 'preview': bpy.context.scene.render.image_settings.file_format = 'JPEG'
                render_to(p); print('SHOT', s['id'], sn, f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
    print('ENGINE-DONE', MODE, flush=True)
main()
