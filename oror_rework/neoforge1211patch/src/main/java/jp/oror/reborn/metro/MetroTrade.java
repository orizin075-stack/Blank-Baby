package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.ItemEnchantments;

/**
 * (r119, the user: "大体のカジノ要素とか取引とか諸々の要素をきちんと実装"; SG-C24 C38 C43 C49) Trade in and between the three cities. Every city has an exchange: eighteen goods by the lot, each dearer where it is rare; the price moves by the
 * hour, by news, and by what one buys and sells oneself. In the City that Never Sleeps also shares in eight houses, a pawnshop, a stall of one's own where others (and the city's folk) buy, and the vault of prizes for chips.
 * All of it stands in the cities' books; prices are reckoned when somebody looks, so that it costs nothing while nobody does.
 */
final class MetroTrade {
    /** Its name, how many a lot, what a lot is worth in gold, and how dear it is in the nether kingdom, at the End, in the city of play (of a hundred; 0: not dealt in there). */
    record Good(Item item, int lot, int base, int... dear) {
    }

    static final Good[] GOODS = {
        new Good(Items.IRON_INGOT, 64, 16, 125, 135, 100), new Good(Items.COPPER_INGOT, 128, 9, 115, 135, 100), new Good(Items.COAL, 128, 8, 75, 140, 105), new Good(Items.REDSTONE, 128, 9, 120, 130, 90), new Good(Items.LAPIS_LAZULI, 64, 8, 130, 120, 100),
        new Good(Items.QUARTZ, 128, 12, 70, 130, 105), new Good(Items.DIAMOND, 4, 32, 118, 112, 100), new Good(Items.EMERALD, 32, 24, 125, 115, 85), new Good(Items.NETHERITE_SCRAP, 2, 40, 76, 125, 110),
        new Good(Items.ENDER_PEARL, 16, 10, 135, 0, 112), new Good(Items.BLAZE_ROD, 16, 20, 70, 130, 115), new Good(Items.GLOWSTONE_DUST, 128, 10, 75, 125, 100), new Good(Items.CHORUS_FRUIT, 64, 6, 145, 68, 120), new Good(Items.SHULKER_SHELL, 4, 26, 135, 75, 115),
        new Good(Items.AMETHYST_SHARD, 64, 10, 125, 110, 95), new Good(Items.LEATHER, 32, 7, 115, 140, 90), new Good(Items.WHEAT, 128, 7, 130, 140, 85), new Good(Items.GUNPOWDER, 64, 11, 105, 130, 92)};
    private static final int KEEP = 18;

    private MetroTrade() {
    }

    private static CompoundTag book(ServerLevel l) {
        return MetroLaw.of(l).file(MetroLife.CITY);
    }

    private static long hour(ServerLevel l) {
        return l.getServer().overworld().getGameTime() / 1000;
    }

    private static int day(ServerLevel l) {
        return (int) (l.getServer().overworld().getGameTime() / 24000) + 1;
    }

    private static void sound(ServerPlayer p, net.minecraft.sounds.SoundEvent e, float pitch) {
        p.serverLevel().playSound(null, p.blockPosition(), e, SoundSource.PLAYERS, .8F, pitch);
    }

    // ---- a price that moves by the hour: how far it stands off its base, in thousandths, and the last of its days

    /** Brings that book of prices up to the hour; of each: how much it swings, how strongly it goes back to its base. */
    private static int[][] march(ServerLevel l, String key, int n, java.util.function.IntUnaryOperator swing, double back, java.util.function.BiConsumer<Integer, Integer> news) {
        CompoundTag c = book(l);
        long now = hour(l), was = c.contains(key + "At") ? c.getLong(key + "At") : now - KEEP;
        int[][] h = new int[n][];
        for (int i = 0; i < n; i++) {
            int[] q = c.getIntArray(key + i);
            h[i] = q.length == KEEP ? q : new int[KEEP];
        }
        int steps = (int) Math.clamp(now - was, 0, 48);
        if (steps > 0) {
            RandomSource r = l.getRandom();
            for (int s = 0; s < steps; s++) {
                int struck = r.nextInt(12) == 0 ? r.nextInt(n) : -1;
                for (int i = 0; i < n; i++) {
                    int at = h[i][KEEP - 1];
                    double to = at * (1 - back) + r.nextGaussian() * swing.applyAsInt(i);
                    if (i == struck) {
                        int by = (r.nextBoolean() ? 1 : -1) * (150 + r.nextInt(200));
                        to += by;
                        if (s >= steps - 6) {
                            news.accept(i, by);
                        }
                    }
                    System.arraycopy(h[i], 1, h[i], 0, KEEP - 1);
                    h[i][KEEP - 1] = (int) Math.clamp(to, -450, 800);
                }
            }
            for (int i = 0; i < n; i++) {
                c.putIntArray(key + i, h[i]);
            }
            c.putLong(key + "At", now);
            MetroLaw.of(l).setDirty();
        }
        return h;
    }

    private static void push(ServerLevel l, String key, int i, int by) {
        int[] h = book(l).getIntArray(key + i);
        if (h.length == KEEP) {
            h[KEEP - 1] = Math.clamp(h[KEEP - 1] + by, -450, 800);
            book(l).putIntArray(key + i, h);
            MetroLaw.of(l).setDirty();
        }
    }

