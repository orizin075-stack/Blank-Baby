"""The eight great ones of the three cities and their two hundred and forty techniques (docs/three_capitals_v2_4_761.md, SK-*), as rows of the same table the mod's 984 techniques are kept in (waza/Waza.java), so that the same
engine runs them: a warning first, then what it does, then an opening. arts118.py <waza_metro.json>.

A line: name | tier 0-3 | behaviour | reach | verbs | kind | shape | count | hits | swings | windup. What is left out has the tier's own measure. Nobody is struck without a warning: the shortest is .55 seconds, a great one two."""
import json
import re
import sys

import index as IX

WU, RC, CD, PW = [12, 20, 28, 42], [14, 18, 28, 56], [90, 190, 380, 900], [24, 32, 46, 68]
WHO = {
    'end_mage': ('SK-EM', '終焉大魔導士', 1.0, ('B070FF', 'F0E0FF', '2A1040'), 'portal'), 'end_general': ('SK-EG', '終焉将軍', 1.2, ('C0B0FF', 'FFFFFF', '201038'), 'end_rod'), 'end_king': ('SK-EK', 'エンダー王', 1.45, ('9040FF', 'FFD0FF', '180028'), 'dragon_breath'),
    'hell_mage': ('SK-PM', '煉獄大魔導士', 1.0, ('FF7020', 'FFD060', '60FF90'), 'flame'), 'hell_general': ('SK-PG', '煉獄将軍', 1.4, ('FF4010', 'FFB040', '501008'), 'lava'), 'hell_king': ('SK-PK', '煉獄王', 1.15, ('FFC830', 'FF8020', 'FFF0C0'), 'flame'),
    'luck_king': ('SK-GK', '賭博王', 1.2, ('FFD040', 'FFFFFF', 'C01020'), 'end_rod'), 'luck_mad': ('SK-MG', '狂賭怪人', 1.2, ('FF30A0', '40FFE0', 'FFE030'), 'firework')}
SOUND = {'MELEE': ['item.armor.equip_chain', 'entity.player.attack.sweep', 'entity.player.attack.strong'], 'PROJECTILE': ['entity.evoker.prepare_attack', 'entity.illusioner.cast_spell', 'entity.generic.hurt'], 'BEAM': ['block.beacon.activate', 'entity.warden.sonic_boom', 'entity.generic.burn'],
         'FIELD': ['block.beacon.power_select', 'block.end_portal_frame.fill', 'block.amethyst_block.break'], 'SONG': ['block.bell.resonate', 'block.bell.use', 'block.amethyst_block.chime'], 'CONTROL': ['block.chain.place', 'block.anvil.land', 'block.chain.break'],
         'MOVE': ['entity.enderman.ambient', 'entity.enderman.teleport', 'entity.player.attack.sweep'], 'SUMMON': ['block.bell.resonate', 'entity.evoker.prepare_summon', 'entity.evoker.cast_spell'], 'BUILD': ['block.piston.extend', 'block.anvil.place', 'block.iron_door.open'],
         'GUARD': ['item.armor.equip_netherite', 'item.shield.block', 'block.amethyst_block.resonate'], 'HEAL': ['block.brewing_stand.brew', 'block.beacon.ambient', 'entity.player.levelup'], 'STATUS': ['entity.evoker.prepare_attack', 'block.bell.use', 'block.amethyst_block.chime'],
         'CURSE': ['block.amethyst_block.resonate', 'block.note_block.chime', 'block.amethyst_cluster.break'], 'GROWTH': ['block.lava.ambient', 'entity.blaze.shoot', 'entity.generic.burn'], 'PACT': ['item.book.page_turn', 'block.enchantment_table.use', 'block.amethyst_block.chime'], 'ADAPT': ['block.note_block.hat', 'block.note_block.bell', 'block.amethyst_block.chime']}

