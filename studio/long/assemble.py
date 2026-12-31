"""Build the finished episode from stills, animations, captions and the mix.
  python3 assemble.py full   -> WORK/full.mp4   1280x720, under 95 MB
  python3 assemble.py teaser -> WORK/teaser.mp4 720x1280, first ~58 s re-framed vertical, end card
  python3 assemble.py frame <sec> -> WORK/check_<sec>.jpg (one frame with captions, to check)"""
import json, os, sys, subprocess, math, re, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from story import load, shot_times, at_time, W
ST, TL = load(); FPS = 30; OW, OH = 1280, 720
MODE = sys.argv[1] if len(sys.argv) > 1 else 'full'
TIMES = shot_times(ST, TL)
FONTDIR = os.path.join(HERE, '..', 'template', 'capfont')
# ------------------------------------------------------------------ captions
def ass(path, vertical=False, t_end=None, shift=0.):
    PX, PY = (720, 1280) if vertical else (1280, 720)
    size, y = (80, 1120) if vertical else (74, 622)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {PX}
PlayResY: {PY}
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,NunitoCap,{size},&H00FFFFFF,&H00FFFFFF,&H00120C08,&H78000000,0,0,0,0,100,100,0,0,1,6,3,5,40,40,0,1
Style: T,NunitoCap,{size + 14},&H00FFFFFF,&H00FFFFFF,&H00120C08,&H78000000,0,0,0,0,100,100,0,0,1,7,3,5,40,40,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    hl = set(ST.get('hl', [])) | {k.lower() for k in ST['cast']}
    f = lambda t: f"{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}"; G = []
    for it in TL['items']:
        cur = []
        for w in it['words']:
            if cur and (len(cur) >= 3 or sum(len(x['w']) + 1 for x in cur) + len(w['w']) > 13): G.append(cur); cur = []
            cur.append(w)
            if w['w'][-1] in '.,!?;:': G.append(cur); cur = []
        if cur: G.append(cur)
    out = head
    for n, g in enumerate(G):
        s = g[0]['s'] - shift; e = g[-1]['e'] - shift; nx = (G[n + 1][0]['s'] - shift) if n + 1 < len(G) else TL['dur']; e = nx if nx - e < .3 else e + .25
        if t_end is not None and s >= t_end: break
        if t_end is not None: e = min(e, t_end)
        if e <= 0: continue
        tx = ''
        for w in g:
            x = w['w'].strip('.,!?;:"'); lo = re.sub(r"[^a-z0-9']", '', x.lower()).replace("'s", '')
            c = '2FD4FF' if (lo in hl or re.match(r'^[0-9]', lo) or lo in ('one', 'ten', 'seven')) else 'FFFFFF'
            tx += f"{{\\c&H{c}&}}{x.upper()} "
        out += f"Dialogue: 0,{f(max(0, s - .03))},{f(e - .03)},C,,0,0,0,,{{\\pos({PX // 2},{y})\\fscx80\\fscy80\\t(0,80,\\fscx104\\fscy104)\\t(80,140,\\fscx100\\fscy100)}}{tx.strip()}\n"
    return out
# ------------------------------------------------------------------ pictures
_cache = {}
def still(sid):
    if sid not in _cache:
        if len(_cache) > 3: _cache.clear()
        im = cv2.imread(f'{W}/stills/{sid}.png')
        if im is None and os.environ.get('ALLOWPV'): im = cv2.imread(f'{W}/preview/{sid}.jpg')
        assert im is not None, f'missing still {sid}'
        _cache[sid] = cv2.resize(im, (1472, 828), interpolation=cv2.INTER_AREA) if im.shape[1] != 1472 else im
    return _cache[sid]
