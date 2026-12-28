"""The wild land about each great city, worked out from a rule and kept nowhere: the same rule stands in metro/MetroLand.java (a map of it would have been half a megabyte for each city)."""
import numpy as np


def vnoise(x, z, cell, seed, octaves=3):
    """Smooth noise from -1 to 1, the same in both languages (the lattice's values come from a hash)."""
    out = np.zeros(np.broadcast(x, z).shape); amp, tot = 1., 0.
    for o in range(octaves):
        s = float(max(2, cell >> o)); fx, fz = x / s, z / s; ix, iz = np.floor(fx).astype(np.int64), np.floor(fz).astype(np.int64); tx, tz = fx - ix, fz - iz; tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)

        def v(i, k):
            h = (i * 374761393 + k * 668265263 + (seed + o) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16; return (h & 0xffff) / 32767.5 - 1
        a, b, c, d = v(ix, iz), v(ix + 1, iz), v(ix, iz + 1), v(ix + 1, iz + 1); out += amp * ((a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz); tot += amp; amp *= .5
    return out / tot


def purgatory(x, z):
    """A sea of fire at 147, the city's rock falling to it in cliffs, crags of basalt standing out of it. Returns ground, depth of rock (None: all the way), which of the land's columns."""
    r = np.hypot(x, z); e = r - 1035; n, m = vnoise(x, z, 96, 3), vnoise(x, z, 24, 40, 2); shore = np.clip((e - 24 + n * 40) / 30, 0, 1); crag = np.clip((n - .36) * 3.2, 0, 1) * np.clip((e - 60) / 60, 0, 1)
    g = np.floor(161 - shore ** 1.4 * 26 + m * 1.6 + crag * 66 + np.where(crag > 0, m * 7, 0) + .5).astype(int); fire = g < 148; k = np.where(m > .42, 3, np.where(m > .12, 2, np.where(m > -.3, 1, 0))); bed = np.clip(g, 130, 145)
    return np.where(fire, bed, g), None, np.where(fire, 4 + bed - 130, k)


PURGATORY = [[(-3, 0, 'smooth_basalt')], [(-3, 0, 'blackstone')], [(-3, 0, 'basalt[axis=y]')], [(-3, 0, 'smooth_basalt')]] + [[(-1, 0, 'magma_block'), (1, 147 - v, 'lava')] for v in range(130, 146)]


def terminus(x, z):
    """An island eight-cornered as the document has it: bastions of rock and cliffs in turn about a radius of 1,120; under it the rock hangs down deepest in the middle; small islands lie about it."""
    r = np.hypot(x, z); a = np.arctan2(z, x); star = 1090 + 34 * np.sign(np.cos(8 * a)) * np.abs(np.cos(8 * a)) ** .45; n, m = vnoise(x, z, 120, 7), vnoise(x, z, 22, 50, 2); rim = star + n * 26 - r; g = np.floor(np.where(rim > 70, 96, 96 - np.clip((70 - rim) / 70, 0, 1) ** 2 * 22 + m * 2.4) + .5).astype(int)
    d = np.clip(rim, 0, 1100); b = np.floor(g - 6 - 150 * (d / 1100) ** .62 - np.abs(n) * 26 * np.clip(d / 90, 0, 1) + m * 6 + .5).astype(int)
    # islets: one in some of the squares of 190 blocks beyond the shore
    ix, iz = np.floor(x / 190.).astype(np.int64), np.floor(z / 190.).astype(np.int64); q = lambda s: vnoise(ix + .0, iz + .0, 2, s, 1); h = lambda s: ((lambda v: ((((v ^ (v >> 13)) * 1274126177) & 0xffffffff) >> 8 & 0xffff) / 65535.)((ix * 374761393 + iz * 668265263 + s * 1274126177) & 0xffffffff))
    cx, cz, rad = (ix + .3 + .4 * h(61)) * 190, (iz + .3 + .4 * h(62)) * 190, 16 + 34 * h(63); far = np.hypot(cx, cz); w = rad - np.hypot(x - cx, z - cz) + m * 5; isle = (rim <= 0) & (w > 0) & (far > 1210) & (h(64) < .42); ig = np.floor(70 + 90 * h(65) + np.minimum(w, 8) * .3 + m * 1.5 + .5).astype(int); ib = np.floor(ig - 3 - w * 1.15 - np.abs(m) * 5 + .5).astype(int)
    solid = rim > 0; return np.where(solid, g, np.where(isle, ig, -32768)), np.where(solid, b, np.where(isle, ib, -32768)), np.where(m > .35, 1, 0)


TERMINUS = [[(-2, 0, 'end_stone')], [(-2, 0, 'end_stone_bricks')]]


def jackpot(x, z):
    """A plain by a bay: the sea in the west and south-west, dunes at its edge, low hills in the north and east."""
    r = np.hypot(x, z); n, m = vnoise(x, z, 220, 11), vnoise(x, z, 30, 60, 2); coast = -1130 - n * 60 + np.clip(-z, 0, 9999) * .12 - x; hill = np.clip((r - 1330 + n * 120) / 300, 0, 1); hill = hill * hill * (3 - 2 * hill)
    g = 96 + hill * (46 + 40 * n) + m * 1.2 * np.clip((r - 1290) / 40, 0, 1); g = np.where(coast > -60, np.minimum(g, 96 - np.clip((coast + 60) / 90, 0, 1) * 16), g); g = np.floor(g + .5).astype(int); sea = g < 92; bed = np.clip(g, 78, 91); return np.where(sea, bed, g), None, np.where(sea, 3 + bed - 78, np.where((coast > -110) & (g < 97), 2, np.where(m > .4, 1, 0)))


JACKPOT = [[(-3, -1, 'dirt'), (0, 0, 'grass_block')], [(-3, -1, 'dirt'), (0, 0, 'coarse_dirt')], [(-4, 0, 'sand')]] + [[(-2, 0, 'sand'), (1, 91 - v, 'water')] for v in range(78, 92)]
