"""next_release.py <previous release zip> <OROR jar from CI> <README for the new release> <out zip> <old rel> <new rel> [<CI jar the previous release was made of>]

Makes the next import zip of 村人クラフト from the previous one: the shipped OROR jar keeps its processed assets (the
optimised textures, the relic models) and takes from the CI jar every class and data file (templates, loot, recipes: r112)
that is new or changed and the mixin list;
with the CI jar of the previous release given, the assets too that are new or changed since it (r113: icons, meshes, films'
pictures, names), and what it no longer has goes, as does a template's .nbt where its packed .osb stands for it;
its version becomes 0.17.39-<new>. The previous README goes into the history file, the new README is added, and the
manifest and preflight scripts name the new release. Everything else is copied as it is.
"""
import io, json, re, sys, zipfile

src, ci_path, readme_path, out, old, new = sys.argv[1:7]
was_path = sys.argv[7] if len(sys.argv) > 7 else None
OLD, NEW = old.upper(), new.upper()
zin = zipfile.ZipFile(src)
old_jar_name = next(n for n in zin.namelist() if re.fullmatch(r'overrides/mods/oror_supreme_bosses-0\.17\.39-' + old + r'\.jar', n))
new_jar_name = old_jar_name.replace('-' + old + '.jar', '-' + new + '.jar')

shipped = zipfile.ZipFile(io.BytesIO(zin.read(old_jar_name)))
ci = zipfile.ZipFile(ci_path)
ci_info = {i.filename: i for i in ci.infolist()}
taken, added, gone = [], [], []
fresh, dead = set(), set()
if was_path:
    was = {i.filename: i.CRC for i in zipfile.ZipFile(was_path).infolist()}
    fresh = {n for n, i in ci_info.items() if n.startswith('assets/') and not i.is_dir() and was.get(n) != i.CRC}
    dead = {n for n in was if n not in ci_info}


def small(name, data):
    """A picture as small as it goes, its pixels the same."""
    if not name.endswith('.png'):
        return data
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    im.load()
    best = data
    rgba = im.convert('RGBA')
    b = io.BytesIO()
    rgba.save(b, 'PNG', optimize=True)
    best = min(best, b.getvalue(), key=len)
    cols = rgba.getcolors(256)
    if cols:
        pal = [c for _, c in sorted(cols, key=lambda c: c[1][3])]
        import numpy as np
        a = np.asarray(rgba).astype('uint32')
        k = a[..., 0] << 24 | a[..., 1] << 16 | a[..., 2] << 8 | a[..., 3]
        keys = np.array([c[0] << 24 | c[1] << 16 | c[2] << 8 | c[3] for c in pal], dtype='uint32')
        o = np.argsort(keys)
        idx = o[np.searchsorted(keys[o], k)].astype('uint8')
        q = Image.fromarray(idx, 'P')
        q.putpalette([v for c in pal for v in c[:3]])
        b = io.BytesIO()
        q.save(b, 'PNG', optimize=True, transparency=bytes(c[3] for c in pal))
        if Image.open(io.BytesIO(b.getvalue())).convert('RGBA').tobytes() == rgba.tobytes():
            best = min(best, b.getvalue(), key=len)
    return best
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w') as jar:
    names = set()
    laid = []
    for info in shipped.infolist():
        data = shipped.read(info.filename)
        c = ci_info.get(info.filename)
        packed = info.filename.replace('/structure/', '/structure_packed/', 1)[:-4] + '.osb'
        if info.filename in dead or info.filename.endswith('.nbt') and packed in ci_info and c is None:
            gone.append(info.filename)
            continue
        if c is not None and c.CRC != info.CRC and (info.filename.endswith('.class') or info.filename.startswith('data/')
                                                         or info.filename == 'oror_reborn.mixins.json'):
            data = ci.read(c)
            taken.append(info.filename)
        if info.filename in fresh:
            data = small(info.filename, ci.read(c))
            taken.append(info.filename)
        if info.filename == 'META-INF/neoforge.mods.toml':
            t = data.decode('utf-8')
            assert '0.17.39-' + old in t
            data = t.replace('0.17.39-' + old, '0.17.39-' + new).encode('utf-8')
        ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        ni.compress_type = info.compress_type
        ni.external_attr = info.external_attr
        laid.append((ni, data))
        names.add(info.filename)
    for c in ci.infolist():
        if c.filename not in names and not c.is_dir() and (c.filename.endswith('.class') or c.filename.startswith('data/') or c.filename in fresh):
            ni = zipfile.ZipInfo(c.filename, date_time=c.date_time)
            ni.compress_type = zipfile.ZIP_DEFLATED
            laid.append((ni, small(c.filename, ci.read(c))))
            added.append(c.filename)
    import squeeze
    for (ni, _), data in zip(laid, squeeze.all_of([(ni.filename, d) for ni, d in laid])):
        jar.writestr(ni, data)
