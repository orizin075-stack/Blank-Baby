"""jfr print --events jdk.GCHeapSummary,jdk.GarbageCollection x.jfr | gc_scenes.py <result.txt>: (r119) the memory, window by window: what is still held after a collection, the longest and the whole of the pauses."""
import collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jfr_top import tod
win = []
for line in open(sys.argv[1], encoding='utf-8', errors='replace'):
    m = re.search(r'PERF-WINDOW (\S+) (\S+) (\S+)', line)
    if m: win.append((tod(m[2]), tod(m[3]), m[1]))
U = {'B': 1e-6, 'bytes': 1e-6, 'kB': 1e-3, 'MB': 1, 'GB': 1000}; ms = {'s': 1000, 'ms': 1, 'us': 1e-3, 'ns': 1e-6}
L, cur = [], None
for line in sys.stdin:
    if line.startswith('jdk.'): cur = {'k': line.split()[0]}; continue
    s = line.strip()
    if cur is None: continue
    m = re.match(r'(startTime|when|heapUsed|sumOfPauses|longestPause|name|cause|committedSize) = (.*)', s)
    if m: cur[m[1]] = m[2].strip('"')
    if line.startswith('}'): L.append(cur); cur = None
def num(v, u): a = v.split(); return float(a[0]) * u[a[1]]
for a, b, n in win + [(0, 1e9, 'the whole run')]:
    after = [num(e['heapUsed'], U) for e in L if e['k'] == 'jdk.GCHeapSummary' and e.get('when') == 'After GC' and a <= tod(e['startTime'].split()[0]) <= b]
    g = [e for e in L if e['k'] == 'jdk.GarbageCollection' and a <= tod(e['startTime'].split()[0]) <= b]
    p = [num(e['sumOfPauses'], ms) for e in g]
    print('%-26s after a collection: least %5.0f MB, most %5.0f MB; %3d collections, pauses %6.0f ms in all, longest %5.0f ms; %s' % (n, min(after, default=0), max(after, default=0), len(g), sum(p), max(p, default=0), dict(collections.Counter(e.get('name') for e in g))))
