"""sq.py <colors.json> <out>: the ten squares side by side."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import squares; from grandlook import LAND
col, out = sys.argv[1:3]; a = []; i = 0
for n in squares.MOD:
    P = dict(LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); k = squares.square(P); s = k.save(out); lo, hi = k.bounds(); print(n, s, lo, hi); a.append('%s/growth/%s/square.nbt@%d,0,%d' % (out, n, i % 5 * 20, i // 5 * 21)); i += 1
subprocess.run([sys.executable, os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'), col, out + '/squares.png', 'se:.55'] + a + ['--size=1800x1000', '--ground=grass_block'])
