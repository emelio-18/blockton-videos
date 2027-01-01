"""Episode 1 of the long series: 'I Feed The Beast In The Pit Every Night'. Writes WORK/story.json."""
import json, math, os
W = os.environ.get('WORK', '/home/claude/work')
cast = {
 "kai": {"base": "hero", "jacket": "#3b4257", "pants": "#2a2a33", "hairstyle": "short", "hair": "#1d1612", "scale": .8, "extra": ["bell"]},
 "gran": {"base": "grandma", "jacket": "#6a4a5e", "pants": "#4a3a44", "scale": .85},
 "beast": {"base": "hero", "jacket": "#2e2a2e", "pants": "#232025", "hairstyle": "bald", "scale": 3.3, "eyes": "#ffb02a", "extra": ["mask", "helmhorns", "cuffs", "armor"], "armorcol": "#34303a"},
 "dad": {"base": "hero", "jacket": "#2e2a2e", "pants": "#232025", "hairstyle": "short", "hair": "#1d1612", "scale": 3.3, "extra": ["cuffs", "armor"], "armorcol": "#34303a"},
 "lord": {"base": "v2", "jacket": "#2a2230", "pants": "#1e1a24", "skin": "#3a2a3e", "eyes": "#c050ff", "hairstyle": "bald", "scale": 4.6, "extra": ["demonface", "horns", "crown", "armor", "cape", "aura"], "horn": "#1a1418", "armorcol": "#2a2630"},
 "gorrak": {"base": "uncle", "jacket": "#5a1418", "pants": "#2a1a1a", "skin": "#8a1a1e", "eyes": "#ff3a1a", "hairstyle": "bald", "scale": 2.3, "extra": ["demonface", "horns", "armor"], "armorcol": "#3a2226"},
 "guard": {"base": "v2", "jacket": "#4a1418", "pants": "#2a1a1a", "skin": "#6a1a20", "eyes": "#ff3a1a", "hairstyle": "bald", "scale": 1.5, "extra": ["demonface", "horns", "armor"], "armorcol": "#2a2226"},
 "guard2": {"base": "uncle", "jacket": "#4a1418", "pants": "#2a1a1a", "skin": "#7a1a1e", "eyes": "#ff3a1a", "hairstyle": "bald", "scale": 1.6, "extra": ["demonface", "horns", "armor"], "armorcol": "#2a2226"},
 "old": {"base": "grandpa", "jacket": "#5a5048", "pants": "#3a342e", "scale": .85},
 "mei": {"base": "girl", "jacket": "#c8486a", "pants": "#3a2a3a", "scale": .75},
 "kid1": {"base": "v1", "jacket": "#4a7a5a", "pants": "#2a3a2a", "scale": .72},
 "kid2": {"base": "v2", "jacket": "#7a5a3a", "pants": "#3a2a22", "scale": .74},
}
voices = {"n": {"mix": ["zm_yunxi", "am_eric"], "rs": 1070}, "gran": {"voice": "bf_lily", "rs": 1060},
          "old": {"voice": "bm_george", "rs": 1080}, "gor": {"voice": "am_onyx", "rs": 1160}, "dad": {"voice": "am_fenrir", "rs": 1070},
          "lord": {"voice": "bm_lewis", "rs": 1230}, "beast": {"voice": "am_onyx", "rs": 1170}}
# ---------------------------------------------------------------- helpers
def C(c, pose='idle', x=0, y=0, z=0, ry=0, face='flat', **k): d = dict(c=c, pose=pose, x=x, y=y, z=z, ry=ry, face=face); d.update(k); return d
def cam(on=None, shot='med', **k): d = dict(shot=shot); d.update(k); d['on'] = on if on is not None else (0, 0, 2); return d
def stair(k):
    a = math.radians(110 + 4.2 * k); return dict(x=round(math.cos(a) * 19.1, 2), y=round(math.sin(a) * 19.1, 2), z=round(.5 + k * 14 / 22, 2), ry=round(110 + 4.2 * k, 1))