jar_bytes = buf.getvalue()

hist_old = next(n for n in zin.namelist() if n.startswith('overrides/README_OROR_HISTORY_r45-'))
prev_rel = re.search(r'r45-(r\d+)_JP', hist_old).group(1)
hist_new = hist_old.replace('r45-' + prev_rel, 'r45-' + old)
prev_readme_name = 'overrides/README_OROR_' + OLD + '_JP.txt'
prev_readme = zin.read(prev_readme_name).decode('utf-8')

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for info in zin.infolist():
        n = info.filename
        if n == prev_readme_name:
            continue
        data = zin.read(n)
        name = n
        if n == old_jar_name:
            name, data = new_jar_name, jar_bytes
        elif n == hist_old:
            name = hist_new
            t = data.decode('utf-8')
            t = t.replace('（r45〜' + prev_rel + '、', '（r45〜' + old + '、', 1)
            t += '\n' + '=' * 78 + '\nREADME_OROR_' + OLD + '_JP.txt\n' + '=' * 78 + '\n' + prev_readme.strip() + '\n'
            data = t.encode('utf-8')
        elif n == 'manifest.json':
            m = json.loads(data.decode('utf-8'))
            m['name'] = m['name'].replace(old, new)
            m['version'] = new
            m['minecraft'] = dict(version=m['minecraft']['version'], recommendedRam=6144, **{k: v for k, v in m['minecraft'].items() if k not in ('version', 'recommendedRam')})   # (r119) measured: two to nearly four gigabytes are held for good; the app's own guess may be four
            data = (json.dumps(m, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        elif n == 'overrides/config/fml.toml':                          # (r114) no asking after newer versions of 160 mods at every start, nor the warning screen about it
            data = data.replace(b'versionCheck = true', b'versionCheck = false')
        elif n.endswith('.ps1') and (old + ' OROR JAR').encode() in data:
            data = data.replace((old + ' OROR JAR').encode(), (new + ' OROR JAR').encode())
        ni = zipfile.ZipInfo(name, date_time=info.date_time)
        ni.compress_type = info.compress_type
        ni.external_attr = info.external_attr
        z.writestr(ni, data, compresslevel=9)
    ri = zipfile.ZipInfo('overrides/README_OROR_' + NEW + '_JP.txt', date_time=zin.infolist()[0].date_time)
    ri.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(ri, open(readme_path, encoding='utf-8').read().encode('utf-8'), compresslevel=9)

import os
size = os.path.getsize(out)
print(json.dumps({'out': out, 'bytes': size, 'under30MB': size < 30_000_000, 'classesTaken': sum(n.endswith('.class') for n in taken),
                  'dataTaken': sum(n.startswith('data/') for n in taken), 'assetsTaken': sum(n.startswith('assets/') for n in taken),
                  'added': len(added), 'assetsAdded': sum(n.startswith('assets/') for n in added), 'gone': gone,
                  'mixinsTaken': 'oror_reborn.mixins.json' in taken, 'history': hist_new}, ensure_ascii=False))
