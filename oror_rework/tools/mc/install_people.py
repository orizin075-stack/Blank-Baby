"""python3 install_people.py <built dir> <patch dir>: the people's rigs, meshes, textures, egg models and names into the overlay and lang."""
import json, os, re, shutil, sys
b, p = sys.argv[1:3]
A = os.path.join(p, 'overlay', 'assets', 'oror_supreme_bosses')
rigs = json.load(open(os.path.join(A, 'rigs.json'))); new = json.load(open(os.path.join(b, 'rigs.json')))
rigs.update(new); json.dump(rigs, open(os.path.join(A, 'rigs.json'), 'w'), separators=(',', ':'))
folk = re.findall(r'f\("(\w+)", "([^"]+)", "([^"]+)"', open(os.path.join(p, 'src/main/java/jp/oror/reborn/people/Folk.java'), encoding='utf-8').read())
assert {f[0] for f in folk} == set(new), ({f[0] for f in folk} ^ set(new))
en = {i: i.capitalize() for i, _, _ in folk}
ja_, en_ = {}, {}
for i, n, t in folk:
    shutil.copy(os.path.join(b, 'meshes', i + '.bin'), os.path.join(A, 'meshes'))
    for s in ('', '_glow'):
        shutil.copy(os.path.join(b, 'textures', i + s + '.png'), os.path.join(A, 'textures', 'entity'))
    json.dump({'parent': 'minecraft:item/template_spawn_egg'}, open(os.path.join(A, 'models', 'item', i + '_spawn_egg.json'), 'w'))
    ja_['entity.oror_supreme_bosses.' + i] = n; ja_['item.oror_supreme_bosses.' + i + '_spawn_egg'] = n + 'のスポーンエッグ'
    en_['entity.oror_supreme_bosses.' + i] = en[i]; en_['item.oror_supreme_bosses.' + i + '_spawn_egg'] = en[i] + ' Spawn Egg'
for f, d in (('ja_jp', ja_), ('en_us', en_)):
    q = os.path.join(p, 'lang', 'oror_supreme_bosses', f + '.json'); j = json.load(open(q, encoding='utf-8')); j.update(d)
    json.dump(dict(sorted(j.items())), open(q, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(folk), 'people installed')
