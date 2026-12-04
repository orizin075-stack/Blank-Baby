"""nf_remap.py <inventory.txt> <patch.json>...: (r93, the user: "ナイトフォールのモーション持ってきて全部適用") the Epic Fight mob
patches' plain attacks (Epic Fight's and Epic Fight Extra's autos and dashes, in combat_behavior) put to EpicFight Nightfall's own for the same weapon: the sword's, the tachi's, the great sword's, the Meen spear's,
the shortsword's for the dagger, the dual swords', the broadblade's for the axe, Sekiro's Kusabimaru for the longsword, the
claw's for the fists (their staggers stay Epic Fight's). Only to animations Nightfall has (the inventory CI writes, out/nf_inventory.txt); guards, counters,
dodges, wake-ups, staggers and the skills are left as they are. Writes the files in place and prints what changed."""
import json, re, sys, collections

inv = sys.argv[1]
have = set()
for line in open(inv, encoding='utf-8'):
    if line.startswith('ANIM '):
        have.add(line.split()[1])

E, X, N = 'epicfight:biped/combat/', 'epicfightx:biped/combat/', 'efn:biped/'
MAP = {}


def put(names, target):
    for n in names:
        MAP[n] = target


for src in (E, X):
    for i in (1, 2, 3):
        put([src + 'sword_auto%d' % i], N + 'nf_sword/nf_sword_auto%d' % i)
        put([src + 'tachi_auto%d' % i, src + 'uchigatana_auto%d' % i], N + 'nf_tachi/nf_tachi_auto%d' % i)
        put([src + 'longsword_auto%d' % i, src + 'mob_longsword%d' % i], N + 'sekiro/kusabimaru/kusabimaru_auto%d' % i)
        put([src + 'dagger_auto%d' % i], N + 'nf_shortsword/nf_shortsword_auto%d' % i)
        put([src + 'dagger_dual_auto%d' % i, src + 'sword_dual_auto%d' % i], N + 'nf_dual/nf_dual_auto%d' % i)
        put([src + 'greatsword_auto%d' % i], N + 'ng_greatsword/ng_great_auto%d' % i)
        put([src + 'spear_twohand_auto%d' % i, src + 'trident_auto%d' % i], N + 'nf_meen/nf_meen_auto%d' % i)
        put([src + 'axe_auto%d' % i], N + 'broadblade/broadblade_auto%d' % i)
        put([src + 'fist_auto%d' % i], N + 'nf_claw/nf_claw_auto%d' % i)
    put([src + 'sword_dash'], N + 'nf_sword/nf_sword_dash')
    put([src + 'tachi_dash'], N + 'nf_tachi/nf_tachi_dash')
    put([src + 'greatsword_dash'], N + 'ng_greatsword/ng_great_dash')
    put([src + 'spear_dash'], N + 'nf_meen/nf_meen_dash')
    put([src + 'dagger_dash'], N + 'nf_shortsword/nf_shortsword_dash')
    put([src + 'dagger_dual_dash', src + 'sword_dual_dash'], N + 'nf_dual/nf_dual_dash')
    put([src + 'axe_dash'], N + 'broadblade/broadblade_dash_slash')
    put([src + 'longsword_dash'], N + 'sekiro/kusabimaru/rushing_tempo')
# the staggers stay Epic Fight's: a stun animation must be Epic Fight's hit kind, or the patch is refused whole
STUN = {}

missing = sorted({v for v in list(MAP.values()) + list(STUN.values()) if v not in have})
if missing:
    print('not in Nightfall (left as they were):', missing)
total = collections.Counter()


def walk(o, f):
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k == 'animation' and isinstance(v, str) and v in MAP and MAP[v] in have:
                o[k] = MAP[v]
                total[f] += 1
            else:
                walk(v, f)
    elif isinstance(o, list):
        for v in o:
            walk(v, f)


for f in sys.argv[2:]:
    d = json.load(open(f, encoding='utf-8'))
    walk(d.get('combat_behavior', []), f)
    st = d.get('stun_animations')
    if isinstance(st, dict):
        for k, v in STUN.items():
            if k in st and v in have and st[k] != v:
                st[k] = v
                total[f] += 1
    json.dump(d, open(f, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    open(f, 'a', encoding='utf-8').write('\n')
for f, n in sorted(total.items()):
    print(n, f)
print('total', sum(total.values()))
