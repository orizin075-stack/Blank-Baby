"""vegas_look.py <site,...>: each great house alone on asphalt at night."""
import os, sys
import numpy as np
import vegas_sites as S
from metro import City, look, table
from vol3 import stand
OUT = '/tmp/claude-0/s/744839924422/scratchpad/'
def go(n, shots=None, size=(760, 560)):
    V = getattr(S, n)(); half = max(V.w, V.d) // 2 + 70; c = City('x', half, -112, 896, 'stone'); c.H[:] = 96; c.C[:] = c.col([(-3, 0, 'gray_concrete')]); cx, cz = -(V.x0 + V.w // 2), -(V.z0 + V.d // 2); stand(c, n, V, cx, 96, cz, (0,)); raw = OUT + 'vg_%s.raw' % n; c.raw(raw, table()); h = V.y0 + V.h; far = max(V.w, V.d, h * 1.1)
    sh = [(OUT + 'vg_%s_0.png' % n, (far * .95, 96 + h * .55, far * .62), (0, 96 + h * .38, 0), 52, size, 4), (OUT + 'vg_%s_1.png' % n, (cx + V.x0 + V.w + 26, 99, cz + 34), (cx + V.x0 + V.w * .5, 96 + h * .28, cz), 82, size, 4)]; look(raw, sh, 'night'); os.remove(raw)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image
    N = sys.argv[1].split(',')
    with ProcessPoolExecutor(3) as p: list(p.map(go, N))
    o = Image.new('RGB', (min(3, len(N)) * 640, (len(N) + 2) // 3 * 944))
    for i, n in enumerate(N): [o.paste(Image.open(OUT + 'vg_%s_%d.png' % (n, k)).convert('RGB').resize((636, 468)), (i % 3 * 640, i // 3 * 944 + k * 472)) for k in (0, 1)]
    o.save(OUT + 'zz.jpg', quality=88)
