"""jfr print --events jdk.ThreadPark,jdk.JavaMonitorEnter,jdk.FileRead x.jfr | jfr_waits.py <result.txt>: (r119) what the server's and the drawing thread stood still for, window by window: who asked, how long in all, the longest."""
import collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jfr_top import FRAME, tod
win = []
for line in open(sys.argv[1], encoding='utf-8', errors='replace'):
    m = re.search(r'PERF-WINDOW (\S+) (\S+) (\S+)', line)
    if m: win.append((tod(m[2]), tod(m[3]), m[1]))
MS = {'s': 1000, 'ms': 1, 'us': 1e-3, 'ns': 1e-6, 'm': 60000}
DULL = re.compile(r'^(java\.|jdk\.|sun\.|it\.unimi|com\.google)|managedBlock|BlockableEventLoop|waitForTasks|ServerChunkCache\.(getChunk|lambda)|Level\.(getChunk|getChunkAt|getBlockState|getFluidState|getHeight)$|LevelReader\.|mixinextras|PathNavigationRegion')
sums = collections.defaultdict(lambda: [0, 0.0, 0.0]); cur = None; inside = False
for line in sys.stdin:
    if line.startswith('jdk.'): cur = dict(k=line.split()[0][4:], f=[]); inside = False; continue
    if cur is None: continue
    s = line.strip()
    m = re.match(r'(startTime|duration|eventThread) = (.*)', s)
    if m: cur[m[1]] = m[2]; continue
    if s.startswith('stackTrace = ['): inside = True; continue
    if inside and s == ']': inside = False; continue
    if inside:
        m = FRAME.match(line)
        if m: cur['f'].append(m[1])
        continue
    if line.startswith('}'):
        t = re.match(r'"(.*?)"', cur.get('eventThread', '')); t = t[1] if t else ''
        if t in ('Server thread', 'main', 'Render thread') and 'duration' in cur and cur['f']:
            a = cur['duration'].split(); d = float(a[0]) * MS.get(a[1], 1); at = tod(cur['startTime'].split()[0]); w = next((n for x, y, n in win if x <= at <= y), 'before or between')
            f = [x for x in cur['f'] if not DULL.search(x)]
            if not any('waitUntilNextTick' in x for x in cur['f'][:14]):
                q = sums[(w, t, cur['k'], ' < '.join('.'.join(x.split('.')[-2:]) for x in f[:7]))]; q[0] += 1; q[1] += d; q[2] = max(q[2], d)
        cur = None
for n in [x[2] for x in win] + ['before or between']:
    print('\n######## ' + n)
    for (w, t, k, p), (c, d, top) in sorted(((k, v) for k, v in sums.items() if k[0] == n), key=lambda q: -q[1][1])[:14]:
        print('  %-7s %7.0f ms in %3d, longest %5.0f  %s  %s' % (t[:6], d, c, top, k, p[:330]))
