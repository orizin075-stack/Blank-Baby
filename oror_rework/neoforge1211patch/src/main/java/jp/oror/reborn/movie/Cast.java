package jp.oror.reborn.movie;

import java.util.HashMap;
import java.util.Map;

/**
 * (r113) Who the films and the domains are of: what one says as it comes, the name of its domain, what stands round it there
 * (sky, floor), what the domain does and its two colours. The user: "専用ムービーとかもほしいかな", "呪術の領域展開みたいなのも欲しい
 * かな神とかの一部の強者には".
 */
public final class Cast {
    /** sky: a picture of domains/&lt;sky&gt;.png; floor: one of circle, water, tiles, cracks, petals, grid; law: Domains' sure hit; way: how its first film is shot. */
    public record Role(String id, String line, String domain, String sky, String floor, String law, int c0, int c1, int way) {
    }

    public static final Map<String, Role> ALL = new HashMap<>();

    private Cast() {
    }

    private static void r(String id, String line, String domain, String sky, String floor, String law, int c0, int c1, int way) {
        ALL.put(id, new Role(id, line, domain, sky, floor, law, c0, c1, way));
    }

    public static Role of(String id) {
        return ALL.get(id);
    }

    static {
        // (r118) the eight of the great cities
        r("end_mage", "座標は、すでに決まっている", "星界断章", "swords", "circle", "slash", 0xC070FF, 0xF0E0FF, 1);
        r("end_general", "名乗れ。――よい、いざ", "紫雷一閃", "swords", "water", "slash", 0xA050FF, 0xF4F0FF, 0);
        r("end_king", "この天穹の下で、終わりを知れ", "終焉天穹", "castle", "circle", "slash", 0x9A4CFF, 0xF0E8FF, 2);
        r("hell_mage", "炉の温度が、良い頃合いだ", "三連炉心", "sun", "circle", "burn", 0xFF9A30, 0x9CFFB0, 1);
        r("hell_general", "鎚で語ろうぞ！", "黄金闘技", "sun", "tiles", "burn", 0xFFB030, 0xFFF0C0, 0);
        r("hell_king", "黄金の庭へようこそ、挑戦者よ", "黄金王庭", "castle", "tiles", "burn", 0xFFD04A, 0xFFF6D0, 2);
        r("luck_king", "イカサマはしない。だから負けない", "天運の卓", "castle", "tiles", "slash", 0xFFD860, 0xFFFFFF, 1);
        r("luck_mad", "ヒャハ！　命も賭けようじゃないか！", "狂賭の輪", "castle", "circle", "slash", 0xFF4AA0, 0xFFE0F4, 2);
        r("kokuhaku", "……抜くまでもないか。いや、抜こう", "千刃無月", "swords", "water", "slash", 0xBFE0FF, 0xFFFFFF, 0);
        r("riha", "ひざまずかなくていいよ。もう、うたったから", "天冠聖歌", "castle", "circle", "mute", 0xFFE493, 0xFFFFFF, 1);
        r("tenki", "見よ。我が在る、ゆえに世界は輝く", "唯我独照", "sun", "tiles", "burn", 0xFFC94A, 0xFFF3C0, 2);
        r("chaos", "かたち？　いま決めるところ", "万象溶融", "eye", "cracks", "chaos", 0xA04CFF, 0xFF7A3C, 4);
        r("berit", "等価だとも。君の命と、私の退屈は", "錬成黄金律", "gears", "circle", "drain", 0xE0A53A, 0x64E4A2, 1);
        r("elseria", "星は、落ちるときがいちばん綺麗なの", "星脈天蓋", "stars", "circle", "meteor", 0x6FA8FF, 0xE6F2FF, 2);
        r("valeria", "起動。――標的、ひとつ", "万機錬兵廠", "gears", "grid", "shells", 0xFF9A3C, 0xFFE0A0, 3);
        r("huang_linghua", "よく来た。まずは一献、それから一手", "黄天龍門", "sakura", "water", "slash", 0xFFD24A, 0xE8483C, 1);
        r("ferdinand", "はっはあ！　壊れるまで遊ぼうじゃないか", "蒸気終日工廠", "gears", "grid", "shells", 0xD98246, 0xFFF0D0, 3);
        r("mels", "構えろ。言葉は、拳のあとでいい", "武極一如", "storm", "cracks", "gravity", 0xE8E0D0, 0xFF6A4A, 0);
        r("hephaistos", "炉に火を入れよ。鋼は悲鳴で鍛える", "典域大鍛炉", "hell", "cracks", "burn", 0xFF7A2A, 0x46D0B8, 3);
        r("nortia", "ルールその一。ルールはなし！", "無法遊園地", "carnival", "tiles", "chaos", 0xFF7AC0, 0xFFE05A, 2);
        r("lucifara", "落ちておいで。下のほうが、よく見える", "失楽聖堂", "blood", "tiles", "curse", 0xC02A3C, 0xF0E0E0, 4);
        r("taika", "越えてみせよ。我はとうに越えた", "超克闘獄", "hell", "cracks", "gravity", 0xFF8A2A, 0xFFE08A, 0);
        r("mary_sue", "だいじょうぶ、結末はもう書いてあるの", "予定調和", "library", "tiles", "judge", 0xFFF0B0, 0xB08AFF, 1);
        r("savior", "赦そう。そのために、まず裁こう", "救世天門", "sun", "circle", "judge", 0xFFE88A, 0xFFFFFF, 2);
        r("gokuka", "咲いたら、散るまで見ていって", "呪禍千本獄", "sakura", "petals", "curse", 0xE03A6A, 0x3AD0A0, 4);
        r("merlinus", "深淵が君を覗くのではない。私が覗いている", "魔導深淵図書", "library", "circle", "mind", 0x9A5CFF, 0xE0C8FF, 3);
        r("enkou", "――――（海鳴り）", "災極深海", "sea", "water", "drown", 0x3CC8D0, 0xE04A5A, 0);
        r("kurma", "山が起きる。それだけのことだ", "嶺脈圧殺", "forest", "cracks", "gravity", 0x8AB04A, 0xE0C060, 0);
        r("teia", "光より先に、私はいる", "光越天路", "crystal", "circle", "meteor", 0x8AD8FF, 0xFFE88A, 2);
        r("bahamut", "――――（深い歌声）", "大海揺籃", "sea", "water", "drown", 0x3A7AE0, 0xC8F0FF, 0);
        r("nun", "はじめに水があった。終わりにも", "原初大水", "sea", "water", "freeze", 0x6AC8FF, 0xE8FFFF, 1);
        r("arcana", "引いたわね。――じゃあ、始めましょう", "運命輪廻", "stars", "circle", "chance", 0xFFD98A, 0x8A5CFF, 1);
        r("eomaia", "はじまりの森が、おまえを覚えている", "始祖原野", "forest", "petals", "bind", 0xC09A5A, 0x6AE0A0, 3);
        r("demiurgos", "空は私が描いた。落書きを消すとしよう", "空創改竄", "crystal", "grid", "erase", 0x9A7AFF, 0xFF6AD0, 4);
        r("hakyoku", "道を空けよとは言わぬ。空くのだ", "無窮覇道", "storm", "cracks", "gravity", 0xFFC04A, 0x303040, 0);
        r("shinra", "食べ物が、立って歩いてきた", "天敵食物連鎖", "forest", "cracks", "drain", 0x6AB04A, 0xE04A3A, 3);
        r("ain_sof_aur", "0でも1でもない。支配とは、余白のないことだ", "無限光界", "white", "grid", "erase", 0xFFF0B0, 0x8A7AE0, 2);
        r("angra_mainyu", "善は疲れるだろう。もう、やめていい", "悪徳全害", "eye", "cracks", "curse", 0xD0405A, 0x6A3A2A, 4);
        r("magna_mater", "おかえり。ずっと、待っていたのよ", "始源胎内", "flesh", "petals", "bind", 0xFFA0A0, 0xFFD8B0, 1);
        r("ouroboros", "終わりなら、もう何度も見た", "無限円環", "rings", "circle", "time", 0xFFD24A, 0x8A7AFF, 1);
        r("yggdrasil", "根は遠く、枝は高く。あなたは、そのあいだ", "玖天世界樹", "forest", "petals", "bind", 0x9AE07A, 0xFFE08A, 3);
        r("miyohime", "面を上げよ。――律を、いま定める", "万律御世", "sakura", "water", "judge", 0xFFB0D0, 0xFFFFFF, 2);
        r("innocence", "いたい？　それ、なあに", "無垢白界", "white", "tiles", "erase", 0xFFFFFF, 0xC8E8FF, 1);
        r("brutality", "いい声で頼む", "凄惨屠場", "blood", "cracks", "slash", 0xE02A2A, 0x501010, 4);
        r("cursed_love", "ねえ、どうして私以外を見たの", "呪縛恋獄", "blood", "petals", "charm", 0xFF5AA0, 0x8A2AFF, 4);
        r("relentless_research", "検体番号を。いや、不要だな", "戒進実験室", "gears", "grid", "mind", 0x6AE0FF, 0xB0FF8A, 3);
        r("forbidden_arcana", "その頁を、めくってしまったのか", "外悪禁書界", "eye", "circle", "mind", 0x8A3AFF, 0x202030, 4);
        r("fallen_savior", "……救えなかった。だから、せめて", "堕天墓標", "swords", "cracks", "slash", 0xA8B8C8, 0xC03A3A, 0);
        r("sweet_pact", "甘いの、好き？　ずっとここにいていいよ", "甘契仙郷", "carnival", "petals", "charm", 0xFFB0E0, 0xFFF0C0, 1);
        r("villager_king", "王の前である。――頭が高い", "玉座の間", "castle", "tiles", "judge", 0xFFD24A, 0xB02A3A, 1);
        r("azazel", "神を射るには、まず空を堕とす", "堕天要塞圏", "storm", "grid", "shells", 0x8AB0FF, 0xFF5A3A, 2);
    }
}
