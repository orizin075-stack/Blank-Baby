package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * (r121) The other side of the city of play. A dealer who stands somewhere else every ten minutes; the night flowers, boiled in a hut by the lake to a powder for fireworks the city has not licensed; a green house that buys it and asks nothing. The watch may stop
 * whoever carries such things: he shows them, pays, denies, or runs; and who is taken sits in a cell for a while (nobody dies of the city's watch here any more). And one may put on the watch's badge oneself, and run after pickpockets.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroDealer {
    /** What one carries hidden (in the city's book, not in one's bag), what the watch calls it, and what it is worth to them. */
    private record Ware(String id, String name, Item icon, int worth, boolean banned) {
    }

    private static final Ware[] WARES = {new Ware("Powder", "夜光粉", Items.GLOWSTONE_DUST, 300, true), new Ware("Mould", "玉の型紙", Items.PAPER, 1200, true), new Ware("Key", "沼の裏の鍵", Items.TRIPWIRE_HOOK, 500, true), new Ware("Flower", "夜光花", Items.TORCHFLOWER, 30, false),
        new Ware("Rough", "拾った原石", Items.TUFF, 30, false), new Ware("Thin", "細いねじ", Items.LIGHTNING_ROD, 40, false), new Ware("Tail", "追い風札", Items.FEATHER, 120, false), new Ware("Head", "向かい風札", Items.PHANTOM_MEMBRANE, 120, false)};
    private static final int MOST_JAIL = 120, FEE = 150;

    private record Ask(long until, Mob by, int worth) {
    }

    private record Term(int cell, long until, long bent) {
    }

    private static final class Duty {
        long until, next;
        Mob thief;
        long escapes;
        int taken;
    }

    private static final Map<UUID, Ask> ASKED = new HashMap<>();
    private static final Map<UUID, Long> LATELY = new HashMap<>();
    private static final Map<UUID, Term> CELLS = new HashMap<>();
    private static final Map<UUID, Duty> DUTY = new HashMap<>();
    private static final Map<UUID, Long> KETTLE = new HashMap<>();

    private MetroDealer() {
    }

    // ---- what one carries

    static int bag(ServerLevel l, UUID id, String what) {
        return MetroHouse.file(l, id).getCompound("Bag").getInt(what);
    }

    static void bag(ServerLevel l, UUID id, String what, int by) {
        CompoundTag f = MetroHouse.file(l, id), b = f.getCompound("Bag");
        b.putInt(what, Math.max(0, b.getInt(what) + by));
        f.put("Bag", b);
        MetroHouse.kept(l);
    }

    /** What the watch would take from him, in chips. */
    static int banned(ServerLevel l, UUID id) {
        int n = 0;
        for (Ware w : WARES) {
            n += w.banned ? bag(l, id, w.id) * w.worth : 0;
        }
        return n;
    }

    private static void emptied(ServerLevel l, UUID id) {
        for (Ware w : WARES) {
            if (w.banned) {
                bag(l, id, w.id, -bag(l, id, w.id));
            }
        }
    }

    static void carried(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < WARES.length; i++) {
            Ware w = WARES[i];
            int n = bag(l, p.getUUID(), w.id);
            MetroWorks.chose(q, 9 + i, new ItemStack(n > 0 ? w.icon : Items.GRAY_DYE, Math.clamp(n, 1, 64)), (n > 0 ? w.banned ? "§c" : "§e" : "§8") + w.name + " " + n, w.banned ? "§c夜警に見つかると取り上げられる" : "", t -> {
            });
        }
        MetroMenu.open(p, "隠しポケット", 3, q);
    }

    // ---- the dealer

    /** Where he stands this time: by the plan alone, another place every ten minutes. */
    static BlockPos at(MetroPlan plan, int shift) {
        RandomSource r = RandomSource.create(shift * 104729L + 5);
        for (int i = 0; i < 300; i++) {
            BlockPos at = MetroWorks.ground(plan, -380 + r.nextInt(740), -850 + r.nextInt(1880), false);
            if (at != null && Math.abs(at.getX()) > 60) {
                return at;
            }
        }
        return new BlockPos(70, 97, 640);
    }

    private static final String[][] TIPS = {{"Pins", "釘のこと", "「沼の台の下に、細い階段がある。釘を留めてる梁はそこだ。髪の毛みたいなねじに替えりゃ、あいだが開く」"}, {"Small", "玉のこと", "「玉は、ねじ工場の奥の鋳場で打ってる。型紙さえ替えちまえば……おっと、型紙は俺が持ってるがね」"},
        {"Fans", "風のこと", "「金の穴のまわりにゃ、送風機がある。地下のレバーを落としゃ、1分だけ街の灯ごと止まる」"}, {"Spot", "しみのこと", "「台の右手前に古いしみがある。あの上でしゃがんで台をたたいても、店の連中からは見えねえ。3回までだ」"}};

    static void open(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        sells(q, l, 10, "Key", 600, "沼の館の、地下へ降りる鉄の扉が開く", true);
        sells(q, l, 11, "Mould", 1500, "玉の型紙。わずかに小さい玉のための", true);
        sells(q, l, 12, "Tail", 150, "氷上の舟に自分で出るとき、2周目の初めに風が押してくれる", false);
        sells(q, l, 13, "Head", 150, "同じく、先頭の舟に向かい風を吹かせる", false);
        int powder = bag(l, p.getUUID(), "Powder"), pays = rate(l) * 7 / 10;
        MetroWorks.chose(q, 15, new ItemStack(Items.GLOWSTONE_DUST, Math.clamp(powder, 1, 64)), powder > 0 ? "§e夜光粉を売る　1つ" + pays + "枚" : "§7夜光粉は持っていない", "緑の家より安いが、いくつでも買う", t -> {
            int n = bag(l, t.getUUID(), "Powder");
            if (n > 0) {
                bag(l, t.getUUID(), "Powder", -n);
                MetroChips.add(l, t.getUUID(), n * pays);
                MetroHouse.sound(t, SoundEvents.VILLAGER_YES, .7F);
                open(t, l);
            }
        });
        for (int i = 0; i < 4; i++) {
            String[] s = TIPS[i];
            boolean told = MetroHouse.file(l, p.getUUID()).getBoolean("Tip" + s[0]);
            int cost = 200 + i * 150;
            MetroWorks.chose(q, 19 + i + (i > 1 ? 1 : 0), new ItemStack(told ? Items.WRITTEN_BOOK : Items.BOOK), told ? "§f" + s[1] : "§e沼の噂――" + s[1] + "（" + cost + "枚）", told ? s[2].replaceAll("(.{26})", "$1\n") : "聞けば、ずっと覚えている", t -> {
                if (!MetroHouse.file(l, t.getUUID()).getBoolean("Tip" + s[0]) && MetroChips.take(t, l, cost)) {
                    MetroHouse.file(l, t.getUUID()).putBoolean("Tip" + s[0], true);
                    MetroHouse.kept(l);
                    MetroHouse.say(t, "§8売人§f" + s[2]);
                    open(t, l);
                }
            });
        }
        q.add(MetroChips.purse(26, p, l));
        MetroMenu.redo(p, "「……なにか、いるかい」", 3, q);
    }

    private static void sells(List<MetroMenu.Choice> q, ServerLevel l, int slot, String id, int price, String says, boolean once) {
        Ware w = java.util.Arrays.stream(WARES).filter(x -> x.id.equals(id)).findFirst().orElseThrow();
        MetroWorks.chose(q, slot, new ItemStack(w.icon), "§e" + w.name + "　" + price + "枚", says + (w.banned ? "\n§c禁制品" : ""), t -> {
            if (once && bag(l, t.getUUID(), id) > 0) {
                MetroHouse.bar(t, "§8「もう持ってるだろう」");
            } else if (MetroChips.take(t, l, price)) {
                bag(l, t.getUUID(), id, 1);
                MetroHouse.sound(t, SoundEvents.BUNDLE_INSERT, 1F);
                MetroHouse.bar(t, "§f" + w.name + "を、隠しポケットに入れた");
                open(t, l);
            }
        });
    }

    // ---- the kettle in the hut, and the green house

    private static final int[] FIRE = {100, 220, 300, 360};
    private static final String[] GLOW = {"§5紫", "§9青", "§6§l金", "§c赤黒"};

    private static int glow(long t) {
        return t < FIRE[0] ? 0 : t < FIRE[1] ? 1 : t < FIRE[2] ? 2 : 3;
    }

    static void kettle(ServerPlayer p, ServerLevel l) {
        long now = l.getGameTime();
        Long since = KETTLE.get(p.getUUID());
        int n = bag(l, p.getUUID(), "Flower");
        List<MetroMenu.Choice> q = new ArrayList<>();
        if (since == null) {
            MetroWorks.chose(q, 13, new ItemStack(n >= 3 ? Items.CAULDRON : Items.GRAY_DYE), n >= 3 ? "§e夜光花3輪を釜に入れる" : "§7夜光花が3輪いる（いま" + n + "輪）", "色が変わっていく。§6金色§7のうちに引き上げれば、夜光粉になる\n花は夜のあいだ、西の芝の丘と湖のほとりに咲く\n§8許しのない花火の粉だ。見つかれば取り上げられる", t -> {
                if (bag(l, t.getUUID(), "Flower") >= 3 && KETTLE.putIfAbsent(t.getUUID(), l.getGameTime()) == null) {
                    bag(l, t.getUUID(), "Flower", -3);
                    MetroHouse.sound(t, SoundEvents.BREWING_STAND_BREW, 1F);
                    kettle(t, l);
                }
            });
        } else {
            int g = glow(now - since);
            MetroWorks.chose(q, 13, new ItemStack(new Item[] {Items.PURPLE_CONCRETE, Items.BLUE_CONCRETE, Items.GOLD_BLOCK, Items.REDSTONE_BLOCK}[g]), "釜の色：" + GLOW[g], "押すと引き上げる", t -> {
                Long s = KETTLE.remove(t.getUUID());
                if (s == null) {
                    return;
                }
                int k = glow(l.getGameTime() - s), made = k == 2 ? 2 : k == 1 ? 1 : 0;
                bag(l, t.getUUID(), "Powder", made);
                MetroHouse.sound(t, made > 0 ? SoundEvents.BREWING_STAND_BREW : SoundEvents.LAVA_EXTINGUISH, 1.3F);
                MetroHouse.bar(t, made == 2 ? "§6見事な金色。§e夜光粉が2つ" : made == 1 ? "§fまだ青い。夜光粉が1つ" : "§7使いものにならない");
                kettle(t, l);
            });
        }
        MetroMenu.redo(p, "舟小屋の釜", 3, q);
    }

    /** What the green house gives for a measure of powder at this time. */
    static int rate(ServerLevel l) {
        return 240 + (int) (RandomSource.create(MetroHouse.shift(l) * 31337L).nextInt(200));
    }

    static void green(ServerPlayer p, ServerLevel l) {
        int n = bag(l, p.getUUID(), "Powder"), f = bag(l, p.getUUID(), "Flower"), pays = rate(l);
        List<MetroMenu.Choice> q = new ArrayList<>();
        MetroWorks.chose(q, 11, new ItemStack(n > 0 ? Items.GLOWSTONE_DUST : Items.GRAY_DYE, Math.clamp(n, 1, 64)), "§e夜光粉を売る　1つ" + pays + "枚", "値は10分ごとに変わる（240〜440枚）\n一日に12個まで　いま" + n + "個", t -> {
            if (bag(l, t.getUUID(), "Powder") > 0) {
                if (!MetroHouse.daily(l, t.getUUID(), "Green", 12)) {
                    MetroHouse.bar(t, "§7「今日は、もう十分だよ」");
                    return;
                }
                bag(l, t.getUUID(), "Powder", -1);
                MetroChips.add(l, t.getUUID(), pays);
                MetroCard.did(l, t.getUUID(), "sell", 1);
                MetroHouse.sound(t, SoundEvents.VILLAGER_YES, 1.2F);
                green(t, l);
            }
        });
        MetroWorks.chose(q, 15, new ItemStack(Items.TORCHFLOWER, Math.clamp(f, 1, 64)), "§f夜光花を売る　1輪20枚", "こちらは、とがめられない　いま" + f + "輪", t -> {
            if (bag(l, t.getUUID(), "Flower") > 0) {
                bag(l, t.getUUID(), "Flower", -1);
                MetroChips.add(l, t.getUUID(), 20);
                MetroHouse.sound(t, SoundEvents.VILLAGER_YES, 1.2F);
                green(t, l);
            }
        });
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.redo(p, "緑の家", 3, q);
    }

    // ---- stopped by the watch

    private static void stopped(ServerPlayer p, ServerLevel l, Mob by) {
        int worth = banned(l, p.getUUID());
        ASKED.put(p.getUUID(), new Ask(l.getGameTime() + 240, by, worth));
        LATELY.put(p.getUUID(), l.getGameTime() + 3600);
        if (by != null) {
            by.getNavigation().stop();
            by.getLookControl().setLookAt(p);
        }
        MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_BIT.value(), .7F);
        question(p, l, worth);
    }

    /** Something was heard: the watch will look at him a little closer. */
    static void noise(ServerPlayer p, ServerLevel l) {
        LATELY.remove(p.getUUID());
        MetroHouse.say(p, "§c物音を聞きつけて、夜警がこちらを見ている……");
    }

    private static void question(ServerPlayer p, ServerLevel l, int worth) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        int fine = Math.max(20, worth / 4);
        MetroWorks.chose(q, 4, new ItemStack(Items.SHIELD), "§b夜警「ちょっと、ポケットの中を見せてもらえるかな」", "12秒のうちに答えること。黙って立ち去れば、追われる", t -> {
        });
        MetroWorks.chose(q, 10, new ItemStack(Items.LIME_DYE), "§a素直に見せる", "禁制品はすべて没収、罰金 " + fine + "枚", t -> {
            if (ASKED.remove(t.getUUID()) != null) {
                emptied(l, t.getUUID());
                fined(l, t.getUUID(), fine);
                t.closeContainer();
                MetroHouse.say(t, "§b夜警「正直でよろしい。次は無いよ」§7（罰金" + fine + "枚）");
            }
        });
        MetroWorks.chose(q, 13, new ItemStack(Items.GOLD_NUGGET), "§e袖の下を渡す（200枚）", "3回に2回は、見なかったことになる\n失敗すれば没収のうえ、留置場に45秒", t -> {
            if (ASKED.containsKey(t.getUUID()) && MetroChips.take(t, l, 200)) {
                ASKED.remove(t.getUUID());
                t.closeContainer();
                if (l.getRandom().nextInt(3) > 0) {
                    MetroHouse.say(t, "§b夜警「……なんだ、ただの落とし物か。お気をつけて」");
                } else {
                    emptied(l, t.getUUID());
                    jail(t, l, 45, "§c夜警「私を買えると思ったのか」");
                }
            }
        });
        MetroWorks.chose(q, 16, new ItemStack(Items.FEATHER), "§6しらを切る", "2回に1回は通る\n見破られれば没収のうえ、留置場に" + 75 + "秒", t -> {
            if (ASKED.remove(t.getUUID()) != null) {
                t.closeContainer();
                if (l.getRandom().nextBoolean()) {
                    MetroHouse.say(t, "§b夜警「そうか、失礼した」");
                } else {
                    emptied(l, t.getUUID());
                    jail(t, l, 75, "§c夜警「では、その光る粉は何かな」");
                }
            }
        });
        MetroMenu.open(p, "職務質問", 3, q);
    }

    private static void fined(ServerLevel l, UUID id, int n) {
        MetroChips.add(l, id, -Math.min(MetroChips.has(l, id), n));
    }

    // ---- the cells

    static boolean jailed(UUID id) {
        return CELLS.containsKey(id);
    }

    static void jail(ServerPlayer p, ServerLevel l, int seconds, String says) {
        MetroPlan plan = MetroHouse.plan(l);
        int[] m = plan.mark("watch_cells");
        int cell = 0;
        for (int i = 0; i < 6; i++) {
            int k = i;
            if (CELLS.values().stream().noneMatch(t -> t.cell == k)) {
                cell = i;
                break;
            }
        }
        MetroLaw.of(l).pardon(p.getUUID());
        DUTY.remove(p.getUUID());
        CELLS.put(p.getUUID(), new Term(cell, l.getGameTime() + Math.min(MOST_JAIL, seconds) * 20L, 0));
        MetroHouse.file(l, p.getUUID()).putInt("Jail", seconds);
        MetroHouse.kept(l);
        p.stopRiding();
        p.closeContainer();
        p.teleportTo(l, m[1 + cell * 3] + .5, m[2 + cell * 3], m[3 + cell * 3] + .5, p.getYRot(), 0);
        MetroHouse.sound(p, SoundEvents.IRON_DOOR_CLOSE, .6F);
        MetroHouse.title(p, "§7留置場", "§8しゃがむたびに、1秒ずつ早く出られる", 50);
        MetroHouse.say(p, says);
    }

    /** One who bends low in his cell gets out sooner. */
    static void bend(ServerPlayer p, ServerLevel l) {
        CELLS.computeIfPresent(p.getUUID(), (k, t) -> l.getGameTime() - t.bent < 5 ? t : new Term(t.cell, t.until - 20, l.getGameTime()));
    }

    private static void cells(ServerLevel l, MetroPlan plan) {
        int[] m = plan.mark("watch_cells"), out = plan.mark("watch_out");
        CELLS.entrySet().removeIf(e -> {
            ServerPlayer p = MetroHouse.guest(l, e.getKey());
            Term t = e.getValue();
            if (p == null) {
                return !MetroTaboo.trial && l.getServer().getPlayerList().getPlayer(e.getKey()) == null;      // (he sits the rest of it when he comes back: the book remembers)
            }
            long left = t.until - l.getGameTime();
            MetroHouse.file(l, e.getKey()).putInt("Jail", (int) Math.max(0, left / 20));
            if (left <= 0) {
                MetroHouse.file(l, e.getKey()).remove("Jail");
                p.teleportTo(l, out[1] + .5, out[2], out[3] + .5, p.getYRot(), 0);
                MetroHouse.sound(p, SoundEvents.IRON_DOOR_OPEN, 1F);
                MetroHouse.bar(p, "§a出てよし。§7もう戻ってくるなよ");
                return true;
            }
            double x = m[1 + t.cell * 3] + .5, y = m[2 + t.cell * 3], z = m[3 + t.cell * 3] + .5;
            if (p.distanceToSqr(x, y, z) > 20) {
                p.teleportTo(l, x, y, z, p.getYRot(), 0);
            }
            MetroHouse.bar(p, "§7釈放まで " + (left / 20 + 1) + "秒　§8しゃがんで反省すると早くなる");
            return false;
        });
    }

    /** The watch of this city takes one alive. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void taken(LivingDeathEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || Metro.at(p.level()) != Metro.JACKPOT || !(e.getSource().getEntity() instanceof Mob m) || !MetroLife.watchman(m) || m.getTags().contains(MetroLife.HELPER) || m.getTags().contains(MetroWorks.SPAR)) {
            return;
        }
        e.setCanceled(true);
        ServerLevel l = p.serverLevel();
        p.setHealth(p.getMaxHealth() * .6F);
        int fine = Math.min(5000, MetroChips.has(l, p.getUUID()) / 10);
        fined(l, p.getUUID(), fine);
        emptied(l, p.getUUID());
        m.setTarget(null);
        jail(p, l, 90, "§c取り押さえられた。§f罰金" + fine + "枚――これで帳消しだ");
    }

    // ---- the badge

    static final String THIEF = "oror_metro_thief";

    static void desk(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        Duty d = DUTY.get(p.getUUID());
        boolean sought = MetroLaw.of(l).sought(l, p.getUUID());
        CompoundTag f = MetroHouse.file(l, p.getUUID());
        if (sought) {
            MetroWorks.chose(q, 13, new ItemStack(Items.CHAIN), "§e出頭する", "留置場に60秒。お尋ね者ではなくなる", t -> jail(t, l, 60, "§b夜警「自分から来るとは、感心だ」"));
            MetroMenu.open(p, "夜警の詰所", 3, q);
            return;
        }
        MetroWorks.chose(q, 11, new ItemStack(Items.SHIELD), d == null ? "§a夜警の仕事を引き受ける（10分）" : "§e勤務を終える（いま" + d.taken + "人）", "街に紛れたスリを追いかけて、触れれば捕まえられる\n1人 " + FEE + "枚。続けて捕まえるほど増える\n逃げ足は速い。光って見えるのは、バッジを着けた者だけではない", t -> {
            if (DUTY.containsKey(t.getUUID())) {
                relieve(t.getUUID(), l);
            } else {
                Duty n = new Duty();
                n.until = l.getGameTime() + 12000;
                n.next = l.getGameTime() + 160;
                DUTY.put(t.getUUID(), n);
                MetroHouse.title(t, "§b夜警", "§7スリが出たら知らせが来る", 40);
            }
            t.closeContainer();
        });
        int w = banned(l, p.getUUID());
        MetroWorks.chose(q, 13, new ItemStack(w > 0 ? Items.GLOWSTONE_DUST : Items.GRAY_DYE), w > 0 ? "§f禁制品を届け出る" : "§7届け出る物はない", "とがめられず、謝礼 " + w / 6 + "枚", t -> {
            int v = banned(l, t.getUUID());
            if (v > 0) {
                emptied(l, t.getUUID());
                MetroChips.add(l, t.getUUID(), v / 6);
                MetroHouse.sound(t, SoundEvents.VILLAGER_YES, 1F);
                desk(t, l);
            }
        });
        MetroWorks.chose(q, 15, new ItemStack(Items.GOLDEN_SWORD), "§6これまでの手柄 " + f.getInt("Arrests") + "人", "10人ごとに、特別手当 1000枚", t -> {
        });
        MetroMenu.open(p, "夜警の詰所", 3, q);
    }

    private static void relieve(UUID id, ServerLevel l) {
        Duty d = DUTY.remove(id);
        if (d != null && d.thief != null) {
            d.thief.discard();
        }
        if (d != null) {
            MetroHouse.say(MetroHouse.guest(l, id), "§b勤務終わり。§f捕まえたスリ " + d.taken + "人");
        }
    }

    private static void duty(ServerLevel l, MetroPlan plan) {
        long now = l.getGameTime();
        for (UUID id : List.copyOf(DUTY.keySet())) {
            Duty d = DUTY.get(id);
            ServerPlayer p = MetroHouse.guest(l, id);
            if (p == null || now > d.until || d.until - now > 12000) {
                relieve(id, l);
                continue;
            }
            if (d.thief == null) {
                if (now >= d.next) {
                    d.thief = thief(l, plan, p);
                    d.escapes = now + 900;
                    d.next = now + 200;
                    if (d.thief != null) {
                        MetroHouse.bar(p, "§c《スリだ！》§f" + (int) Math.sqrt(d.thief.distanceToSqr(p)) + "マス先――光っている者を追え");
                        MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_BIT.value(), 1.6F);
                    }
                }
                continue;
            }
            if (!d.thief.isAlive() || now > d.escapes || d.thief.distanceToSqr(p) > 90 * 90) {
                MetroHouse.bar(p, "§7見失った……");
                d.thief.discard();
                d.thief = null;
                d.next = now + 400;
                continue;
            }
            if (d.thief.distanceToSqr(p) < 4.4) {
                arrest(l, p, d);
                continue;
            }
            Vec3 a = d.thief.position().subtract(p.position()).multiply(1, 0, 1);
            if (a.length() < 26 && d.thief instanceof net.minecraft.world.entity.PathfinderMob m) {
                Vec3 to = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(m, 18, 6, p.position());
                if (to != null && (m.getNavigation().isDone() || now % 40 == 0)) {
                    m.getBrain().setMemory(MemoryModuleType.WALK_TARGET, new WalkTarget(to, 1.0F, 1));
                    m.getNavigation().moveTo(to.x, to.y, to.z, 1.0);
                }
            }
            if (now % 20 == 0) {
                MetroHouse.bar(p, "§c《スリ》§f" + (int) a.length() + "マス　§7逃げ切られるまで " + (d.escapes - now) / 20);
            }
        }
    }

    private static Mob thief(ServerLevel l, MetroPlan plan, ServerPlayer p) {
        RandomSource r = l.getRandom();
        for (int i = 0; i < 40; i++) {
            double a = r.nextDouble() * Math.PI * 2, q = 22 + r.nextDouble() * 16;
            int x = (int) Math.floor(p.getX() + Math.cos(a) * q), z = (int) Math.floor(p.getZ() + Math.sin(a) * q);
            if (!l.hasChunk(x >> 4, z >> 4)) {
                continue;
            }
            BlockPos at = MetroWorks.ground(plan, x, z, false);
            if (at == null) {
                continue;
            }
            Mob m = MetroLife.folk(l, Metro.JACKPOT, plan, at);
            if (m == null || m.isBaby()) {
                if (m != null) {
                    m.discard();
                }
                continue;
            }
            m.addTag(THIEF);
            m.setGlowingTag(true);
            if (m.getAttribute(Attributes.MOVEMENT_SPEED) != null) {
                m.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(.26);
            }
            return m;
        }
        return null;
    }

    // ---- by the clock

    static void tick(ServerLevel l, MetroPlan plan) {
        long now = l.getGameTime();
        if (!CELLS.isEmpty() && now % 10 == 0) {
            cells(l, plan);
        }
        if (!DUTY.isEmpty() && now % 5 == 0) {
            duty(l, plan);
        }
        if (!KETTLE.isEmpty() && now % 10 == 0) {
            KETTLE.entrySet().removeIf(e -> {
                ServerPlayer p = MetroHouse.guest(l, e.getKey());
                if (p == null || now - e.getValue() > FIRE[3]) {
                    MetroHouse.bar(p, "§c焦げついた……");
                    return true;
                }
                if (p.containerMenu instanceof MetroMenu m && m.titled("舟小屋の釜") && (glow(now - e.getValue()) != glow(now - e.getValue() - 10))) {
                    kettle(p, l);
                    MetroHouse.sound(p, SoundEvents.BUBBLE_COLUMN_UPWARDS_AMBIENT, 1.4F);
                }
                return false;
            });
        }
        if (now % 40 != 17) {
            return;
        }
        Set<UUID> late = new HashSet<>();
        ASKED.forEach((id, a) -> {
            if (now > a.until) {
                late.add(id);
            }
        });
        for (UUID id : late) {
            ASKED.remove(id);
            ServerPlayer p = MetroHouse.guest(l, id);
            if (p != null) {
                p.closeContainer();
                MetroHouse.say(p, "§c答えずに立ち去った――夜警が笛を吹く！");
                MetroLaw.of(l).crime(l, Metro.JACKPOT, p, false);
            }
        }
        for (ServerPlayer p : l.players()) {
            UUID id = p.getUUID();
            CompoundTag f = MetroHouse.file(l, id);
            if (f.contains("Jail") && !CELLS.containsKey(id) && p.isAlive()) {
                jail(p, l, Math.max(5, f.getInt("Jail")), "§7残りの分だけ、もう少し");
                continue;
            }
            if (p.isCreative() || p.isSpectator() || CELLS.containsKey(id) || ASKED.containsKey(id) || LATELY.getOrDefault(id, 0L) > now || banned(l, id) == 0 || MetroLaw.of(l).sought(l, id)) {
                continue;
            }
            Mob m = l.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(7, 3, 7), x -> MetroLife.watchman(x) && !x.getTags().contains(MetroLife.HELPER) && x.hasLineOfSight(p)).stream().findFirst().orElse(null);
            if (m != null && l.getRandom().nextInt(3) == 0) {
                stopped(p, l, m);
            }
        }
    }

    static long term(ServerLevel l, UUID id) {
        Term t = CELLS.get(id);
        return t == null ? 0 : t.until - l.getGameTime();
    }

    static long onDuty(ServerLevel l, UUID id) {
        Duty d = DUTY.get(id);
        return d == null ? 0 : d.until - l.getGameTime();
    }

    static void over() {
        ASKED.clear();
        LATELY.clear();
        CELLS.clear();
        KETTLE.clear();
        DUTY.values().forEach(d -> {
            if (d.thief != null) {
                d.thief.discard();
            }
        });
        DUTY.clear();
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        UUID id = p.getUUID();
        over();
        MetroHouse.file(l, id).remove("Bag");
        MetroHouse.file(l, id).remove("GreenDay");
        MetroChips.add(l, id, 4000);
        open(p, l);
        int had = MetroChips.has(l, id);
        MetroMenu.last.get(0).does().accept(p);
        MetroMenu.last.get(1).does().accept(p);
        if (bag(l, id, "Key") != 1 || bag(l, id, "Mould") != 1 || MetroChips.has(l, id) != had - 2100 || banned(l, id) != 1700) {
            bad.add("the dealer: key " + bag(l, id, "Key") + ", mould " + bag(l, id, "Mould") + ", chips " + had + " -> " + MetroChips.has(l, id));
        }
        BlockPos a = at(plan, 1), b = at(plan, 2), c = at(plan, 3);
        if (a.equals(b) || b.equals(c)) {
            bad.add("the dealer never moves");
        }
        bag(l, id, "Flower", 3);
        kettle(p, l);
        MetroMenu.last.get(0).does().accept(p);
        KETTLE.computeIfPresent(id, (k, v) -> v - 250);
        kettle(p, l);
        MetroMenu.last.get(0).does().accept(p);
        had = MetroChips.has(l, id);
        green(p, l);
        MetroMenu.last.get(0).does().accept(p);
        if (bag(l, id, "Powder") != 1 || MetroChips.has(l, id) != had + rate(l)) {
            bad.add("the kettle: powder " + bag(l, id, "Powder") + ", chips " + had + " -> " + MetroChips.has(l, id));
        }
        stopped(p, l, null);
        int worth = banned(l, id);
        had = MetroChips.has(l, id);
        MetroMenu.last.get(1).does().accept(p);
        if (banned(l, id) != 0 || MetroChips.has(l, id) != had - worth / 4 || ASKED.containsKey(id)) {
            bad.add("the watch: still " + banned(l, id) + ", fined " + (had - MetroChips.has(l, id)) + " for " + worth);
        }
        int[] m = plan.mark("watch_cells"), out = plan.mark("watch_out");
        for (int i = 0; i < 6; i++) {
            BlockPos at = new BlockPos(m[1 + i * 3], m[2 + i * 3], m[3 + i * 3]);
            if (!l.getBlockState(at).getCollisionShape(l, at).isEmpty() || !l.getBlockState(at.above()).getCollisionShape(l, at.above()).isEmpty() || l.getBlockState(at.below()).isAir()) {
                bad.add("cell " + i + " is no place to stand: " + l.getBlockState(at) + " on " + l.getBlockState(at.below()));
            }
        }
        jail(p, l, 60, "");
        long left = CELLS.get(id).until;
        bend(p, l);
        bend(p, l);
        if (CELLS.get(id).until != left - 20 || p.distanceToSqr(m[1] + .5, m[2], m[3] + .5) > 4) {
            bad.add("the cell: " + (left - CELLS.get(id).until) + " off, at " + p.blockPosition().toShortString());
        }
        CELLS.clear();
        MetroHouse.file(l, id).remove("Jail");
        Mob t = thief(l, plan, p);
        if (t == null) {
            BlockPos q = new BlockPos(out[1], out[2], out[3]);
            p.setPos(q.getX() + .5, q.getY(), q.getZ() + .5);
            t = thief(l, plan, p);
        }
        if (t == null) {
            bad.add("no thief by the watch's house");
        } else {
            Duty d = new Duty();
            d.until = l.getGameTime() + 6000;
            d.escapes = l.getGameTime() + 600;
            d.thief = t;
            had = MetroChips.has(l, id);
            DUTY.put(id, d);
            t.setPos(p.getX() + 1, p.getY(), p.getZ());
            arrest(l, p, d);
            if (MetroChips.has(l, id) < had + FEE || d.thief != null) {
                bad.add("the thief is not taken: " + had + " -> " + MetroChips.has(l, id));
            }
            DUTY.clear();
        }
        MetroHouse.file(l, id).remove("Bag");
        return bad;
    }

    private static void arrest(ServerLevel l, ServerPlayer p, Duty d) {
        d.taken++;
        int pay = FEE + Math.min(10, d.taken - 1) * 25;
        CompoundTag f = MetroHouse.file(l, p.getUUID());
        f.putInt("Arrests", f.getInt("Arrests") + 1);
        pay += f.getInt("Arrests") % 10 == 0 ? 1000 : 0;
        MetroChips.add(l, p.getUUID(), pay);
        MetroCard.did(l, p.getUUID(), "arrest", 1);
        MetroHouse.sparks(l, ParticleTypes.WAX_ON, d.thief.position().add(0, 1, 0), 16, .4, .2);
        MetroHouse.sound(l, p.position(), SoundEvents.CHAIN_PLACE, 1F, .9F);
        MetroHouse.title(p, "§b逮捕", "§e+" + pay + "枚　§7" + d.taken + "人目", 24);
        d.thief.discard();
        d.thief = null;
        d.next = l.getGameTime() + 500 + l.getRandom().nextInt(600);
    }
}