BEAST = C('beast', 'sit', 0, 6, 0, face='flat'); TALLY = dict(p='tally', x=0, y=19.9, z=0)
CHAINS = dict(p='chainweb', x=0, y=6, z=0, r=17)
def faz(k, off=0): return round(110 + 4.2 * k - 90 + off, 1)
def pit(cast_, cm, **k): d = dict(set='pit', light='night', cast=cast_, cam=cm); d.update(k); return d
def vil(cast_, cm, **k): d = dict(set='village', light='night', cast=cast_, cam=cm); d.update(k); return d
def hall(cast_, cm, **k): d = dict(set='throne', light='night', cast=cast_, cam=cm); d.update(k); return d
def forest(cast_, cm, **k): d = dict(set='forest', light='night', cast=cast_, cam=cm); d.update(k); return d
def cell(cast_, cm, **k): d = dict(set='cell', light='dark', cast=cast_, cam=cm); d.update(k); return d
def battle(cast_, cm, **k): d = dict(set='battle', light='dusk', cast=cast_, cam=cm); d.update(k); return d
LORD_RIM = C('lord', 'sit', 0, 25, 17.6); THRONE_RIM = dict(p='throne', x=0, y=24, z=14)
LORD_HALL = C('lord', 'sit', 0, 26.6, 5.4)
ARMY = dict(p='army', x=0, y=24, rows=16, cols=44, face=0)
BOWL = lambda x=0, y=1.8: dict(p='bowl', x=x, y=y, z=.16, s=.8)
L = []
def ln(sp, text, shot, gap=.38, **k): L.append((sp, text, shot, gap, k))
n = lambda *a, **k: ln('n', *a, **k)
# ---------------------------------------------------------------- COLD OPEN
n("Tonight, ten thousand demons turned around at the same time.", battle([C('kai', 'stand', 0, 0, ry=180)], cam('kai', pos=(3, -8, 5), look=(0, 20, 4), lens=28), props=[ARMY | {'face': 180}]), mv='none', anim=dict(dur=99, to={'props': [{'p': 'army', 'face': 0}], 'cam': {'pos': (2.4, -5.5, 4.6)}}))
n("And every single one of them was looking at me.", pit([C('kai', 'stand', 0, -1, face='shock')], cam('kai', 'close', az=10)), mv='none', anim=dict(dur=99, blink=['kai'], blinks=[.7], to={'cam': {'zoom': .8, 'az': 2}, 'cast': {'kai': {'p': {'head': (-8, 0, 0)}}}}))
n("All because of the little bell I've worn around my neck since the day I was born.", pit([C('kai', 'stand', 0, -1, face='sad')], cam('kai', 'xclose', dz=-.88, az=-15)), mv='none', anim=dict(dur=99, to={'cam': {'zoom': .82, 'az': -5}}))
n("To understand why, you need to know what I do every single night.", pit([C('kai', 'walk', **stair(8))], cam('kai', 'wide', az=faz(8, -30))), mv='none', anim=dict(dur=99, walk=['kai'], to={'cast': {'kai': stair(6.6)}, 'cam': {'az': faz(6.6, -30)}}))
n("So let me go back to the beginning.", vil([], cam((0, 6, 3), 'wide', dist=34, h=10)), mv='none', gap=.8, anim=dict(dur=99, to={'cam': {'dist': 27, 'h': 8, 'az': 10}}))
# ---------------------------------------------------------------- CH1 THE WALK
n("My name is Kai. I'm twelve years old, and I live in Ashfall village.", vil([C('kai', 'stand', 0, 0, face='smile')], cam('kai', 'med', az=-15)), mv='none', anim=dict(dur=99, blink=['kai'], blinks=[.2, .85], to={'cam': {'az': -5, 'zoom': .88}, 'cast': {'kai': {'p': {'aR': (160, 15)}}}}))
n("Every night, when the moon slips behind the mountain, Grandma hands me one bowl of rice.", vil([C('gran', 'reach', -1.2, 0, ry=-70, face='smile'), C('kai', 'reach', 1.4, 0, ry=70, face='flat')], cam((0, 0, 2.6), dist=9, h=1, lens=35), props=[dict(p='bowl', x=-.3, y=-.4, z=2.3, s=.7)]), mv='none', anim=dict(dur=99, blink=['gran', 'kai'], blinks=[.6], to={'props': [{'p': 'bowl', 'x': .55}], 'cam': {'dist': 8, 'az': 8}}))
n("Then I walk to the edge of the giant pit in the middle of our village.", pit([C('kai', 'walk', **stair(21))], cam('kai', 'low', az=faz(21), dist=16)), mv='none', anim=dict(dur=99, walk=['kai'], to={'cast': {'kai': stair(19.6)}, 'cam': {'az': faz(19.6)}}))
n("And I go down. One thousand steps. All the way to the bottom.", pit([C('kai', 'walk', **stair(14))], cam('kai', 'med', az=faz(14, 25))), mv='none', anim=dict(dur=99, walk=['kai'], to={'cast': {'kai': stair(12.6)}, 'cam': {'az': faz(12.6, 25)}}))
n("Nobody else in the village is allowed to go down there. Only me.", pit([C('kai', 'walk', **stair(6))], cam('kai', 'high', az=faz(6, -20))), mv='none', anim=dict(dur=99, walk=['kai'], to={'cast': {'kai': stair(4.6)}, 'cam': {'az': faz(4.6, -20)}}))
n("At the bottom, there's something sitting in the dark.", pit([BEAST], cam('beast', 'wide', az=8), props=[CHAINS], light='dark'), mv='none', gap=.6, anim=dict(dur=99, to={'cam': {'zoom': .85}}))
n("It's held down by one thousand chains. I counted them once. It took me the whole night.", pit([BEAST], cam('beast', 'wide', az=-30, h=12), props=[CHAINS]), mv='none', anim=dict(dur=99, to={'cam': {'az': -8, 'h': 9}}))
n("It's taller than our house. It wears an iron mask with horns, and its eyes glow like coals.", pit([BEAST], cam('beast', 'close', az=10, dz=-.5), props=[CHAINS]), mv='none', anim=dict(dur=99, to={'cam': {'zoom': .85, 'az': 0}, 'cast': {'beast': {'p': {'head': (-6, 8, 0)}}}}))
n("And every night, the moment my foot touches the last step, those eyes open.", pit([BEAST], cam('beast', 'xclose', az=0, dz=-.3), props=[CHAINS]), mv='none', gap=.6, anim=dict(dur=99, to={'cam': {'zoom': .75}, 'cast': {'beast': {'p': {'head': (-12, 0, 0)}}}}))
n("The first time I saw it, I was five years old.", pit([C('kai', 'stand', **dict(stair(0), ry=20), face='shock')], cam('kai', 'med', az=faz(0))), mv='in')
n("I dropped the bowl and ran all the way home, crying.", pit([C('kai', 'run', **dict(stair(4), ry=110 + 4.2 * 4 + 180), face='scream')], cam('kai', 'med', az=faz(4, 40))), mv='left')
n("Grandma didn't yell at me. She just made another bowl, and walked me back down.", pit([C('gran', 'walk', **stair(3)), C('kai', 'walk', **stair(5), face='sad')], cam('gran', 'med', az=faz(3, 30), dist=10)), mv='right')
n("She stopped on the very last step. She never goes further than the last step.", pit([C('gran', 'stand', **dict(stair(0), ry=20), face='sad')], cam('gran', 'med', az=faz(0, -15))), mv='in')
ln('gran', "Put the bowl down, Kai. Don't be afraid. It will never hurt you.", pit([C('gran', 'point', **dict(stair(0), ry=20), face='talk')], cam('gran', 'close', az=faz(0, 10))), mv='in')
n("I asked her how she could know that. She didn't answer.", pit([C('kai', 'lookup', -3.6, 14.5, ry=221, face='sad'), C('gran', 'stand', **dict(stair(0), ry=20), face='flat')], cam('gran', 'med', az=faz(0, 30), dist=12)), mv='in')
n("She just looked at the beast. And the beast looked back at her.", pit([BEAST], cam('beast', 'med', az=-25), props=[CHAINS]), mv='in')
n("Like the two of them knew something I didn't.", pit([C('gran', 'stand', **dict(stair(0), ry=20), face='sad'), BEAST], cam((-3, 10, 5), pos=(10, -6, 8), look=(-3, 10, 6), lens=26), props=[CHAINS]), mv='left', gap=.8)
n("Grandma has three rules. And in twelve years, she has never explained a single one.", vil([C('gran', 'point', 0, 0, face='flat')], cam('gran', 'med', az=-20)), mv='in')
n("Rule one. Never take off the bell. I'll get to that.", vil([C('kai', 'stand', 0, 0, face='flat')], cam('kai', 'close', az=10, dz=-1)), mv='in')
n("Rule two. Never stay down there after the moon comes back out.", pit([], cam((0, 0, 14), pos=(0, -4, 3), look=(-20, 60, 40), lens=24)), mv='up')
n("Rule three. Never tell anyone what the beast does for me.", pit([BEAST], cam('beast', 'med', az=-10), props=[CHAINS]), mv='in')
n("I broke all three of them.", vil([C('kai', 'stand', 0, 0, face='sly')], cam('kai', 'xclose', az=-15)), mv='in', gap=.7)
n("And this is the story of what happened when I did.", pit([C('kai', 'walk', **stair(12))], cam('kai', 'high', az=faz(12, -30), dist=14, h=10)), mv='down', gap=1.0)
# ---------------------------------------------------------------- CH2 THE BOWL
n("So I put the bowl down in front of it. And here's the weird part.", pit([C('kai', 'kneel', 0, -.4, ry=180), BEAST], cam('kai', 'med', az=-50, dist=10, h=3), props=[CHAINS, BOWL()]), mv='in')
n("It never eats the rice.", pit([], cam((0, 1.8, .5), pos=(0, -2.5, 2.5), look=(0, 1.8, .4), lens=50), props=[CHAINS, BOWL()]), mv='in', gap=.6)
n("Not once in seven years. It just pushes the bowl back toward me, with one finger.", pit([C('beast', 'sit', 0, 6, p={'aR': (60, 0, 0)}), C('kai', 'kneel', 0, -1.2, ry=180)], cam('kai', 'med', az=-35, dist=11, h=4), props=[CHAINS, BOWL(0, .4)]), mv='right')
n("And it watches me until I eat it. Every last grain.", pit([C('kai', 'sit', 0, -1, face='happy'), BEAST], cam('kai', 'med', az=20, dist=10), props=[CHAINS, dict(p='bowl', on='kai', hand='R', s=.7, rot=(0, 0, 0))]), mv='in')
n("Then it closes its eyes again, and goes back to sleep.", pit([BEAST], cam('beast', 'close', az=-10), props=[CHAINS], light='dark'), mv='out')
n("At first, I thought it was a trick. That it was fattening me up so it could eat me.", pit([C('kai', 'sit', 0, -1, face='sad', p={'head': (15, 0, 10)}), BEAST], cam('kai', 'close', az=-30), props=[CHAINS]), mv='in')
n("But nobody fattens you up for seven whole years.", pit([C('kai', 'stand', 0, -1, ry=180), BEAST], cam((0, 3, 6), pos=(0, -16, 2), look=(0, 6, 9), lens=24), props=[CHAINS]), mv='up', gap=.6)
n("There's something else down there that nobody knows about. Not even Grandma.", pit([], cam((0, 0, 3), pos=(4, -4, 3), look=(-12, 15, 3), lens=30), light='dark'), mv='in')
n("On the wall behind the beast, there are scratches. Tiny lines, scratched into the brick.", pit([], cam((0, 20, 3), pos=(1, 13, 3.5), look=(0, 21, 3.5), lens=40), props=[TALLY]), mv='right')
n("I tried to count them once. I got to four thousand, and I fell asleep.", pit([C('kai', 'stand', 0, 16, ry=180, face='flat', p={'aR': (100, 0, 0)})], cam('kai', 'med', az=150, dist=8), props=[TALLY]), mv='in')
n("Someone had been counting. Counting days. For a very long time.", pit([C('kai', 'stand', 0, 16, ry=180, face='shock')], cam('kai', 'close', az=200), props=[TALLY]), mv='in', gap=.8)
n("And then, there's the bell.", pit([C('kai', 'stand', 0, -1)], cam('kai', 'xclose', dz=-1.0)), mv='in', gap=.6)
n("Grandma tied it around my neck when I was a baby. The cord has never been cut.", vil([C('gran', 'reach', -1.2, 0, ry=-70, face='smile'), C('kai', 'stand', 1.1, 0, ry=80)], cam('kai', 'close', az=60)), mv='in')
ln('gran', "Rule number one in this house. Never take off the bell. Not to sleep. Not to bathe. Never.", vil([C('gran', 'point', 0, 0, ry=-20, face='angry')], cam('gran', 'close', az=-20)), mv='in')
n("And my bell does something no bell should ever do.", vil([C('kai', 'stand', 0, 0, face='flat')], cam('kai', 'xclose', az=15)), mv='in')
n("It rings by itself. Softly. Thump. Thump. Like a heartbeat.", vil([C('kai', 'stand', 0, 0, face='flat')], cam('kai', 'xclose', dz=-1.0, az=-10)), mv='in', gap=.7)
n("When I'm calm, it rings slow. But when the Iron Lord is close, it goes crazy.", vil([C('kai', 'shield', 0, 0, face='shock')], cam('kai', 'med', az=25)), mv='in', gap=.8)
n("But the beast isn't the scariest thing in Ashfall. Not even close.", pit([BEAST, LORD_RIM], cam((0, 10, 12), pos=(0, -16, 1.5), look=(0, 14, 15), lens=20), props=[CHAINS, THRONE_RIM]), mv='up', gap=.8)
# ---------------------------------------------------------------- CH3 THE IRON LORD
n("The Iron Lord rules everything, from the black mountains all the way to the sea.", hall([LORD_HALL], cam('lord', 'wide', dist=44, h=8)), mv='in')
n("He sits on a stone throne, at the very edge of the pit, staring straight down into it.", pit([LORD_RIM], cam('lord', pos=(6, -2, 2), look=(0, 24, 22), lens=24), props=[THRONE_RIM, CHAINS]), mv='up')
n("And there's something that nobody in Ashfall ever says out loud.", vil([C('kid1', 'idle', -1.5, 0, ry=-60, face='flat'), C('kid2', 'idle', 1.5, 0, ry=60, face='flat'), C('gran', 'idle', 0, 2, face='sad')], cam((0, 0, 2.5), dist=10, h=1.5)), mv='in')
n("The Iron Lord hasn't stood up in twelve years.", pit([LORD_RIM], cam('lord', 'close', az=0, dz=-1), props=[THRONE_RIM]), mv='in', gap=.7)
n("Twelve years. The exact same number as my age.", pit([C('kai', 'lookup', 0, -1, ry=180, face='flat')], cam('kai', 'close', az=160)), mv='in', gap=.7)
n("His army is ten thousand demons. They camp in the hills all around our village.", battle([], cam((0, 30, 3), pos=(0, -10, 10), look=(0, 30, 2), lens=28), props=[ARMY]), mv='right')
n("And once every month, his captain Gorrak comes down to collect the tribute.", vil([C('gorrak', 'walk', 0, 2, face='flat')], cam('gorrak', 'med', az=-20)), mv='in')
n("Gorrak is as big as three men. He carries a meat hook instead of a sword.", vil([C('gorrak', 'stand', 0, 2, p={'aR': (20, 10)})], cam('gorrak', 'low', dist=9), props=[dict(p='hook', on='gorrak', hand='R', s=2.2, rot=(90, 0, 0))]), mv='up')
n("Every month, he walks past every house. And every month, he stops at ours.", vil([C('gorrak', 'stand', 0, 3, ry=90), C('gran', 'idle', -5, 3, ry=-90, face='flat')], cam((-2, 3, 4), dist=20, h=3, az=0)), mv='right')
n("He sniffs the air. Then he looks at me. And my bell starts to ring.", vil([C('gorrak', 'bow', 0, 3, ry=-30), C('kai', 'stand', -3, -2, ry=40, face='shock')], cam('gorrak', 'ots', **{'from': 'kai'})), mv='in')
n("Grandma always steps in front of me. She's half his size, but she never moves.", vil([C('gran', 'armsout', -1.5, 0, ry=60, face='angry'), C('kai', 'cower', -3, -.5, ry=60, face='shock'), C('gorrak', 'stand', 3, 1.5, ry=-110)], cam('gran', 'med', az=-20, dist=10)), mv='in')
n("He always leaves. But every month, he leaves a little slower.", vil([C('gorrak', 'walk', 0, 6, ry=180)], cam('gorrak', 'wide', az=10)), mv='out', gap=.8)
n("The tribute is one bowl of rice from every single house in Ashfall.", vil([C('guard', 'carry', -3, 3), C('guard2', 'carry', 3, 3)], cam((0, 3, 2.5), dist=22, h=5)), mv='in')
n("But our house always pays two. Grandma has never missed it. Not once.", vil([C('gran', 'carry', 0, 0, face='flat')], cam('gran', 'med', az=15), props=[dict(p='bowl', x=-.6, y=-1.4, z=2.7, s=.6), dict(p='bowl', x=.6, y=-1.4, z=2.7, s=.6)]), mv='in')
n("One time, Gorrak asked her why our house pays double.", vil([C('gorrak', 'bow', 2, 2, ry=-120), C('gran', 'stand', -2, 0, ry=60, face='flat')], cam('gorrak', 'med', az=-40, dist=12)), mv='in')
ln('gran', "Because I'm old, and I'm hungry.", vil([C('gran', 'stand', 0, 0, face='sly')], cam('gran', 'close', az=-10)), mv='in', gap=.6)
n("Gorrak laughed. But I knew where the second bowl went. It went down the stairs.", pit([C('kai', 'walk', **stair(9))], cam('kai', 'med', az=faz(9, 30)), props=[dict(p='bowl', on='kai', hand='R', s=.6, rot=(0, 0, 0))]), mv='right', gap=.8)
# ---------------------------------------------------------------- CH4 THE VILLAGE
n("The other kids in Ashfall don't play with me. Their parents won't let them.", vil([C('kid1', 'stand', -2, 2, ry=160, face='flat'), C('kid2', 'stand', 0, 2.5, ry=180, face='flat'), C('kai', 'stand', 1, -3, ry=200, face='sad')], cam('kai', 'ots', **{'from': 'kai'}) | {'on': 'kid2'}), mv='in')
n("They call me the beast boy. They say I smell like the pit.", vil([C('kid1', 'point', -1.5, 0, ry=-30, face='happy'), C('kid2', 'raise', 1.2, .5, ry=-20, face='happy')], cam((0, 0, 2), dist=8, h=.6)), mv='in')
n("Once, a girl named Mei asked me what was down there. So I told her the truth.", vil([C('mei', 'stand', -1.1, 0, ry=-75, face='smile'), C('kai', 'stand', 1.1, 0, ry=75, face='talk')], cam((0, 0, 2.4), dist=8, h=.8, az=-10)), mv='in')
n("A beast in a thousand chains, that gives me its dinner. She never talked to me again.", vil([C('mei', 'run', -1, 4, ry=170, face='shock'), C('kai', 'stand', 1.2, -1, ry=30, face='sad')], cam('kai', 'med', az=-20)), mv='out')
n("That was me breaking rule number three. And I paid for it.", vil([C('kai', 'stand', 0, 0, face='sad')], cam('kai', 'close', az=25)), mv='in')
n("By the next morning, the whole village knew. The beast boy talks to the monster.", vil([C('kid1', 'point', -2, 2, ry=200, face='happy'), C('kid2', 'point', 2, 2, ry=160, face='happy'), C('mei', 'stand', 0, 4, ry=180, face='sad')], cam((0, 2, 2.5), dist=10, h=2)), mv='in')
n("But a week later, I found a rice cake on our doorstep, wrapped in a leaf.", vil([], cam((0, -1.5, .4), pos=(0, -3.6, 1.4), look=(0, -1.5, .3), lens=45), props=[dict(p='bowl', x=0, y=-1.5, z=.1, s=.7)]), mv='in')
n("There was a note under it. It said, sorry. My father made me.", vil([C('kai', 'kneel', 0, 0, face='smile')], cam('kai', 'close', az=-20)), mv='in')
n("The note was from Mei. I still keep it under my pillow.", vil([C('mei', 'stand', 0, 6, ry=180, face='smile')], cam('mei', 'wide', az=10)), mv='out', gap=.8)
n("So mostly, it's just me, Grandma, and the beast.", vil([C('kai', 'stand', 0, 0, ry=0, face='sad')], cam('kai', 'wide', dist=26, h=6)), mv='out', gap=.7)
n("I asked Grandma about my parents once. She said they left when I was a baby.", vil([C('gran', 'sit', -1.3, 0, ry=-60, face='flat'), C('kai', 'stand', 1.2, -.3, ry=60, face='sad')], cam((0, 0, 2), dist=9, h=1.2, az=15)), mv='in')
n("She says it the same way every time. Like she practiced it.", vil([C('gran', 'sit', 0, 0, face='flat')], cam('gran', 'close', az=10)), mv='in')
n("And every time she says it, she looks toward the pit.", vil([C('gran', 'sit', 0, 0, face='sad', p={'head': (0, 35, 0)})], cam('gran', 'close', az=-30)), mv='in', gap=.8)
# ---------------------------------------------------------------- CH5 NIGHTS WITH THE BEAST
n("When I was nine, I started talking to the beast.", pit([C('kai', 'sit', -1.8, -.5, ry=200, face='talk'), BEAST], cam((0, 3, 4), pos=(-12, -12, 5), look=(0, 3, 4), lens=28), props=[CHAINS]), mv='in')
n("I told it about my day. About the kids. About Gorrak. About my bell.", pit([C('kai', 'sit', -1.8, -.5, ry=200, face='talk')], cam('kai', 'close', az=30)), mv='in')
n("It never said anything back. But whenever I said Gorrak's name, its chains rattled.", pit([BEAST], cam('beast', 'med', az=40), props=[CHAINS]), mv='left')
n("One night, I fell asleep down there. When I woke up, it was morning.", pit([C('kai', 'lie', 0, -1, face='blink')], cam('kai', 'high', dist=8, h=9), light='morning', key=dict(e=1500)), mv='out')
n("And the beast had curled its giant hand around me. Like a wall.", pit([C('beast', 'sit', 0, 6, p={'aR': (60, 0, -25), 'aL': (60, 0, 25)}), C('kai', 'lie', 0, -.5, ry=90, face='blink')], cam((0, 1, 2), pos=(9, -9, 6), look=(0, 1.5, 2), lens=30), props=[CHAINS], light='morning', key=dict(e=1500)), mv='in')
n("Its eyes were open. It had been awake all night, watching the stairs.", pit([BEAST], cam('beast', 'xclose', az=-20), props=[CHAINS], light='morning'), mv='in')
n("Watching them, like it was waiting for someone to come down.", pit([], cam((-6, 17, 3), pos=(2, 3, 3), look=(-6.5, 17.9, 4), lens=35), light='morning'), mv='in')
n("That was rule number two. I had stayed down there after the moon came out.", pit([C('kai', 'stand', 0, -1, face='shock')], cam('kai', 'med', az=-30), light='morning'), mv='in')
n("And the beast had stayed awake, all night long, so nothing could reach me.", pit([BEAST], cam('beast', 'wide', az=15), props=[CHAINS], light='morning'), mv='out')
n("I didn't tell Grandma. It was the first secret I ever kept from her.", pit([C('kai', 'walk', **dict(stair(10), ry=110 + 42 + 180), face='flat')], cam('kai', 'med', az=faz(10, -30)), light='morning'), mv='right', gap=.8)
# ---------------------------------------------------------------- CH6 THE NIGHT I TOOK IT OFF
n("When I was ten, I broke rule number one.", vil([C('kai', 'stand', 0, 0, face='sly')], cam('kai', 'close', az=20)), mv='in')
n("I wanted to know what would happen. So I untied the bell. Just for one second.", vil([C('kai', 'stand', 0, 0, face='flat', p={'aR': (110, 0, 25), 'aL': (110, 0, -25), 'head': (20, 0, 0)})], cam('kai', 'close', az=-10, dz=-.8)), mv='in')
n("The moment it left my neck, it stopped ringing.", vil([C('kai', 'stand', 0, 0, face='shock')], cam('kai', 'xclose', az=10)), mv='in', gap=.7)
n("And from the bottom of the pit, the whole village heard a roar.", pit([C('beast', 'sit', 0, 6, p={'head': (-30, 0, 0)})], cam('beast', 'low', dist=18), props=[CHAINS]), mv='in', anim=None)
n("Every dog in Ashfall started howling. Every chain in the pit pulled tight.", pit([C('beast', 'sit', 0, 6, p={'lean': 20, 'aL': (40, 30), 'aR': (40, 30)})], cam('beast', 'wide', az=35, h=8), props=[CHAINS]), mv='right')
n("And up on the edge of the pit, the Iron Lord's fingers moved.", pit([C('lord', 'sit', 0, 25, 17.6, p={'aR': (30, 10)})], cam('lord', 'close', az=25, dz=-5), props=[THRONE_RIM]), mv='in', gap=.6)
n("I tied the bell back on so fast, I burned my fingers on the cord.", vil([C('kai', 'stand', 0, 0, face='scream', p={'aR': (110, 0, 25), 'aL': (110, 0, -25)})], cam('kai', 'close', az=20)), mv='in')
n("The ringing started again. The roar stopped. And the Lord's hand went still.", pit([LORD_RIM], cam('lord', 'med', az=-15), props=[THRONE_RIM]), mv='out')
n("Grandma came running into my room, white as a ghost.", vil([C('gran', 'run', 0, 2, face='shock')], cam('gran', 'med', az=-10)), mv='in')
ln('gran', "Never again, Kai. Promise me. Never, ever again.", vil([C('gran', 'hug', -.6, 0, ry=-80, face='sad'), C('kai', 'hug', .8, 0, ry=80, face='sad')], cam((0, 0, 3.2), dist=9, h=1.2, az=20)), mv='in')
n("I promised her. And I kept that promise for two years.", vil([C('kai', 'stand', 0, 0, face='sad')], cam('kai', 'med', az=-25)), mv='out')
n("Until the night Gorrak broke it for me.", vil([C('gorrak', 'stand', 0, 2)], cam('gorrak', 'xclose', az=10)), mv='in', gap=1.0)
n("But a few months after that, the Iron Lord did something he had never done before.", hall([LORD_HALL], cam('lord', 'wide', dist=40, h=10, az=15)), mv='in')
n("He sent for me.", hall([LORD_HALL], cam('lord', 'close', az=0)), mv='in', gap=.8)
ln('gor', "The Lord wants to see the beast boy. Tonight.", vil([C('gorrak', 'stand', 0, 2, ry=10)], cam('gorrak', 'low', dist=8, az=-10)), mv='up', gap=.6)
n("Grandma's hands were shaking. She tied my bell cord tighter. Twice.", vil([C('gran', 'reach', -1, 0, ry=-70, face='sad'), C('kai', 'stand', 1, 0, ry=80, face='flat')], cam('gran', 'close', az=-60)), mv='in')
ln('gran', "Whatever happens in there, Kai, keep your heart calm.", vil([C('gran', 'stand', 0, 0, face='sad')], cam('gran', 'xclose', az=10)), mv='in', gap=.6)
n("I didn't understand what she meant. Not then.", vil([C('kai', 'stand', 0, 0, face='flat')], cam('kai', 'close', az=-20)), mv='in')
n("The Iron Lord's hall is carved right into the mountain. The doors are so tall, clouds get stuck on them.", hall([], cam((0, 10, 10), pos=(0, -12, 2), look=(0, 20, 14), lens=20)), mv='up')
n("Inside, it was freezing cold. And at the very end of the hall, he was waiting.", hall([C('kai', 'walk', 0, 2, ry=180), LORD_HALL], cam('kai', 'ots', **{'from': 'kai'}) | {'on': 'lord'}), mv='in')
n("Up close, the Iron Lord was bigger than anything I'd ever seen. Even bigger than the beast.", hall([C('kai', 'stand', 0, 14, ry=180), LORD_HALL], cam((0, 18, 4), pos=(9, 4, 2), look=(0, 22, 9), lens=24)), mv='up')
n("His eyes were purple. And when he looked at me, it felt like he was looking right through me.", hall([LORD_HALL], cam('lord', 'xclose', az=-10)), mv='in')
ln('lord', "So. You are the one who feeds my prisoner.", hall([LORD_HALL], cam('lord', 'close', az=12)), mv='in', gap=.6)
n("I said yes. My voice cracked. And my bell started to ring. Thump, thump, thump.", hall([C('kai', 'stand', 0, 14, face='shock')], cam('kai', 'close', az=10)), mv='in')
n("Then I remembered what Grandma said. Keep your heart calm. So I breathed. Slowly.", hall([C('kai', 'stand', 0, 14, face='blink')], cam('kai', 'xclose', az=-10)), mv='in')
n("And the bell slowed down with me. Thump. Thump.", hall([C('kai', 'stand', 0, 14, face='flat')], cam('kai', 'xclose', dz=-1.0)), mv='in', gap=.7)
ln('lord', "Tell me, boy. Does it ever speak to you?", hall([LORD_HALL], cam('lord', 'close', az=-15)), mv='in', gap=.6)
n("I said no. And back then, that was the truth.", hall([C('kai', 'stand', 0, 14, face='flat')], cam('kai', 'close', az=20)), mv='in')
n("He stared at me for a long time. Then his eyes moved down. To my chest.", hall([LORD_HALL], cam('lord', 'xclose', az=5, dz=-.4)), mv='in', gap=.6)
n("To the bell.", hall([C('kai', 'stand', 0, 14, face='shock')], cam('kai', 'xclose', dz=-1.0, az=10)), mv='in', gap=.9)
n("The whole hall went quiet. Even the fire stopped crackling.", hall([C('kai', 'stand', 0, 14), LORD_HALL], cam('kai', 'wide', az=0, dist=30, h=10)), mv='out', gap=.8)
ln('lord', "Go home, little bell.", hall([LORD_HALL], cam('lord', 'close', az=0)), mv='in', gap=.9)
n("I ran the whole way home. Grandma was waiting by the door with a kitchen knife in her hand.", vil([C('gran', 'stand', 0, 0, face='angry', p={'aR': (40, 0, 0)})], cam('gran', 'med', az=-15), light='dark'), mv='in')
n("She didn't sleep that night. Neither did I.", vil([C('gran', 'sit', -1.2, 0, ry=-70, face='flat'), C('kai', 'sit', 1.2, 0, ry=70, face='sad')], cam((0, 0, 1.5), dist=9, h=2), light='dark'), mv='in')
n("And down in the pit, I could hear the chains moving. All night long.", pit([C('beast', 'sit', 0, 6, p={'lean': 15})], cam('beast', 'wide', az=-35), props=[CHAINS], light='dark'), mv='in', gap=1.0)
# ---------------------------------------------------------------- CH7 THE BEAST SPEAKS
n("Not long after that, the beast did something it had never done before.", pit([BEAST], cam('beast', 'wide', az=-15), props=[CHAINS], light='dark'), mv='in')
n("It spoke. Just one word. Its voice sounded like rocks grinding together.", pit([BEAST], cam('beast', 'close', az=15), props=[CHAINS]), mv='in', gap=.6)
ln('beast', "Soon.", pit([BEAST], cam('beast', 'xclose', az=0), props=[CHAINS]), mv='in', gap=1.0)
n("I asked it what it meant. Soon what? But it just closed its eyes.", pit([C('kai', 'stand', 0, -1, ry=180, face='talk'), BEAST], cam('kai', 'ots', **{'from': 'kai'}) | {'on': 'beast'}, props=[CHAINS]), mv='in')
n("Three days later, it was tribute day. And everything changed.", vil([C('gorrak', 'walk', 0, 3), C('guard', 'walk', -4, 6), C('guard2', 'walk', 4, 6)], cam('gorrak', 'wide', az=0), light='dusk'), mv='in')
n("Gorrak didn't stop at our house. He walked straight to the pit.", pit([C('gorrak', 'stand', **dict(stair(21), ry=110 + 88.2 + 180))], cam('gorrak', pos=(-6, -1, 2), look=(-18, -6, 21), lens=30), light='dusk', key=dict(pos=(-8, -3, 20), e=2500)), mv='up')
n("He stood at the top of the stairs for a long time, staring down into the dark.", pit([C('gorrak', 'stand', **dict(stair(21), ry=108), p={'head': (25, 0, 0)})], cam((0, 0, 0), pos=(-8, -2, 18), look=(-18, -6, 22), lens=30), light='dusk', key=dict(pos=(-8, -3, 20), e=2500)), mv='in')
n("Then he turned and looked back at our house.", vil([C('gorrak', 'stand', 0, 4, ry=180)], cam('gorrak', 'med', az=200), light='dusk'), mv='in')
n("And he smiled.", vil([C('gorrak', 'stand', 0, 4, ry=20)], cam('gorrak', 'xclose', az=20), light='dusk'), mv='in', gap=1.0)
n("That night, Grandma told me to stay home. For the first time in seven years.", vil([C('gran', 'point', 0, 0, face='angry')], cam('gran', 'close', az=-15)), mv='in')
n("But I couldn't. If I didn't go down, who was going to feed the beast?", vil([C('kai', 'sit', 0, 0, face='sad')], cam('kai', 'med', az=30, h=3)), mv='in')
n("So I climbed out of my window, and went the long way. Through the forest.", forest([C('kai', 'walk', 0, 0, ry=200, face='flat')], cam('kai', 'med', az=150), props=[dict(p='bowl', on='kai', hand='R', s=.6, rot=(0, 0, 0))]), mv='right')
n("That's when I heard voices. They were coming from the old prison, behind the Iron Lord's hall.", forest([C('kai', 'lookup', 0, 0, ry=160, face='shock')], cam('kai', 'close', az=25)), mv='in')
n("Two guards were dragging an old man into a cell.", cell([C('guard', 'walk', -2.2, 1, ry=90), C('old', 'fall', 0, 1.5, ry=90, face='sad'), C('guard2', 'walk', 2.4, 1, ry=90)], cam((0, 1, 3), dist=15, h=4)), mv='left')
n("After they left, I crept up to the bars. The old man was looking right at me.", cell([C('old', 'sit', 0, 2, face='flat')], cam('old', 'med', az=0)), mv='in')
n("No. Not at me. He was looking at my bell.", cell([C('old', 'sit', 0, 2, face='shock', p={'head': (15, 0, 0)})], cam('old', 'close', az=10)), mv='in', gap=.7)
ln('old', "Where did you get that, boy?", cell([C('old', 'sit', 0, 2, face='talk')], cam('old', 'close', az=-10)), mv='in', gap=.7)
n("I didn't answer. He laughed. And then he started coughing.", cell([C('old', 'sit', 0, 2, face='happy', p={'lean': 15})], cam('old', 'med', az=25)), mv='out')
ln('old', "Twelve years ago, a warrior walked into the Iron Lord's hall. Alone.", hall([C('dad', 'walk', 0, 2, ry=180, scale=1), LORD_HALL], cam((0, 10, 4), pos=(0, -10, 5), look=(0, 20, 6), lens=26), light='dark'), mv='in')
ln('old', "They called him the Wolf of Ashfall. Strongest man who ever lived in your village.", hall([C('dad', 'stand', 0, 2, ry=180, scale=1, face='angry')], cam('dad', 'med', az=150), light='dark'), mv='in')
ln('old', "And he walked out with the one thing the Lord can't live without.", hall([C('dad', 'run', 0, 6, face='angry')], cam('dad', 'med', az=-20), light='dark', props=[dict(p='orb', on='dad', hand='R', col='#ff2a2a', glow=10, s=.5)]), mv='in')
ln("old", "The Lord's own heart.", hall([], cam((0, 0, 2), pos=(0, -3, 2.2), look=(0, 0, 2), lens=45), props=[dict(p='orb', x=0, y=0, z=2, col='#ff2a2a', glow=10, s=.7)], light='dark'), mv='in', gap=.9)
ln('old', "Without it, the Lord is too weak to stand. That's why he sits.", pit([LORD_RIM], cam('lord', 'med', az=30), props=[THRONE_RIM]), mv='in')
ln('old', "He tore the world apart looking for that warrior. And he found him.", battle([C('guard', 'walk', 0, 0)], cam((0, 24, 3), pos=(-14, -6, 6), look=(0, 22, 3), lens=26), props=[ARMY | {'face': 0}]), mv='left')
ln('old', "But he never found the heart. They say it's hidden somewhere it can still beat.", cell([C('old', 'sit', 0, 2, face='talk')], cam('old', 'xclose', az=0)), mv='in', gap=.8)
ln('old', "And they say the Wolf had a son. Born the very same night he stole the heart.", cell([C('old', 'sit', 0, 2, face='flat', p={'head': (10, 20, 0)})], cam('old', 'close', az=-25)), mv='in', gap=.8)
n("Twelve years ago. A son. The same night.", cell([C('kai', 'stand', 0, -2, face='shock')], cam('kai', 'close', az=20)), mv='in', gap=.8)
n("My bell went thump, thump, thump against my chest.", cell([C('kai', 'stand', 0, -2, face='shock')], cam('kai', 'xclose', dz=-1.0)), mv='in', gap=.7)
ln('old', "Go home, boy. And don't let anyone hear that bell.", cell([C('old', 'sit', 0, 2, face='sad')], cam('old', 'close', az=20)), mv='in')
n("I ran. I didn't go to the pit. I ran straight home.", forest([C('kai', 'run', 0, 0, ry=-20, face='scream')], cam('kai', 'med', az=-30)), mv='left', gap=.8)
# ---------------------------------------------------------------- CH8 GRANDMA
n("Grandma was sitting by the door, waiting for me in the dark.", vil([C('gran', 'sit', 0, 0, face='flat')], cam('gran', 'med', az=-15), light='dark'), mv='in')
n("I told her everything. The old man. The warrior. The heart.", vil([C('kai', 'stand', 1, 0, ry=70, face='talk'), C('gran', 'sit', -1.2, 0, ry=-70, face='flat')], cam('kai', 'close', az=50), light='dark'), mv='in')
n("She was quiet for a long time. Then she took my hand.", vil([C('gran', 'sit', 0, 0, face='sad')], cam('gran', 'close', az=-20), light='dark'), mv='in', gap=.7)
ln('gran', "Your father didn't leave you, Kai.", vil([C('gran', 'sit', 0, 0, face='sad')], cam('gran', 'xclose'), light='dark'), mv='in', gap=.8)
ln('gran', "He never left. Not for one single night.", vil([C('gran', 'sit', 0, 0, face='talk')], cam('gran', 'close', az=15), light='dark'), mv='in', gap=.8)
n("I asked her where he was. She opened her mouth to tell me.", vil([C('kai', 'stand', 0, 0, face='shock')], cam('kai', 'close', az=-20), light='dark'), mv='in')
n("And that's when my bell rang louder than it ever had.", vil([C('kai', 'stand', 0, 0, face='shock')], cam('kai', 'xclose', dz=-1.0, az=15), light='dark'), mv='in', gap=.6)
n("Thump. Thump. Thump. Because something huge was walking past our window.", vil([C('gorrak', 'walk', 0, 4, ry=90)], cam('gorrak', 'wide', az=-10), light='dark'), mv='right', gap=.6)
n("It was Gorrak. And he was heading for the pit.", pit([C('gorrak', 'walk', **dict(stair(19), ry=110 + 79.8 + 0))], cam('gorrak', 'med', az=faz(19, 30))), mv='in')
n("With a rope, a hook, and twenty demons right behind him.", pit([C('gorrak', 'walk', **stair(15)), C('guard', 'walk', **stair(18)), C('guard2', 'walk', **stair(21))], cam('guard', 'wide', az=faz(18)), props=[dict(p='hook', on='gorrak', hand='R', s=2.2, rot=(90, 0, 0))]), mv='left', gap=.9)
# ---------------------------------------------------------------- CH9 THE DESCENT
n("I didn't think. I just grabbed the bowl, and I ran.", vil([C('kai', 'run', 0, 0, ry=10, face='angry')], cam('kai', 'med', az=-10)), mv='in')
n("Grandma was shouting my name, but I was already on the stairs.", pit([C('kai', 'run', **stair(16))], cam('kai', 'med', az=faz(16, 30))), mv='right')
n("I ran past the step where I dropped the bowl when I was five. Past the step where Grandma always stops.", pit([C('kai', 'run', **stair(2))], cam('kai', 'med', az=faz(2, -30))), mv='left')
n("One thousand steps. I had never taken them so fast.", pit([C('kai', 'run', **stair(8))], cam('kai', 'high', az=faz(8, 20))), mv='down')
n("Gorrak's demons were already at the bottom, hammering at the chains.", pit([C('guard', 'fight', -3, 1, ry=40), C('guard2', 'fight', 3, 1, ry=-40), BEAST], cam('beast', 'wide', az=20, h=5), props=[CHAINS]), mv='in')
n("But the chains didn't break. Not a single link.", pit([C('guard2', 'fight', 3, 1, ry=-40)], cam('guard2', 'close', az=-60), props=[CHAINS]), mv='in')
n("The beast didn't fight them. It didn't even move. It just sat there, eyes closed.", pit([BEAST], cam('beast', 'close', az=-10), props=[CHAINS], light='dark'), mv='in')
n("Then it smelled me coming. And its eyes snapped open.", pit([BEAST], cam('beast', 'xclose'), props=[CHAINS]), mv='in', gap=.6)
n("It looked at me, and slowly shook its head.", pit([C('beast', 'sit', 0, 6, p={'head': (0, 25, 0)})], cam('beast', 'close', az=15), props=[CHAINS]), mv='in')
n("Like it was telling me to go back up. But it was too late.", pit([C('kai', 'stand', 0, -1, ry=180, face='shock')], cam('kai', 'close', az=150)), mv='in', gap=.6)
n("Gorrak stepped out of the shadows, right behind me.", pit([C('kai', 'stand', 0, -1, face='shock'), C('gorrak', 'stand', 1.8, 2.5)], cam('kai', 'med', az=0, dist=11)), mv='in', gap=.6)
ln('gor', "So this is where the little bell rings.", pit([C('gorrak', 'bow', 0, -4.5, ry=180)], cam('gorrak', 'close', az=180)), mv='in', gap=.7)
n("He grabbed me by the bell cord, and lifted me off the ground.", pit([C('gorrak', 'punch', 0, -4.5, ry=180), C('kai', 'lifted', held_by='gorrak', face='scream', ry=0)], cam('gorrak', 'med', az=120, dist=13)), mv='up',
  anim=dict(dur=2.6, to={'cast': {'gorrak': {'p': {'aR': (130, 0, 0)}}}, 'cam': {'az': 105}}))
