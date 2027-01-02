"""coins.py: the money of the city of play, five pieces (1, 10, 100, 1000, 10000 crowns): three round coins and two plaques, each with the crown of the tower. Writes textures and models."""
import json, math, os
from PIL import Image
O = os.path.join(os.path.dirname(__file__), '../../neoforge1211patch/overlay/assets/oror_supreme_bosses/')
# rim, rim's shade, face, face's shade, light, mark, mark's shade
SET = {1: ('c98352', '6e3a1e', 'b56a3c', '8f4d29', 'f0b88a', '7a4022', '5b2d17'), 10: ('d9e2ea', '64717e', 'b4c1cc', '8896a3', 'ffffff', '5f6d7a', '47525d'), 100: ('ffe27a', '8a5a10', 'f3bb33', 'c98a1c', 'fff6c9', '9a6212', '704509'),
       1000: ('e8c35a', '7c551a', '8b3fc4', '5f2590', 'd79bff', 'ffd75e', 'b98420'), 10000: ('ffe08a', '9c6f1d', '20222c', '12131a', '5a6180', 'ffd24d', 'c98a1c')}
h = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
CROWN = ('#.##.#', '######', '.####.')                                   # a crown five wide; on the plaques seven
CROWN7 = ('#..##..#', '##.##.##', '########', '.######.')
def coin(n):
    rim, rs, face, fs, li, mk, ms = map(h, SET[n]); im = Image.new('RGBA', (16, 16)); px = im.load()
    for y in range(16):
        for x in range(16):
            r = math.hypot(x - 7.5, y - 7.2)
            if r <= 6.9: px[x, y] = rs if r > 6.05 else rim if r > 5.1 else face
            elif math.hypot(x - 7.5, y - 8.2) <= 6.9 and y < 15: px[x, y] = rs                    # its thickness, below
            if r <= 6.05 and r > 5.1 and (x - 7.5) + (y - 7.2) > 2: px[x, y] = fs
            if r <= 5.1 and (x - 7.5) + (y - 7.2) > 4.2: px[x, y] = fs
            if 4.6 < r <= 6.05 and (x - 7.5) + (y - 7.2) < -6.4: px[x, y] = li
    for j, row in enumerate(CROWN):
        for i, q in enumerate(row):
            if q == '#': px[5 + i, 6 + j] = mk
    for i in range(1, 5): px[5 + i, 9] = ms
    px[4, 4] = li; px[5, 3] = li; return im
def plaque(n):
    rim, rs, face, fs, li, mk, ms = map(h, SET[n]); im = Image.new('RGBA', (16, 16)); px = im.load()
    for y in range(2, 14):
        for x in range(1, 15):
            e = x in (1, 14) or y in (2, 12); c = (x in (1, 14)) and y in (2, 12, 13)
            if c: continue
            px[x, y] = rs if y == 13 else rim if e else fs if x + y > 20 else face
            if not e and y < 13 and (x in (2, 13) or y in (3, 11)) and (x + y) % 2 == 0: px[x, y] = ms
    for x in range(3, 7): px[x, 3] = li
    for j, row in enumerate(CROWN7):
        for i, q in enumerate(row):
            if q == '#': px[4 + i, 5 + j] = mk if j or i not in (0, 7) else li
    for i in range(1, 7): px[4 + i, 9] = ms
    for k in (0, 1, 4, 5): px[5 + k, 10] = mk
    return im
for n in SET:
    (coin if n < 1000 else plaque)(n).save(O + 'textures/item/crown_%d.png' % n); json.dump({'parent': 'item/generated', 'textures': {'layer0': 'oror_supreme_bosses:item/crown_%d' % n}}, open(O + 'models/item/crown_%d.json' % n, 'w'), separators=(',', ':'))
if __name__ == '__main__':
    o = Image.new('RGBA', (5 * 170, 170), (70, 74, 84, 255))
    for i, n in enumerate(SET): a = Image.open(O + 'textures/item/crown_%d.png' % n).resize((160, 160), 0); o.paste(a, (5 + i * 170, 5), a)
    o.save('/tmp/claude-0/s/744839924422/scratchpad/coins.png')
