"""filmfont.py <folder of @fontsource/shippori-mincho's files> <out.ttf>: the letters the films write, and only those, out of Shippori Mincho (SIL Open Font License 1.1; its licence goes with it)."""
import sys, os, re, json, glob, unicodedata
from io import BytesIO
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
from fontTools import subset
R = '/home/user/Blank-Baby/oror_rework/'; D, OUT = sys.argv[1], sys.argv[2]
t = open(sys.argv[3] if len(sys.argv) > 3 else R + 'neoforge1211patch/src/main/java/jp/oror/reborn/movie/Cast.java', encoding='utf8').read()
j = json.load(open(R + 'neoforge1211patch/lang/oror_supreme_bosses/ja_jp.json', encoding='utf8')); t += ''.join(v for k, v in j.items() if k.startswith(('entity.', 'item.')))
for f in glob.glob(R + '**/relic_v9.json', recursive=True): t += ''.join(re.findall(r'"name"\s*:\s*"([^"]+)"', open(f, encoding='utf8').read()))
t += '極致領域展開討滅覚醒神域開門三つの試練を越えし者へ第二形態終焉降臨建国王国戦艦空母要塞襲来七禍神罰――「」『』・…。、！？　' + ''.join(chr(c) for c in range(0x20, 0x7f)) + ''.join(chr(c) for c in range(0x3041, 0x30ff))
for f in glob.glob(R + 'neoforge1211patch/src/main/java/jp/oror/reborn/movie/**/*.java', recursive=True) + glob.glob(R + 'neoforge1211patch/src/main/java/jp/oror/reborn/relic/*.java'): t += ''.join(re.findall(r'"([^"\n]*)"', open(f, encoding='utf8').read()))      # (r117: every word that is ever said: the names of three were half in another face)
t += ''.join(x['name'] for x in json.load(open(R + 'neoforge1211patch/overlay/assets/oror_supreme_bosses/characters.json', encoding='utf8')))
want = {ord(c) for c in t if ord(c) >= 0x20}; parts = []; have = set()
for f in sorted(glob.glob(D + '/*-800-normal*.woff2')):
    x = TTFont(f); cm = set(x.getBestCmap()) & want - have
    if not cm: continue
    o = subset.Options(); o.layout_features = []; o.hinting = False; o.notdef_outline = True; o.name_IDs = ['*']; o.drop_tables += ['GSUB', 'GPOS', 'GDEF', 'vhea', 'vmtx', 'BASE', 'VORG', 'STAT', 'DSIG']
    s = subset.Subsetter(o); s.populate(unicodes=cm); s.subset(x); x.flavor = None; b = '/tmp/claude-0/s/744839924422/scratchpad/font/p%03d.ttf' % len(parts); x.save(b); parts.append(b); have |= cm
m = Merger().merge(parts); m.save(OUT)
miss = {chr(c) for c in want - have if unicodedata.category(chr(c))[0] not in 'CZ'}
print(len(have), 'letters', os.path.getsize(OUT), 'bytes; not in it:', ''.join(sorted(miss))[:80])
