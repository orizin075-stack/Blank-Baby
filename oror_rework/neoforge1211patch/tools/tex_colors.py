#!/usr/bin/env python3
"""(r113) The mean colour of every block's top and side, from the client's and the mods' own textures, for tools/worldshot
(pictures of the structures the test server built). Only the means are kept.

    python3 -I tools/tex_colors.py out.json jar...
"""
import io
import json
import re
import sys
import zipfile

from PIL import Image


def main(out, jars):
    files = {}
    for j in jars:
        z = zipfile.ZipFile(j)
        for n in z.namelist():
            if re.match(r'assets/[^/]+/(blockstates/.+\.json|models/block/.+\.json|textures/block/.+\.png)$', n):
                files[n] = z

    def js(n):
        try:
            return json.loads(files[n].read(n))
        except Exception:
            return None

    def rid(s):
        return s.split(':', 1) if ':' in s else ('minecraft', s)

    memo = {}

    def mean(tex):
        if tex in memo:
            return memo[tex]
        ns, p = rid(tex)
        n = f'assets/{ns}/textures/{p}.png'
        v = None
        if n in files:
            im = Image.open(io.BytesIO(files[n].read(n))).convert('RGBA')
            px = [q for q in im.getdata() if q[3] > 40]
            if px:
                v = [round(sum(q[i] for q in px) / len(px)) for i in range(3)] + [round(len(px) / (im.width * im.height), 2)]
        memo[tex] = v
        return v

    def textures(model, depth=0):
        ns, p = rid(model)
        d = js(f'assets/{ns}/models/{p}.json')
        if not d or depth > 12:
            return {}
        t = textures(d['parent'], depth + 1) if isinstance(d.get('parent'), str) else {}
        t.update({k: v for k, v in (d.get('textures') or {}).items() if isinstance(v, str)})
        return t

    def pick(t, keys):
        for k in list(keys) + list(t):
            v = t.get(k)
            for _ in range(8):
                if isinstance(v, str) and v.startswith('#'):
                    v = t.get(v[1:])
            if isinstance(v, str) and not v.startswith('#'):
                m = mean(v)
                if m:
                    return m
        return None

    res = {}
    for n in sorted(files):
        m = re.match(r'assets/([^/]+)/blockstates/(.+)\.json$', n)
        if not m:
            continue
        d = js(n)
        if not d:
            continue
        found = re.findall(r'"model":\s*"([^"]+)"', json.dumps(d))
        for model in found:
            t = textures(model)
            top = pick(t, ('top', 'end', 'up', 'all', 'texture', 'particle', 'cross', 'pattern', 'wall'))
            side = pick(t, ('side', 'front', 'north', 'all', 'wall', 'texture', 'cross', 'particle', 'end'))
            if top and side:
                res[f'{m[1]}:{m[2]}'] = [top, side]
                break
    json.dump(res, open(out, 'w'), separators=(',', ':'))
    print(len(res), 'blocks')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
