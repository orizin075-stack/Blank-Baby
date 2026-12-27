"""trails.py <overlay assets dir> [new=left|right] [tip=top|bottom]: the streak every plain stroke of the relic weapons leaves (r116, the user: "武器のモーションやエフェクト").

Epic Fight draws a ribbon behind a blade; what it looks like stands in item_skins/<item>.json. The relics had none, so all of them left the same pale smear.
Each now has its own colour, its own length (the kind of weapon), and a picture of our own: a hard bright edge at the blade's tip, threads that run back from it, nothing at the grip."""
import json, math, os, random, sys
from PIL import Image

NS = 'oror_supreme_bosses'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mc'))
#        kind          from the grip       to the tip            how long it stays
REACH = {'katana': ((0, .1, -.3), (0, .15, -1.75), 6), 'sword': ((0, .05, -.3), (0, .1, -1.5), 5), 'greatsword': ((0, 0, -.3), (0, -.1, -2.3), 7), 'scythe': ((0, 0, -1.0), (0, .3, -2.4), 7),
         'chakram': ((0, 0, -.1), (0, .1, -1.0), 6), 'rapier': ((0, .1, -.5), (0, .15, -1.9), 4), 'polearm': ((0, .15, -1.0), (0, .25, -2.5), 6), 'heavy': ((0, 0, -.8), (0, 0, -2.1), 7),
         'toyhammer': ((0, 0, -.7), (0, 0, -1.8), 6), 'fist': ((0, 0, .1), (0, 0, -.55), 5), 'whip': ((0, .1, -.6), (0, .2, -2.8), 8), 'magic': ((0, .1, -.6), (0, .15, -1.7), 5),
         'gatling': ((0, 0, -.6), (0, 0, -1.5), 4), 'cannon': ((0, 0, -.6), (0, 0, -1.6), 4), 'bow': ((0, .6, -.2), (0, -.6, -.2), 4), 'shield': ((0, .4, -.3), (0, -.4, -.3), 4)}


def picture(path, newest='right', tip='top', w=128, h=64):
    R = random.Random(7); im = Image.new('RGBA', (w, h)); p = im.load()
    threads = [(R.random() ** .7 * .9 + .06, R.uniform(.006, .03), R.uniform(.25, .9), R.uniform(.15, 1.0)) for _ in range(26)]         # where from the tip, how thick, how bright, how far back it runs
    for y in range(h):
        d = (y + .5) / h                                                 # 0 at the tip, 1 at the grip
        for x in range(w):
            back = (x + .5) / w; back = 1 - back if newest == 'right' else back        # 0 at the blade, 1 at the oldest end
            a = 1.0 * math.exp(-((d - .035) / .028) ** 2) + .55 * math.exp(-d / .13) + .16 * (1 - d) ** 2
            for at, thick, bright, run in threads:
                a += bright * .5 * math.exp(-((d - at) / thick) ** 2) * max(0, 1 - back / run) * (1 - d)
            a *= (1 - back) ** .6 * min(1, d / .012) * (1 - d) ** .35
            v = max(0, min(1, a)); c = int(150 + 105 * min(1, a * 1.1))
            p[x, y if tip == 'top' else h - 1 - y] = (c, c, c, int(255 * v))
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, optimize=True)


def main(out, *a):
    o = dict(s.split('=') for s in a); base = os.path.join(out, NS)
    import re
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mc', 'weapon_kinds.py'), encoding='utf8').read()
    kind = eval(re.search(r'^CHARACTERS = (\{.*?^\})', src, re.S | re.M)[1])
    picture(os.path.join(base, 'textures', 'particle', 'relic_trail.png'), o.get('new', 'right'), o.get('tip', 'top'))
    os.makedirs(os.path.join(base, 'item_skins'), exist_ok=True); n = 0
    for r in json.load(open(os.path.join(base, 'relics.json'), encoding='utf8')):
        if r['slot'] not in ('weapon', 'legend'): continue
        a_, b_, life = REACH[kind[r['character']]]; c = r['color']; rgb = [c >> 16 & 255, c >> 8 & 255, c & 255]; m = max(rgb) or 1; rgb = [min(255, int(v * 255 / m)) for v in rgb]
        big = 1.15 if r['slot'] == 'legend' else 1.0
        json.dump({'trail': {'color': rgb, 'begin_pos': [round(v, 3) for v in a_], 'end_pos': [round(b_[0] * big, 3), round(b_[1] * big, 3), round(b_[2] * big, 3)], 'lifetime': life + (r['slot'] == 'legend') * 2, 'interpolations': 6,
                             'texture_path': NS + ':textures/particle/relic_trail.png', 'particle_type': 'epicfight:swing_trail'}}, open(os.path.join(base, 'item_skins', r['id'] + '.json'), 'w'), separators=(',', ':')); n += 1
    print(n, 'trails')


main(*sys.argv[1:])