n("My feet were kicking at the air. The cord was cutting into my neck.", pit([C('gorrak', 'punch', 0, -4.5, ry=180, p={'aR': (130, 0, 0)}), C('kai', 'lifted', held_by='gorrak', face='scream', ry=0)], cam('kai', 'close', az=20)), mv='in')
ln('gor', "Twelve years, the Lord has waited. Twelve years, he has heard that ringing in his sleep.", pit([C('gorrak', 'punch', 0, -4.5, ry=180, p={'aR': (130, 0, 0)})], cam('gorrak', 'xclose', az=200)), mv='in')
ln('gor', "And it was here the whole time. Around the neck of a little rat.", pit([C('gorrak', 'punch', 0, -4.5, ry=180, p={'aR': (130, 0, 0)}), C('kai', 'lifted', held_by='gorrak', face='scream', ry=0), BEAST], cam('gorrak', 'med', az=140, dist=9), props=[CHAINS]), mv='in', gap=.6)
n("The beast pulled against its chains. For the first time in my whole life.", pit([C('beast', 'sit', 0, 6, p={'lean': 25, 'aL': (60, 30), 'aR': (60, 30)})], cam('beast', 'low', dist=16), props=[CHAINS]), mv='in',
  anim=dict(dur=2.4, shake=.5, to={'cast': {'beast': {'p': {'lean': 35, 'aL': (80, 40), 'aR': (80, 40)}}}}))
