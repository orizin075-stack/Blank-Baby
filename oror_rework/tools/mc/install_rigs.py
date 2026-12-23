"""python3 install_rigs.py <built dir> <patch dir> name ...: rigs, meshes and textures of the named (a rig's texture is its own)."""
import json, os, shutil, sys
b, p, names = sys.argv[1], sys.argv[2], sys.argv[3:]
A = os.path.join(p, 'overlay', 'assets', 'oror_supreme_bosses')
rigs = json.load(open(os.path.join(A, 'rigs.json'))); new = json.load(open(os.path.join(b, 'rigs.json')))
for n in names:
    rigs[n] = new[n]
    shutil.copy(os.path.join(b, 'meshes', n + '.bin'), os.path.join(A, 'meshes'))
    for s in ('', '_glow'): shutil.copy(os.path.join(b, 'textures', n + s + '.png'), os.path.join(A, 'textures', 'entity'))
json.dump(rigs, open(os.path.join(A, 'rigs.json'), 'w'), separators=(',', ':'))
print(len(names), 'rigs installed')
