#!/usr/bin/env python3
"""(r118) The pictures of the twenty-four taboo relics (metro/MetroRelic), in the house style of the pack's relics.   python3 taboos118.py <patch dir>"""
import json, math, os, sys
from PIL import Image
from pixart import Art, mat, icon_frame
import relic_icons as I
G, M, C, E = lambda c, g=.6: mat('gem', c, glow=g), lambda c: mat('metal', c), lambda c: mat('cloth', c), lambda c, g=.7: mat('energy', c, glow=g, outline=False)
D = {}
def d(id, up=True):
    def w(f): D[id] = (up, f); return f
    return w
def blade(a, u0, u1, w0, w1, m, edge, tip=8):                             # a double-edged blade from u0 to its point
    a.sym([(u0, 0.1), (u0, w0), (u1 - tip, w1), (u1, 0.1)], edge, 2); a.sym([(u0, 0.1), (u0, w0 * .5), (u1 - tip * 1.6, w1 * .5), (u1 - tip * .8, 0.1)], m, 3)
def hilt(a, wrap, guard, gem, w=13):
    a.poly([(4, -2.2), (22, -2.2), (22, 2.2), (4, 2.2)], C(wrap), 1); a.ell(3, 0, 4, 4, M(guard), 2); a.poly([(21, -w), (27, -w + 2), (27, w - 2), (21, w)], M(guard), 4); a.ell(24, 0, 3.4, 3.4, G(gem), 6)

@d('em01')
def _(a):                                                                 # 虚空の断章: a torn leaf of the first book, the void looks through its rent
    a.poly([(8, -26), (90, -30), (96, -10), (88, 4), (94, 22), (84, 30), (12, 28), (6, 8), (12, -8)], C('#2a1f3e'), 1); a.poly([(16, -20), (82, -23), (84, 22), (20, 21)], C('#c9b8e6'), 2)
    [a.stroke([(78 - k * 12, -16), (78 - k * 12, -4 + (k % 2) * 3)], 1.2, C('#5a3a8a'), 3) for k in range(5)]; a.poly([(70, 4), (52, 14), (30, 8), (38, 2), (56, -2)], mat('gem', '#120a1e'), 4); a.stroke([(68, 5), (52, 12), (33, 7)], 1.6, E('#c070ff'), 5); [a.dot(u, v, G('#e8c8ff', .9), 6) for u, v in ((52, 6), (44, 7), (60, 5))]
@d('em02')
def _(a): I.a_armillary(a, '#3a2a5a', '#d8cce8', '#b07cff')              # 星界羅針盤
@d('em03')
def _(a):                                                                 # 界裂の刃芯: the bare core of a blade, split down its middle
    a.poly([(8, -7), (46, -10), (96, -1), (52, -1), (10, -1)], M('#e6e0ee'), 2); a.poly([(8, 7), (40, 10), (90, 2), (50, 1), (10, 1)], M('#8f86a8'), 2); a.stroke([(8, 0), (30, .5), (54, -.5), (92, 0)], 2.6, E('#c050ff', .9), 4); a.poly([(2, -6), (12, -10), (12, 10), (2, 6)], M('#3a2f52'), 3); [a.dot(u, v, G('#d090ff', .9), 5) for u, v in ((66, -13), (76, 11), (34, -15), (24, 14))]
@d('eg01', False)
def _(a):                                                                 # 滅城の大剣: as broad as a door
    a.sym([(26, .1), (26, 13), (84, 15), (92, 11), (98, .1)], M('#5a5570'), 2); a.sym([(28, .1), (28, 7.5), (82, 9), (92, .1)], M('#d8d2e4'), 3); a.poly([(30, -1.4), (84, -1.4), (84, 1.4), (30, 1.4)], E('#a050ff', .5), 4); hilt(a, '#2a2038', '#cfc6de', '#b060ff', 17)
