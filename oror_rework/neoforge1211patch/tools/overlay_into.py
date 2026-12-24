"""python3 -I overlay_into.py <overlay dir> <jar>: (r113) the branch's own assets over the last built jar's, for a look without a new build. A mesh that the jar already
holds (packed, pack_mesh.py) is left as the jar has it, so that the look goes through the game's own unpacking."""
import os, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack_mesh

over, jar = sys.argv[1:3]
new = {}
for root, _, names in os.walk(os.path.join(over, 'assets')):
    for f in names:
        p = os.path.join(root, f); new[os.path.relpath(p, over).replace(os.sep, '/')] = open(p, 'rb').read()
tmp = jar + '.tmp'; same = put = 0
with zipfile.ZipFile(jar) as src, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as dst:
    packs = 'jp/oror/reborn/client/MeshPack.class' in src.namelist()
    for i in src.infolist():
        d = src.read(i)
        if i.filename in new:
            n = new.pop(i.filename)
            if packs and '/meshes/' in i.filename: n = pack_mesh.pack(n)
            same += n == d; put += n != d; d = n
        dst.writestr(i, d)
    for k, n in sorted(new.items()):
        dst.writestr(k, pack_mesh.pack(n) if packs and '/meshes/' in k else n); put += 1
shutil.move(tmp, jar); print(f'overlay: {same} as in the jar, {put} put in, meshes {"packed" if packs else "as they are"}')
