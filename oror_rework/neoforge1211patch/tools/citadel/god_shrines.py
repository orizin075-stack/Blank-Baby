"""python3 god_shrines.py <old structure dir> <out dir> [god ...]: the gods' holy grounds (shrine.py, shrines.py, trials.py),
packed (osb.py) as structure_packed/<god>_citadel.osb, with each old citadel's own chests and lairs."""
import gzip
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import anvil
import god_citadels as old
import osb
import shrine as Q
import shrines
import stage_kit
import trials as X

W_, D_, H_ = Q.W, Q.D, Q.H
GU = X.guardian


# (first trial, what of), (second), the guardian, what is said of it
TALES = {
    'kokuhaku': (('flames', 'blade'), ('order', 'undead'), GU('wither_skeleton', '無銘の剣鬼', 420, 13, 1.35, 'netherite_sword', None, 'iron', speed=.33), '太刀筋は大きい。振り終わりに踏み込め'),
    'riha': (('hush', 'undead'), ('leap', ''), GU('skeleton', '玉座の近衛長', 360, 11, 1.4, 'bow', None, 'golden', head='golden_helmet', with_=[('stray', 3)]), '歌を忘れた兵が、いまも冠を守っている'),
    'tenki': (('flames', 'light'), ('fires', ''), GU('husk', '黄金の執政', 460, 13, 1.5, 'golden_sword', 'shield', 'golden'), '黄金の鎧は重い。背に回れ'),
    'chaos': (('maze', ''), ('leap', ''), GU('enderman', '形を失くした者', 440, 14, 1.2), '目を合わせるな。もう遅いが'),
    'berit': (('flames', 'poison'), ('order', 'undead'), GU('witch', '錬成に溶けた助手', 380, 10, 1.3, with_=[('slime', 4)]), '薬が尽きる瞬間がある。そこを突け'),
    'elseria': (('order', 'spirit'), ('leap', ''), GU('stray', '星図の番人', 380, 11, 1.4, 'bow', None, 'diamond'), '遠くへ離れるほど、矢は正確になる'),
    'valeria': (('flames', 'steam'), ('race', ''), GU('iron_golem', '試作零号機', 600, 16, 1.2), '腕が上がったら離れろ。装甲は背が薄い'),
    'huang_linghua': (('order', 'undead'), ('hunt', 'undead'), GU('vindicator', '門前の武僧', 420, 13, 1.35, 'iron_sword', None, 'chainmail', speed=.36), '息をつく間に、もう懐にいる'),
    'ferdinand': (('race', ''), ('flames', 'steam'), GU('vindicator', '工廠の親方', 460, 14, 1.4, 'netherite_axe', None, 'iron'), '槌は重い。振り下ろした後が隙だ'),
    'mels': (('hunt', 'illager'), ('leap', ''), GU('zombie', '滝壺の挑戦者', 480, 14, 1.5, 'iron_sword', 'iron_sword', 'iron', speed=.32), 'かつて王に挑み、まだ負けを認めていない'),
    'hephaistos': (('fires', ''), ('flames', 'flame'), GU('blaze', '炉心の番火', 420, 12, 1.6, with_=[('magma_cube', 3)]), '炎が消えるのは、息を吸うときだけ'),
    'nortia': (('race', ''), ('order', 'spirit'), GU('creeper', '壊れた着ぐるみ', 360, 8, 1.6), '近づきすぎると、弾ける'),
    'lucifara': (('hush', 'undead'), ('flames', 'curse'), GU('wither_skeleton', '堕ちた聖堂騎士', 460, 14, 1.4, 'netherite_sword', 'shield', 'netherite'), '祈りの形だけが残っている'),
    'taika': (('hunt', 'nether'), ('race', ''), GU('ravager', '闘技の獣王', 560, 15, 1.1), '突進は曲がれない。壁を背にして誘え'),
    'mary_sue': (('maze', ''), ('order', 'spirit'), GU('evoker', '筆を折った語り部', 380, 10, 1.25), '書きかけの怪物を呼ぶ。手を止めさせろ'),
    'savior': (('fires', ''), ('flames', 'light'), GU('skeleton', '沈黙の聖像', 440, 12, 1.5, 'golden_sword', 'shield', 'golden'), '光の届かぬところでは、ただの石だ'),
    'gokuka': (('flames', 'poison'), ('hush', 'spirit'), GU('bogged', '花に喰われた庭師', 400, 11, 1.4, 'bow', None, None, head='flowering_azalea', with_=[('cave_spider', 4)]), '花が開く前に近づけ'),
    'merlinus': (('order', 'spirit'), ('maze', ''), GU('evoker', '写本の魔導師', 400, 11, 1.3, with_=[('vex', 4)]), '詠唱の手を狙え'),
    'enkou': (('leap', ''), ('flames', 'water'), GU('drowned', '沈んだ船長', 460, 13, 1.5, 'trident', None, 'iron'), '投げた銛は、すぐには戻らない'),
    'kurma': (('leap', ''), ('hunt', 'wild'), GU('iron_golem', '山守の岩兵', 620, 16, 1.25), '足もとは見えていない'),
    'teia': (('flames', 'light'), ('leap', ''), GU('breeze', '風切りの幼竜', 360, 10, 2.0), '跳ぶ前に、必ず沈みこむ'),
    'bahamut': (('flames', 'water'), ('fires', ''), GU('drowned', '深海の祭司', 460, 13, 1.5, 'trident', None, 'diamond'), '潮の音が止んだら来る'),
    'nun': (('leap', ''), ('order', 'sea'), GU('slime', '形なき一滴', 420, 10, 1.6), '割れるほど速くなる'),
    'arcana': (('order', 'spirit'), ('race', ''), GU('witch', '札を配る女', 380, 11, 1.3, with_=[('vex', 3)]), '引いた札は、もう裏返せない'),
    'eomaia': (('hunt', 'wild'), ('maze', ''), GU('ravager', '古き森の獣', 560, 15, 1.1), '地を掻いたら、突進が来る'),
    'demiurgos': (('leap', ''), ('flames', 'thunder'), GU('enderman', '竜に仕えた影', 440, 14, 1.3), '跳んだ先は、いつもあなたの背だ'),
    'hakyoku': (('hunt', 'undead'), ('flames', 'curse'), GU('wither_skeleton', '覇王の先陣', 500, 15, 1.5, 'netherite_axe', 'shield', 'netherite'), '一歩も退かぬ者は、横に弱い'),
    'shinra': (('hush', 'wild'), ('leap', ''), GU('spider', '天敵の落とし子', 420, 12, 1.8, speed=.4), '天井を見上げろ'),
    'ain_sof_aur': (('order', 'undead'), ('flames', 'light'), GU('husk', '光の徴税官', 480, 14, 1.5, 'golden_axe', 'shield', 'diamond'), '光を奪えば、鎧は消える'),
    'angra_mainyu': (('flames', 'curse'), ('hunt', 'nether'), GU('piglin_brute', '悪徳の看守', 480, 15, 1.4, 'netherite_axe', None, 'golden'), '痛みを喜ぶ。長引かせるな'),
    'magna_mater': (('maze', ''), ('fires', ''), GU('witch', '産屋の老婆', 420, 11, 1.4, with_=[('cave_spider', 5)]), '子らを先に退けよ'),
    'ouroboros': (('race', ''), ('maze', ''), GU('husk', '同じ日を生きる番人', 460, 13, 1.45, 'iron_sword', 'shield', 'diamond'), '太刀筋は、いつも同じ順で繰り返す'),
    'yggdrasil': (('leap', ''), ('fires', ''), GU('bogged', '根に抱かれた射手', 400, 12, 1.5, 'bow', None, 'leather', head='moss_block'), '枝葉の陰から出てこない。灯りで誘え'),
    'miyohime': (('order', 'spirit'), ('hush', 'undead'), GU('vindicator', '鳥居の舞手', 400, 13, 1.25, 'golden_sword', None, 'leather', speed=.38), '舞が止まる一拍を待て'),
    'innocence': (('hush', 'spirit'), ('leap', ''), GU('stray', '白き人形', 400, 12, 1.4, 'iron_sword', None, 'iron'), '痛みを知らない。だから止まらない'),
    'brutality': (('hunt', 'nether'), ('flames', 'blade'), GU('piglin_brute', '血に酔う処刑人', 540, 17, 1.5, 'netherite_axe', None, 'netherite'), '一撃は重い。受けずに避けよ'),
    'cursed_love': (('hush', 'spirit'), ('flames', 'petal'), GU('witch', '捨てられた花嫁', 420, 12, 1.35, head='white_wool', with_=[('vex', 4)]), '指輪を見せるな'),
    'relentless_research': (('flames', 'thunder'), ('order', 'machine'), GU('iron_golem', '自動警備機七号', 580, 16, 1.15, with_=[('silverfish', 5)]), '警報が鳴ったら、手遅れだ'),
    'forbidden_arcana': (('maze', ''), ('flames', 'void'), GU('evoker', '禁書の主', 440, 12, 1.35, with_=[('vex', 4)]), '読み上げが終わる前に'),
    'fallen_savior': (('hunt', 'undead'), ('hush', 'undead'), GU('wither_skeleton', '勇者の従者', 460, 14, 1.35, 'diamond_sword', 'shield', 'diamond'), '主の名を呼びながら斬りかかってくる'),
    'sweet_pact': (('race', ''), ('flames', 'petal'), GU('slime', '甘い怪物', 420, 10, 1.7, with_=[('vex', 3)]), 'おいしそうに見えても、近づくな'),
}


