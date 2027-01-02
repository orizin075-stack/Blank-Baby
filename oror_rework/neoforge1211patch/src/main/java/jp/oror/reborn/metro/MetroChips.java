package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * (r119, SG-C01 C08 C34 C59) The city of play's own money: chips, ten for a bar of gold, kept in the city's book under each guest's name. Nothing of them lies about, so that none can be copied, lost or stolen. Whoever has too few when he
 * stakes pays the rest out of the gold he carries. What he has staked in all makes him the house's guest of a higher rank.
 */
final class MetroChips {
    static final int BAR = 10;
    private static final int[] RANK = {0, 1000, 10000, 50000, 200000};
    static final String[] TITLE = {"一般客", "銀の客", "金の客", "白金の客", "冠の客"};
    private static final String[] COLOUR = {"§f", "§7", "§e", "§b", "§d"};
    /** The most one may lay at once, by rank. */
    static final int[] MOST = {500, 1000, 2500, 5000, 20000};

    private MetroChips() {
    }

    private static CompoundTag file(ServerLevel l, UUID id) {
        return MetroLaw.of(l).file(id);
    }

    static int has(ServerLevel l, UUID id) {
        return file(l, id).getInt("Chips");
    }

    static void add(ServerLevel l, UUID id, int n) {
        CompoundTag f = file(l, id);
        f.putInt("Chips", (int) Math.min(1_000_000_000L, Math.max(0, (long) f.getInt("Chips") + n)));
        MetroLaw.of(l).setDirty();
    }

    static int gold(ServerPlayer p) {
        return p.getInventory().countItem(Items.GOLD_INGOT);
    }

    /** All he could lay: his account, the crowns on him and the gold. */
    static int worth(ServerPlayer p, ServerLevel l) {
        return p.isCreative() ? 1_000_000 : has(l, p.getUUID()) + MetroCoin.carried(p) + gold(p) * BAR;
    }

    /** So many out of his account, the rest out of his purse, the last of it changed out of his gold. */
    static boolean take(ServerPlayer p, ServerLevel l, int n) {
        int has = has(l, p.getUUID());
        if (has < n) {
            if (!p.isCreative() && worth(p, l) < n) {
                p.displayClientMessage(Component.literal("§7クラウンが足りません（" + n + "枚いります／いま" + has + "枚）。金の延べ棒1本＝" + BAR + "枚"), true);
                return false;
            }
            int pieces = p.isCreative() ? n - has : MetroCoin.out(p, l, n - has);
            add(l, p.getUUID(), pieces);
            int bars = Math.max(0, (n - has(l, p.getUUID()) + BAR - 1) / BAR);
            if (bars > 0) {
                p.getInventory().clearOrCountMatchingItems(s -> s.is(Items.GOLD_INGOT), bars, p.inventoryMenu.getCraftSlots());
                add(l, p.getUUID(), bars * BAR);
            }
        }
        add(l, p.getUUID(), -n);
        return true;
    }

