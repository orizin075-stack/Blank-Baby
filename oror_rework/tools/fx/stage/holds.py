"""holds.py <dir> [who,who]: how everyone stands with what he holds, as in the game when nothing is asked of him (stances.json), from before and from his right."""
import sys; from kit import *; import bodykit as K
S = sys.argv[1]; ST = json.load(open(os.path.join(B.OVER, 'assets/oror_supreme_bosses/stances.json'))); W3 = os.path.join(S, 'w3/assets/oror_supreme_bosses/models/item/relic3d')
who = sys.argv[2].split(',') if len(sys.argv) > 2 else [w for w in K.RIGS if w in ST and 'arm_r' in {b['name'] for b in K.RIGS[w]['bones']} and os.path.exists(f'{W3}/{w}_weapon.obj')]
f = Film(who[0], len(who) * 20); f.j['bodies'] = who; f.room(0, sky=dict(top=[.45, .55, .72], low=[.62, .68, .78]), fog=None); g = B.Set(40, 1, 40); [g.put(x, 0, z, 'smooth_stone' if (x + z) % 2 else 'polished_andesite') for x in range(40) for z in range(40)]; GOT['films/tiles'] = g; f.set('films/tiles', at=(0, -1, 0), pre=True); c = []
for i, w in enumerate(who):
    f.pose(**{w: dict(ST[w]['pose'], **({'aim_r': ST[w]['aim']} if 'aim' in ST[w] else {}))}); f.actor([(0, w, 'h'), (9999, w)], who=w, on=[i * 20, i * 20 + 20], **(dict(sheath=dict(bone='saya', at=[0, 0, 0], edge=[0, 0, -1]), bare=-1) if ST[w].get('sheathed') else dict(bare=1 if 'aim' in ST[w] else -1)))
    for k, (x, y, z) in enumerate(((-.7, 1.3, 3.6), (-3.3, 1.5, 1.2))): c.append((i * 20 + k * 10, x, y, z, 0, 1.05, 0, 48, 0, 'h'))
f.cam(*c); f.pack(f'{S}/holds'); print(len(who), ' '.join(who))