    private static String line(int[] h) {
        int lo = Arrays.stream(h).min().orElse(0), hi = Math.max(lo + 40, Arrays.stream(h).max().orElse(0));
        StringBuilder b = new StringBuilder(h[KEEP - 1] >= h[KEEP - 6] ? "§a" : "§c");
        for (int v : h) {
            b.append((char) ('▁' + Math.min(7, (v - lo) * 8 / (hi - lo + 1))));
        }
        return b.toString();
    }

    private static String way(int[] h) {
        int d = h[KEEP - 1] - h[KEEP - 3];
        return d > 30 ? "§a▲" : d < -30 ? "§c▼" : "§7→";
    }

    // ---- the exchange of goods

    private static int[][] goods(ServerLevel l) {
        return march(l, "Mk", GOODS.length, i -> 32, .07, (i, by) -> book(l).putString("MkNews", (by > 0 ? "§a" : "§c") + GOODS[i].item.getDescription().getString() + (by > 0 ? "が品薄：隊商の到着が遅れている" : "がだぶついている：大口の荷が届いた")));
    }

    /** What a lot costs there, and what one gets for it; in that city's coin. */
    static int price(Metro m, int i, int off, boolean buys) {
        double v = GOODS[i].base * GOODS[i].dear[m.ordinal()] / 100.0 * (1 + off / 1000.0) * (buys ? 1.07 : .93) / (m == Metro.TERMINUS ? .6 : 1);   // (a pearl is worth six tenths of a bar)
        return Math.max(1, (int) (buys ? Math.ceil(v) : Math.floor(v)));
    }