def build(god, chests, spawners):
    V = dict(shrines.GODS[god])
    g = Q.Grid(seed=sum(map(ord, god)))
    Q.outside(g, V)
    marks, seats, backs, lairs = X.build(g, V, TALES[god], chests, spawners)
    g.set(Q.C, Q.P + 1, Q.AZ, 'oror_supreme_bosses:%s_boss_seal' % god)

    def free(p):
        x, y, z = map(round, p)
        s = g.get(x, y - 1, z)
        return not g.solid(x, y, z) and not g.solid(x, y + 1, z) and s and not any(k in s for k in ('water', 'air', '_wall', 'fence', 'stairs', 'slab', 'lantern', 'candle', 'campfire', 'lever'))
    left = list(chests)
    # the best of them behind the seal, before the god's feet
    best = left.pop()
    spots = [(Q.C, Q.P + 1, Q.AZ - 10)] + seats + backs
    place = [best] + left
    used = []
    for p in spots:
        if not place:
            break
        p = tuple(map(round, p))
        if free(p) and p not in used:
            c = place.pop(0); used.append(p)
            g.set(*p, old.chest_state(c, 'south'), c[1])
    if place:
        raise RuntimeError('%s: %d chests find no place' % (god, len(place)))
    todo = list(spawners)
    for p in lairs:
        p = tuple(map(round, p))
        if todo and free(p) and p not in used:
            used.append(p); g.set(*p, 'spawner', todo.pop(0))
    if todo:
        raise RuntimeError('%s: %d lairs find no place' % (god, len(todo)))
    stage_kit.connect(g)
    lights(g)
    return g, used