n("All one thousand chains went tight at once. The whole pit shook.", pit([C('beast', 'sit', 0, 6, p={'lean': 35, 'aL': (80, 40), 'aR': (80, 40)})], cam('beast', 'wide', az=-40, h=10), props=[CHAINS]), mv='in')
n("But they held. They always held.", pit([], cam((0, 6, 2), pos=(5, -3, 3), look=(0, 6, 2), lens=40), props=[CHAINS]), mv='in', gap=.7)
n("Then Gorrak pulled. And the bell cord snapped.", pit([C('gorrak', 'throw', 0, -4.5, ry=180), C('kai', 'fall', 0, -1.5, z=.5, face='scream')], cam('kai', 'med', az=30, dist=10)), mv='in', gap=.6)
n("My bell hit the stone floor. It cracked. And it went quiet.", pit([], cam((0, -2, .3), pos=(.5, -4.6, 1.1), look=(0, -2, .3), lens=45), props=[dict(p='bellitem', x=0, y=-2, z=.15, s=1.4)]), mv='in', gap=1.1)
n("For the first time in twelve years, my bell stopped ringing.", pit([C('kai', 'lie', 0, -1.5, face='shock'), C('gorrak', 'stand', 0, -4.5, ry=180), BEAST], cam('beast', 'wide', az=0, h=14), props=[CHAINS, dict(p='bellitem', x=1, y=-2.8, z=.15, s=1.4)], light='dark'), mv='out', gap=1.2)
# ---------------------------------------------------------------- CH10 THE CHAINS
n("And the moment it went silent...", pit([BEAST], cam('beast', 'xclose'), props=[CHAINS]), mv='in', gap=.8)
n("Every single chain broke. All at once.", pit([C('beast', 'sit', 0, 6, face='flat')], cam('beast', 'low', dist=22), props=[CHAINS, dict(p='embers', x=0, y=4, z=0)]), mv='none',
  anim=dict(dur=3.0, shake=1.0, to={'cast': {'beast': {'pose': 'raise', 'z': 0}}, 'props': [{'p': 'chainweb', 's': 1.9, 'z': -3}], 'cam': {'dist': 26}}))
