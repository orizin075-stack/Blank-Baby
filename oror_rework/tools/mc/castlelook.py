"""castlelook.py <colors.json> <out dir> [names...]: a castle, saved to a scratch folder and pictured from two sides."""
import importlib, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import growthstyles as Y  # noqa: E402
import growthgen as G  # noqa: E402
import castles_a  # noqa: E402
mods = [castles_a]
for m in ('castles_b', 'castles_c'):
    try: mods.append(importlib.import_module(m))
    except ModuleNotFoundError: pass
ALL = {}; [ALL.update(m.CASTLES) for m in mods]
LAND = {P['dir']: P for P in Y.LANDS}; LAND['folk'] = G.FOLK; LAND['dark'] = G.DARK
if __name__ == '__main__':
    col, out = sys.argv[1:3]; NB = os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'); ps = []
    for n in sys.argv[3:] or ALL:
        P = dict(LAND[n]); P['dir'] = n; p = ALL[n](P); print(n, p.save(out))
        for v in ('se', 'sw', 'low'):
            ps.append(subprocess.Popen([sys.executable, NB, col, '%s/%s_%s.png' % (out, n, v), v + (':0.82' if v != 'low' else ':0.7'), '%s/growth/%s/keep.nbt@0,0,0' % (out, n), '--size=900x760']))
    [q.wait() for q in ps]
