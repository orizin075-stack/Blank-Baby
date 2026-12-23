"""python3 build_all.py <outdir> [name ...]: build_bb's recipes, four at a time (rigs.json, meshes/, textures/, preview/)."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor


def one(a):
    import build_bb
    try:
        return a[1], *build_bb.build_one(a[1], build_bb.recipes()[a[1]], a[0])[:2]
    except Exception:
        import traceback
        return a[1], None, traceback.format_exc().splitlines()[-5:]


if __name__ == '__main__':
    import build_bb
    out = sys.argv[1]; names = sys.argv[2:] or list(build_bb.recipes())
    os.makedirs(os.path.join(out, 'preview'), exist_ok=True)
    rp = os.path.join(out, 'rigs.json'); rigs = json.load(open(rp)) if os.path.exists(rp) else {}
    with ProcessPoolExecutor(4) as p:
        for n, j, q in p.map(one, [(out, n) for n in names]):
            if j is None: print('FAILED', n, q); continue
            rigs[n] = j; print(n, q, j['height'], flush=True)
    json.dump(rigs, open(rp, 'w'), separators=(',', ':'))