@d('eg02')
def _(a):                                                                 # 戦鬼の籠手
    a.poly([(6, -22), (44, -18), (48, 20), (6, 24)], M('#dcd6e6'), 2); [a.poly([(u, -23), (u + 5, -23), (u + 5, 24), (u, 24)], M('#4a4062'), 3) for u in (10, 26, 40)]; a.poly([(46, -18), (74, -20), (78, 16), (48, 20)], M('#a49bb8'), 3)
    [a.poly([(74, v), (94 - abs(k - 1.5) * 3, v + 1), (94 - abs(k - 1.5) * 3, v + 7), (74, v + 8)], M('#dcd6e6'), 4) for k, v in enumerate((-20, -10.5, -1, 8.5))]; a.poly([(50, 18), (68, 26), (74, 21), (60, 14)], M('#a49bb8'), 4); a.ell(60, -2, 7, 7, G('#e0304a'), 6)
@d('eg03')
def _(a): I.a_orb(a, '#2a2038', '#cfc6de', '#b45cff'); a.stroke([(84, -6), (62, 6), (66, -4), (44, 5)], 2.6, E('#fff0ff', .95), 7)
@d('ek01')
def _(a): I.a_crown(a, '#2a1f3e', '#d8d0e6', '#b050ff', points=5)
@d('ek02')
def _(a):                                                                 # 始祖の黒鱗: one great scale, ridge upon ridge
    a.sym([(4, .1), (22, 24), (58, 32), (84, 22), (98, .1)], M('#15101f'), 1); a.sym([(12, .1), (26, 17), (56, 23), (78, 15), (88, .1)], M('#33284a'), 2); a.sym([(22, .1), (32, 10), (54, 13), (70, 8), (76, .1)], M('#5a4a7e'), 3); a.stroke([(8, 0), (92, 0)], 1.6, E('#a060f0', .6), 5)
@d('ek03', False)
def _(a): blade(a, 26, 99, 7, 5.5, M('#fff2d6'), M('#c9a8ff'), 12); a.poly([(30, -.9), (90, -.9), (90, .9), (30, .9)], E('#ffd070', .9), 5); hilt(a, '#4a2f7a', '#f0d890', '#ffb050', 14)
@d('pm01')
def _(a):                                                                 # 太陽の心臓: a sun with twelve tongues
    for k in range(12): t = k * math.pi / 6; r = 46 if k % 2 == 0 else 38; a.poly([(50 + math.sin(t - .2) * 24, math.cos(t - .2) * 24), (50 + math.sin(t) * r, math.cos(t) * r), (50 + math.sin(t + .2) * 24, math.cos(t + .2) * 24)], M('#e8b030' if k % 2 else '#ff8a28'), 1)
    a.ell(50, 0, 27, 27, M('#c8641a'), 2); a.ell(50, 0, 21, 21, G('#ffb030', .9), 3); a.ell(56, -6, 8, 8, G('#fff4c0', 1), 4)
@d('pm02')
def _(a): I.a_chalice(a, '#c23020', '#f0b840', '#ff9a30'); [a.poly([(80, v - 4), (99 - abs(v) * .7, v), (80, v + 4)], E('#ffb040', .9), 7) for v in (-10, 0, 10)]
def hammer(a, head, band, glow, haft, big):
    a.poly([(2, -2.4), (70, -2.4), (70, 2.4), (2, 2.4)], C(haft), 1); [a.poly([(u, -3), (u + 4, -3), (u + 4, 3), (u, 3)], M(band), 2) for u in (4, 20, 36)]
    a.poly([(60, -big), (92, -big), (92, big), (60, big)], M(head), 3); [a.poly([(58, v), (94, v), (94, v + 5), (58, v + 5)], M(band), 4) for v in (-big, big - 5)]; a.ell(76, 0, 7.5, 7.5, G(glow, .85), 6)
