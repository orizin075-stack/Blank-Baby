"""motions.py <motion table.json> <overlay assets dir>: which movement of the body goes with which technique (r117, the user: "武器のモーションやエフェクトや動画は…").

Till r116 123 techniques shared 26 motions, 38 of the 39 magical ones two thrusts of a spear, and he who used one stood still while it gathered (up to three and a half seconds).
Each has now its own course: how he stands while it gathers, the stroke that lets it go, and for the third technique the last movement when what was formed falls.
All are motions the pack already holds and registers (Epic Fight, Epic Fight Extra, Epic Fight - Iron's Spells compat, REFM): only their names stand here.
The table (neoforge1211patch/tools/motion_sheet.py, by the workflow "EF animation names probe") tells when in a motion the blow falls: the moment its hand moves fastest."""
import json, sys

PRE = {'c': 'efiscompat:biped/living/', 'X': 'epicfightx:biped/combat/', 'K': 'epicfightx:biped/skill/', 'e': 'epicfight:biped/combat/', 's': 'epicfight:biped/skill/', 'm': 'epicfight:biped/emote/',
       'r': 'refm:biped/combat/', 'f': ''}                             # f: by its name in Epic Fight's own list
# (r116) none of Weapons of Miracles: its motions carry deeds of its weapons with them, and in another's hand they stopped the game
#  character: first | second: stand > stroke | third: stand > stroke > last.  "a/b": b if this pack has no a
MOVES = '''
kokuhaku: e:uchigatana_sheath_auto | f:BIPED_HOLD_UCHIGATANA_SHEATHING > K:battojutsu_dash/e:uchigatana_sheath_dash | f:BIPED_HOLD_UCHIGATANA_SHEATHING > K:battojutsu/s:battojutsu
riha: c:casting_one_hand_staff_front_right | c:chanting_one_hand_staff_right > c:casting_two_hand_below_right | c:chanting_two_hand_top > c:casting_two_hand_top > c:casting_two_hand_explosion
tenki: c:casting_one_hand_inward | c:chanting_one_hand_staff_right > K:sharp_stab/e:longsword_dash | c:chanting_two_hand_back > c:casting_two_hand_explosion > X:fist_auto5/e:fist_auto3
chaos: c:casting_two_hand_below_right | c:chanting_two_hand_explosion > c:casting_two_hand_explosion | c:chanting_two_hand_staff_top > c:casting_two_hand_staff_top > c:casting_two_hand_explosion
berit: X:fist_auto3/e:fist_auto1 | c:chanting_two_hand_explosion > X:fist_auto5/e:fist_auto3 | c:chanting_two_hand_top > c:casting_two_hand_stomp > c:casting_two_hand_top
elseria: c:casting_one_hand_staff_front_left | c:chanting_one_hand_staff_left > c:casting_one_hand_staff_top_left | c:chanting_two_hand_top > c:casting_two_hand_staff_top > c:casting_one_hand_top
valeria: c:continuous_two_hand_front | c:chanting_two_hand_stomp > c:casting_two_hand_stomp | c:chanting_two_hand_back > K:the_guillotine/s:the_guillotine > X:hammer_onehand_auto5/e:axe_auto2
huang_linghua: X:spear_twohand_auto4/e:spear_twohand_auto1 | c:chanting_two_hand_staff_top > c:casting_two_hand_staff_top | c:chanting_two_hand_top > X:spear_twohand_auto5/e:spear_twohand_auto2 > K:heartpiercer/s:heartpiercer
ferdinand: c:continuous_two_hand_front | c:chanting_one_hand_front > c:casting_one_hand_buff | c:chanting_one_hand_top > c:casting_one_hand_top > c:continuous_two_hand_front
mels: X:fist_auto4/e:fist_auto3 | c:chanting_one_hand_staff_left > s:grasping_spire_second/e:spear_dash | c:chanting_two_hand_explosion > K:sharp_stab/e:spear_dash > c:casting_two_hand_explosion
hephaistos: X:spear_onehand_auto1/e:spear_onehand_auto | c:chanting_two_hand_explosion > X:spear_twohand_auto3/e:spear_twohand_auto1 | c:chanting_two_hand_staff_top > c:casting_two_hand_stomp > X:spear_twohand_auto5/e:spear_dash
nortia: X:hammer_onehand_auto1/e:axe_auto1 | c:chanting_one_hand_stomp > X:hammer_onehand_auto4/e:axe_auto2 | m:hopak > X:hammer_onehand_auto5/s:the_guillotine > c:casting_two_hand_top
lucifara: X:scythe_twohand_auto1/e:axe_auto1 | c:chanting_one_hand_staff_left > K:scythe_evasive_strike_l/e:axe_dash | c:chanting_two_hand_top > X:scythe_twohand_auto5/s:the_guillotine > K:scythe_skill_01_slash/s:sweeping_edge
taika: X:fist_auto2/e:fist_auto1 | c:continuous_two_hand_front > X:fist_auto4/e:fist_auto3 | c:chanting_two_hand_back > K:relentless_combo/s:relentless_combo > X:fist_dash/e:fist_dash
mary_sue: c:casting_one_hand_buff | c:chanting_one_hand_staff_right > c:casting_one_hand_staff_front_right | c:chanting_one_hand_top > c:casting_two_hand_top > X:greatsword_auto1/e:greatsword_auto1
savior: c:casting_two_hand_staff_top | c:chanting_one_hand_front > c:casting_one_hand_inward | c:chanting_two_hand_top > c:casting_two_hand_explosion > c:casting_one_hand_buff
gokuka: X:dagger_dual_auto1/e:dagger_dual_auto1 | c:chanting_two_hand_stomp > X:fist_auto5/e:fist_auto3 | c:chanting_two_hand_back > K:dancing_edge/s:dancing_edge > c:casting_two_hand_explosion
merlinus: c:casting_one_hand_staff_top_left | c:chanting_one_hand_staff_right > c:casting_one_hand_staff_front_left | c:chanting_two_hand_staff_top > c:casting_two_hand_staff_top > c:casting_two_hand_top
enkou: X:trident_twohand_auto1/e:trident_auto1 | c:chanting_two_hand_staff_top > X:trident_twohand_auto4/e:trident_auto2 | c:chanting_two_hand_back > K:tsunami/s:tsunami > X:trident_twohand_auto5/e:trident_auto3
kurma: K:pickaxe_skill/e:axe_auto1 | c:chanting_two_hand_stomp > c:casting_two_hand_stomp | c:chanting_two_hand_staff_top > K:the_guillotine/s:the_guillotine > c:casting_two_hand_stomp
teia: c:casting_two_hand_bow | c:chanting_two_hand_bow > c:casting_two_hand_bow | c:chanting_two_hand_flying/c:chanting_two_hand_bow > c:casting_two_hand_bow > c:casting_one_hand_top
bahamut: c:casting_one_hand_inward | c:chanting_one_hand_front > c:casting_one_hand_buff | c:chanting_two_hand_top > c:casting_two_hand_top > c:casting_two_hand_explosion
nun: c:casting_one_hand_staff_front_left | m:hopak > c:casting_two_hand_back | m:hopak > c:casting_two_hand_stomp > c:casting_two_hand_explosion
arcana: c:casting_one_hand_staff_front_right | c:chanting_one_hand_staff_left > c:casting_two_hand_back | c:chanting_two_hand_explosion > c:casting_two_hand_explosion > c:casting_two_hand_back
eomaia: X:spear_twohand_auto2/e:spear_twohand_auto1 | c:chanting_one_hand_stomp > c:casting_one_hand_below | c:chanting_two_hand_back > X:spear_twohand_auto4/e:spear_twohand_auto2 > X:spear_twohand_dash/e:spear_dash
demiurgos: X:greatsword_auto2/e:greatsword_auto1 | c:chanting_one_hand_staff_left > X:greatsword_auto4/e:greatsword_dash | c:chanting_two_hand_top > X:greatsword_auto1/e:greatsword_auto1 > X:greatsword_auto5/s:steel_whirlwind
hakyoku: c:casting_two_hand_back | c:chanting_two_hand_explosion > c:casting_two_hand_stomp | c:chanting_two_hand_back > c:casting_two_hand_explosion > c:continuous_two_hand_front
shinra: c:casting_one_hand_staff_front_right | c:continuous_one_hand_staff_right > K:sharp_stab/s:sharp_stab | c:continuous_one_hand_staff_right > r:rapier_dash/e:sword_dash
ain_sof_aur: X:longsword_liechtenauer_auto1/e:longsword_auto1 | c:chanting_one_hand_top > c:casting_one_hand_top | c:chanting_two_hand_top > X:longsword_liechtenauer_auto3/e:longsword_auto3 > K:sweeping_edge/s:sweeping_edge
angra_mainyu: X:yoto_onehand_auto4/e:sword_auto1 | c:chanting_two_hand_staff_top > c:casting_two_hand_staff_top | c:chanting_two_hand_back > K:scythe_skill_01_slash/s:dancing_edge > c:casting_two_hand_explosion
magna_mater: c:casting_one_hand_below | c:chanting_two_hand_stomp > c:casting_one_hand_buff | c:chanting_two_hand_explosion > c:casting_two_hand_top > c:casting_two_hand_explosion
ouroboros: X:dagger_dual_auto5/e:dagger_dual_auto1 | c:chanting_two_hand_stomp > X:dagger_dual_auto4/e:dagger_dual_auto3 | c:chanting_two_hand_top > X:sword_dual_auto5/e:sword_dual_auto3 > K:dancing_edge/s:dancing_edge
yggdrasil: c:casting_two_hand_below_right | c:chanting_one_hand_top > c:casting_one_hand_buff | c:chanting_two_hand_top > c:casting_two_hand_top > c:casting_two_hand_stomp
miyohime: c:casting_one_hand_top | c:chanting_one_hand_staff_right > c:casting_one_hand_staff_front_right | c:chanting_two_hand_top > c:casting_two_hand_staff_top > c:casting_one_hand_staff_front_left
innocence: m:wave_hand/c:casting_one_hand_below | c:chanting_two_hand_explosion > c:casting_two_hand_explosion | m:hopak > c:casting_two_hand_top > m:laugh
brutality: X:axe_auto5/e:axe_auto1 | c:chanting_two_hand_back > K:pickaxe_skill/e:axe_auto2 | c:chanting_two_hand_back > K:relentless_combo/s:relentless_combo > K:the_guillotine/s:the_guillotine
cursed_love: c:continuous_two_hand_front | c:chanting_two_hand_explosion > c:casting_one_hand_below | c:chanting_two_hand_top > c:casting_two_hand_back > c:casting_two_hand_explosion
relentless_research: r:rapier_auto1/e:sword_auto1 | c:chanting_one_hand_staff_right > c:casting_one_hand_below | c:chanting_two_hand_explosion > r:rapier_auto3/e:sword_dash > K:heartpiercer/s:heartpiercer
forbidden_arcana: X:yoto_onehand_auto2/e:sword_auto1 | c:chanting_one_hand_staff_left > c:casting_one_hand_staff_top_left | c:chanting_two_hand_back > K:dancing_edge/s:dancing_edge > c:casting_two_hand_top
fallen_savior: c:casting_one_hand_staff_front_right | c:chanting_two_hand_staff_top > c:casting_two_hand_staff_top | c:chanting_one_hand_top > X:longsword_liechtenauer_auto6/e:longsword_auto3 > X:greatsword_auto5/s:sweeping_edge
sweet_pact: c:casting_one_hand_inward | c:chanting_one_hand_front > c:casting_one_hand_staff_front_left | c:chanting_two_hand_top > c:casting_two_hand_back > c:casting_one_hand_below
'''
TOOL_R, TOOL_L = 5, 8


