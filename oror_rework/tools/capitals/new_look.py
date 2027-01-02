"""new_look.py <name,...>: the new houses alone, at night, from before and from within."""
import os, sys
import vegas_new as S
from metro import City, look, table
from PIL import Image
OUT = '/tmp/claude-0/s/744839924422/scratchpad/'
IN = {'mire': [((15, 110, 20), (-2, 104, -18)), ((0, 98.5, 20), (0, 108, -18)), ((-16, 90.2, -14), (-20, 89, -22))], 'screws': [((16, 99, 11), (-6, 98, -6)), ((8, 98.6, -17), (-6, 97.5, -21))], 'watch': [((12, 98.6, 11), (-4, 98, 3)), ((15, 98.2, -5), (-8, 97.6, -11))]}
def go(n):
    d = getattr(S, n)(); q = list(d.c); x0, x1, z0, z1 = (f(p[i] for p in q) for i in (0, 2) for f in (min, max)); h = max(p[1] for p in q); half = max(x1, -x0, z1, -z0) + 40; c = City('x', half, -112, 896, 'stone'); c.H[:] = 96; c.C[:] = c.col([(-3, 0, 'gray_concrete')]); c.draw(n, d); c.stand(n, 0, 96, 0, 0); raw = OUT + 'nw_%s.raw' % n; c.raw(raw, table()); f = max(x1 - x0, z1 - z0, h * 1.3)
    sh = [(OUT + 'nw_%s_0.png' % n, (f * .62, 96 + h * .75, z1 + f * .62), (0, 96 + h * .42, 0), 60, (900, 620), 4)] + [(OUT + 'nw_%s_%d.png' % (n, i + 1), e, t, 84, (900, 620), 4) for i, (e, t) in enumerate(getattr(S, 'LOOK', {}).get(n) or IN.get(n, []))]; look(raw, sh, 'night'); os.remove(raw); return [s[0] for s in sh]
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as p: L = [f for r in p.map(go, sys.argv[1].split(',')) for f in r]
    o = Image.new('RGB', (1808, -(-len(L) // 2) * 624)); [o.paste(Image.open(f).convert('RGB'), (i % 2 * 904, i // 2 * 624)) for i, f in enumerate(L)]; o.save(OUT + 'nw.jpg', quality=86); print(len(L))