@d('pm03', False)
def _(a): hammer(a, '#3a2226', '#c8641a', '#ff5a18', '#5a2a1a', 22); [a.stroke([(66, s * 16), (76, s * 10), (86, s * 15)], 1.8, E('#ff8a30', .9), 5) for s in (-1, 1)]
@d('pg01', False)
def _(a): hammer(a, '#f0c040', '#a86c14', '#ff4030', '#6a3a1a', 27); a.poly([(64, -27), (72, -27), (72, 27), (64, 27)], M('#fff0b0'), 5)
@d('pg02')
def _(a): I.a_chalice(a, '#f6d24a', '#e8a828', '#e03030')
@d('pg03')
def _(a): I.a_ring(a, '#8a2018', '#b0762a', '#ff3020', studs=True)
@d('pk01')
def _(a):                                                                 # 尽きざる黄金嚢: a full purse, gold at its mouth
    a.sym([(4, .1), (6, 22), (26, 32), (52, 26), (66, 12), (68, .1)], C('#a8302a'), 1); a.sym([(10, .1), (12, 14), (28, 20), (48, 14), (56, .1)], C('#c8483a'), 2); a.poly([(64, -14), (71, -14), (71, 14), (64, 14)], M('#e8b030'), 4); a.sym([(70, .1), (72, 14), (88, 20), (84, .1)], C('#a8302a'), 2); [a.ell(u, v, 6.5, 6.5, M('#ffd54a'), 3) for u, v in ((84, -8), (90, 3), (82, 10))]; a.ell(30, 0, 9, 9, M('#ffd54a'), 5); a.ell(30, 0, 4.5, 4.5, M('#c88a1a'), 6)
@d('pk02')
def _(a): I.a_pendant(a, '#8a1a24', '#f0c040', '#ff5a3a')
@d('pk03')
def _(a):                                                                 # 真紅の王鎧
    a.sym([(6, .1), (8, 20), (50, 24), (62, 34), (88, 30), (92, 12), (82, 8), (80, .1)], M('#a81a24'), 1); a.sym([(14, .1), (16, 12), (46, 15), (58, 20), (72, 14), (70, .1)], M('#d83a34'), 2); [a.poly([(u, -23), (u + 4, -23), (u + 4, 23), (u, 23)], M('#f0c040'), 3) for u in (8, 24)]; [a.poly([(66, s * 22), (90, s * 20), (94, s * 32), (70, s * 37)], M('#f0c040'), 4) for s in (-1, 1)]; a.ell(54, 0, 8, 8, G('#ffcf4a', .8), 6)
@d('gk01')
def _(a):                                                                 # 黒金の無限チップ
    a.ell(50, 0, 46, 46, M('#16161e'), 1)
    for k in range(8): t = k * math.pi / 4; a.poly([(50 + math.sin(t - .17) * 46, math.cos(t - .17) * 46), (50 + math.sin(t + .17) * 46, math.cos(t + .17) * 46), (50 + math.sin(t + .17) * 34, math.cos(t + .17) * 34), (50 + math.sin(t - .17) * 34, math.cos(t - .17) * 34)], M('#f0c040'), 2)
    a.ring(50, 0, 32, 28, M('#f0c040'), 3); [a.ring(50, v, 10, 6, G('#ffe070', .7), 4) for v in (-9, 9)]
@d('gk02')
def _(a): I.a_talisman(a, '#f6efdc', '#c81a2a', '#f0c040'); a.ell(22, 0, 9, 9, M('#c81a2a'), 7); a.ell(22, 0, 4.5, 4.5, M('#ffd860'), 8)
@d('gk03')
def _(a):                                                                 # 神眼のモノクル
    a.ring(58, 0, 34, 27, M('#f0c040'), 3); a.ell(58, 0, 27, 27, G('#7adcff', .55), 1); a.poly([(74, -14), (80, -8), (60, 12), (54, 6)], G('#e8fbff', .9), 2); a.ell(58, 0, 7, 11, G('#ffcf50', .9), 4); a.ell(58, 0, 3, 8, mat('gem', '#1a1420'), 5); a.curve((30, 16), (14, 30), (4, 6), 2.2, M('#d8a030'), 4); a.ell(5, 4, 5, 5, M('#f0c040'), 5)
