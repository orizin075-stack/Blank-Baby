package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * (r119, SG-C25) Ten of the city's houses, each of which stands there, may be had: a stall, a shop, a hotel, a race course. Whoever has one sets its prices by the day's custom, keeps it in repair, builds it finer, and takes what the till holds;
 * his name stands over its counter, and in his own house he pays less. The people of the city stay who they are and where they are: it is the business that is sold, never the homes. A till is reckoned when somebody looks into it.
 */
final class MetroDeeds {
    private enum Line {
        FOOD("食べ物", Items.COOKED_BEEF), INN("宿", Items.RED_BED), GOODS("買い物", Items.CHEST), SHOW("遊び", Items.FIREWORK_ROCKET);

        final String says;
        final Item sign;

        Line(String says, Item sign) {
            this.says = says;
            this.sign = sign;
        }
    }

    /** Its name, the counter it is (its name among MetroWorks), its line, its look, what it is worth in chips. */
    private record Deed(String name, String of, Line line, Item sign, int price) {
    }

    private static final Deed[] ALL = {
        new Deed("旧市街の屋台", "旧市街の屋台", Line.FOOD, Items.COOKIE, 900), new Deed("大通りの野外喫茶", "大通りの楽団", Line.FOOD, Items.CAKE, 2400),
        new Deed("記念売店", "記念売店", Line.GOODS, Items.PAINTING, 1800), new Deed("刀剣と時計の修理店", "刀剣と時計の修理店", Line.GOODS, Items.CLOCK, 2800), new Deed("万商大市場", "万商大市場", Line.GOODS, Items.EMERALD, 5200),
        new Deed("数字の家", "数字の家（ケノ）", Line.SHOW, Items.PAPER, 3600), new Deed("大観覧車", "大観覧車のりば", Line.SHOW, Items.SEA_LANTERN, 7800), new Deed("水上競走場", "水上競走場の投票所", Line.SHOW, Items.OAK_BOAT, 12000),
        new Deed("ストリップ南のホテル", "ストリップ南のホテルの受付", Line.INN, Items.WHITE_BED, 6500), new Deed("湖畔の迎賓ホテル", "湖畔の迎賓ホテル", Line.INN, Items.CYAN_BED, 9000)};
    private static final int[] SLOT = {10, 11, 12, 13, 14, 19, 20, 21, 22, 23};
    private static final String[] WAY = {"安売り", "ふつう", "高級"}, WAY_SAYS = {"客が少ない日に強い。多い日も売り上げは伸びない", "どんな日もそこそこ", "客が多い日だけ大もうけ。少ない日は売れない。改装するほど有利"},
        CUSTOM = {"§9とても少ない", "§b少ない", "§fふつう", "§e多い", "§6とても多い"};
    /** The most days a till holds. */
    private static final int WEEK = 7, FINEST = 3, HELD = 3;
    private static final Map<UUID, Integer> LOOK = new HashMap<>();

    private MetroDeeds() {
    }

    private static int day(ServerLevel l) {
        return (int) (l.getServer().overworld().getGameTime() / 24000) + 1;
    }

