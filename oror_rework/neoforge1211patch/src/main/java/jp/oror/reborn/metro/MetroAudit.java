package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** (r119, SG-C06 C59) The public record of the games: of every one how often it was played, what was laid and what came back of a hundred beside what it should be, and the last things that fell. Anybody may read it; nothing in it can be changed. */
final class MetroAudit {
    private record Of(String id, String name, Item icon, String should) {
    }

    private static final Of[] ALL = {new Of("ROULETTE", "ルーレット", Items.RED_CONCRETE, "97.3"), new Of("WHEEL", "大当たりの輪", Items.NETHER_STAR, "78〜89"), new Of("TWENTYONE", "二十一", Items.BLACK_DYE, "およそ99"), new Of("BACCARAT", "バカラ", Items.BLUE_CONCRETE, "98.7〜99（引き分け86）"),
        new Of("HOLDEM", "ホールデム", Items.RED_DYE, "およそ98"), new Of("SICBO", "大小", Items.BONE, "97.2（小さな欄は87〜98）"), new Of("CRAPS", "クラップス", Items.BONE_MEAL, "98.6（小さな欄は83〜97）"), new Of("REELS", "回胴機", Items.BELL, "およそ97"), new Of("CARDS", "ビデオポーカー", Items.PAPER, "およそ99"),
        new Of("KENO", "数字の家", Items.WHITE_CONCRETE, "およそ92"),
        new Of("SUITS", "色合わせ", Items.LIME_CONCRETE, "腕しだい（四人が互角なら92.5）"), new Of("HILO", "数字の上下", Items.COMPARATOR, "97（一度ごと）"), new Of("STONE", "石割り", Items.TUFF, "95（売れば91）"), new Of("WELL", "度胸の井戸", Items.RAW_GOLD, "いちばんうまく降りて96"), new Of("ICE", "氷上の舟", Items.BIRCH_BOAT, "腕しだい"),
        new Of("LEAP", "跳び渡り", Items.RABBIT_FOOT, "腕しだい"), new Of("MIRE", "底なし沼", Items.HEAVY_CORE, "台しだい（受付に、いまの見込みが出ています）")};

    private MetroAudit() {
    }

    static void note(ServerLevel l, java.util.UUID who, String id, int laid, int back, String told) {
        MetroCard.did(l, who, "play:" + id, 1);
        MetroCard.did(l, who, "win:" + id, back > laid ? 1 : 0);
        MetroCard.did(l, who, "five", back >= laid * 5L ? 1 : 0);
        MetroCard.did(l, who, "laid", laid);
        CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY), a = c.getCompound("Audit"), g = a.getCompound(id);
        g.putInt("N", g.getInt("N") + 1);
        g.putLong("Laid", g.getLong("Laid") + laid);
        g.putLong("Back", g.getLong("Back") + back);
        ListTag last = g.getList("Last", Tag.TAG_STRING);
        last.add(0, StringTag.valueOf(told));
        while (last.size() > 8) {
            last.remove(last.size() - 1);
        }
        g.put("Last", last);
        a.put(id, g);
        c.put("Audit", a);
        MetroLaw.of(l).setDirty();
    }

    static void open(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        CompoundTag a = MetroLaw.of(l).file(MetroLife.CITY).getCompound("Audit");
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < ALL.length; i++) {
            Of o = ALL[i];
            CompoundTag g = a.getCompound(o.id);
            List<String> says = new ArrayList<>(List.of("§f" + g.getInt("N") + "回　賭け " + g.getLong("Laid") + "枚　払い戻し " + g.getLong("Back") + "枚", "実際に戻った割合 §e" + (g.getLong("Laid") == 0 ? "――" : Math.round(g.getLong("Back") * 1000.0 / g.getLong("Laid")) / 10.0 + "％"),
                "決まりの上での割合 " + o.should + "％"));
            ListTag last = g.getList("Last", Tag.TAG_STRING);
            for (int k = 0; k < last.size(); k++) {
                says.add("§8" + last.getString(k));
            }
            q.add(new MetroMenu.Choice(i < 9 ? i : i < 18 ? i : 9 + i, MetroMenu.icon(new ItemStack(o.icon), "§e" + o.name, says.toArray(String[]::new)), t -> {
            }));
        }
        MetroWorks.chose(q, 22, new ItemStack(Items.WRITTEN_BOOK), "§f監査の決まり", "結果は、賭けた瞬間に決まって帳簿に残る。映像はあとから流れるだけ\n途中で街を出ても、勝ち分は次に来たときに戻る\n回数が少ないうちは、割合は大きくぶれます\nいまのたまり金（七が三つ） " + MetroMachines.pot(l) + "枚\n\n§c訴えの鐘：" + MetroCheat.hint(l), t -> {
        });
        MetroMenu.open(p, w.name(), 3, q);
    }
}
