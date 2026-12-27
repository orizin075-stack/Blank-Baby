"""motion_sheet.py <jar> ...: how each Epic Fight biped animation of the given jars moves, in numbers: its length and,
at eight moments of it, where the joints of the body are (blocks from the feet, x right, y forward, z up; the step
forward left in), a 32nd of a block to the unit. Printed as one compressed block between two marks, for the log.
To choose a motion that says what a technique's text says (r117); nothing of the files themselves is kept.
Reads jars as zip files only."""
import base64, json, re, sys, zipfile, zlib

SHOW = ['Root', 'Chest', 'Head', 'Arm_R', 'Hand_R', 'Tool_R', 'Arm_L', 'Hand_L', 'Tool_L', 'Thigh_R', 'Leg_R', 'Thigh_L', 'Leg_L']
MOMENTS = 8
SKIP = re.compile(r'(^|/)(data|property|properties)/')
QUIET = re.compile(r'(^|/)living/')


def mul(a, b):
    return [sum(a[r * 4 + k] * b[k * 4 + c] for k in range(4)) for r in range(4) for c in range(4)]


def matrix(v):
    """An older file has the 4x4 itself; a newer one its place, turn (w x y z) and size."""
    if isinstance(v, dict):
        p, q, s = v.get('loc', [0, 0, 0]), v.get('rot', [1, 0, 0, 0]), v.get('sca', [1, 1, 1])
        w, x, y, z = q
        return [(1 - 2 * (y * y + z * z)) * s[0], 2 * (x * y - z * w) * s[1], 2 * (x * z + y * w) * s[2], p[0],
                2 * (x * y + z * w) * s[0], (1 - 2 * (x * x + z * z)) * s[1], 2 * (y * z - x * w) * s[2], p[1],
                2 * (x * z - y * w) * s[0], 2 * (y * z + x * w) * s[1], (1 - 2 * (x * x + y * y)) * s[2], p[2], 0, 0, 0, 1]
    return v if len(v) == 16 else [c for row in v for c in row]


def at(sheet, t):
    times, mats = sheet['time'], sheet['transform']
    i = 0
    while i + 1 < len(times) and times[i + 1] <= t + 1e-4:
        i += 1
    return matrix(mats[i])


jars = [(p, zipfile.ZipFile(p)) for p in sys.argv[1:]]
for p, z in jars:
    if 'efis' in p:
        print('EFIS', ' '.join(n for n in z.namelist() if 'animmodels' in n)[:6000])
tree, bind = {}, {}
for p, z in jars:
    if 'assets/epicfight/animmodels/entity/biped.json' in z.namelist():
        arm = json.loads(z.read('assets/epicfight/animmodels/entity/biped.json'))['armature']

        def walk(node, parent):
            tree[node['name']] = parent
            if 'transform' in node:
                bind[node['name']] = matrix(node['transform'])
            for c in node.get('children', []):
                walk(c, node['name'])
        for root in arm['hierarchy']:
            walk(root, None)
print('joints', list(tree))

table, bad, odd = [], 0, {}
for p, z in jars:
    n0 = len(table)
    for n in sorted(z.namelist()):
        m = re.match(r'assets/([^/]+)/animmodels/animations/(.+)\.json$', n)
        if not m or SKIP.search(m.group(2)) or QUIET.search(m.group(2)) and m.group(1) == 'epicfight':
            continue
        try:
            d = json.loads(z.read(n))
            a = {j['name']: j for j in d['animation']}
            if 'Torso' not in a and 'Chest' not in a:
                continue
            end = max(max(j['time']) for j in a.values() if j['time'])
            frames = []
            for k in range(MOMENTS):
                t, world, row = end * k / (MOMENTS - 1), {}, []
                for j, up in tree.items():
                    l = at(a[j], t) if j in a and a[j]['time'] else bind.get(j)
                    if l is None:
                        continue
                    world[j] = mul(world[up], l) if up in world else l
                for j in SHOW:
                    w = world.get(j)
                    row += [max(-32000, min(32000, round(w[i] * 32))) for i in (3, 7, 11)] if w else [0, 0, 0]
                frames.append(row)
            table.append([m.group(1) + ':' + m.group(2), round(end, 2), frames])
        except Exception as e:
            bad += 1
            odd.setdefault(repr(e)[:80], n)
    print(p.split('/')[-1], len(table) - n0)
print('read', len(table), 'refused', bad, dict(list(odd.items())[:5]))
raw = base64.b85encode(zlib.compress(json.dumps(table, separators=(',', ':')).encode(), 9)).decode()
print('MOTIONS-BEGIN', len(raw))
for i in range(0, len(raw), 4000):
    print('M|' + raw[i:i + 4000])
print('MOTIONS-END')