ARTS = {
    'end_mage': """座標鎖射撃|0|PROJECTILE|24|MARK||6|3|1,5,9
位相跳躍|0|MOVE|10||SIDE
攻撃門展開|1|BUILD|22|SHOCK|TURRET|15|2
移動門連鎖|1|MOVE|16|HASTE|BEHIND
重力反転弾|1|FIELD|18|GRAVITY LIFT||15||6,16,26
座標核召喚|1|BUILD|20|MIGHT|FORGE
空間圧縮波|2|SONG|14|PULL SLAM||15||10
反射窓展開|1|GUARD|8|REFLECT WARD
虚空断層の線|1|BEAM|24|SHATTER||15||1,6,11
遅延門罠|1|BUILD|18|BLAST|TRAP
分身残像|1|STATUS|14|BLIND INVIS
空間交換術|1|STATUS|18|SWAP
浮遊砲台設置|1|BUILD|24||TURRET|10|2
反響偽音弾|0|PROJECTILE|22|CONFUSE||15|2|1,7
紫雷連鎖|1|CONTROL|18|SHOCK||10||2,8,14
転移封鎖陣|1|FIELD|14|SILENCE SLOW||7||8,20
高所退避砲撃|2|PROJECTILE|26|BLAST||15|4|2,8,14,20
弾道屈折壁|1|GUARD|8|REFLECT
空間減速域|1|FIELD|16|SLOW||15||10,24
座標記憶連撃|1|CURSE|24|SHOCK|TIMER|15||4,10,16
異界霧展開|1|SONG|18|BLIND||15||8
結晶雨|2|PROJECTILE|24|SHATTER||6|5|2,8,14,20
術式書防衛|0|GUARD|6|WARD
偽の逃走門|1|BUILD|16|CONFUSE|TRAP
真空引き込み|2|FIELD|14|PULL BLAST||15||6,14,24
座標崩しの連弾|1|PROJECTILE|26|SHATTER||6|3|1,4,7,10,13
魔導結界盾|1|GUARD|6|WARD CLEANSE
逆相星列|2|PROJECTILE|26|MARK||0|5|1,6,11,16,21
鏡界反転陣|2|FIELD|16|CONFUSE SWAP||7||10,24
終焉座標・零点|3|FIELD|22|GRAVITY SLAM BLAST||15||20,34,48""",
    'end_general': """瞬歩居合|0|MELEE|7|MARK||4||2|3|14
連転三連斬|1|MELEE|4.5|||4||2,9,17|1,2,4
近接牽制射撃|0|PROJECTILE|18|||6|3|1,3,5
兜割り・空間墜撃|1|MELEE|5|SLAM||4||4|4|24
回転払い・虚空輪|1|MELEE|6|KNOCK||4||4|6
迎撃構え|1|GUARD|5|REFLECT
追撃突刺|0|MELEE|5|||6||1,5,9|3,3,3
断空剣圧|1|PROJECTILE|20|KNOCK||4|1|2
鎧締め・気合回復|1|HEAL|2|HEAL_ALLY WARD
残像二択斬り|1|MELEE|5|CONFUSE||4||3|1
紫雷帯剣|1|STATUS|3|MIGHT
銃剣切替連撃|1|MOVE|18|HASTE|TOWARD
盾砕きの一閃|2|MELEE|6|SHATTER ARMORBREAK||4||3|0|36
壁蹴り三角跳び|1|MOVE|12||UP
刀圧牽制射線|1|PROJECTILE|22|SLOW||6|3|1,5,9
瞬間背後回り|0|MOVE|10||BEHIND
武器弾きパリィ|0|GUARD|4|REFLECT
飛来弾一刀両断|0|GUARD|6|REFLECT WARD
地面踏み砕き|1|SONG|8|SLAM SLOW||2||5
戦場中央への礼撃|0|STATUS|8|MIGHT
低空薙ぎ払い|0|MELEE|5|KNOCK||4||2|5
紫炎の斬跡|1|FIELD|8|WITHER||4||4,14,24
投げ槍状剣撃|1|PROJECTILE|26|SHATTER||6|1|2
連銃牽制・退避|0|MOVE|10||BACK
決闘の旗立て|1|BUILD|10|MIGHT|FORGE
怒涛の五連瞬斬|2|MELEE|5.5|MARK||4||2,8,14,20,28|1,2,0,2,4
気迫の衝撃波|0|SONG|6|KNOCK||15||3
無想一閃・終極|3|MELEE|10|SHATTER||4||3|0|50
単騎双刃|2|MELEE|5|||4||1,5,9,13,17,21|0,1,2,0,1,6
武神の証明|3|MELEE|6.5|ARMORBREAK KNOCK||4||2,8,14,20,26,34,44|1,2,0,6,3,2,4""",
    'end_king': """王威の重力波|1|SONG|18|GRAVITY KNOCK||15||6
終焉龍息|2|BEAM|28|WITHER||13||1,5,9,13,17,21
王権転移連撃|1|MOVE|24|MIGHT|TOWARD
空間裂斬|1|PROJECTILE|28|SHATTER||4|1|2
浮上翼撃と急降下|2|MELEE|9|SLAM KNOCK||3||4,18|6,4
近衛召集|1|SUMMON|14||1||2
王の鼓舞|1|STATUS|16|MIGHT HASTE
玉座防壁展開|1|GUARD|10|WARD CLEANSE
終焉の雨|2|PROJECTILE|28|||13|5|2,9,16,23,30
座標圧縮槍|1|PROJECTILE|28|SHATTER||6|4|1,6,11,16
尾撃の薙ぎ払い|0|MELEE|8|KNOCK||4||3|6
虚空嵐の渦|2|FIELD|20|PULL SLOW||13||10,22,34
王冠の閃光|1|SONG|20|BLIND||15||6
連続空間断裂|2|GROWTH|18|SHATTER||15|4|6,14,22
龍爪の連続叩き|1|MELEE|7|||4||2,8,14|1,2,4
空間封鎖の柱|1|BUILD|16|SLOW|TRAP
異界召喚門|2|SUMMON|16||2||2
王の威圧咆哮|0|SONG|12|FEAR||15||4
滑空ブレス掃射|2|BEAM|30|BURN||13||1,6,11,16,21
浮島落下演出|2|PROJECTILE|26|SLAM||2|4|4,14,24
逆転移の吸引|1|CONTROL|24|PULL||15||4
王権の雷柱|1|FIELD|22|SHOCK||10||8,18
衛兵庇護陣|1|STATUS|18|WARD
紫炎の環|1|SONG|20|WITHER||13||8
断界の盾撃|1|MELEE|6|ARMORBREAK||4||4|3|30
終末の星雨|2|PROJECTILE|28|||0|5|2,8,14,20,26,32
偽りの休息|1|GUARD|8|REFLECT
王極・空間滅界|3|FIELD|32|SLAM BLAST GRAVITY||15||24,40,56|0|60
王極・始祖龍哮|3|SONG|30|WITHER KNOCK||13||12,28,44|0|60
王極・終焉戴冠|3|MELEE|10|SLAM SHATTER||4||6,18,30,42,56|4,0,2,4,4|50""",
    'hell_mage': """炉心火球弾|0|PROJECTILE|24|BURN||11|1|2
溶岩間欠泉|1|GROWTH|18|BURN LIFT||11|2|4,12
三連炉心熱波|2|SONG|22|BURN||11||4,16,28
煉金毒霧投擲|1|FIELD|18|POISON BLIND||12||6,16,26
炎壁の檻|1|CONTROL|16|BURN SLOW||11||4,14
回復薬の調合|1|HEAL|3|HEAL_ALLY
冷却と加熱の切替|1|FIELD|20|FROST||11||10,24
紅蓮の噴流|1|BEAM|26|BURN||11||1,5,9,13
溶融金属の溝流し|2|GROWTH|20|BURN||11|4|4,12,20
爆薬フラスコ雨|2|PROJECTILE|22|BLAST||2|5|2,10,18
灰煙の目くらまし|1|SONG|16|BLIND||13||6
耐火剥がし薬|1|PROJECTILE|20|DISPEL||12|1|2
炎精ゴーレム召喚|1|SUMMON|12||1||2
磁熱吸引|1|CONTROL|18|PULL ARMORBREAK||10||4
火花散布|0|PROJECTILE|10|BURN||10|5|1,4
炉心オーバーロード|2|FIELD|16|BLAST BURN||11||30|0|44
溶岩盾の展開|1|GUARD|8|WARD REFLECT
沸騰蒸気の噴出|1|SONG|12|KNOCK BLIND||9||5
連鎖爆縮の印|1|GROWTH|18|BLAST||11|3|6,14,22
灼熱の床模様|2|FIELD|22|BURN||11||14,30
触媒鉱石の投射|0|PROJECTILE|22|BURN||14|1|2
煙幕転移|0|MOVE|12|INVIS|BACK
偽の回復瓶|1|BUILD|14|BLAST|TRAP
炉圧の開放|1|SONG|24|SLOW BURN||13||8
鉄滓の壁|1|GUARD|6|WARD
燃える魔導陣|1|BUILD|16|BURN|TRAP
大釜の転がり|1|PROJECTILE|20|KNOCK||2|1|3
太陽炉心・極熱|3|SONG|30|BURN WITHER||11||20,36,52|0|60
賢者薬・一時暴走|2|STATUS|3|HASTE MIGHT
紅蓮煉獄陣|3|GROWTH|24|BURN BLAST LIFT||11|5|8,18,28,38|0|50""",
    'hell_general': """大鎚・大地割り|1|MELEE|6|SLAM||2||4|4|24
灼熱回転鎚|1|MELEE|6.5|BURN KNOCK||11||4,14|6,6
重装ブルート突進|1|MOVE|26|KNOCK|TOWARD|2||4||30
溶岩地波|1|PROJECTILE|22|BURN LIFT||11|3|2
盾弾き重打|1|MELEE|5|ARMORBREAK KNOCK||4||4|0|28
踏み込み肩体当たり|0|MELEE|3.5|KNOCK||2||2|3
鉄鎖の引き寄せ|1|CONTROL|22|PULL||6||4
黄金の戦吼|1|STATUS|16|MIGHT
跳躍粉砕撃|2|MELEE|8|SLAM BLAST||2||6|4|32
柱叩き折り|1|PROJECTILE|18|SLAM||2|4|3,9
火花噴き上げ|1|SONG|10|BURN||11||4
交代命令・護衛呼び|1|SUMMON|12||1||2
連続三段重鎚|1|MELEE|5.5|SLAM||2||4,16,30|1,2,4
溶岩水門の小開放|2|GROWTH|20|BURN||11|4|6,16,26
鉄の足踏み|0|SONG|7|SLOW||2||3
兜頭突き|0|MELEE|3|STOP||2||2|3
武器構えの威圧|0|GUARD|5|REFLECT KNOCK
破片投げ|0|PROJECTILE|22|SLAM||2|1|2
灼熱の残煙|1|FIELD|8|BURN||11||4,14,24
開戦の鎚礼|0|STATUS|6|MIGHT
鎧の熱放出|1|SONG|9|BURN||11||8
横薙ぎ吹き飛ばし|1|MELEE|6.5|KNOCK||4||4|0
軍鼓のリズム連携|1|SONG|14|SLAM||1||4,14,24
予備戦鎚の引き抜き|1|STATUS|4|MIGHT HASTE
踏み付け拘束|1|CONTROL|6|BIND||2||3,12
熱波の竜巻|2|FIELD|18|LIFT BURN||11||8,18,28
戦場の灰舞い|1|SONG|18|BLIND||13||6
剛王粉砕・極|3|MELEE|10|SLAM BLAST SHATTER||2||6|4|64
燃える闘魂|2|STATUS|4|MIGHT WARD
双鎚の演舞|3|MELEE|7|SLAM BURN||11||4,12,20,28,36,48|1,2,6,1,2,4""",
    'hell_king': """黄金の号令|1|STATUS|20|MIGHT
近衛召集|1|SUMMON|14||1||2
補給要請・金リンゴ|1|HEAL|4|HEAL_ALLY
王笏の炎閃|0|BEAM|20|BURN||11||1,5,9
護衛交代退避|0|MOVE|12|WARD|BACK
黄金障壁展開|1|GUARD|12|WARD
溶岩泉召喚|1|GROWTH|18|BURN||11|3|4,12
王の再生祝詞|1|HEAL|14|HEAL_ALLY CLEANSE
閃光転移|0|MOVE|12||BLINK
錬金兵の派遣|1|SUMMON|14||2||1
炎術斉射命令|2|PROJECTILE|26|BURN||11|5|2,10,18
黄金の衝波|0|SONG|8|KNOCK||15||3
玉座防壁の展開|1|GUARD|8|WARD REFLECT
戦術的後退射撃|0|PROJECTILE|22|BURN||11|2|1,6
偽りの降伏・奇襲|2|CURSE|18|STOP|TIMER|11||6
黄金雨|1|PROJECTILE|20|BURN||1|4|2,8,14
忠誠の誓い|1|STATUS|10|MIGHT WARD
門鎖閉鎖の命令|1|CONTROL|20|BIND||14||4
焼却の勅命|2|FIELD|24|BURN||11||8,20,32
国庫金貨の散布|1|STATUS|18|HASTE MIGHT
王冠の威光|1|SONG|18|BLIND||15||6
部隊再編の笛|1|STATUS|24|HASTE CLEANSE
炎の盾兵召喚|2|SUMMON|14||3||2
熱い地面叩き|1|SONG|12|SLAM BURN||11||5
退路確保の煙|0|MOVE|12|INVIS|BACK
戦意高揚の鐘|1|STATUS|24|HASTE
王家剣の振るい|0|MELEE|4.5|||4||2,8|0,2
黄金軍団・総進撃|3|SUMMON|18|MIGHT|1||2||0|40
国王親征|2|STATUS|4|MIGHT HASTE WARD
不退の黄金冠|3|SONG|24|BURN KNOCK||11||10,22,34,48|0|46""",
    'luck_king': """裁きの札投げ|0|PROJECTILE|24|MARK||5|1|1,5
扇状フルハウス|1|PROJECTILE|22|||5|5|2
配当確定の撃ち抜き|1|BEAM|34|SHATTER||15||3|0|26
チップ障壁展開|1|GUARD|8|WARD
盤面スライド|1|CONTROL|20|PULL KNOCK||14||4
確率の天秤|1|ADAPT|6|MIGHT
規律の警備要請|1|SUMMON|14||1||2
偽札デコイ|1|PROJECTILE|22|CONFUSE||5|4|1,6
終局のレイズ|2|MELEE|9|SLAM SHATTER||1||4|3|38
連続ベット|1|PROJECTILE|24|MARK||1|2|1,5,9,13
フォールド撤退|0|MOVE|12||BACK
札の跳弾|1|PROJECTILE|26|||5|2|2,8
卓上フラッシュ|1|SONG|16|BLIND||15||5
黄金ダイスの落下|1|PROJECTILE|22|SLAM||14|3|3,11
ポット・プレッシャー|2|FIELD|18|SLOW PULL||1||10,22,34
時間制限の宣告|1|CURSE|20|WEAKEN|TIMER|15||4
チェック＆カウンター|1|GUARD|5|REFLECT
心理誘導|1|ADAPT|8|HASTE
チップ連鎖爆破|2|GROWTH|18|BLAST||1|5|4,10,16,22
札の雨|1|PROJECTILE|24|||5|5|2,8,14
座席転換の合図|1|STATUS|20|SWAP
審判の鐘|1|SONG|22|DISPEL||15||8
鋭利なジョーカー|1|PROJECTILE|26|DRAIN||5|1|2
静音ステップ|0|MOVE|14||TOWARD
公開宣言・二択撃|1|MELEE|6|KNOCK||4||3,13|0,2|26
王の最善手|1|CURSE|24|SHATTER|ATTACK|5||4
資金温存の守勢|1|GUARD|5|WARD CLEANSE
完全確率・極|3|PROJECTILE|28|MARK||5|5|1,5,9,13,17,21,25,29
逆算の終止符|2|GUARD|8|REFLECT MIGHT
最終配当・一世一局|3|BEAM|36|SHATTER BLAST||15||4,16,28,42|0|56""",
    'luck_mad': """運命賽子|1|PROJECTILE|20|SLAM||14|1|4
運命輪盤|2|FIELD|26|CONFUSE||1||12,28,44
賭貨突進|1|MOVE|26|KNOCK|TOWARD|1||4
破産の一撃|2|MELEE|7|SLAM SHATTER||1||4|4|38
トランプ手裏剣|0|PROJECTILE|22|||5|3|1,5
狂笑連続ベット|1|MELEE|4.5|||5||2,7,12,17|0,1,2,6
運命契約|1|PACT|14|MIGHT|OFFER
双六飛び|0|MOVE|12||SIDE
破滅の足場|2|GROWTH|18|SLAM||14|5|8,18,28
爆弾チップ投げ|1|PROJECTILE|20|BLAST||1|3|2,9
コイン二択斬り|0|MELEE|5|||1||3|2
反動の道化跳び|0|MOVE|14|HASTE|BLINK
一攫千金|2|PROJECTILE|24|MARK||1|5|2,6,10,14
賭貨ばら撒き|1|GROWTH|14|MARK||1|4|4,12
歪みベルの鐘|1|SONG|20|CONFUSE||15||6
ハズレ引き爆発|1|SONG|9|BLAST||11||4
強気の倍プッシュ|1|STATUS|3|MIGHT
回転ステッキ|0|MELEE|4|||6||1,4,7,10|0,2,0,6
切り札のすり替え|1|ADAPT|8|HASTE
偽の宝箱落とし|1|BUILD|14|BLAST|TRAP
紙吹雪の目くらまし|1|SONG|16|BLIND||8||5
逆さ重力のいたずら|1|FIELD|16|GRAVITY LIFT||15||8,20
じゃんけん強打|1|MELEE|5.5|KNOCK||2||4|3|26
道化の拍手|0|HEAL|3|HEAL_ALLY
連鎖小爆発|1|GROWTH|18|BLAST||11|5|4,9,14,19
観客の野次|0|STATUS|18|WEAKEN
賭場閉店の予告鐘|1|STATUS|6|HASTE
最後の一賭|3|HEAL|4|HEAL_ALLY DEATHWARD|||||0|50
大当たり・狂宴|3|PROJECTILE|26|MARK||0|5|2,6,10,14,18,22,26,30
破産宣言・全弾放出|3|PROJECTILE|28|BLAST||1|5|2,7,12,17,22,27,34"""}


