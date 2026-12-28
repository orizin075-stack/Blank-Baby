"""python3 build_people.py <outdir> [name ...]: bosses118.py's recipes to textures/, meshes/, rigs.json, preview/ (four at a time)."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor


def one(a):
    import build_bb, bosses118
    try:
        return a[1], *build_bb.build_one(a[1], bosses118.R[a[1]], a[0])[:2]
    except Exception as ex:
        import traceback
        return a[1], None, traceback.format_exc().splitlines()[-4:]


if __name__ == '__main__':
    import build_bb
    import bosses118
    out, names = sys.argv[1], sys.argv[2:] or list(bosses118.R)
    rp = os.path.join(out, 'rigs.json'); rigs = json.load(open(rp)) if os.path.exists(rp) else {}
    os.makedirs(os.path.join(out, 'preview'), exist_ok=True)
    with ProcessPoolExecutor(4) as p:
        for n, j, q in p.map(one, [(out, n) for n in names]):
            if j is None: print('FAILED', n, q); continue
            rigs[n] = j; print(n, q, j['height'], flush=True)
    json.dump(rigs, open(rp, 'w'), separators=(',', ':'))