@d('mg01')
def _(a): I.a_chalice(a, '#6a1f8a', '#e86ab8', '#7dffb0'); [a.dot(u, v, G(c, .9), 7) for u, v, c in ((94, -12, '#7dffb0'), (97, 4, '#ffd060'), (90, 15, '#60c8ff'))]
@d('mg02')
def _(a): I.a_dice(a, '#7a2a9a', '#f6efe6', '#ff4a8a')
@d('mg03')
def _(a): I.a_crown(a, '#8a1a5a', '#3a2440', '#ff5ab0', points=3)

if __name__ == '__main__':
    out = sys.argv[1]; A = os.path.join(out, 'overlay/assets/oror_supreme_bosses'); S = Image.new('RGB', (8 * 104, 3 * 104), (110, 116, 130))
    names = dict(em01='虚空の断章', em02='星界羅針盤', em03='界裂の刃芯', eg01='滅城の大剣', eg02='戦鬼の籠手', eg03='紫雷の心臓', ek01='簒奪者の王冠', ek02='始祖の黒鱗', ek03='王剣・黎明', pm01='太陽の心臓', pm02='不死鳥の聖杯', pm03='紅蓮の戦鎚', pg01='破界の黄金鎚', pg02='王家の黄金杯', pg03='狂戦士の腕輪', pk01='尽きざる黄金嚢', pk02='覇王の宝玉', pk03='真紅の王鎧', gk01='黒金の無限チップ', gk02='天運の権利書', gk03='神眼のモノクル', mg01='混沌の聖杯', mg02='運命歪曲のダイス', mg03='破戒の王冠')
    en = dict(em01='Fragment of the Void', em02='Astral Compass', em03='Riftblade Core', eg01='Castle-Breaker Greatsword', eg02='War Fiend Gauntlet', eg03='Heart of Violet Thunder', ek01="Usurper's Crown", ek02='Black Scale of the First', ek03='Royal Sword Dawn', pm01='Heart of the Sun', pm02='Phoenix Chalice', pm03='Crimson Warhammer', pg01='World-Breaking Gold Hammer', pg02='Royal Golden Cup', pg03="Berserker's Bracelet", pk01='Bottomless Gold Purse', pk02="Overlord's Jewel", pk03='Crimson Royal Armour', gk01='Black-Gold Infinite Chip', gk02='Deed of Fortune', gk03='Monocle of the Divine Eye', mg01='Chaos Chalice', mg02='Fate-Bending Dice', mg03='Crown of the Broken Vow')
    for i, (k, (up, f)) in enumerate(D.items()):
        a = Art(icon_frame(32, upright=up)); f(a); r = a.render(); r = r[0] if isinstance(r, tuple) else r; im = Image.fromarray(r, 'RGBA'); im.save(os.path.join(A, 'textures/item/taboo_%s.png' % k), optimize=True)
        json.dump({'parent': 'minecraft:item/' + ('handheld' if k in ('eg01', 'ek03', 'pm03', 'pg01') else 'generated'), 'textures': {'layer0': 'oror_supreme_bosses:item/taboo_' + k}}, open(os.path.join(A, 'models/item/taboo_%s.json' % k), 'w'), separators=(',', ':')); b = im.resize((96, 96), 0); S.paste(b, (i % 8 * 104 + 4, i // 8 * 104 + 4), b)
    for l, q in (('ja_jp', names), ('en_us', en)):
        p = os.path.join(out, 'lang/oror_supreme_bosses/%s.json' % l); o = json.load(open(p)); o.update({'item.oror_supreme_bosses.taboo_' + k: v for k, v in q.items()}); json.dump(o, open(p, 'w'), ensure_ascii=False, indent=2)
    S.save('/tmp/claude-0/s/744839924422/scratchpad/zz.png'); print(len(D))
