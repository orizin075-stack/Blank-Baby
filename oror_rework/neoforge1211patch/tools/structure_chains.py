"""structure_chains.py <overlay dir> <name ...>: hang the lanterns of OROR's structure templates (r112).

A lantern set to hang with nothing over it (the kingdom's houses, shops and halls, the villager fortress: one block or
more under the ceiling) hung in the air, and fell off as an item as soon as a block beside it changed. Between it and the
ceiling, up to five blocks up, a chain is set; one standing right on a floor with no ceiling near stands instead.
The templates in the overlay are rewritten in place.
"""
import gzip, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'citadel'))
import anvil
from anvil import Typed, val

OPEN = ('minecraft:air', 'minecraft:cave_air', 'minecraft:structure_void')


def hang(nbt):
    pal = nbt['palette']

    def state(name, props):
        for i, p in enumerate(pal):
            if p['Name'] == name and {k: val(v) for k, v in (p.get('Properties') or {}).items()} == props:
                return i
        pal.append({'Name': name, 'Properties': dict(props)})
        return len(pal) - 1

    names = [p['Name'] for p in pal]
    lantern = {i: p for i, p in enumerate(pal) if p['Name'] in ('minecraft:lantern', 'minecraft:soul_lantern')
               and val((p.get('Properties') or {}).get('hanging', 'false')) == 'true'}
    at = {tuple(val(v) for v in b['pos']): b for b in nbt['blocks']}
    is_open = lambda q: q not in at or val(at[q]['state']) >= len(names) or names[val(at[q]['state'])] in OPEN
    todo = [(q, b) for q, b in at.items() if val(b['state']) in lantern and is_open((q[0], q[1] + 1, q[2]))]
    chain = state('minecraft:chain', {'axis': 'y', 'waterlogged': 'false'}) if todo else None
    chains = stood = left = 0
    for (x, y, z), b in todo:
        up = next((d for d in range(2, 6) if not is_open((x, y + d, z))), 0)
        if not is_open((x, y - 1, z)):
            p = lantern[val(b['state'])]
            b['state'] = Typed(3, state(p['Name'], {'hanging': 'false', 'waterlogged': 'false'}))
            stood += 1
        elif up:
            for d in range(1, up):
                q = (x, y + d, z)
                if q in at:
                    at[q]['state'] = Typed(3, chain)
                else:
                    nbt['blocks'].append({'state': Typed(3, chain), 'pos': [Typed(3, v) for v in q]})
                chains += 1
        else:
            left += 1
    return {'lanterns': len(todo), 'chains': chains, 'stood': stood, 'left': left}


if __name__ == '__main__':
    base = os.path.join(sys.argv[1], 'data/oror_supreme_bosses/structure')
    for name in sys.argv[2:]:
        path = os.path.join(base, name + '.nbt')
        raw = gzip.decompress(open(path, 'rb').read())
        nbt = anvil.read_nbt_typed(raw)
        assert anvil.write_nbt(nbt) == raw, 'the template does not come back unchanged'
        print(name, hang(nbt), flush=True)
        with open(path, 'wb') as f:
            f.write(gzip.compress(anvil.write_nbt(nbt), 6, mtime=0))
