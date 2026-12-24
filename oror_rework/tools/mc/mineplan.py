"""mineplan.py (r114, the user: "鉱夫っている？ きちんとした挙動してる？"): the house over a town's mine, in each country's wood and stone: a shed on posts with a winding frame, its floor open where the stair goes down (realm/Mine.java digs
the stair, the chamber and the first galleries). The hole in the layer y 0 says where: its southernmost row is the first step."""
from housekit import *  # noqa: F401,F403


def mine(P):
    b = Home('mine', P); g = b.g; C = 15; log = b.log(); h = b.h
    for x in range(C - 5, C + 6):
        for z in range(9, 21):
            g.set(x, 0, z, b.base())
    for z in range(11, 17):                                            # where one goes down
        for x in (C - 1, C, C + 1):
            g.set(x, 0, z, AIR)
        for x in (C - 2, C + 2):
            g.set(x, 1, z, P['fence'])
    for x in range(C - 2, C + 3):
        g.set(x, 1, 10, P['fence'])
    for x in (C - 5, C + 5):
        for z in (9, 14, 20):
            for y in range(1, 5):
                g.set(x, y, z, log)
        for z in range(10, 20):
            if z != 14:
                g.set(x, 1, z, b.base()); g.set(x, 2, z, P['fence'] if z % 2 else b.base()) if z < 18 else None
    for x in range(C - 5, C + 6):
        g.set(x, 4, 20, b.log('x')); g.set(x, 4, 9, b.log('x'))
        for y in (1, 2, 3):
            if x not in (C - 5, C + 5):
                g.set(x, y, 9, b.base() if y < 3 else P['plank'])
    for z in range(9, 21):
        for x in (C - 5, C + 5):
            g.set(x, 4, z, b.log('z'))
    h.gable(C - 5, 9, C + 5, 20, 5, 'z', P['plank'], 1, 1, True)
    for x in (C - 3, C + 3):                                           # the frame over the hole, through the roof, its wheel and rope
        for y in range(1, 15):
            g.set(x, y, 13, log)
        g.set(x, 15, 13, P['fence'])
    for x in range(C - 3, C + 4):
        g.set(x, 14, 13, b.log('x'))
    for a in range(0, 360, 20):
        y, z = 14 + round(math.sin(math.radians(a)) * 2.2), 13 + round(math.cos(math.radians(a)) * 2.2)
        g.set(C, y, z, P['plank']) if (y, z) != (14, 13) else None
    for y in range(8, 12):
        if is_open(g.get(C, y, 13)):
            g.set(C, y, 13, 'chain[axis=y,waterlogged=false]')
    g.set(C - 4, 1, 18, *BARREL); g.set(C - 4, 1, 17, 'hay_block[axis=y]'); g.set(C + 4, 1, 18, 'raw_iron_block'); g.set(C + 4, 1, 17, 'raw_copper_block'); g.set(C + 4, 1, 10, 'coal_block'); g.set(C + 4, 2, 10, 'coal_block'); g.set(C + 3, 1, 10, 'coal_block'); g.set(C - 4, 1, 10, 'crafting_table')
    g.set(C - 4, 3, 18, lantern(P['lamp'], True)) if is_open(g.get(C - 4, 4, 18)) is False else g.set(C - 4, 4, 18, lantern(P['lamp'], True)); g.set(C + 4, 4, 12, lantern(P['lamp'], True))
    for z in (21, 22):
        for x in range(C - 1, C + 2):
            g.set(x, 0, z, P['path'] if 'path' in P else b.base())
    return b.p


if __name__ == '__main__':
    import os, subprocess, sys
    import castlelook
    col, out = sys.argv[1:3]; a = []
    for i, n in enumerate(castlelook.LAND):
        P = dict(castlelook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); print(n, mine(P).save(out)); a.append('%s/growth/%s/mine.nbt@%d,0,%d' % (out, n, i % 5 * 17, i // 5 * 20))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'), col, out + '/mines.png', 'se:0.7'] + a + ['--size=1300x800'])
