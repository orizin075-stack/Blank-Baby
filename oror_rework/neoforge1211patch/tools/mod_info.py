"""For each file of a CurseForge manifest: its project's name and summary (CurseForge's site API) and, from the jar
fetched beside it, each mod's id, display name, version and description (META-INF/neoforge.mods.toml).

  python3 -I mod_info.py <manifest.json> <jar dir with index.json> <out.json>
"""
import json, os, re, sys, time, urllib.request, zipfile

AGENT = {'User-Agent': 'Mozilla/5.0 (oror-nightfall-ci)', 'Accept': 'application/json'}


def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None


def toml_mods(jar):
    out = []
    try:
        z = zipfile.ZipFile(jar)
        name = next((n for n in ('META-INF/neoforge.mods.toml', 'META-INF/mods.toml') if n in z.namelist()), None)
        if not name:
            return out
        t = z.read(name).decode('utf-8', 'replace')
        for block in re.split(r'^\[\[mods\]\]\s*$', t, flags=re.M)[1:]:
            block = re.split(r'^\[\[', block, flags=re.M)[0]
            def field(k):
                m = re.search(r'^\s*' + k + r'\s*=\s*("""(.*?)"""|\'\'\'(.*?)\'\'\'|"(.*?)"|\'(.*?)\')', block, flags=re.M | re.S)
                return next((g for g in (m.groups()[1:] if m else ()) if g is not None), '').strip()
            out.append({'id': field('modId'), 'name': field('displayName'), 'version': field('version'),
                        'description': re.sub(r'\s+', ' ', field('description'))[:400]})
    except Exception as ex:
        out.append({'error': str(ex)})
    return out


def main(manifest, jars, dest):
    files = json.load(open(manifest, encoding='utf-8'))['files']
    index = json.load(open(os.path.join(jars, 'index.json'))) if os.path.exists(os.path.join(jars, 'index.json')) else {}
    rows = []
    for f in files:
        key = f"{f['projectID']}/{f['fileID']}"
        info = ((get(f"https://www.curseforge.com/api/v1/mods/{f['projectID']}") or {}).get('data')) or {}
        jar = index.get(key)
        rows.append({'project': f['projectID'], 'file': f['fileID'], 'jar': jar, 'name': info.get('name'),
                     'summary': info.get('summary'), 'categories': [c.get('name') for c in info.get('categories') or []],
                     'mods': toml_mods(os.path.join(jars, jar)) if jar and os.path.exists(os.path.join(jars, jar)) else []})
    json.dump(rows, open(dest, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(rows), 'files', sum(1 for r in rows if r['summary']), 'with a summary', sum(1 for r in rows if r['mods']), 'with mods.toml')


if __name__ == '__main__':
    main(*sys.argv[1:4])