def kb(img, mv, u, out=(OW, OH)):
    """Ken Burns crop of img for progress u (0..1)."""
    H, Wd = img.shape[:2]; ar = out[0] / out[1]; u = .5 - .5 * math.cos(math.pi * min(1, max(0, u)))
    if mv == 'in': s = 1.0 + .11 * u; cx, cy = .5, .5
    elif mv == 'out': s = 1.11 - .11 * u; cx, cy = .5, .5
    elif mv in ('left', 'right'): s = 1.12; cx = .5 + (.05 - .1 * u) * (1 if mv == 'left' else -1); cy = .5
    elif mv in ('up', 'down'): s = 1.12; cy = .5 + (.05 - .1 * u) * (1 if mv == 'up' else -1); cx = .5
    else: s = 1.02 + .01 * u; cx, cy = .5, .5
    cw = Wd / s; ch = cw / ar
    if ch > H / s * 1.0001: ch = H / s; cw = ch * ar
    x0 = min(max(0, cx * Wd - cw / 2), Wd - cw); y0 = min(max(0, cy * H - ch / 2), H - ch)
    M = np.float32([[out[0] / cw, 0, -x0 * out[0] / cw], [0, out[1] / ch, -y0 * out[1] / ch]])
    return cv2.warpAffine(img, M, out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def anim_frames(sid):
    d = f'{W}/anim/{sid}'
    return sorted(os.listdir(d)) if os.path.isdir(d) else []
def frame_at(t, out=(OW, OH)):
    for s, a, b in TIMES:
        if a <= t < b or s is TIMES[-1][0]: break
    sid = s['id']; u = (t - a) / max(.01, b - a); fr = anim_frames(sid) if s.get('anim') else []
    if fr:
        k = min(len(fr) - 1, int((t - a) * FPS)); im = cv2.imread(f'{W}/anim/{sid}/{fr[k]}')
        if im.shape[1] != out[0]: im = cv2.resize(im, out, interpolation=cv2.INTER_AREA)
        # after the animation ends, keep a slow push on its last frame
        if (t - a) * FPS >= len(fr):
            v = ((t - a) - len(fr) / FPS) / max(.01, (b - a) - len(fr) / FPS); im = kb(cv2.resize(im, (1472, 828)), 'in', v * .5, out)
        img = im
    else: img = kb(still(sid), s.get('mv', 'in'), u, out)
    if t < .25: img = (img * (t / .25)).astype(np.uint8)
    return img
def encode(path, frames, n, size, vf_extra, audio, a_start=0., dur=None, crf=23, maxrate='640k', af='anull'):
    w, h = size
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
           '-ss', str(a_start), '-i', audio, '-map', '0:v', '-map', '1:a',
           '-vf', f"scale=out_color_matrix=bt709:out_range=tv,eq=saturation=1.07:contrast=1.03:gamma=1.04,vignette=PI/9,{vf_extra}format=yuv420p",
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-maxrate', maxrate, '-bufsize', '1600k', '-g', '120', '-profile:v', 'high',
           '-color_range', 'tv', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-af', af, '-c:a', 'aac', '-b:a', '96k' if w > h else '128k', '-t', str(dur or n / FPS), '-movflags', '+faststart', path + '.part.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frames(i).tobytes())
        if i % 1800 == 0: print('frame', i, '/', n, flush=True)
    p.stdin.close(); assert p.wait() == 0, 'ffmpeg failed'; os.replace(path + '.part.mp4', path)
if MODE == 'full':
    open(f'{W}/cap.ass', 'w').write(ass(f'{W}/cap.ass')); n = int(TL['dur'] * FPS)
    encode(f'{W}/full.mp4', lambda i: frame_at(i / FPS), n, (OW, OH), f"ass={W}/cap.ass:fontsdir={FONTDIR},", f'{W}/mixn.wav', dur=TL['dur'])
    print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'compact', f'{W}/full.mp4'], capture_output=True, text=True).stdout)
elif MODE == 'teaser':
    # the teaser: the first lines up to a cliffhanger line (story "teaser_end" = line id, its end), then an end card
    te = at_time(TL, ST.get('teaser_end', 'L14') + '>') + .4; card = 3.0; n = int((te + card) * FPS)
    bg = None
    def vert(i):
        t = i / FPS
        if t >= te:
            img = frame_at(te - .05); big = cv2.resize(img, (2276, 1280)); x0 = (2276 - 720) // 2; base = cv2.GaussianBlur(big[:, x0:x0 + 720], (0, 0), 18) * .45
            return base.astype(np.uint8)
        img = frame_at(t); big = cv2.resize(img, (2276, 1280)); x0 = (2276 - 720) // 2
        bgv = cv2.GaussianBlur(big[:, x0:x0 + 720], (0, 0), 22) * .55; out = bgv.astype(np.uint8)
        fg = cv2.resize(img, (1351, 760)); xs = (1351 - 720) // 2; out[270:1030] = fg[:, xs:xs + 720]; return out
    cap = ass(None, vertical=True, t_end=te)
    f = lambda t: f"{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}"
    for k, (tx, y) in enumerate((("FULL STORY", 520), ("ON YOUTUBE", 620), ("{\\c&H2FD4FF&}OLD BLOCKTON", 760))):
        cap += f"Dialogue: 1,{f(te + .1 + k * .25)},{f(te + card)},T,,0,0,0,,{{\\pos(360,{y})\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}{tx}\n"
    cap += f"Dialogue: 1,{f(.0)},{f(te)},T,,0,0,0,,{{\\pos(360,190)\\fs66}}{{\\c&H2FD4FF&}}{ST.get('teaser_title', ST['title']).upper()}\n"
    open(f'{W}/cap_t.ass', 'w').write(cap)
    encode(f'{W}/teaser.mp4', vert, n, (720, 1280), f"ass={W}/cap_t.ass:fontsdir={FONTDIR},", f'{W}/mixn.wav', dur=(te + card), maxrate='2500k', crf=20, af=f'afade=t=out:st={te - .2:.2f}:d=1.2')
    print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'compact', f'{W}/teaser.mp4'], capture_output=True, text=True).stdout)
elif MODE == 'frame':
    t = float(sys.argv[2]); cv2.imwrite(f'{W}/check_{t:g}.jpg', frame_at(t))
elif MODE == 'clip':  # python3 assemble.py clip 10 25 -> WORK/clip.mp4 (with captions) for checking
    a0, b0 = float(sys.argv[2]), float(sys.argv[3]); open(f'{W}/cap_c.ass', 'w').write(ass(None, shift=a0)); n = int((b0 - a0) * FPS)
    encode(f'{W}/clip.mp4', lambda i: frame_at(a0 + i / FPS), n, (OW, OH), f"ass={W}/cap_c.ass:fontsdir={FONTDIR},", f'{W}/mixn.wav', a_start=a0, dur=b0 - a0)
