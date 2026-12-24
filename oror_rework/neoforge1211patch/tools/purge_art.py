"""purge_art.py <overlay dir> [preview.png]: (r113) the Mark of the Purge, 32 x 32: a map unrolled, the raiders' place on it ringed in red, a brass spyglass laid across, a seal of wax."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items_art as A


def mark():
    c = A.Canvas()
    # the sheet, a little askew, its ends rolled
    c.poly([(5, 6), (26, 4), (28, 25), (7, 28)], 'paper', 2)
    c.path([(4, 6), (26, 3)], 3.4, 'paper'); c.path([(6, 29), (29, 26)], 3.4, 'paper')
    # the land on it: a wood, a river, a road
    for x, y in ((9, 11), (10, 10), (11, 12), (8, 13), (22, 9), (23, 11)): c.px(x, y, 'emerald', 1); c.px(x, y + 1, 'emerald', 0)
    for i in range(8): c.px(7 + i, 22 - int(1.6 * math.sin(i * 0.8)), 'blue', 2)
    # the place, ringed twice, crossed out
    c.ring(18, 15, 6.4, 5.0, 'cloth', 3); c.ring(18, 15, 3.2, 2.2, 'cloth', 2)
    c.line(18, 7, 18, 11, 1, 'cloth', 3); c.line(18, 19, 18, 23, 1, 'cloth', 3); c.line(10, 15, 14, 15, 1, 'cloth', 3); c.line(22, 15, 26, 15, 1, 'cloth', 3)
    c.px(18, 15, 'cloth', 4)
    # the spyglass
    c.line(3, 27, 12, 18, 4.4, 'leather'); c.line(10, 20, 15, 15.4, 3.2, 'gold'); c.line(3, 27, 4.6, 25.4, 5.6, 'gold'); c.line(9, 21, 10.4, 19.6, 5.0, 'gold')
    c.px(3, 28, 'crystal', 4); c.px(2, 27, 'crystal', 3)
    # the seal
    c.orb(25, 24, 3.6, 'cloth'); c.px(25, 24, 'gold', 4); c.px(24, 24, 'gold', 3); c.px(26, 24, 'gold', 3); c.px(25, 23, 'gold', 3); c.px(25, 25, 'gold', 3)
    return c.render()


if __name__ == '__main__':
    o = os.path.join(sys.argv[1], 'assets', 'oror_supreme_bosses'); im = mark(); im.save(os.path.join(o, 'textures', 'item', 'den_mark.png'))
    json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'oror_supreme_bosses:item/den_mark'}}, open(os.path.join(o, 'models', 'item', 'den_mark.json'), 'w'))
    r = os.path.join(sys.argv[1], 'data', 'oror_supreme_bosses', 'recipe'); os.makedirs(r, exist_ok=True)
    json.dump({'type': 'minecraft:crafting_shaped', 'category': 'equipment', 'pattern': [' I ', 'RMR', ' S '], 'key': {'I': {'item': 'minecraft:ink_sac'}, 'R': {'item': 'minecraft:red_dye'}, 'M': {'item': 'minecraft:map'}, 'S': {'item': 'minecraft:spyglass'}}, 'result': {'id': 'oror_supreme_bosses:den_mark', 'count': 1}}, open(os.path.join(r, 'den_mark.json'), 'w'), indent=1)
    if len(sys.argv) > 2:
        from PIL import Image
        b = Image.new('RGBA', (400, 200), (139, 139, 139, 255)); b.alpha_composite(im.resize((192, 192), 0), (4, 4)); b.alpha_composite(im.resize((32, 32), 0), (230, 80)); b.save(sys.argv[2])
