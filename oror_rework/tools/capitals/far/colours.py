"""python3 colours.py: overlay/assets/oror_supreme_bosses/metro_far.json, one colour for every block the great cities are built of (its top and its side, half and half), for metro/client/MetroFar."""
import json
import lzma
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, '..', '..', '..', 'neoforge1211patch'); sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(R, 'tools', 'worldshot')]
import metro
import nbtshot
import shot
names = set()
for c in ('jackpot', 'purgatory', 'terminus'):
    b = open(os.path.join(R, 'overlay/data/oror_supreme_bosses/metro', c + '.omt'), 'rb').read(); n = int.from_bytes(b[4:8], 'big'); names |= {s.partition('[')[0] for s in json.loads(lzma.decompress(b[8:8 + n], format=lzma.FORMAT_ALONE))['palette']}
names = sorted(names - {'air'}); head = []
for n in names:
    tint = 0 if n == 'grass_block' or n.endswith('_leaves') and n not in ('cherry_leaves', 'azalea_leaves', 'flowering_azalea_leaves') or n in ('vine', 'short_grass', 'fern') else 0x7F7F7F
    head.append(['Block{minecraft:%s}' % n, tint, 0, 0, []])
pals, _ = shot.colours(dict(palette=head), metro.table())
o = {n: ''.join('%02x' % min(255, round((p[k] + p[3 + k]) * 127.5)) for k in range(3)) for n, p in zip(names, pals[1:])}
f = os.path.join(R, 'overlay/assets/oror_supreme_bosses/metro_far.json'); json.dump(o, open(f, 'w'), separators=(',', ':')); print(len(o), 'blocks', os.path.getsize(f), 'bytes', {k: o[k] for k in ('sea_lantern', 'gold_block', 'lava', 'red_concrete') if k in o})