    static void exchange(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        Metro m = Metro.at(l);
        int[][] h = goods(l);
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int k = 0; k < GOODS.length; k++) {
            int i = k;
            Good g = GOODS[i];
            if (g.dear[m.ordinal()] == 0) {
                continue;
            }
            int off = h[i][KEEP - 1];
            List<String> says = new ArrayList<>(List.of("§f買値 §e" + MetroWorks.coin(m) + price(m, i, off, true) + "　§f売値 §e" + MetroWorks.coin(m) + price(m, i, off, false) + "　" + way(h[i]), line(h[i]) + " §8この18時間"));
            for (Metro o : Metro.values()) {
                ServerLevel there = o == m ? null : o.level(l.getServer());
                int[] a = there == null ? new int[0] : book(there).getIntArray("Mk" + i);
                if (there != null && g.dear[o.ordinal()] > 0) {
                    int f = a.length == KEEP ? a[KEEP - 1] : 0;
                    says.add("§8" + o.title + "：売値 " + MetroWorks.coin(o) + price(o, i, f, false));
                }
            }
            says.add("左クリックで1口買う、右クリックで1口売る");
            q.add(new MetroMenu.Choice(i, MetroMenu.icon(new ItemStack(g.item, Math.min(64, g.lot)), g.item.getDescription().getString() + " §7×" + g.lot, says.toArray(String[]::new)), t -> {
                deal(t, l, m, i, MetroMenu.button != 1);
                exchange(t, l, w);
            }));
        }
        String n = book(l).getString("MkNews");
        MetroWorks.chose(q, 22, new ItemStack(Items.PAPER), "§f相場の知らせ", (n.isEmpty() ? "§7目立った動きはありません" : n) + "\n§7値は1時間（50秒）ごとに動き、大きく売れば下がり、買えば上がる\n§7都ごとに、よく採れる物は安く、遠い物は高い", t -> {
        });
        MetroWorks.chose(q, 18, new ItemStack(MetroWorks.money(m)), "§e手持ち " + (p.isCreative() ? "∞" : MetroWorks.purse(p, m)), "", t -> {
        });
        MetroMenu.redo(p, w.name(), 3, q);
    }

    static boolean deal(ServerPlayer p, ServerLevel l, Metro m, int i, boolean buys) {
        Good g = GOODS[i];
        int off = goods(l)[i][KEEP - 1], cost = price(m, i, off, buys);
        if (buys ? off > 760 : off < -420) {                            // (SG-C09: no window that buys without an end what a farm gives)
            p.displayClientMessage(Component.literal(buys ? "§7売り切れです。荷が届くまでお待ちください" : "§7倉がいっぱいです。値が戻るまで、もう買い取れません"), true);
            return false;
        }
        if (buys) {
            if (!MetroWorks.pay(p, m, cost)) {
                return false;
            }
            MetroWorks.give(p, new ItemStack(g.item, g.lot));
        } else {
            if (p.getInventory().countItem(g.item) < g.lot) {
                p.displayClientMessage(Component.literal("§7" + g.item.getDescription().getString() + "が" + g.lot + "個いります"), true);
                return false;
            }
            p.getInventory().clearOrCountMatchingItems(x -> x.is(g.item), g.lot, p.inventoryMenu.getCraftSlots());
            MetroWorks.give(p, new ItemStack(MetroWorks.money(m), cost));
        }
        push(l, "Mk", i, buys ? 28 : -28);
        MetroCard.did(l, p.getUUID(), "deal", 1);
        sound(p, SoundEvents.VILLAGER_YES, 1F);
        p.displayClientMessage(Component.literal("§f" + g.item.getDescription().getString() + " ×" + g.lot + (buys ? " §7を買った（" : " §7を売った（") + MetroWorks.coin(m) + cost + "）"), true);
        return true;
    }

    // ---- shares in the houses of the city of play; in chips

    record House(String name, Item sign, int base, int swing, int gives, String says) {
    }

    static final House[] HOUSES = {
        new House("天運興業", Items.CLOCK, 220, 26, 10, "中央の大楼を営む。手堅い"), new House("王冠ホテル", Items.RED_BED, 140, 24, 12, "ストリップに七棟"), new House("砂漠電飾", Items.SEA_LANTERN, 80, 40, 5, "街の灯りの半分を作る"), new House("湖畔噴水組", Items.WATER_BUCKET, 60, 32, 8, "水の都合で上がり下がり"),
        new House("黄金競走会", Items.SADDLE, 110, 46, 8, "客の入りしだい"), new House("煉獄鍛造", Items.NETHERITE_SCRAP, 300, 30, 10, "戦があれば上がる"), new House("終焉真珠商会", Items.ENDER_PEARL, 180, 38, 7, "遠くて、知らせが遅い"), new House("影町運送", Items.BARREL, 40, 75, 0, "何を運ぶかは聞かないこと")};
    private static final int MOST = 400;

    private static int[][] houses(ServerLevel l) {
        return march(l, "St", HOUSES.length, i -> HOUSES[i].swing, .025, (i, by) -> book(l).putString("StNews", (by > 0 ? "§a" : "§c") + HOUSES[i].name + (by > 0 ? "、大口の契約をまとめる" : "、見込み違いの損を出す")));
    }

    static int share(int i, int off) {
        return Math.max(2, (int) Math.round(HOUSES[i].base * (1 + off / 1000.0)));
    }

    private static final java.util.Map<UUID, int[]> LOOK = new java.util.HashMap<>();

    static void shares(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        int[][] h = houses(l);
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        int[] has = held(f, "Shares"), paid = held(f, "SharesPaid"), look = LOOK.computeIfAbsent(p.getUUID(), k -> new int[] {0, 10});
        int gives = dividend(l, f, has, h);
        List<MetroMenu.Choice> q = new ArrayList<>();
        int all = 0;
        for (int k = 0; k < HOUSES.length; k++) {
            int i = k, now = share(i, h[i][KEEP - 1]);
            House o = HOUSES[i];
            all += has[i] * now;
            String mine = has[i] == 0 ? "§8持っていません" : "§f持ち株 " + has[i] + "　平均 " + paid[i] / has[i] + "枚　" + (now * has[i] >= paid[i] ? "§a+" : "§c") + (now * has[i] - paid[i]) + "枚";
            q.add(new MetroMenu.Choice(i, MetroMenu.icon(new ItemStack(o.sign, Math.clamp(has[i], 1, 64)), "§e" + o.name + "　§f" + now + "枚 " + way(h[i]), line(h[i]) + " §8この18時間", mine, o.says + "。分け前は1日 " + o.gives / 10.0 + "％", "左クリックで" + look[1] + "株買う、右クリックで売る（手数料2％）"), t -> {
                look[0] = i;
                trade(t, l, i, MetroMenu.button == 1 ? -look[1] : look[1]);
                shares(t, l, w);
            }));
        }
        // the chosen house's last nine times two hours, drawn in panes
        int[] s = h[look[0]];
        int lo = Arrays.stream(s).min().orElse(0), hi = Math.max(lo + 60, Arrays.stream(s).max().orElse(0));
        for (int x = 0; x < 9; x++) {
            int v = s[x * 2 + 1], up = 1 + (v - lo) * 3 / (hi - lo + 1);
            boolean rise = v >= s[x * 2];
            for (int y = 0; y < up; y++) {
                MetroWorks.chose(q, 36 - y * 9 + x, new ItemStack(rise ? Items.LIME_STAINED_GLASS_PANE : Items.RED_STAINED_GLASS_PANE), HOUSES[look[0]].name + " §f" + share(look[0], v) + "枚", 16 - x * 2 + "時間前", t -> {
                });
            }
        }
        String n = book(l).getString("StNews");
        q.add(MetroChips.purse(45, p, l, "持ち株の値打ち " + all + "枚" + (gives > 0 ? "\n§a分け前 " + gives + "枚を受け取りました" : "")));
        MetroWorks.chose(q, 49, new ItemStack(Items.PAPER), "§f街の知らせ", (n.isEmpty() ? "§7目立った動きはありません" : n) + "\n§7値は1時間（50秒）ごとに動く。損をすることもあります\n§71社につき" + MOST + "株まで", t -> {
        });
        MetroWorks.chose(q, 53, new ItemStack(Items.REPEATER), "§e1回に " + look[1] + "株", "押すたびに 1 → 10 → 50", t -> {
            look[1] = look[1] == 1 ? 10 : look[1] == 10 ? 50 : 1;
            shares(t, l, w);
        });
        MetroMenu.redo(p, w.name(), 6, q);
    }

    private static int[] held(CompoundTag f, String k) {
        int[] a = f.getIntArray(k);
        return a.length == HOUSES.length ? a : new int[HOUSES.length];
    }

    private static int dividend(ServerLevel l, CompoundTag f, int[] has, int[][] h) {
        int now = day(l), since = f.contains("SharesDay") ? f.getInt("SharesDay") : now, sum = 0;
        for (int i = 0; i < has.length; i++) {
            sum += (int) ((long) has[i] * share(i, h[i][KEEP - 1]) * HOUSES[i].gives * Math.min(7, now - since) / 1000);
        }
        f.putInt("SharesDay", now);
        if (sum > 0) {
            f.putInt("Chips", f.getInt("Chips") + sum);
        }
        MetroLaw.of(l).setDirty();
        return sum;
    }

    static boolean trade(ServerPlayer p, ServerLevel l, int i, int n) {
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        int[] has = held(f, "Shares"), paid = held(f, "SharesPaid");
        int now = share(i, houses(l)[i][KEEP - 1]);
        n = Math.clamp(n, -has[i], MOST - has[i]);
        if (n == 0) {
            p.displayClientMessage(Component.literal(has[i] == 0 ? "§7売る株がありません" : "§71社につき" + MOST + "株までです"), true);
            return false;
        }
        if (n > 0) {
            if (!MetroChips.take(p, l, (int) Math.ceil(now * n * 1.02))) {
                return false;
            }
            paid[i] += now * n;
        } else {
            MetroChips.add(l, p.getUUID(), (int) (now * -n * .98));
            paid[i] -= (int) ((long) paid[i] * -n / has[i]);
        }
        has[i] += n;
        f.putIntArray("Shares", has);
        f.putIntArray("SharesPaid", paid);
        push(l, "St", i, n / 5);
        MetroCard.did(l, p.getUUID(), "share", Math.abs(n));
        sound(p, SoundEvents.VILLAGER_WORK_CARTOGRAPHER, 1.1F);
        p.displayClientMessage(Component.literal("§f" + HOUSES[i].name + " §7を" + Math.abs(n) + "株" + (n > 0 ? "買った" : "売った") + "（1株" + now + "枚）　§8チップ" + MetroChips.has(l, p.getUUID())), true);
        return true;
    }

    // ---- what a thing is worth, in chips

    private static final java.util.Map<Item, Double> WORTH = new java.util.HashMap<>();

    private static void worth(String... a) {
        for (String s : a) {
            String[] q = s.split("=");
            Item i = BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(q[0]));
            if (i != Items.AIR) {
                WORTH.put(i, Double.parseDouble(q[1]));
            }
        }
    }

    static {
        for (Good g : GOODS) {
            WORTH.put(g.item, g.base * (double) MetroChips.BAR / g.lot);
        }
        worth("gold_ingot=10", "gold_block=90", "gold_nugget=1.1", "raw_gold=9", "iron_block=22", "raw_iron=2.2", "diamond_block=700", "emerald_block=66", "netherite_ingot=1150", "ancient_debris=230", "netherite_block=10000", "lapis_block=11", "redstone_block=6", "coal_block=5.5", "copper_block=6", "golden_apple=85",
            "enchanted_golden_apple=1500", "golden_carrot=5", "totem_of_undying=480", "elytra=1500", "nether_star=2500", "beacon=3200", "conduit=1300", "trident=1500", "heart_of_the_sea=700", "nautilus_shell=40", "echo_shard=110", "ghast_tear=100", "ender_eye=11", "end_crystal=110", "dragon_breath=35", "dragon_egg=30000",
            "dragon_head=900", "wither_skeleton_skull=400", "experience_bottle=12", "name_tag=28", "saddle=90", "lead=12", "ender_chest=90", "shulker_box=280", "jukebox=70", "clock=42", "compass=12", "spyglass=25", "recovery_compass=700", "phantom_membrane=14", "rabbit_foot=40", "slime_ball=3", "magma_cream=11", "honeycomb=3",
            "netherite_upgrade_smithing_template=600", "crying_obsidian=8", "obsidian=4", "respawn_anchor=280", "lodestone=360", "sponge=80", "bell=90", "mace=3200", "heavy_core=2600", "breeze_rod=45", "wind_charge=8", "ominous_trial_key=180", "trial_key=40", "bookshelf=6", "book=2", "cake=30", "honey_block=14",
            "diamond_sword=170", "diamond_pickaxe=250", "diamond_axe=250", "diamond_shovel=85", "diamond_hoe=160", "diamond_helmet=400", "diamond_chestplate=640", "diamond_leggings=560", "diamond_boots=320", "netherite_sword=1400", "netherite_pickaxe=1450", "netherite_axe=1450", "netherite_shovel=1300", "netherite_hoe=1300",
            "netherite_helmet=1650", "netherite_chestplate=1900", "netherite_leggings=1800", "netherite_boots=1550", "iron_sword=5", "iron_pickaxe=8", "iron_axe=8", "iron_helmet=12", "iron_chestplate=20", "iron_leggings=17", "iron_boots=10", "golden_helmet=45", "golden_chestplate=72", "golden_leggings=63", "golden_boots=36",
            "bow=5", "crossbow=8", "shield=6", "fishing_rod=4", "turtle_helmet=60", "wolf_armor=40", "diamond_horse_armor=250", "golden_horse_armor=100", "enchanted_book=10", "painting=4", "goat_horn=30", "sniffer_egg=250", "music_disc_pigstep=300", "music_disc_otherside=300", "music_disc_relic=250", "music_disc_creator=320");
    }

    /** Of all of it; 0 where nobody would name a price. */
    static int worth(ItemStack s) {
        if (s.isEmpty()) {
            return 0;
        }
        Double d = WORTH.get(s.getItem());
        ResourceLocation id = BuiltInRegistries.ITEM.getKey(s.getItem());
        double v = d != null ? d : id.getPath().startsWith("music_disc") ? 150 : id.getPath().endsWith("armor_trim_smithing_template") ? 500 : 0;
        if (v == 0) {
            return 0;
        }
        double w = 0;
        for (ItemEnchantments e : List.of(s.getOrDefault(net.minecraft.core.component.DataComponents.ENCHANTMENTS, ItemEnchantments.EMPTY), s.getOrDefault(net.minecraft.core.component.DataComponents.STORED_ENCHANTMENTS, ItemEnchantments.EMPTY))) {
            for (var q : e.entrySet()) {
                boolean bad = q.getKey().is(net.minecraft.tags.EnchantmentTags.CURSE);
                w += bad ? -40 : 30 * Math.pow(1.6, q.getIntValue() - 1) * (q.getKey().is(net.minecraft.tags.EnchantmentTags.TREASURE) ? 4 : 1) + 15;
            }
        }
        if (s.isDamageableItem()) {
            v *= .35 + .65 * (s.getMaxDamage() - s.getDamageValue()) / s.getMaxDamage();
        }
        return (int) Math.max(1, Math.min(2_000_000, (v + Math.max(0, w)) * s.getCount()));
    }

    // ---- the pawnshop

    private static final int DAYS = 7;

    static void pawn(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        ListTag a = f.getList("Pawn", Tag.TAG_COMPOUND);
        int now = day(l);
        for (int i = a.size() - 1; i >= 0; i--) {                       // what was not fetched in time goes under the hammer
            if (now - a.getCompound(i).getInt("Day") > DAYS) {
                MetroAuction.lot(l, a.getCompound(i).getCompound("Item"));
                a.remove(i);
                p.sendSystemMessage(Component.literal("§7《質屋》期日を過ぎた品が、競売場へ回されました"));
            }
        }
        ItemStack held = p.getMainHandItem();
        int v = worth(held) * 45 / 100, n = held.getCount();
        List<MetroMenu.Choice> q = new ArrayList<>();
        MetroWorks.chose(q, 2, held.isEmpty() ? new ItemStack(Items.ITEM_FRAME) : held.copy(), held.isEmpty() ? "§7手に持った品を見ます" : held.getHoverName().getString() + " ×" + n, v == 0 ? held.isEmpty() ? "" : "§7この品には、値がつけられません" : "§e貸せるのは " + v + "枚", t -> {
        });
        if (v > 0) {
            MetroWorks.chose(q, 4, new ItemStack(Items.CHEST), "§a質に入れる：" + v + "枚を借りる", "7日以内なら " + back(v) + "枚で戻ってくる\n過ぎれば、品は競売へ", t -> {
                ItemStack s = t.getMainHandItem();
                if (!ItemStack.isSameItemSameComponents(s, held) || s.getCount() != n || a.size() >= 9) {
                    t.displayClientMessage(Component.literal(a.size() >= 9 ? "§7預かれるのは9点までです" : "§7手の品が変わりました"), true);
                    return;
                }
                CompoundTag c = new CompoundTag();
                c.put("Item", s.save(l.registryAccess()));
                c.putInt("Loan", v);
                c.putInt("Day", day(l));
                a.add(c);
                f.put("Pawn", a);
                t.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, ItemStack.EMPTY);
                MetroChips.add(l, t.getUUID(), v);
                sound(t, SoundEvents.VILLAGER_YES, .9F);
                pawn(t, l, w);
            });
            MetroWorks.chose(q, 6, new ItemStack(Items.GOLD_NUGGET), "§6そのまま売る：" + worth(held) * 55 / 100 + "枚", "戻ってきません", t -> {
                ItemStack s = t.getMainHandItem();
                if (ItemStack.isSameItemSameComponents(s, held) && s.getCount() == n) {
                    MetroChips.add(l, t.getUUID(), worth(s) * 55 / 100);
                    t.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, ItemStack.EMPTY);
                    sound(t, SoundEvents.VILLAGER_YES, .9F);
                    pawn(t, l, w);
                }
            });
        }
        for (int i = 0; i < a.size(); i++) {
            CompoundTag c = a.getCompound(i);
            int loan = c.getInt("Loan");
            ItemStack s = ItemStack.parseOptional(l.registryAccess(), c.getCompound("Item"));
            MetroWorks.chose(q, 9 + i, s.isEmpty() ? new ItemStack(Items.BARRIER) : s, "§f" + s.getHoverName().getString() + " ×" + s.getCount(), "§e" + back(loan) + "枚で受け出す\nあと" + (DAYS - now + c.getInt("Day")) + "日", t -> {
                if (a.contains(c) && MetroChips.take(t, l, back(loan))) {
                    a.remove(c);
                    f.put("Pawn", a);
                    MetroWorks.give(t, s.copy());
                    sound(t, SoundEvents.ARMOR_EQUIP_GENERIC.value(), 1F);
                    pawn(t, l, w);
                }
            });
        }
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.redo(p, w.name(), 3, q);
    }

    private static int back(int loan) {
        return loan + (loan + 9) / 10;
    }

    // ---- a stall of one's own: others buy, and so do the folk of the city

    static void stall(ServerPlayer p, ServerLevel l, MetroWorks.Work w, int page) {
        sold(l);
        ListTag a = book(l).getList("Shelf", Tag.TAG_COMPOUND);
        List<MetroMenu.Choice> q = new ArrayList<>();
        ItemStack held = p.getMainHandItem();
        int v = worth(held), n = held.getCount(), mine = 0, slot = 9;
        for (Tag t : a) {
            mine += ((CompoundTag) t).getUUID("Of").equals(p.getUUID()) ? 1 : 0;
        }
        int[] ask = {v * 8 / 10, v, v * 12 / 10, v * 14 / 10};
        String[] how = {"すぐ売れる", "ふつう", "気長に", "まず売れない"};
        MetroWorks.chose(q, 0, held.isEmpty() ? new ItemStack(Items.ITEM_FRAME) : held.copy(), held.isEmpty() ? "§7手に持った品を並べます" : held.getHoverName().getString() + " ×" + n, held.isEmpty() ? "" : v == 0 ? "§7街の者は買いません（ほかの人は買えます）" : "街での値打ち " + v + "枚", t -> {
        });
        for (int i = 0; i < 4 && !held.isEmpty(); i++) {
            int cost = v == 0 ? new int[] {50, 200, 1000, 5000}[i] : Math.max(1, ask[i]), has = mine;
            MetroWorks.chose(q, 2 + i, new ItemStack(Items.NAME_TAG), "§e" + cost + "枚で並べる", (v == 0 ? "" : how[i] + "\n") + "売れたら5％を場所代に", t -> {
                ItemStack s = t.getMainHandItem();
                if (has >= 9 || !ItemStack.isSameItemSameComponents(s, held) || s.getCount() != n) {
                    t.displayClientMessage(Component.literal(has >= 9 ? "§7並べられるのは9点までです" : "§7手の品が変わりました"), true);
                    return;
                }
                CompoundTag c = new CompoundTag();
                c.put("Item", s.save(l.registryAccess()));
                c.putUUID("Of", t.getUUID());
                c.putString("Name", t.getGameProfile().getName());
                c.putInt("Ask", cost);
                ListTag b = book(l).getList("Shelf", Tag.TAG_COMPOUND);
                b.add(c);
                book(l).put("Shelf", b);
                MetroLaw.of(l).setDirty();
                t.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, ItemStack.EMPTY);
                sound(t, SoundEvents.ITEM_FRAME_ADD_ITEM, 1F);
                stall(t, l, w, page);
            });
        }
        q.add(MetroChips.purse(8, p, l));
        for (int i = page * 36; i < a.size() && slot < 45; i++) {
            CompoundTag c = a.getCompound(i);
            ItemStack s = ItemStack.parseOptional(l.registryAccess(), c.getCompound("Item"));
            boolean own = c.getUUID("Of").equals(p.getUUID());
            MetroWorks.chose(q, slot++, s.isEmpty() ? new ItemStack(Items.BARRIER) : s, (own ? "§a" : "§f") + s.getHoverName().getString() + " ×" + s.getCount(), "§e" + c.getInt("Ask") + "枚　§7" + c.getString("Name") + "の品\n" + (own ? "押すと引き取ります" : "押すと買います"), t -> {
                ListTag b = book(l).getList("Shelf", Tag.TAG_COMPOUND);
                if (!b.contains(c) || !own && !MetroChips.take(t, l, c.getInt("Ask"))) {
                    return;
                }
                b.remove(c);
                if (!own) {
                    paid(l, c, t.getGameProfile().getName());
                }
                MetroLaw.of(l).setDirty();
                MetroWorks.give(t, s.copy());
                sound(t, SoundEvents.ITEM_FRAME_REMOVE_ITEM, 1F);
                stall(t, l, w, page);
            });
        }
        if (a.size() > 36) {
            MetroWorks.chose(q, 53, new ItemStack(Items.ARROW), "§f次のページ", "", t -> stall(t, l, w, (page + 1) * 36 >= a.size() ? 0 : page + 1));
        }
        MetroMenu.redo(p, w.name(), 6, q);
    }

    private static void paid(ServerLevel l, CompoundTag c, String who) {
        int get = c.getInt("Ask") * 95 / 100;
        UUID of = c.getUUID("Of");
        MetroChips.add(l, of, get);
        ServerPlayer p = l.getServer().getPlayerList().getPlayer(of);
        if (p != null) {
            p.sendSystemMessage(Component.literal("§6《委託市》§f" + ItemStack.parseOptional(l.registryAccess(), c.getCompound("Item")).getHoverName().getString() + " が " + who + " に売れ、§e" + get + "枚§fが口座に入りました"));
        }
    }

    /** What the city's folk have bought since somebody last looked: the cheaper the sooner. */
    static void sold(ServerLevel l) {
        CompoundTag c = book(l);
        long now = hour(l);
        int steps = (int) Math.clamp(now - (c.contains("ShelfAt") ? c.getLong("ShelfAt") : now), 0, 72);
        c.putLong("ShelfAt", now);
        ListTag a = c.getList("Shelf", Tag.TAG_COMPOUND);
        for (int i = a.size() - 1; i >= 0 && steps > 0; i--) {
            CompoundTag s = a.getCompound(i);
            int v = worth(ItemStack.parseOptional(l.registryAccess(), s.getCompound("Item")));
            double r = v == 0 ? 9 : s.getInt("Ask") / (double) v, chance = r > 1.5 ? 0 : r > 1.3 ? .01 : r > 1.1 ? .05 : r > .9 ? .15 : .45;
            if (l.getRandom().nextDouble() < 1 - Math.pow(1 - chance, steps)) {
                a.remove(i);
                paid(l, s, "街の者");
            }
        }
        MetroLaw.of(l).setDirty();
    }

    // ---- the vault of prizes

    private static final String[] PRIZES = {"firework_rocket*64=60=0", "golden_apple*4=400=0", "experience_bottle*64=800=0", "name_tag*3=120=0", "music_disc_pigstep*1=600=0", "netherite_upgrade_smithing_template*1=1200=1", "totem_of_undying*1=900=1", "shulker_box*2=700=1", "lodestone*2=900=1",
        "silence_armor_trim_smithing_template*1=2500=1", "enchanted_golden_apple*2=3600=2", "netherite_ingot*1=1600=2", "elytra*1=3500=2", "trident*1=3500=2", "sniffer_egg*2=900=2", "nether_star*1=6000=3", "mace*1=9000=3", "beacon*2=9000=3", "netherite_ingot*9=13000=3", "dragon_head*1=3000=3", "enchanted_golden_apple*16=24000=4",
        "nether_star*8=40000=4", "netherite_block*2=24000=4"};

    static void prizes(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        int rank = MetroChips.rank(l, p.getUUID());
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < PRIZES.length; i++) {
            String[] a = PRIZES[i].split("[*=]");
            ItemStack s = new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(a[0])), Integer.parseInt(a[1]));
            int cost = Integer.parseInt(a[2]), need = Integer.parseInt(a[3]);
            MetroWorks.chose(q, i, rank >= need ? s : new ItemStack(Items.GRAY_DYE), (rank >= need ? "§e" : "§8") + s.getHoverName().getString() + " ×" + s.getCount(), cost + "枚" + (rank >= need ? "" : "\n§8「" + MetroChips.TITLE[need] + "」から"), t -> {
                if (MetroChips.rank(l, t.getUUID()) < need) {
                    t.displayClientMessage(Component.literal("§7「" + MetroChips.TITLE[need] + "」になると、選べます"), true);
                } else if (MetroChips.free(t, l) && MetroChips.take(t, l, cost)) {
                    MetroWorks.give(t, s.copy());
                    sound(t, SoundEvents.PLAYER_LEVELUP, 1.4F);
                    prizes(t, l, w);
                }
            });
        }
        q.add(MetroChips.purse(31, p, l));
        MetroMenu.redo(p, w.name(), 4, q);
    }

    // ---- a word with one of the folk, and what he has to sell

    private static final int[][] FOLK = {{0, 2, 5, 8, 10, 11, 13, 15}, {2, 6, 9, 12, 13, 14, 16, 17}, {0, 3, 6, 7, 9, 12, 14, 15, 16}};
    private static final java.util.Map<UUID, int[]> DEALT = new java.util.HashMap<>();

    /** Two things he sells and two he would like to have, a little under or over the exchange, a few times a day; one may haggle with him once. */
    static void folk(ServerPlayer p, ServerLevel l, net.minecraft.world.entity.Mob b) {
        Metro m = Metro.at(l);
        int[] of = FOLK[m.ordinal()];
        RandomSource r = RandomSource.create(b.getUUID().getLeastSignificantBits() ^ day(l) * 7919L);
        if (DEALT.size() > 400) {
            DEALT.clear();
        }
        int[] dealt = DEALT.computeIfAbsent(b.getUUID(), k -> new int[] {0, 0, 0, 0, 0});
        int[][] h = goods(l);
        List<MetroMenu.Choice> q = new ArrayList<>();
        int from = r.nextInt(of.length);
        for (int k = 0; k < 4; k++) {
            int slot = k, i = of[(from + k * 2 + (k > 1 ? 1 : 0)) % of.length];
            Good g = GOODS[i];
            boolean sells = k < 2;
            if (g.dear[m.ordinal()] == 0) {
                continue;
            }
            int parts = g.lot >= 64 ? 4 : g.lot >= 16 ? 2 : 1, n = g.lot / parts, sway = r.nextInt(13) - 3 - dealt[4] * 8;
            double one = GOODS[i].base * g.dear[m.ordinal()] / 100.0 * (1 + h[i][KEEP - 1] / 1000.0) / (m == Metro.TERMINUS ? .6 : 1) / parts;
            int cost = Math.max(1, sells ? (int) Math.ceil(one * (1.03 + sway / 100.0)) : (int) Math.floor(one * (.97 - sway / 100.0)));
            boolean out = dealt[k] >= 3;
            MetroWorks.chose(q, 10 + k * 2, new ItemStack(out ? Items.GRAY_DYE : g.item, out ? 1 : n), (out ? "§8" : sells ? "§a売る：" : "§e買い取る：") + g.item.getDescription().getString() + " ×" + n, out ? "今日は、もう終わり" : MetroWorks.coin(m) + cost + "　§8あと" + (3 - dealt[k]) + "回", t -> {
                if (dealt[slot] >= 3 || !b.isAlive() || b.distanceToSqr(t) > 64) {
                    return;
                }
                if (sells) {
                    if (!MetroWorks.pay(t, m, cost)) {
                        return;
                    }
                    MetroWorks.give(t, new ItemStack(g.item, n));
                } else {
                    if (t.getInventory().countItem(g.item) < n) {
                        t.displayClientMessage(Component.literal("§7" + g.item.getDescription().getString() + "が" + n + "個いります"), true);
                        return;
                    }
                    t.getInventory().clearOrCountMatchingItems(x -> x.is(g.item), n, t.inventoryMenu.getCraftSlots());
                    MetroWorks.give(t, new ItemStack(MetroWorks.money(m), cost));
                }
                dealt[slot]++;
                MetroCard.did(l, t.getUUID(), "folk", 1);
                sound(t, m == Metro.PURGATORY ? SoundEvents.PIGLIN_CELEBRATE : m == Metro.TERMINUS ? SoundEvents.ENDERMAN_AMBIENT : SoundEvents.VILLAGER_YES, 1F);
                folk(t, l, b);
            });
        }
        MetroWorks.chose(q, 22, new ItemStack(dealt[4] == 0 ? Items.GOAT_HORN : Items.GRAY_DYE), dealt[4] == 0 ? "§f値切る" : dealt[4] > 0 ? "§aまけてもらった" : "§c機嫌をそこねた", dealt[4] == 0 ? "うまくいけば8％得、だめなら8％損（信用が高いほど通りやすい）" : "", t -> {
            if (dealt[4] == 0) {
                dealt[4] = l.getRandom().nextInt(200) < 90 + MetroWorks.credit(l, t.getUUID()) ? 1 : -1;
                sound(t, dealt[4] > 0 ? SoundEvents.VILLAGER_YES : SoundEvents.VILLAGER_NO, 1F);
                folk(t, l, b);
            }
        });
        MetroWorks.chose(q, 26, new ItemStack(MetroWorks.money(m)), "§e手持ち " + (p.isCreative() ? "∞" : MetroWorks.purse(p, m)), "", t -> {
        });
        MetroMenu.redo(p, "住民との取引", 3, q);
    }

    // ---- the checks

    static List<String> trial(ServerPlayer p, ServerLevel l) {
        List<String> bad = new ArrayList<>();
        UUID id = p.getUUID();
        for (Metro m : Metro.values()) {
            for (int i = 0; i < GOODS.length; i++) {
                if (GOODS[i].dear.length != 3 || GOODS[i].dear[m.ordinal()] > 0 && price(m, i, 0, true) <= price(m, i, 0, false)) {
                    bad.add("the price of " + GOODS[i].item + " in " + m);
                }
            }
        }
        // a lot bought and sold again loses by it; what is carried to where it is dear gains
        p.getInventory().clearContent();
        p.getInventory().setItem(0, new ItemStack(Items.GOLD_INGOT, 64));
        boolean a = deal(p, l, Metro.JACKPOT, 7, true);
        int lot = p.getInventory().countItem(Items.EMERALD), paid = 64 - p.getInventory().countItem(Items.GOLD_INGOT);
        boolean b = deal(p, l, Metro.JACKPOT, 7, false);
        int lost = 64 - p.getInventory().countItem(Items.GOLD_INGOT);
        if (!a || !b || lot != 32 || paid <= 0 || lost <= 0 || lost >= paid) {
            bad.add("a lot of emeralds: " + lot + " for " + paid + ", lost " + lost);
        }
        // shares
        MetroChips.add(l, id, 5000);
        int had = MetroChips.has(l, id), now = share(1, houses(l)[1][KEEP - 1]);
        trade(p, l, 1, 10);
        int cost = had - MetroChips.has(l, id);
        trade(p, l, 1, -10);
        int left = had - MetroChips.has(l, id);
        if (cost != (int) Math.ceil(now * 10 * 1.02) || left <= 0 || left > cost / 8 + 10) {
            bad.add("ten shares at " + now + ": " + cost + ", lost " + left);
        }
        // pawned and fetched again
        ItemStack s = new ItemStack(Items.DIAMOND_SWORD);
        p.getInventory().clearContent();
        p.getInventory().selected = 0;
        p.getInventory().setItem(0, s.copy());
        MetroWorks.Work w = new MetroWorks.Work(Metro.JACKPOT, MetroWorks.Kind.PAWN, "質屋", 0, 0, "");
        had = MetroChips.has(l, id);
        pawn(p, l, w);
        press(p, 4);
        int got = MetroChips.has(l, id) - had;
        boolean gone = p.getInventory().getItem(0).isEmpty();
        press(p, 9);
        int fee = had - MetroChips.has(l, id);
        if (!gone || got != 76 || fee != 8 || p.getInventory().countItem(Items.DIAMOND_SWORD) != 1) {
            bad.add("the pawnshop: " + gone + ", got " + got + ", fee " + fee);
        }
        // on the stall, and bought by the folk
        had = MetroChips.has(l, id);
        stall(p, l, w, 0);
        press(p, 2);
        int on = book(l).getList("Shelf", Tag.TAG_COMPOUND).size();
        for (int i = 0; i < 40; i++) {
            book(l).putLong("ShelfAt", hour(l) - 10);
            sold(l);
        }
        int earned = MetroChips.has(l, id) - had;
        if (on < 1 || earned != 136 * 95 / 100) {
            bad.add("the stall: " + on + " on it, earned " + earned);
        }
        p.getInventory().clearContent();
        return bad;
    }

    static void press(ServerPlayer p, int slot) {
        MetroMenu.last.stream().filter(c -> c.slot() == slot).findFirst().ifPresent(c -> c.does().accept(p));
    }
}
