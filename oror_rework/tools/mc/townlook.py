"""townlook2.py <colors.json> <out dir> [--row=a,b,...] [names...]: a country's town as streets: two rows that face each other over a street, and each house by itself."""
import importlib, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from grandlook import LAND  # noqa: E402
MODS = ('town_west', 'town_wa', 'town_heian', 'town_kara', 'town_sand', 'town_terra', 'town_snow', 'town_jungle', 'town_dark', 'town_ash', 'town_ice'); TOWNS = {}
for m in MODS:
    if os.path.exists(os.path.join(HERE, m + '.py')): TOWNS.update(importlib.import_module(m).TOWNS)
if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if not v.startswith('--')]; opt = {v.split('=')[0]: v.split('=', 1)[1] for v in sys.argv[1:] if v.startswith('--')}; col, out = a[:2]; NB = os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'); ps = []
    for n in a[2:] or TOWNS:
        t = time.time(); P = dict(LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); sz = {}
        for b, left in TOWNS[n](P):
            s = b.save(out); sz[b.nm] = s; print(n, b.nm, s, ('NOT IN: ' + ', '.join(left)) if left else '')
        print('%.1fs' % (time.time() - t), flush=True); parts = []; zf = 0
        for row in (('tower', 'barracks', 'tavern', 'gate'), ('home_1', 'home_2', 'home_3', 'forge', 'store', 'corner')):
            d = max(sz[q][2] for q in row if q in sz); x = 0
            for q in row:
                if q in sz: parts.append('%s/growth/%s/%s.nbt@%d,0,%d' % (out, n, q, x, zf + d - sz[q][2])); x += sz[q][0] + 3
            zf += d + 7
        gr = '--ground=' + ('sand' if 'sand' in n else 'snow_block' if n in ('dark_ice', 'folk_snow') else 'red_sand' if 'terra' in n else 'coarse_dirt' if n == 'dark' else 'blackstone' if n == 'dark_ash' else 'grass_block')
        for v in opt.get('--views', 'se:0.5,low:0.42').split(','): ps.append(subprocess.Popen([sys.executable, NB, col, '%s/T_%s_%s.png' % (out, n, v.split(':')[0]), v] + parts + ['--size=1800x1000', gr]))
        for q in filter(None, opt.get('--one', '').split(',')): ps.append(subprocess.Popen([sys.executable, NB, col, '%s/O_%s_%s.png' % (out, n, q), 'se:.9', '%s/growth/%s/%s.nbt@0,0,0' % (out, n, q), '--size=900x900', gr]))
        while sum(p.poll() is None for p in ps) >= 4: time.sleep(.2)
    [q.wait() for q in ps]
