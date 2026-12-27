"""poses.py <dir> <who> pose,pose,... : how one stands and holds what he holds, from before, from the side and a little from above."""
import sys, os; from films_a import *; import films_a as A
S, who, ps = sys.argv[1], sys.argv[2], sys.argv[3].split(','); src = ALL[who](); f = Film(who, len(ps) * 30); f.pose(**src.j['poses']); f.room(0, sky=dict(top=[.45, .55, .72], low=[.62, .68, .78]), fog=None); g = B.Set(40, 1, 40); [g.put(x, 0, z, 'smooth_stone' if (x + z) % 2 else 'polished_andesite') for x in range(40) for z in range(40)]; GOT['films/tiles'] = g; f.set('films/tiles', at=(0, -1, 0), pre=True)
c = []
for i, p in enumerate(ps):
    f.actor([(0, p, 'h'), (9999, p)], on=[i * 30, i * 30 + 30], sheath=dict(bone='saya', at=[0, 0, 0], edge=[0, 0, -1]) if who == 'kokuhaku' else None, bare=-1 if p in ('sheathed', 'easy', 'rest') else .55 if p == 'into' else 1)
    for k, (x, y, z) in enumerate(((-.9, 1.3, 2.9), (2.0, 1.7, 2.3), (-2.8, 1.5, .8))): c.append((i * 30 + k * 10, x, y, z, 0, 1.05, 0, 44, 0, 'h'))
f.cam(*c); f.pack(f'{S}/poses_{who}')
