"""python3 install_bosses118.py <built dir> <patch dir>: the eight great ones' rigs, meshes, textures, egg models and names into the overlay and lang."""
import json, os, shutil, sys
b, p = sys.argv[1:3]; A = os.path.join(p, 'overlay', 'assets', 'oror_supreme_bosses')
N = dict(end_mage=('終焉大魔導士', 'Archmage of the End'), end_general=('終焉将軍', 'General of the End'), end_king=('エンダー王', 'The Ender King'), hell_mage=('煉獄大魔導士', 'Archmage of Purgatory'), hell_general=('煉獄将軍', 'General of Purgatory'), hell_king=('煉獄王', 'King of Purgatory'), luck_king=('賭博王', 'The Gambling King'), luck_mad=('狂賭怪人', 'The Mad Gambler'))
rigs = json.load(open(os.path.join(A, 'rigs.json'))); new = json.load(open(os.path.join(b, 'rigs.json'))); assert set(new) == set(N); rigs.update(new); json.dump(rigs, open(os.path.join(A, 'rigs.json'), 'w'), separators=(',', ':')); ja, en = {}, {}
for i, (j, e) in N.items():
    shutil.copy(os.path.join(b, 'meshes', i + '.bin'), os.path.join(A, 'meshes')); [shutil.copy(os.path.join(b, 'textures', i + s + '.png'), os.path.join(A, 'textures', 'entity')) for s in ('', '_glow')]; json.dump({'parent': 'minecraft:item/template_spawn_egg'}, open(os.path.join(A, 'models', 'item', i + '_spawn_egg.json'), 'w'))
    ja['entity.oror_supreme_bosses.' + i], ja['item.oror_supreme_bosses.' + i + '_spawn_egg'] = j, j + 'のスポーンエッグ'; en['entity.oror_supreme_bosses.' + i], en['item.oror_supreme_bosses.' + i + '_spawn_egg'] = e, e + ' Spawn Egg'
for f, d in (('ja_jp', ja), ('en_us', en)): q = os.path.join(p, 'lang', 'oror_supreme_bosses', f + '.json'); o = json.load(open(q, encoding='utf-8')); o.update(d); json.dump(dict(sorted(o.items())), open(q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(N), 'installed', sum(os.path.getsize(os.path.join(b, 'meshes', i + '.bin')) for i in N))