def rows():
    chars, out = [], []
    for who, (pre, name, k, col, mote) in WHO.items():
        E = {e['id']: e for e in IX.entries() if e['id'].startswith(pre)} if hasattr(IX, 'entries') else {}
        chars.append(dict(id=who, name=name, direction='', sound='', shape='')); L = ARTS[who].split('\n'); assert len(L) == 30, (who, len(L))
        for n, l in enumerate(L, 1):
            f = [v.strip() for v in l.split('|')] + [''] * 11; nm, tier, beh, reach, verbs, kind, shape, count, hits, arcs, wu = f[:11]; tier = int(tier); e = E.get('%s%02d' % (pre, n))
            if e: assert re.sub(r'[（(].*', '', e['name']).strip() == nm, (e['id'], e['name'], nm)
            hits = [int(v) for v in hits.split(',')] if hits else []; act = max(hits) + 6 if hits else 16 if beh in ('STATUS', 'GUARD', 'HEAL', 'BUILD', 'SUMMON', 'ADAPT', 'PACT') else 10
            wu = int(wu) if wu else WU[tier] + (4 if beh in ('FIELD', 'GROWTH', 'BEAM') else 0); power = round(PW[tier] * k * (.8 if beh in ('PROJECTILE', 'GROWTH', 'FIELD') and len(hits) > 3 else 1), 1); p = [0] if beh in ('SONG', 'FIELD') else [8] if beh in ('GUARD',) else [4, 5] if tier == 3 else []
            out.append(['%s_%02d' % (who, n), who, n, nm, tier, beh, wu, act, RC[tier], CD[tier] + (60 if beh in ('SUMMON', 'HEAL', 'BUILD') else 0), float(reach), hits, verbs.split(), kind, int(shape or 15), int(count or 1), list(col), SOUND[beh], p, None, ['dust', mote if mote in ('end_rod', 'flame') else 'end_rod'], [int(v) for v in arcs.split(',')] if arcs else [0], power])
    return dict(version='118', characters=chars, techniques=out)


if __name__ == '__main__':
    o = rows(); json.dump(o, open(sys.argv[1], 'w'), ensure_ascii=False, separators=(',', ':')); T = o['techniques']; print(len(T), 'techniques', {b: sum(t[5] == b for t in T) for b in sorted({t[5] for t in T})}, 'shortest warning', min(t[6] for t in T))
