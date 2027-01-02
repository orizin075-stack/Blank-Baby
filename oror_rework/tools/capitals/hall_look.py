"""hall_look.py <style> <carpets a,b> <wood> [hall wall glass light]: one gaming hall by itself, seen from its ways."""
import os, sys
import numpy as np
from PIL import Image
import vegas_kit as K
from metro import City, look, table
from vol3 import Vol, stand
OUT = '/tmp/claude-0/s/744839924422/scratchpad/'
def go(a):
    k, style, ca, wood, wall, glass, glow = a; V = Vol(-70, 0, -62, 70, 22, 62); P = K.box(V, -64, -56, 64, 56); K.hall(V, P, 0, 13, wall, glass, carpets=ca, wood=wood, light=glow, glow=glow, style=style)
    c = City('x', 96, -112, 896, 'stone'); c.H[:] = 96; c.C[:] = c.col([(-3, 0, 'gray_concrete')]); stand(c, 'h', V, 0, 96, 0, (0,)); raw = OUT + 'hl_%d.raw' % k; c.raw(raw, table())
    sh = [(OUT + 'hl_%d_%d.png' % (k, i), e, t, 80, (900, 560), 4) for i, (e, t) in enumerate((((2, 98.8, 50), (8, 99, 0)), ((34, 98.8, 2), (-30, 100, 6)), ((-29, 104, 34), (10, 97, -12)), ((44, 99, -26), (10, 98.5, -12))))]
    look(raw, sh, 'night', (-70, -62, 70, 62)); os.remove(raw); return k
if __name__ == '__main__':
    import vegas_floor as F
    SET = [(0, ('red', 'yellow'), 'dark_oak', 'white_concrete', 'red_stained_glass', F.WARM), (1, ('blue', 'light_blue'), 'spruce', 'smooth_quartz', 'orange_stained_glass', F.COOL), (2, ('green', 'lime'), 'jungle', 'green_terracotta', 'lime_stained_glass', F.GREEN), (3, ('purple', 'magenta'), 'warped', 'black_concrete', 'light_blue_stained_glass', F.COOL), (4, ('red', 'orange'), 'mangrove', 'smooth_sandstone', 'orange_stained_glass', F.AMBER), (5, ('green', 'white'), 'oak', 'white_terracotta', 'yellow_stained_glass', F.WARM)]
    N = [int(x) for x in sys.argv[1].split(',')]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as p: list(p.map(go, [(k,) + SET[k] for k in N]))
    o = Image.new('RGB', (1804, len(N) * 1124))
    for i, k in enumerate(N): [o.paste(Image.open(OUT + 'hl_%d_%d.png' % (k, q)).convert('RGB'), (q % 2 * 904, i * 1124 + q // 2 * 562)) for q in range(4)]
    o.save(OUT + 'zh.jpg', quality=86)
