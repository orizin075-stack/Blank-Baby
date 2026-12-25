"""grandlook.py <colors.json> <out dir> [--views=se,low,...] [names...]: a great castle, saved to a scratch folder and pictured."""
import importlib, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import growthgen as G, growthstyles as Y  # noqa: E402
LAND = {P['dir']: P for P in Y.LANDS}; LAND['folk'] = G.FOLK; LAND['dark'] = G.DARK
ALL = {}
for m in ('grand_west', 'grand_wa', 'grand_heian', 'grand_kara', 'grand_sand', 'grand_terra', 'grand_snow', 'grand_jungle', 'grand_dark', 'grand_ash', 'grand_ice'):
    if os.path.exists(os.path.join(HERE, m + '.py')): ALL.update(importlib.import_module(m).CASTLES)


def make(n):
    P = dict(LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); return ALL[n](P)


if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if not v.startswith('--')]; opt = {v.split('=')[0]: v.split('=', 1)[1] for v in sys.argv[1:] if v.startswith('--')}; col, out = a[:2]; NB = os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'); ps = []
    for n in a[2:] or ALL:
        t = time.time(); k = make(n); print(n, k.save(out), '%.1fs' % (time.time() - t), flush=True)
        for v in opt.get('--views', 'se,low').split(','):
            w, _, d = v.partition(':'); ps.append(subprocess.Popen([sys.executable, NB, col, '%s/G_%s_%s.png' % (out, n, w), w + ':' + (d or ('.8' if w != 'low' else '.66')), '%s/growth/%s/keep.nbt@0,0,0' % (out, n), '--size=' + opt.get('--size', '1300x1000')] + (['--cut=' + opt['--cut']] if '--cut' in opt else [])))
        while sum(p.poll() is None for p in ps) >= 3: time.sleep(.2)
    [q.wait() for q in ps]
