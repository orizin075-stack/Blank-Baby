"""fieldguns.py <template dir> [report.json]: the capital's weapons on the land too, not only on its walls (r86, the user:
"陸上にも置いてねきちんと").

The capital's 168 guns stood on its walls, in its casemates and on its redoubts' platforms, its anti-aircraft guns on pads
among the inner fields; on the open land round it (the outer belt beyond the outermost wall, cleared of rubble in r85)
there was not one. Now each of its four sides has, out in the belt, a line of field positions:
  * four field gun emplacements (Mle 1934 and BL-132 in turn): a pad of polished andesite five across, a parapet of
    stone brick slabs round it (half a block high, so the gun fires over it), open at the back;
  * two anti-aircraft positions (HPJ-11) the same way, with nothing over them for the sky;
  * two tank positions (M1A2, T-90A): a hardstand of stone bricks nine long and five wide, crewed (driver and gunner).
Each one faces out from the capital. A place is taken only where the land is the belt's own grass, level, open to the
sky, with no field, water, path or road on it, and nothing built within four blocks of it; the search goes along the side
from where it is wanted until such a place is found.
"""
import sys, os, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import template_io

GROUND = template_io.GROUND
SOIL = ('grass_block', 'dirt', 'coarse_dirt', 'podzol')
OPEN = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'cornflower', 'allium',
        'azure_bluet', 'oxeye_daisy', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip')
PAD = 'minecraft:polished_andesite'
RIM = 'minecraft:stone_brick_slab[type=bottom,waterlogged=false]'
STAND = 'minecraft:stone_bricks'
# (kind, vehicle, seats, still, where along the side) for each side
PLAN = [('field', 'mle_1934', 1, True, -430), ('field', 'bl_132', 1, True, -250), ('field', 'bl_132', 1, True, 250),
        ('field', 'mle_1934', 1, True, 430), ('field_aa', 'hpj_11', 1, True, -340), ('field_aa', 'hpj_11', 1, True, 340),
        ('field_tank', 'm_1a_2', 2, False, -150), ('field_tank', 't_90a', 2, False, 150)]
SIDES = [((1, 0), -90.0), ((-1, 0), 90.0), ((0, 1), 0.0), ((0, -1), 180.0)]   # (outward, yaw facing outward)
RINGS = (560, 545, 575, 530, 590)


def name(st):
    return None if st is None else st.split('[')[0].split(':')[-1]


class Land:
    def __init__(self, t):
        self.t = t
        self.cache = {}

    def column(self, x, z):
        """'soil' (level open grass), 'built' (anything made at or above the ground), or 'other'."""
        k = (x, z)
        c = self.cache.get(k)
        if c is None:
            g = name(self.t.get(x, GROUND, z))
            above = [name(self.t.get(x, y, z)) for y in range(GROUND + 1, GROUND + 24)]
            if g in SOIL and all(a in OPEN for a in above):
                c = 'soil'
            elif all(a in OPEN or a is None for a in above) and g in SOIL + ('water', 'gravel', 'sand', 'stone'):
                c = 'other'
            else:
                c = 'built'
            self.cache[k] = c
        return c

    def fits(self, cx, cz, hx, hz):
        """A place (half sizes hx, hz) of open grass with nothing built within four blocks of it."""
        for x in range(cx - hx - 4, cx + hx + 5):
            for z in range(cz - hz - 4, cz + hz + 5):
                c = self.column(x, z)
                inside = abs(x - cx) <= hx + 1 and abs(z - cz) <= hz + 1
                if c == 'built' or inside and c != 'soil':
                    return False
        return True


def main():
    folder = sys.argv[1]
    t = template_io.Template(folder)
    land = Land(t)
    path = os.path.join(folder, 'garrison.json')
    g = json.load(open(path))
    entries = g['entries']
    entries[:] = [e for e in entries if e.get('post') not in ('field', 'field_aa', 'field_tank')]
    placed, missing = [], []
    taken = []
    for (ox, oz), yaw in SIDES:
        for kind, vehicle, seats, still, along in PLAN:
            tank = kind == 'field_tank'
            found = None
            for shift in range(0, 61, 3):
                for s in ((shift,) if shift == 0 else (shift, -shift)):
                    for r in RINGS:
                        a = along + s
                        cx, cz = (r * ox, a) if ox else (a, r * oz)
                        # a tank's hardstand lies along the way it faces
                        hx, hz = ((4, 2) if ox else (2, 4)) if tank else (3, 3)
                        if any(abs(cx - px) < 14 and abs(cz - pz) < 14 for px, pz in taken):
                            continue
                        if land.fits(cx, cz, hx, hz):
                            found = (cx, cz, hx, hz)
                            break
                    if found:
                        break
                if found:
                    break
            if not found:
                missing.append({'side': [ox, oz], 'kind': kind, 'along': along})
                continue
            cx, cz, hx, hz = found
            taken.append((cx, cz))
            if tank:
                for x in range(cx - hx, cx + hx + 1):
                    for z in range(cz - hz, cz + hz + 1):
                        t.set(x, GROUND, z, STAND)
                        for y in range(GROUND + 1, GROUND + 4):
                            t.set(x, y, z, 'minecraft:air')
            else:
                for x in range(cx - 3, cx + 4):
                    for z in range(cz - 3, cz + 4):
                        edge = max(abs(x - cx), abs(z - cz)) == 3
                        t.set(x, GROUND, z, PAD)
                        for y in range(GROUND + 1, GROUND + 4):
                            t.set(x, y, z, 'minecraft:air')
                        # the back of the parapet is open: the way in, toward the capital
                        back = (x - cx) * ox + (z - cz) * oz <= -2 and abs((x - cx) * oz + (z - cz) * ox) <= 1
                        if edge and not back:
                            t.set(x, GROUND + 1, z, RIM)
            e = {'role': 'TANK', 'x': cx, 'y': GROUND + 1, 'z': cz, 'yaw': yaw, 'post': kind, 'vehicle': vehicle, 'seats': seats}
            if still:
                e['still'] = True
            entries.append(e)
            placed.append(e)
    t.save()
    json.dump(g, open(path, 'w'), ensure_ascii=False, indent=0)
    report = {'placed': len(placed), 'missing': missing, 'byKind': dict(collections.Counter(e['post'] for e in placed)),
              'posts': [[e['post'], e['vehicle'], e['x'], e['z']] for e in placed]}
    print(json.dumps({k: v for k, v in report.items() if k != 'posts'}))
    if len(sys.argv) > 2:
        json.dump(report, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