n("One thousand chains, snapping like dry sticks.", pit([C('beast', 'raise', 0, 6)], cam('beast', 'wide', az=30, h=6), props=[dict(p='embers', x=0, y=4, z=0)]), mv='out')
n("The beast stood up. It was so tall, its horns scraped the wall.", pit([C('beast', 'stand', 0, 6)], cam('beast', 'low', dist=14, az=10)), mv='up')
n("The demons dropped their hammers. Gorrak dropped his hook.", pit([C('guard', 'cower', -4, -2, ry=40), C('guard2', 'cower', 4, -2, ry=-40), C('gorrak', 'stand', 0, -4.5, ry=180, face='flat')], cam('gorrak', 'med', az=180, dist=16)), mv='in')
n("And then, the iron mask on its face cracked right down the middle.", pit([C('beast', 'stand', 0, 6)], cam('beast', 'close', az=-10)), mv='in', gap=.6)
n("It fell to the floor in two pieces.", pit([], cam((0, 2, .5), pos=(2, -2, 1.5), look=(0, 2.5, .6), lens=40), props=[dict(p='mask_item', x=-.8, y=2, z=0, s=2.2, rz=30), dict(p='mask_item', x=1.3, y=3, z=0, s=2.2, rz=-50, ry=80)]), mv='in', gap=.8)
n("Under the mask was a man. A giant man, with tired eyes.", pit([C('dad', 'stand', 0, 6, face='sad')], cam('dad', 'close', az=10)), mv='in', gap=.6)
n("His hair was the same as mine. His nose was the same as mine.", pit([C('dad', 'stand', 0, 6, face='sad')], cam('dad', 'xclose', az=25)), mv='in')
n("And a face that I had only ever seen in the water, when I looked down.", pit([C('kai', 'lie', 0, -1.5, face='shock')], cam('kai', 'high', dist=6, h=6)), mv='in')
n("He looked exactly like me.", pit([C('dad', 'stand', 0, 6, face='flat')], cam('dad', 'xclose')), mv='in', gap=.9)
ln('dad', "Hello, Kai.", pit([C('dad', 'stand', 0, 6, face='smile')], cam('dad', 'close', az=-15)), mv='in', gap=1.0)
n("Gorrak moved first. He swung his hook with everything he had.", pit([C('gorrak', 'fight', 0, -1, ry=180), C('dad', 'stand', 0, 6, face='angry')], cam('gorrak', 'ots', **{'from': 'gorrak'}) | {'on': 'dad'}, props=[dict(p='hook', on='gorrak', hand='R', s=2.2, rot=(90, 0, 0))]), mv='in')
n("My father didn't dodge. He just raised one hand.", pit([C('dad', 'stand', 0, 6, face='angry', p={'aR': (150, 0, 0)})], cam('dad', 'low', dist=12)), mv='up', gap=.5)
n("And hit him. Once.", pit([C('dad', 'stand', 0, 6, face='angry', p={'aR': (150, 0, 0)}), C('gorrak', 'fight', 0, 1, ry=180)], cam((0, 3, 4), pos=(17, -7, 10), look=(0, 2, 9), lens=17)), mv='none',
  anim=dict(dur=2.0, shake=1.2, to={'cast': {'dad': {'p': {'aR': (90, 0, 0), 'lean': 18}}, 'gorrak': {'y': -14, 'z': 6, 'pose': 'fall', 'p': {'pitch': -70}}}}), gap=.8)