    /** A stake is laid (it counts for his rank). */
    static boolean stake(ServerPlayer p, ServerLevel l, int n) {
        if (!take(p, l, n)) {
            return false;
        }
        CompoundTag f = file(l, p.getUUID());
        int was = rank(l, p.getUUID());
        f.putInt("Laid", (int) Math.min(2_000_000_000L, (long) f.getInt("Laid") + n));
        f.putInt("Staked", f.getInt("Staked") + Math.max(1, n / BAR));
        MetroLaw.of(l).setDirty();
        int now = rank(l, p.getUUID());
        if (now > was) {
            p.sendSystemMessage(Component.literal(COLOUR[now] + "《不夜賭都》" + TITLE[now] + "になりました§f――1回に" + MOST[now] + "枚まで賭けられます。両替所で、毎日の心づけも受け取れます"));
            l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1F);
        }
        return true;
    }

    /** What comes back of it. */
    static void won(ServerLevel l, UUID id, int n) {
        add(l, id, n);
        CompoundTag f = file(l, id);
        f.putInt("Won", f.getInt("Won") + n / BAR);
        f.putInt("Best", Math.max(f.getInt("Best"), n));
    }

    static int rank(ServerLevel l, UUID id) {
        int n = file(l, id).getInt("Laid"), r = 0;
        while (r + 1 < RANK.length && n >= RANK[r + 1]) {
            r++;
        }
        return r;
    }

    static int most(ServerPlayer p, ServerLevel l) {
        return MOST[rank(l, p.getUUID())];
    }

    static String told(ServerPlayer p, ServerLevel l) {
        int r = rank(l, p.getUUID());
        return "§eクラウン " + has(l, p.getUUID()) + "枚　" + COLOUR[r] + TITLE[r];
    }

    static MetroMenu.Choice purse(int slot, ServerPlayer p, ServerLevel l, String... more) {
        List<String> a = new ArrayList<>(List.of("口座のクラウン。金の延べ棒1本＝" + BAR + "枚", "足りない分は、手持ちの硬貨と札、金の順に自動で使う", "手持ち " + MetroCoin.carried(p) + "枚", "1回に賭けられるのは " + most(p, l) + "枚まで"));
        a.addAll(List.of(more));
        return new MetroMenu.Choice(slot, MetroMenu.icon(MetroCoin.icon(has(l, p.getUUID())), told(p, l), a.toArray(String[]::new)), t -> {
        });
    }

    // ---- lent by the house (SG-C10): never more than that, a tenth on top, and no gold or prizes out till it is paid

    private static final int[] LENT = {300, 1000, 3000, 10000, 30000};

    static int owes(ServerLevel l, UUID id) {
        return file(l, id).getInt("Debt");
    }

    static boolean free(ServerPlayer p, ServerLevel l) {
        int n = owes(l, p.getUUID());
        if (n > 0) {
            p.displayClientMessage(Component.literal("§7両替所に借りた" + n + "枚を返すまで、クラウンは持ち出せません"), true);
        }
        return n <= 0;
    }

    private static void lend(ServerPlayer t, ServerLevel l, MetroWorks.Work w) {
        CompoundTag f = file(l, t.getUUID());
        int n = owes(l, t.getUUID()), most = LENT[rank(l, t.getUUID())];
        if (n > 0) {
            if (has(l, t.getUUID()) < n) {
                t.displayClientMessage(Component.literal("§7返すには、口座に" + n + "枚いります"), true);
                return;
            }
            add(l, t.getUUID(), -n);
            f.remove("Debt");
        } else {
            add(l, t.getUUID(), most);
            f.putInt("Debt", most + most / 10);
        }
        MetroLaw.of(l).setDirty();
        ring(t, l);
        cage(t, l, w);
    }

    // ---- the cashier's cage

    static void cage(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        CompoundTag f = file(l, p.getUUID());
        int r = rank(l, p.getUUID()), next = r + 1 < RANK.length ? RANK[r + 1] - f.getInt("Laid") : 0;
        q.add(purse(4, p, l, "", next > 0 ? "次の「" + TITLE[r + 1] + "」まで、あと" + next + "枚" : "これより上の客はいません"));
        int[] n = {1, 8, 64};
        for (int i = 0; i < 3; i++) {
            int k = n[i];
            MetroWorks.chose(q, 10 + i, new ItemStack(Items.GOLD_INGOT, k), "§e金" + k + "本 → クラウン" + k * BAR + "枚", "", t -> {
                if (gold(t) < k) {
                    t.displayClientMessage(Component.literal("§7金の延べ棒が足りません"), true);
                } else {
                    t.getInventory().clearOrCountMatchingItems(s -> s.is(Items.GOLD_INGOT), k, t.inventoryMenu.getCraftSlots());
                    add(l, t.getUUID(), k * BAR);
                    ring(t, l);
                    cage(t, l, w);
                }
            });
            MetroWorks.chose(q, 14 + i, MetroCoin.icon(k * BAR), "§6クラウン" + k * BAR + "枚 → 金" + k + "本", "", t -> out(t, l, w, k));
        }
        MetroWorks.chose(q, 22, new ItemStack(Items.GOLD_BLOCK), "§6ぜんぶ金にする", "クラウン" + has(l, p.getUUID()) / BAR * BAR + "枚 → 金" + has(l, p.getUUID()) / BAR + "本（1回に576本まで）", t -> out(t, l, w, Math.min(576, has(l, t.getUUID()) / BAR)));
        int day = (int) (l.getGameTime() / 24000) + 1;
        boolean got = f.getInt("Comp") == day;
        MetroWorks.chose(q, 26, new ItemStack(got ? Items.GRAY_DYE : Items.CAKE), got ? "§7今日の心づけは、受け取りました" : "§d今日の心づけ：クラウン" + comp(r) + "枚", "客の位で増えます（1日1回）\n一般20・銀60・金200・白金600・冠2000枚", t -> {
            CompoundTag g = file(l, t.getUUID());
            if (g.getInt("Comp") != day) {
                g.putInt("Comp", day);
                add(l, t.getUUID(), comp(rank(l, t.getUUID())));
                ring(t, l);
                cage(t, l, w);
            }
        });
        int[] held = {100, 1000, 10000};
        for (int i = 0; i < 3; i++) {
            int k = held[i];
            MetroWorks.chose(q, 1 + i - (i > 2 ? 0 : 0), MetroCoin.icon(k), "§f" + k + "枚を手に持つ", "口座から、硬貨や札で引き出す。人に渡したり、しまっておいたりできる", t -> {
                if (!free(t, l) || has(l, t.getUUID()) < k) {
                    t.displayClientMessage(Component.literal("§7口座に" + k + "枚ありません"), true);
                    return;
                }
                add(l, t.getUUID(), -k);
                MetroCoin.hand(t, k);
                ring(t, l);
                cage(t, l, w);
            });
        }
        MetroWorks.chose(q, 6, new ItemStack(Items.BUNDLE), "§f手持ちの硬貨と札を、ぜんぶ口座へ（" + MetroCoin.carried(p) + "枚）", "手に持って右クリックでも入る", t -> {
            int k = MetroCoin.carried(t);
            add(l, t.getUUID(), MetroCoin.out(t, l, k));
            ring(t, l);
            cage(t, l, w);
        });
        if (MetroRenew.kept(l) > 0) {
            MetroWorks.chose(q, 8, new ItemStack(Items.CHEST), "§aお預かりしている品（" + MetroRenew.kept(l) + "点）", "街が改装される前に、街の箱に入っていた品です。押すとお返しします", t -> {
                MetroRenew.back(t, l);
                cage(t, l, w);
            });
        }
        int owes = owes(l, p.getUUID());
        MetroWorks.chose(q, 24, new ItemStack(owes > 0 ? Items.RED_DYE : Items.PAPER), owes > 0 ? "§c借りた分を返す：" + owes + "枚" : "§fクラウンを借りる：" + LENT[r] + "枚", owes > 0 ? "返すまで、金や景品には替えられません" : "返すのは " + (LENT[r] + LENT[r] / 10) + "枚。期限も、それ以上の利息もなし\n返すまで、金や景品には替えられません", t -> lend(t, l, w));
        MetroWorks.chose(q, 18, new ItemStack(Items.BOOK), "§fあなたの帳簿", "賭けた総数 " + f.getInt("Laid") + "枚\n1回でいちばん大きな払い戻し " + f.getInt("Best") + "枚\n札の大会の優勝 " + f.getInt("Cups") + "回\n塔の認定 " + f.getInt("Storey") + "階\n\n遊ぶ前に、失ってもよい分だけを替えておくのがこつです", t -> {
        });
        MetroMenu.open(p, w.name(), 3, q);
    }

    private static int comp(int rank) {
        return new int[] {20, 60, 200, 600, 2000}[rank];
    }

    private static void out(ServerPlayer t, ServerLevel l, MetroWorks.Work w, int bars) {
        if (!free(t, l)) {
            return;
        }
        if (bars <= 0 || has(l, t.getUUID()) < bars * BAR) {
            t.displayClientMessage(Component.literal("§7クラウンが足りません"), true);
            return;
        }
        add(l, t.getUUID(), -bars * BAR);
        MetroWorks.give(t, new ItemStack(Items.GOLD_INGOT, bars));
        ring(t, l);
        cage(t, l, w);
    }

    static void ring(ServerPlayer t, ServerLevel l) {
        l.playSound(null, t.blockPosition(), SoundEvents.CHAIN_PLACE, SoundSource.PLAYERS, .8F, 1.6F);
    }
}