def lights(g):
    """An unseen light (minecraft:light) wherever one stands on the terrace, in the halls and on the stairs, one in five steps."""
    for (x, y, z), s in list(g.c.items()):
        if s != Q.AIR and s is not None and x % 5 == 2 and z % 5 == 2 and y >= X.D0:
            if g.get(x, y + 1, z) in (Q.AIR,) and g.get(x, y + 2, z) in (Q.AIR, None) and not any(k in s for k in ('water', 'campfire', 'torch')):
                if abs(x - Q.C) <= 5 and abs(z - Q.AZ) <= 5 and y >= Q.P:
                    continue
                g.set(x, y + 1, z, 'light[level=9,waterlogged=false]')


def one(a):
    god, src, out = a
    n = anvil.read_nbt_typed(gzip.decompress(open(os.path.join(src, god + '_citadel.nbt'), 'rb').read()))
    seal, chests, spawners, dv = old.harvest(n)
    g, used = build(god, chests, spawners)
    k = osb.write(os.path.join(out, god + '_citadel.osb'), (W_, H_, D_), g.c, g.be)
    return god, len(g.c), k


if __name__ == '__main__':
    src, out, want = sys.argv[1], sys.argv[2], sys.argv[3:] or sorted(shrines.GODS)
    total = 0
    with ProcessPoolExecutor(4) as p:
        for r in p.map(one, [(k, src, out) for k in want]):
            print(*r, flush=True); total += r[2]
    print('bytes', total)