n("Gorrak flew across the pit, and hit the wall so hard the bricks cracked.", pit([C('gorrak', 'lie', 0, -17)], cam('gorrak', 'med', az=150, h=4)), mv='in')
n("He didn't get up. And twenty demons ran for the stairs.", pit([C('guard', 'run', **dict(stair(3), ry=110 + 12.6 + 180)), C('guard2', 'run', **dict(stair(6), ry=110 + 25.2 + 180))], cam('guard', 'wide', az=faz(4))), mv='left', gap=.9)
# ---------------------------------------------------------------- CH11 THE TRUTH
n("My father knelt down, and picked up my broken bell.", pit([C('dad', 'kneel', 0, 0, face='sad'), C('kai', 'sit', 0, -4, ry=180, face='sad')], cam('dad', 'med', az=-40)), mv='in')
n("My father. The beast in the pit had been my father the whole time.", pit([C('kai', 'sit', 0, -4, ry=180, face='sad')], cam('kai', 'close', az=160)), mv='in', gap=.8)
n("Every bowl of rice. Every night. He was there.", pit([C('beast', 'sit', 0, 6, p={'aR': (60, 0, 0)}), C('kai', 'kneel', 0, -1.2, ry=180)], cam('kai', 'med', az=-35, dist=11, h=4), props=[CHAINS, BOWL(0, .4)], key=dict(e=900)), mv='in', gap=.8)
n("Twelve years ago, he was the warrior who walked into the Iron Lord's hall.", hall([C('dad', 'walk', 0, 4, ry=180, scale=1), LORD_HALL], cam((0, 14, 5), pos=(6, -4, 6), look=(0, 20, 6), lens=26), light='dark'), mv='in')
n("He took the Lord's heart. But he knew the Lord would find him, anywhere he ran.", forest([C('dad', 'run', 0, 0, ry=10, face='angry', scale=1)], cam('dad', 'med', az=20), props=[dict(p='orb', on='dad', hand='R', col='#ff2a2a', glow=8, s=.5)]), mv='right')
n("So he hid it in the one place nobody would ever look.", vil([C('gran', 'carry', 0, 0, face='sad')], cam('gran', 'close', az=10, dz=-1.2), light='dark', props=[dict(p='bellitem', x=0, y=-1.3, z=2.4, s=1.6, glow=2)]), mv='in')
n("Inside a little bell. Around the neck of his newborn son.", vil([C('kai', 'stand', 0, 0, face='flat')], cam('kai', 'xclose', dz=-1.0), light='dark'), mv='in', gap=.8)
n("Then he let the Lord catch him. He let them chain him in the pit.", pit([C('beast', 'sit', 0, 6)], cam('beast', 'wide', az=-20, h=10), props=[CHAINS], light='dark'), mv='down')
n("So the Lord would think the heart was down there with him. And never once look at me.", pit([LORD_RIM], cam('lord', 'close', az=-25), props=[THRONE_RIM]), mv='in')
n("And he swore an oath. He would never break those chains while my bell was ringing.", pit([C('dad', 'kneel', 0, 0, face='sad')], cam('dad', 'close', az=20)), mv='in')
n("Because as long as it rang, the heart was safe. And so was I.", pit([C('kai', 'sit', 0, -4, ry=180, face='sad')], cam('kai', 'close', az=150)), mv='in')
n("Every night for seven years, he gave me his food, so I would grow up strong.", pit([C('kai', 'sit', 0, -1, face='happy'), BEAST], cam('kai', 'med', az=-25, dist=10), props=[CHAINS, dict(p='bowl', on='kai', hand='R', s=.7, rot=(0, 0, 0))], light='dark'), mv='in')
n("And every night, he stayed awake, watching the stairs. Guarding me.", pit([BEAST], cam('beast', 'med', az=40), props=[CHAINS], light='dark'), mv='in')
n("And those scratches on the wall? Four thousand, three hundred and eighty of them.", pit([], cam((0, 20, 3), pos=(-1, 12, 4), look=(0, 21, 3.5), lens=35), props=[TALLY]), mv='left')
n("One for every night he spent in those chains, keeping me alive.", pit([C('dad', 'kneel', 0, 0, face='sad')], cam('dad', 'med', az=30)), mv='in', gap=.8)
ln('dad', "I'm sorry, Kai. Twelve years, and I never got to hold you.", pit([C('dad', 'kneel', 0, -1, face='sad')], cam('dad', 'close', az=-10)), mv='in', gap=.8)
n("I shook my head. Because that wasn't true.", pit([C('kai', 'stand', 0, -4, ry=180, face='sad')], cam('kai', 'close', az=170)), mv='in')
ln('n', "You did. Every night. You just used your hand.", pit([C('dad', 'sit', 0, 6, face='smile', p={'aR': (60, 0, -25), 'aL': (60, 0, 25)}), C('kai', 'hug', 0, -.5, ry=180, face='sad')], cam((0, 1, 2), pos=(9, -9, 6), look=(0, 1.5, 2.5), lens=30), key=dict(e=900)), mv='in', gap=1.0)
n("Grandma knew the whole time. Because the beast in the pit was her son.", pit([C('gran', 'stand', **dict(stair(0), ry=20), face='sad')], cam('gran', 'close', az=faz(0, -25))), mv='in')
n("I looked up. She was standing on the last step, crying.", pit([C('gran', 'stand', **dict(stair(0), ry=20), face='sad')], cam('gran', 'close', az=faz(0, 15))), mv='in')
n("And for the first time in twelve years, she took one more step.", pit([C('gran', 'walk', -5.5, 15.5, ry=20, face='smile'), C('dad', 'stand', -2, 9, ry=200, face='sad')], cam((-4, 12, 3), pos=(-14, 9, 4), look=(-3.8, 12.2, 4), lens=30), key=dict(e=900)), mv='in', gap=1.0)
# ---------------------------------------------------------------- CH12 THE LORD STANDS
n("Then the ground started to shake.", pit([C('kai', 'stand', 0, -4, face='shock'), C('dad', 'stand', 3, -1, ry=200)], cam('kai', pos=(-8, -14, 5), look=(0, -3, 3), lens=28)), mv='in', gap=.6)
n("Up on the edge of the pit, something that hadn't moved in twelve years was moving.", pit([LORD_RIM], cam('lord', pos=(-5, -2, 2), look=(0, 24, 22), lens=24), props=[THRONE_RIM]), mv='up')
n("The broken bell in my father's hand was glowing red. Beating. Faster and faster.", pit([C('dad', 'kneel', 0, 0, p={'aR': (80, 0, 0)})], cam((0, -3.5, .6), pos=(1.2, -7.5, 1.6), look=(0, -3.5, .7), lens=40), key=dict(e=900), props=[dict(p='bellitem', x=0, y=-3.5, z=.15, s=1.6, glow=6, rz=20)]), mv='in')
n("The heart was awake. And it was calling to its owner.", pit([], cam((0, 0, .5), pos=(.6, -3.2, 1.3), look=(0, 0, .45), lens=50), props=[dict(p='bellitem', x=0, y=0, z=.15, s=1.4, glow=8, rz=20)]), mv='in', gap=.6)
n("The Iron Lord put both hands on his throne.", pit([C('lord', 'sit', 0, 25, 17.6, p={'aL': (40, 25), 'aR': (40, 25)})], cam('lord', 'med', az=20), props=[THRONE_RIM]), mv='in', gap=.6)
n("And for the first time in twelve years, he stood up.", pit([LORD_RIM], cam('lord', pos=(0, -4, 2), look=(0, 23, 22), lens=30), props=[THRONE_RIM]), mv='none',
  anim=dict(dur=3.0, shake=.8, to={'cast': {'lord': {'pose': 'stand', 'z': 14, 'y': 22}}, 'cam': {'look': (0, 22, 26)}}), gap=.9)