def main(table, out):
    T = {a[0]: a for a in json.load(open(table))}
    unknown = set()

    def name(s):
        s = s.strip(); n = PRE[s[0]] + s[2:]
        if n not in T and s[0] != 'f': unknown.add(n)
        return n

    def fall(n):
        """Ticks from its beginning to the blow: the middle of the quickest eighth of either hand's way."""
        if n not in T: return 4
        _, length, F = T[n]; best = (0, 0)
        for k in range(1, len(F)):
            for j in (TOOL_R, TOOL_L):
                v = sum((F[k][j * 3 + i] - F[k - 1][j * 3 + i]) ** 2 for i in range(3)) ** .5
                if v > best[0]: best = (v, k)
        return max(1, min(16, round((best[1] - .5) / (len(F) - 1) * length * 20)))

    res = {}
    for line in MOVES.strip().splitlines():
        who, _, rest = line.partition(':'); parts = [p.strip() for p in rest.split('|')]; assert len(parts) == 3, line
        for slot, p in enumerate(parts):
            acts = [[name(x) for x in a.split('/')] for a in p.split('>')]
            if slot == 0: acts = [[]] + acts
            acts += [[]] * (3 - len(acts))
            res['%s_weapon#%d' % (who.strip(), slot)] = {'stand': acts[0], 'stroke': acts[1], 'falls': [fall(n) for n in acts[1]], 'last': acts[2], 'lastFalls': [fall(n) for n in acts[2]]}
    json.dump(res, open(out + '/oror_supreme_bosses/relic_motion.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    seen = {}
    for k, r in res.items(): seen.setdefault((tuple(r['stand']), tuple(r['stroke']), tuple(r['last'])), []).append(k)
    print(len(res), 'techniques;', len({n for r in res.values() for a in ('stand', 'stroke', 'last') for n in r[a][:1]}), 'motions;', len(seen), 'courses; alike:', [v for v in seen.values() if len(v) > 1]); print('not in the table:', sorted(unknown))


main(*sys.argv[1:3])