    /** That house's page in the city's book. */
    private static CompoundTag page(ServerLevel l, int i) {
        CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY);
        if (!c.contains("Deed" + i)) {
            c.put("Deed" + i, new CompoundTag());
        }
        return c.getCompound("Deed" + i);
    }

    /** How many come on that day, by line: -2 to 2, the same for everybody, and known beforehand. */
    static int custom(int day, int line) {
        RandomSource r = RandomSource.create(day * 52711L + line * 1299709L);
        r.nextInt();
        return r.nextInt(3) + r.nextInt(3) - 2;
    }

    /** What a house brings in a day, in chips, its keep already paid. */
    static int brings(int price, int way, int finer, int custom, int since, boolean set) {
        double f = way == 0 ? .95 + .04 * custom : way == 1 ? 1 + .2 * custom : .7 + .5 * custom + .12 * finer;
        return (int) Math.round(price * (.075 * (1 + .25 * finer) * Math.max(0, f) * Math.max(.6, 1 - .04 * since) * (set ? 1.1 : 1) - .025));
    }

    /** What it is worth today. */
    private static int worth(ServerLevel l, int i) {
        return Math.max(ALL[i].price / 2, (int) Math.round(ALL[i].price * (1 + MetroTrade.march(l, "Dd", ALL.length, k -> 18, .05, (k, by) -> {
        })[i][MetroTrade.KEEP - 1] / 1000.0)));
    }

    /** What the house gives for it: the market's price less a seventh, and half of what was built. */
    private static int sells(ServerLevel l, int i, CompoundTag d) {
        return (int) (worth(l, i) * .86) + d.getInt("Built") / 2;
    }

    /** Now and then somebody wants to have it, for more than it is worth; 0: nobody today. A house only just bought is asked for by nobody: to buy and sell on the same day is always a loss. */
    private static int asked(ServerLevel l, int i, CompoundTag d) {
        RandomSource r = RandomSource.create(day(l) * 7919L + i * 104729L);
        r.nextInt();
        return r.nextInt(6) != 0 || day(l) - d.getInt("Since") < HELD ? 0 : (int) ((worth(l, i) + d.getInt("Built") * .7) * (1.05 + r.nextInt(5) * .05));
    }

    static boolean has(ServerLevel l, UUID id, int i) {
        CompoundTag d = page(l, i);
        return d.hasUUID("Owner") && d.getUUID("Owner").equals(id);
    }

    /** All of one line in one hand: a tenth more. */
    private static boolean set(ServerLevel l, UUID id, Line line) {
        for (int i = 0; i < ALL.length; i++) {
            if (ALL[i].line == line && !has(l, id, i)) {
                return false;
            }
        }
        return true;
    }

    /** The days since somebody last looked go into the till. */
    private static CompoundTag till(ServerLevel l, int i) {
        CompoundTag d = page(l, i);
        int now = day(l);
        if (d.hasUUID("Owner") && d.getInt("Day") < now) {
            boolean set = set(l, d.getUUID("Owner"), ALL[i].line);
            int n = d.getInt("Till");
            for (int t = Math.max(d.getInt("Day"), now - WEEK); t < now; t++) {
                n += brings(ALL[i].price, d.getInt("Way"), d.getInt("Finer"), custom(t, ALL[i].line.ordinal()), t - d.getInt("Mended"), set);
            }
            d.putInt("Till", Math.max(0, n));
            d.putInt("Day", now);
            MetroLaw.of(l).setDirty();
        }
        return d;
    }

    /** Who has that counter; empty: the city. */
    static String owner(ServerLevel l, MetroWorks.Work w) {
        int i = of(w);
        return i < 0 || Metro.at(l) != Metro.JACKPOT ? "" : page(l, i).getString("Name");
    }

    /** In his own house one pays four fifths. */
    static boolean own(ServerLevel l, UUID id, MetroWorks.Work w) {
        int i = of(w);
        return i >= 0 && Metro.at(l) == Metro.JACKPOT && has(l, id, i);
    }

    private static int of(MetroWorks.Work w) {
        for (int i = 0; i < ALL.length; i++) {
            if (w.m() == Metro.JACKPOT && ALL[i].of.equals(w.name())) {
                return i;
            }
        }
        return -1;
    }

    private static void sound(ServerPlayer p, SoundEvent e, float pitch) {
        p.serverLevel().playSound(null, p.blockPosition(), e, SoundSource.PLAYERS, .8F, pitch);
    }

    private static void say(ServerPlayer p, String s) {
        p.displayClientMessage(Component.literal(s), true);
    }

    // ---- the counter

    static void open(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        UUID id = p.getUUID();
        int look = LOOK.getOrDefault(id, 0), now = day(l), all = 0, in = 0;
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (Line k : Line.values()) {
            int a = custom(now, k.ordinal()), b = custom(now + 1, k.ordinal()), c = custom(now + 2, k.ordinal());
            MetroWorks.chose(q, 2 + k.ordinal() + (k.ordinal() > 1 ? 1 : 0), new ItemStack(k.sign), "§e" + k.says + "の客足　" + CUSTOM[a + 2], "明日：" + CUSTOM[b + 2] + "\n§7あさって：" + CUSTOM[c + 2], t -> {
            });
        }
        for (int i = 0; i < ALL.length; i++) {
            int k = i;
            Deed o = ALL[i];
            CompoundTag d = till(l, i);
            boolean mine = has(l, id, i), taken = d.hasUUID("Owner") && !mine;
            int price = worth(l, i);
            all += mine ? price : 0;
            in += mine ? d.getInt("Till") : 0;
            MetroWorks.chose(q, SLOT[i], new ItemStack(taken ? Items.GRAY_DYE : o.sign), (k == look ? "§6▶ " : "") + (mine ? "§a" : taken ? "§8" : "§e") + o.name + "　§f" + price + "枚", o.line.says + "の店　" + (mine ? "§aあなたの店　§eレジ " + d.getInt("Till") + "枚"
                : taken ? "§8主は " + d.getString("Name") : "§7売りに出ています") + "\n§7" + (mine ? state(d, now) : "いまの客足なら1日およそ" + brings(o.price, 1, 0, custom(now, o.line.ordinal()), 0, false) + "枚") + "\n§8選ぶと、下に手続きが出ます", t -> {
                LOOK.put(t.getUUID(), k);
                open(t, l, w);
            });
        }
        Deed o = ALL[look];
        CompoundTag d = page(l, look);
        int i = look, price = worth(l, i);
        if (!d.hasUUID("Owner")) {
            MetroWorks.chose(q, 40, new ItemStack(Items.WRITABLE_BOOK), "§a" + o.name + "を買う　§f" + price + "枚", "経営権だけを買います。働く人も客も、そのまま\n毎日の売り上げがレジに入る（最大" + WEEK + "日ぶん）\n看板に名前が出て、自分の店の買い物は2割引き\n§8チップが足りない分は金の延べ棒から", t -> {
                buy(t, l, i);
                open(t, l, w);
            });
        } else if (has(l, id, i)) {
            int way = d.getInt("Way"), finer = d.getInt("Finer"), since = now - d.getInt("Mended"), mend = Math.max(1, o.price / 200 * Math.min(10, since)), build = o.price * 2 / 5, bid = asked(l, i, d), back = sells(l, i, d);
            MetroWorks.chose(q, 37, new ItemStack(way == 0 ? Items.COPPER_INGOT : way == 1 ? Items.IRON_INGOT : Items.GOLD_INGOT), "§e値付け：" + WAY[way], WAY_SAYS[way] + "\n§7この値付けで、今日はおよそ" + brings(o.price, way, finer, custom(now, o.line.ordinal()), since, set(l, id, o.line))
                + "枚\n§8押すたびに 安売り → ふつう → 高級", t -> {
                d.putInt("Way", (way + 1) % 3);
                MetroLaw.of(l).setDirty();
                sound(t, SoundEvents.VILLAGER_WORK_CARTOGRAPHER, 1.2F);
                open(t, l, w);
            });
            MetroWorks.chose(q, 38, new ItemStack(since == 0 ? Items.GRAY_DYE : Items.BRUSH), since == 0 ? "§8手入れは行き届いています" : "§e手入れをする　§f" + mend + "枚", "傷みで1日に4%ずつ売り上げが落ちる（最大40%）\n§7いまの落ち込み " + Math.min(40, since * 4) + "%", t -> {
                if (since > 0 && MetroChips.take(t, l, mend)) {
                    d.putInt("Mended", now);
                    MetroLaw.of(l).setDirty();
                    sound(t, SoundEvents.ANVIL_USE, 1.3F);
                    open(t, l, w);
                }
            });
            MetroWorks.chose(q, 39, new ItemStack(finer >= FINEST ? Items.NETHER_STAR : Items.SCAFFOLDING), finer >= FINEST ? "§6これ以上ない改装ずみ" : "§e改装する　§f" + build + "枚", "売り上げが25%ずつ増え、「高級」が効きやすくなる\n§7いま " + finer + "／" + FINEST + "段", t -> {
                if (finer < FINEST && MetroChips.take(t, l, build)) {
                    d.putInt("Finer", finer + 1);
                    d.putInt("Built", d.getInt("Built") + build);
                    d.putInt("Mended", now);
                    MetroLaw.of(l).setDirty();
                    sound(t, SoundEvents.UI_STONECUTTER_TAKE_RESULT, .9F);
                    open(t, l, w);
                }
            });
            MetroWorks.chose(q, 41, new ItemStack(Items.GOLD_NUGGET, Math.clamp(d.getInt("Till") / 20, 1, 64)), "§eレジから受け取る　§f" + d.getInt("Till") + "枚", "最大" + WEEK + "日ぶんたまります。全部の店から一度に受け取ります", t -> {
                take(t, l);
                open(t, l, w);
            });
            MetroWorks.chose(q, 42, new ItemStack(Items.BARRIER), "§c売る　§f" + back + "枚", "いまの相場の86%と、改装代の半分\n§8押すとすぐに手放します", t -> {
                sell(t, l, i, back);
                open(t, l, w);
            });
            if (bid > 0) {
                MetroWorks.chose(q, 43, new ItemStack(Items.NAME_TAG), "§d買いたいという人がいます　§f" + bid + "枚", "今日だけの申し出です。相場より高く手放せます", t -> {
                    sell(t, l, i, bid);
                    open(t, l, w);
                });
            }
        } else {
            MetroWorks.chose(q, 40, new ItemStack(Items.GRAY_DYE), "§8" + o.name + "は " + d.getString("Name") + " のもの", "手放されるまで買えません", t -> {
            });
        }
        q.add(MetroChips.purse(45, p, l, "持っている店の値打ち " + all + "枚　レジの合計 " + in + "枚"));
        MetroWorks.chose(q, 53, new ItemStack(Items.PAPER), "§f経営のこつ", "客足の多い日は「高級」、少ない日は「安売り」\n店を空けるなら「ふつう」が無難\n値段は相場で動く。安い時に買って高い時に売るのも商い\n同じ種類の店を全部そろえると、売り上げ+10%", t -> {
        });
        MetroMenu.redo(p, w.name(), 6, q);
    }

    private static String state(CompoundTag d, int now) {
        return "値付け " + WAY[d.getInt("Way")] + "　改装 " + d.getInt("Finer") + "段　傷み " + Math.clamp((now - d.getInt("Mended")) * 4L, 0, 40) + "%";
    }

    private static boolean buy(ServerPlayer p, ServerLevel l, int i) {
        CompoundTag d = page(l, i);
        if (d.hasUUID("Owner") || !MetroChips.take(p, l, worth(l, i))) {
            return false;
        }
        d.putUUID("Owner", p.getUUID());
        d.putString("Name", p.getGameProfile().getName().replaceAll("[^\\p{L}\\p{N}_ -]", ""));
        d.putInt("Day", day(l));
        d.putInt("Mended", day(l));
        d.putInt("Since", day(l));
        d.putInt("Way", 1);
        d.putInt("Finer", 0);
        d.putInt("Built", 0);
        d.putInt("Till", 0);
        MetroLaw.of(l).setDirty();
        MetroWorks.relabel(ALL[i].of);
        sound(p, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, 1.1F);
        p.sendSystemMessage(Component.literal("§6《不夜賭都》§e" + ALL[i].name + "§f の経営権を買いました。毎日の売り上げは、この窓口で受け取れます"));
        return true;
    }

    private static void sell(ServerPlayer p, ServerLevel l, int i, int n) {
        if (!has(l, p.getUUID(), i)) {
            return;
        }
        int till = page(l, i).getInt("Till");
        MetroLaw.of(l).file(MetroLife.CITY).put("Deed" + i, new CompoundTag());
        MetroChips.add(l, p.getUUID(), n + till);
        MetroWorks.relabel(ALL[i].of);
        sound(p, SoundEvents.VILLAGER_YES, .9F);
        say(p, "§f" + ALL[i].name + " §7を手放した　§e+" + n + "枚" + (till > 0 ? "§7（レジの" + till + "枚も）" : ""));
    }

    /** What is in the tills of all his houses. */
    private static int take(ServerPlayer p, ServerLevel l) {
        int n = 0;
        for (int i = 0; i < ALL.length; i++) {
            if (has(l, p.getUUID(), i)) {
                CompoundTag d = till(l, i);
                n += d.getInt("Till");
                d.putInt("Till", 0);
            }
        }
        MetroChips.add(l, p.getUUID(), n);
        sound(p, n > 0 ? SoundEvents.EXPERIENCE_ORB_PICKUP : SoundEvents.VILLAGER_NO, .8F);
        say(p, n > 0 ? "§eレジから" + n + "枚を受け取った" : "§7レジは空です");
        return n;
    }

    // ---- the checks

    static List<String> trial(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        List<String> bad = new ArrayList<>();
        UUID id = p.getUUID();
        for (Deed d : ALL) {
            if (MetroWorks.ALL.get(Metro.JACKPOT).stream().noneMatch(x -> x.name().equals(d.of))) {
                bad.add("no counter of the name " + d.of);
            }
        }
        // a year of each way, mended by the week: the plain way pays, the best way for each day pays more, and no house is worth less than a month of itself
        for (int finer = 0; finer <= FINEST; finer += 3) {
            long plain = 0, best = 0;
            for (int t = 1; t <= 360; t++) {
                int c = custom(t, 1);
                plain += brings(10000, 1, finer, c, t % 7, false);
                best += Math.max(brings(10000, 0, finer, c, t % 7, false), Math.max(brings(10000, 1, finer, c, t % 7, false), brings(10000, 2, finer, c, t % 7, false)));
            }
            long cost = 10000 + finer * 4000L;
            org.slf4j.LoggerFactory.getLogger("OROR Metro").info("METRO-DEEDS {\"finer\":{},\"plainDay\":{},\"bestDay\":{},\"cost\":{}}", finer, plain / 360, best / 360, cost);
            if (plain / 360 < cost / 60 || best < plain * 21 / 20 || best / 360 > cost / 10) {
                bad.add("a house finer by " + finer + " brings " + plain / 360 + " to " + best / 360 + " a day for " + cost);
            }
        }
        MetroChips.add(l, id, 20000);
        LOOK.put(id, 2);
        open(p, l, w);
        int had = MetroChips.has(l, id), price = worth(l, 2);
        MetroTrade.press(p, 40);
        boolean mine = has(l, id, 2), again = buy(p, l, 2);
        int paid = had - MetroChips.has(l, id);
        page(l, 2).putInt("Day", day(l) - 30);                          // a month away: the till holds a week of it
        page(l, 2).putInt("Mended", day(l) - 7);
        open(p, l, w);
        int till = page(l, 2).getInt("Till");
        had = MetroChips.has(l, id);
        MetroTrade.press(p, 41);
        int took = MetroChips.has(l, id) - had;
        MetroTrade.press(p, 41);
        int twice = MetroChips.has(l, id) - had - took;
        MetroTrade.press(p, 39);
        boolean finer = page(l, 2).getInt("Finer") == 1;
        MetroWorks.Work shop = MetroWorks.ALL.get(Metro.JACKPOT).stream().filter(x -> x.name().equals("記念売店")).findFirst().orElse(null);
        boolean own = shop != null && own(l, id, shop) && !owner(l, shop).isEmpty();
        int early = asked(l, 2, page(l, 2)), late = 0;
        for (int i = 0; i < ALL.length; i++) {
            CompoundTag old = new CompoundTag();
            old.putInt("Since", day(l) - HELD);
            late += asked(l, i, old) > 0 ? 1 : 0;
        }
        had = MetroChips.has(l, id);
        MetroTrade.press(p, 42);
        int back = MetroChips.has(l, id) - had;
        if (!mine || again || early != 0 || late > 7 || paid != price || till <= 0 || till > price || took != till || twice != 0 || !finer || !own || has(l, id, 2) || back <= 0 || back >= price + 720) {
            bad.add("the deed: mine " + mine + ", again " + again + ", paid " + paid + " of " + price + ", till " + till + ", took " + took + " and " + twice + ", finer " + finer + ", own " + own + ", sold for " + back);
        }
        return bad;
    }
}