n("He was taller than the pit was deep.", pit([C('lord', 'stand', 0, 22, 14)], cam('lord', pos=(3, -2, 1.5), look=(0, 22, 27), lens=28), props=[THRONE_RIM]), mv='up', gap=.7)
n("In the hills, ten thousand torches lit up, all at once.", battle([], cam((0, 30, 3), pos=(0, -10, 6), look=(0, 30, 3), lens=28), props=[ARMY, dict(p='embers', x=0, y=26, z=0, n=300)], light='night'), mv='in')
n("Up on the rim of the pit, the whole village had come out of their houses. Even Mei.", vil([C('mei', 'stand', 0, 0, face='shock', ry=180), C('kid1', 'stand', -2.5, .5, ry=180), C('kid2', 'stand', 2.5, .5, ry=180)], cam('mei', 'med', az=180, dist=10)), mv='in')
n("Ten thousand demons turned around. All at the same time.", battle([C('kai', 'stand', 0, 0, ry=180)], cam('kai', 'high', dist=16, h=9, lens=24), props=[ARMY | {'face': 180}]), mv='none',
  anim=dict(dur=3.0, to={'props': [{'p': 'army', 'face': 0}]}), gap=.6)
n("And every single one of them was looking at me.", pit([C('kai', 'stand', 0, -4, face='shock')], cam('kai', 'close', az=10)), mv='in', gap=.9)
ln('lord', "Give me back my heart.", pit([C('lord', 'stand', 0, 22, 14, p={'aR': (80, 0, 0)})], cam('lord', 'xclose', az=0)), mv='in', gap=1.0)
n("My father stood up beside me. He was breathing hard. Twelve years in chains.", pit([C('dad', 'stand', 1.5, -3, face='angry'), C('kai', 'stand', -1.5, -4, face='flat')], cam('dad', 'low', dist=12, az=-10)), mv='up')
n("He looked up at the Iron Lord. Then he looked down at me. And he smiled.", pit([C('dad', 'stand', 0, -3, ry=-30, face='smile', p={'head': (25, 0, 0)})], cam('dad', 'close', az=-20)), mv='in')
n("He put the broken bell in my hand, and closed my fingers around it.", pit([C('kai', 'stand', -1.2, -3, ry=20, p={'aR': (60, 0, 0)}, face='flat')], cam('kai', 'close', az=30, dz=-.6), key=dict(e=700), props=[dict(p='bellitem', on='kai', hand='R', s=1.6, glow=5, rot=(90, 0, 0))]), mv='in')
ln('dad', "It has been beating next to your heart for twelve years, Kai. It knows you now.", pit([C('dad', 'kneel', 0, -2, face='smile')], cam('dad', 'close', az=10)), mv='in', gap=.8)
n("The bell was warm. And it was beating in time with mine.", pit([C('kai', 'stand', 0, -3, p={'aR': (70, 0, 0)}, face='flat')], cam('kai', 'close', az=-15, dz=-.8), props=[dict(p='bellitem', on='kai', hand='R', s=1.6, glow=6, rot=(90, 0, 0))]), mv='in', gap=.7)
n("The Iron Lord took one step toward the pit. And the whole world shook.", pit([C('lord', 'walk', 0, 21, 14)], cam('lord', pos=(-4, -2, 1.5), look=(0, 21, 26), lens=28), props=[THRONE_RIM]), mv='in', gap=.8)
n("He has ten thousand demons.", battle([], cam((0, 30, 3), pos=(0, -6, 4), look=(0, 30, 4), lens=26), props=[ARMY]), mv='in', gap=.8)
n("I have his heart.", pit([C('kai', 'stand', 0, -3, p={'aR': (70, 0, 0)}, face='brave')], cam('kai', 'close', az=12), props=[dict(p='bellitem', on='kai', hand='R', s=1.6, glow=8, rot=(90, 0, 0))]), mv='in', gap=.2)
music = [dict(at=a, mood=m) for a, m in (("L1", "tense"), ("L6", "calm"), ("L11", "tense"), ("L15", "sad"), ("L23", "tense"), ("L29", "calm"), ("L36", "tense"), ("L40", "calm"),
  ("L46", "tense"), ("L64", "sad"), ("L77", "calm"), ("L87", "tense"), ("L95", "sad"), ("L99", "tense"), ("L133", "tense"), ("L140", "sad"), ("L149", "tense"), ("L152", "sad"),
  ("L158", "tense"), ("L162", "epic"), ("L180", "tense"), ("L183", "silent"), ("L185", "epic"), ("L191", "sad"), ("L196", "epic"), ("L201", "sad"), ("L222", "epic"))]
