"""taboo_art.py <overlay dir> [preview.png]: (r113) the Book of Taboos, 32 x 32: a black volume bound in gold and chained shut, an eye open on its cover, with its model and recipe."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items_art as A


def book():
    c = A.Canvas()
    # the leaves, seen at the foot and the fore edge
    c.poly([(8, 27), (25, 23), (27, 26), (10, 30)], 'paper', 2); c.poly([(25, 5), (27, 8), (27, 26), (25, 23)], 'paper', 3)
    c.line(10, 28.6, 26, 24.8, 1, 'paper', 1)
    # the board and its spine
    c.poly([(7, 7), (24, 3), (25, 23), (8, 27)], 'void', 2); c.poly([(5, 8), (8, 7), (9, 28), (6, 28)], 'violet', 0)
    c.line(8, 7, 8.6, 27, 1.2, 'void', 0)
    # gold at the corners and along the spine
    for q in ([(20, 4), (24, 3), (24, 7)], [(25, 19), (25, 23), (21, 24)], [(9, 7), (12, 6), (9, 10)], [(9, 23), (13, 26), (9, 27)]): c.poly(q, 'gold', 3)
    for y in (11, 17, 23): c.line(5, y + 0.5, 8, y, 1.4, 'gold', 2)
    # the eye
    c.poly([(11, 15), (16, 10), (22, 13), (17, 19)], 'blood', 1); c.poly([(12, 15), (16, 11.4), (21, 13.4), (17, 17.6)], 'star', 3)
    c.orb(16.5, 14.4, 2.6, 'blood'); c.line(16.6, 12.4, 16.8, 16.4, 1, 'void', 0); c.px(15, 13, 'white', 4)
    for x, y in ((16, 7), (12, 9), (21, 8), (18, 21), (13, 20)): c.px(x, y, 'blood', 3)
    # the chain across it, broken where it was held
    for i, (x, y) in enumerate(((6, 24), (9, 23), (12, 22), (15, 21.4), (20, 20), (23, 19), (26, 18))): c.ring(x, y, 1.9, 0.8, 'iron', 3 if i % 2 else 2)
    c.px(17, 22, 'ember', 4); c.px(18, 19, 'ember', 3)
    return c.render()


if __name__ == '__main__':
    o = os.path.join(sys.argv[1], 'assets', 'oror_supreme_bosses'); im = book(); im.save(os.path.join(o, 'textures', 'item', 'taboo_book.png'))
    json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'oror_supreme_bosses:item/taboo_book'}}, open(os.path.join(o, 'models', 'item', 'taboo_book.json'), 'w'))
    r = os.path.join(sys.argv[1], 'data', 'oror_supreme_bosses', 'recipe'); os.makedirs(r, exist_ok=True)
    json.dump({'type': 'minecraft:crafting_shaped', 'category': 'equipment', 'pattern': ['OSO', 'EBE', 'OCO'], 'key': {'O': {'item': 'minecraft:crying_obsidian'}, 'S': {'item': 'minecraft:wither_skeleton_skull'},
        'E': {'item': 'minecraft:ender_eye'}, 'B': {'item': 'minecraft:book'}, 'C': {'item': 'minecraft:chain'}}, 'result': {'id': 'oror_supreme_bosses:taboo_book', 'count': 1}}, open(os.path.join(r, 'taboo_book.json'), 'w'), indent=1)
    if len(sys.argv) > 2:
        from PIL import Image
        b = Image.new('RGBA', (400, 200), (139, 139, 139, 255)); b.alpha_composite(im.resize((192, 192), 0), (4, 4)); b.alpha_composite(im.resize((32, 32), 0), (230, 80)); b.save(sys.argv[2])
