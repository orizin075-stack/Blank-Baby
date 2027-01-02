"""python3 -I extra_mods.py <mods folder> <slug or project id>...: (r119, the measures) a mod that the pack does not have, fetched to see what it would do: the newest file for 1.21.1 NeoForge; prints project, file and name, so
that the manifest can name it."""
import json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_pack import CDN, FILES, AGENT, get
for a in sys.argv[2:]:
    if a == 'ours':                                                     # (our own last built jar in the place of the pack's)
        import shutil
        R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); v = next(l for l in open(os.path.join(R, 'gradle.properties')) if l.startswith('release_version=')).split('=')[1].strip()
        j = os.path.join(R, 'out', 'oror_supreme_bosses-%s.jar' % v); shutil.copy(j, sys.argv[1]); print('EXTRA ours', os.path.basename(j), os.path.getsize(j)); continue
    pid = int(a) if a.isdigit() else (get('https://api.cfwidget.com/minecraft/mc-mods/' + a) or {}).get('id')
    if not pid: print(a, 'NO PROJECT'); continue
    ok = []
    for page in range(12):
        rows = (get(FILES.format(pid, page)) or {}).get('data') or []
        ok += [r for r in rows if '1.21.1' in r.get('gameVersions', []) and 'NeoForge' in r.get('gameVersions', [])]
        if ok or len(rows) < 50: break
    if not ok: print(a, pid, 'NO FILE'); continue
    for r in ok[:4]: print('  has', r['id'], r['fileName'], r.get('gameVersions'), str(r.get('dateCreated'))[:10], r.get('releaseType'))
    f = ok[0]; u = CDN.format(f['id'] // 1000, f['id'] % 1000, urllib.parse.quote(f['fileName']))
    d = urllib.request.urlopen(urllib.request.Request(u, headers=AGENT), timeout=300).read(); open(os.path.join(sys.argv[1], os.path.basename(f['fileName'])), 'wb').write(d)
    print('EXTRA', a, pid, f['id'], f['fileName'], len(d))