# ---------------------------------------------------------------- build json
# 10-minute cut (Stan, Dec 31): these lines are left out; ids keep their original numbers.
DROP = {15, 16, 17, 19, 20, 22, 33, 34, 35, 42, 49, 55, 57, 58, 59, 60, 61, 62, 63, 64, 65, 69, 70, 71, 72, 73, 75, 78, 79, 83, 86, 91, 95, 97,
        *range(99, 122), 128, 139, 145, 153, 164, 165, 175, 180, 203, 212, 213, 230, 234}
MV_CAM = {'in': {'zoom': .92}, 'out': {'zoom': 1.08}, 'left': {'az': 8}, 'right': {'az': -8}, 'up': {'dz': .6}, 'down': {'dz': -.6}, 'none': {'zoom': .96}}
def auto_anim(s):
    """gentle real motion for a shot that has no hand-made animation: camera drift + the engine's auto character motion"""
    c = s['cam']; mv = s.get('mv', 'in')
    if 'pos' in c:
        P, T = c['pos'], c['look']; d = [T[i] - P[i] for i in range(3)]
        if mv == 'in' or mv == 'none': to = {'pos': tuple(P[i] + d[i] * (.1 if mv == 'in' else .04) for i in range(3))}
        elif mv == 'out': to = {'pos': tuple(P[i] - d[i] * .1 for i in range(3))}
        elif mv in ('left', 'right'):
            sgn = 1 if mv == 'left' else -1; n = (math.hypot(d[0], d[1]) or 1); to = {'pos': (P[0] - sgn * d[1] / n * 1.2, P[1] + sgn * d[0] / n * 1.2, P[2])}
        else: to = {'look': (T[0], T[1], T[2] + (.8 if mv == 'up' else -.8))}
    else:
        to = dict(MV_CAM.get(mv, {'zoom': .9}))
        if 'az' in to: to['az'] = c.get('az', 0) + to['az']
        if 'dz' in to: to['dz'] = c.get('dz', 0) + to['dz']
    return dict(dur=99, auto=True, to={'cam': to})
shots, lines = [], []
for i, (sp, text, shot, gap, k) in enumerate(L):
    if i + 1 in DROP: continue
    lid = f'L{i + 1}'; lines.append(dict(id=lid, sp=sp, text=text, gap=round(gap + .12, 2), speed=.92 if sp == "n" else .95)); s = dict(shot); s['id'] = f's{i + 1:03d}'; s['at'] = lid
    s['mv'] = k.get('mv', 'in'); a = k.get('anim')
    s['anim'] = dict(a, auto=True) if a else auto_anim(s)
    shots.append(s)
kept = [int(x['id'][1:]) for x in lines]
def fix(a):
    n = int(a[1:]); return 'L%d' % min(x for x in kept if x >= n)
music = [dict(at=fix(m['at']), mood=m['mood']) for m in music]
hl = ["bell", "beast", "chains", "pit", "heart", "gorrak", "iron", "lord", "grandma", "father", "kai", "demons", "soon", "never", "twelve", "thousand", "once", "mask", "ashfall", "rice", "stairs", "steps", "warrior", "roar", "ringing", "mine", "hook", "son", "me"]
thumb = pit([C('kai', 'stand', -3.4, -7.4, ry=-10, face='shock'), C('beast', 'sit', 0, 6, p={'head': (10, -10, 0)})], cam((0, 0, 0), pos=(-1.2, -16, 2.6), look=(-.5, 4, 7.5), lens=26), props=[CHAINS, dict(p='bowl', on='kai', hand='R', s=.7, rot=(0, 0, 0))], key=dict(pos=(-6, -10, 8), e=900))
st = dict(target=600.0, thumb=thumb, title="I Feed The Beast In The Pit Every Night", teaser_end="L14", teaser_title="He has been in\\N1,000 chains for\\N12 years", music=music, cast=cast, voices=voices, lines=lines, shots=shots, hl=hl, lead=.3, tail=1.2)
json.dump(st, open(f'{W}/story.json', 'w'), indent=0)
print(len(lines), 'lines', sum(len(x['text'].split()) for x in lines), 'words')
