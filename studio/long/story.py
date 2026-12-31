"""Shared helpers: load story.json + tl.json and work out when each shot starts and ends."""
import json, os
W = os.environ.get('WORK', '/home/claude/work')

def load():
    st = json.load(open(f'{W}/story.json'))
    tl = json.load(open(f'{W}/tl.json')) if os.path.exists(f'{W}/tl.json') else None
    return st, tl

def at_time(tl, at):
    """'L5' = start of line L5, 'L5:3' = start of word 3 of L5, 'L5>' = end of L5, a number = seconds."""
    if isinstance(at, (int, float)): return float(at)
    it = {i['id']: i for i in tl['items']}
    if at.endswith('>'): return it[at[:-1]]['e']
    if ':' in at:
        a, w = at.split(':'); return it[a]['words'][int(w)]['s']
    return it[at]['s']

def shot_times(st, tl):
    """list of (shot, start, end). First shot starts at 0; each ends where the next starts; last ends at the end."""
    sh = st['shots']; ts = [0.0] + [at_time(tl, s['at']) - 0.05 for s in sh[1:]]
    out = []
    for i, s in enumerate(sh):
        e = ts[i + 1] if i + 1 < len(sh) else tl['dur']
        out.append((s, max(0.0, ts[i]), e))
    return out
