"""grid.py: the whole capital template as numpy arrays, fast (r88).

    g = grid.load(folder)   -> grid.Grid: .ids (uint16 [x, y, z], x and z from -640, y from 48), .names (id -> state key)
    g.at(x, y, z)            the state key at save coordinates
"""
import numpy as np
import template_io, anvil, anvil_edit

X0, Z0, Y0, H = -640, -640, 48, 144


class Grid:
    def __init__(self, ids, names):
        self.ids, self.names = ids, names

    def at(self, x, y, z):
        return self.names[self.ids[x - X0, y - Y0, z - Z0]]

    def mask(self, pred):
        """Bool array, true where pred(state key) holds."""
        lut = np.array([bool(pred(n)) for n in self.names])
        return lut[self.ids]


def load(folder):
    t = template_io.Template(folder)
    names, index = ['minecraft:air'], {'minecraft:air': 0}
    ids = np.zeros((1280, H, 1280), np.uint16)
    for (cx, cz) in t.index:
        nbt = t.chunk(cx, cz)
        x0, z0 = cx * 16 - X0, cz * 16 - Z0
        have = set()
        for sec in nbt['sections']:
            sy = anvil.val(sec['Y'])
            if not 3 <= sy <= 11 or sec.get('block_states') is None:
                continue
            pal, idx = anvil_edit.decode(sec['block_states'])
            lut = np.zeros(len(pal), np.uint16)
            for i, p in enumerate(pal):
                k = template_io.norm(anvil_edit.key(p))
                if k not in index:
                    index[k] = len(names)
                    names.append(k)
                lut[i] = index[k]
            a = lut[np.asarray(idx).reshape(16, 16, 16)]          # [y, z, x]
            ids[x0:x0 + 16, sy * 16 - Y0:sy * 16 - Y0 + 16, z0:z0 + 16] = a.transpose(2, 0, 1)
            have.add(sy)
        for sy in range(3, 12):
            if sy not in have and sy * 16 < template_io.GROUND:
                k = 'minecraft:dirt'
                if k not in index:
                    index[k] = len(names)
                    names.append(k)
                ids[x0:x0 + 16, sy * 16 - Y0:sy * 16 - Y0 + 16, z0:z0 + 16] = index[k]
    return Grid(ids, names)
