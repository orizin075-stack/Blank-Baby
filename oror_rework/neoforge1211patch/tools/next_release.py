"""next_release.py <previous release zip> <OROR jar from CI> <README for the new release> <out zip> <old rel> <new rel>

Makes the next import zip of 村人クラフト from the previous one: the shipped OROR jar keeps its processed assets (the
optimised textures, the relic models) and takes from the CI jar every class and data file (templates, loot, recipes: r112)
that is new or changed and the mixin list;
its version becomes 0.17.39-<new>. The previous README goes into the history file, the new README is added, and the
manifest and preflight scripts name the new release. Everything else is copied as it is.
"""
import io, json, re, sys, zipfile

src, ci_path, readme_path, out, old, new = sys.argv[1:7]
OLD, NEW = old.upper(), new.upper()
zin = zipfile.ZipFile(src)
old_jar_name = next(n for n in zin.namelist() if re.fullmatch(r'overrides/mods/oror_supreme_bosses-0\.17\.39-' + old + r'\.jar', n))
new_jar_name = old_jar_name.replace('-' + old + '.jar', '-' + new + '.jar')

shipped = zipfile.ZipFile(io.BytesIO(zin.read(old_jar_name)))
ci = zipfile.ZipFile(ci_path)
ci_info = {i.filename: i for i in ci.infolist()}
taken, added = [], []
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w') as jar:
    names = set()
    for info in shipped.infolist():
        data = shipped.read(info.filename)
        c = ci_info.get(info.filename)
        if c is not None and c.CRC != info.CRC and (info.filename.endswith('.class') or info.filename.startswith('data/')
                                                         or info.filename == 'oror_reborn.mixins.json'):
            data = ci.read(c)
            taken.append(info.filename)
        if info.filename == 'META-INF/neoforge.mods.toml':
            t = data.decode('utf-8')
            assert '0.17.39-' + old in t
            data = t.replace('0.17.39-' + old, '0.17.39-' + new).encode('utf-8')
        ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        ni.compress_type = info.compress_type
        ni.external_attr = info.external_attr
        jar.writestr(ni, data)
        names.add(info.filename)
    for c in ci.infolist():
        if c.filename not in names and not c.is_dir() and (c.filename.endswith('.class') or c.filename.startswith('data/')):
            ni = zipfile.ZipInfo(c.filename, date_time=c.date_time)
            ni.compress_type = zipfile.ZIP_DEFLATED
            jar.writestr(ni, ci.read(c))
            added.append(c.filename)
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
            data = (json.dumps(m, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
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
                  'dataTaken': [n for n in taken if n.startswith('data/')], 'classesAdded': added,
                  'mixinsTaken': 'oror_reborn.mixins.json' in taken, 'history': hist_new}, ensure_ascii=False))
