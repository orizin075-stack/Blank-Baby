"""vegas_in.py <site,...>: the halls of the great houses from within, two looks each."""
import os, sys
import vegas_halls as H
import vegas_sites as S
from metro import City, look, table
from vol3 import stand
OUT = '/tmp/claude-0/s/744839924422/scratchpad/'
def go(n):
    V = getattr(S, n)(); half = max(V.w, V.d) // 2 + 20; c = City('x', half, -112, 896, 'stone'); c.H[:] = 96; c.C[:] = c.col([(-3, 0, 'gray_concrete')]); cx, cz = -(V.x0 + V.w // 2), -(V.z0 + V.d // 2); stand(c, n, V, cx, 96, cz, (0,)); raw = OUT + 'vi_%s.raw' % n; c.raw(raw, table()); hx, hz, R, h = H.HALLS[n][:4]; X, Z = cx + hx, cz + hz
    look(raw, [(OUT + 'vi_%s_0.png' % n, (X + 6, 96 + 6, Z + R + 9), (X - 2, 96 + 5.5, Z - 4), 88, (760, 480), 4), (OUT + 'vi_%s_1.png' % n, (X + R - 2, 96 + 3, Z - R + 4), (X - 6, 96 + h - 3, Z + 8), 88, (760, 480), 4)], 'night', (X - 60, Z - 60, X + 60, Z + 60)); os.remove(raw)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image
    N = sys.argv[1].split(',')
    with ProcessPoolExecutor(3) as p: list(p.map(go, N))
    o = Image.new('RGB', (4 * 504, (len(N) + 1) // 2 * 322))
    for i, n in enumerate(N): [o.paste(Image.open(OUT + 'vi_%s_%d.png' % (n, k)).convert('RGB').resize((500, 316)), ((i % 2 * 2 + k) * 504, i // 2 * 322)) for k in (0, 1)]
    o.save(OUT + 'zz.jpg', quality=88)
