package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/**
 * (r121, SG-C47 C26) The city's guide: one chooses where one would like to go, and an arrow shows the way there, step by step, till one stands before it. And the thing it warns of: a den that is none of the city's houses, in another back street every ten minutes, where nobody wins. Whoever looks twice sees
 * why, and the watch is grateful for a word.
 */
final class MetroGuide {
    private record Goal(MetroWorks.Kind kind, String name, Item icon, String says) {
    }

    private static final Goal[] GOALS = {new Goal(MetroWorks.Kind.MART, "世界百貨店", Items.GLOBE_BANNER_PATTERN, "全MODの品がそろう、6階建ての百貨店"), new Goal(MetroWorks.Kind.MIRE, "底なし沼の館", Items.HEAVY_CORE, "家ほどもある、大玉の台"), new Goal(MetroWorks.Kind.ICE, "氷上の舟の競技場", Items.BIRCH_BOAT, "自分で舟をこいで2周"),
        new Goal(MetroWorks.Kind.LEAP, "跳び渡りの館", Items.RABBIT_FOOT, "水の上の足場を、時計と競って"), new Goal(MetroWorks.Kind.WELL, "度胸の井戸", Items.RAW_GOLD, "四人の我慢くらべ"), new Goal(MetroWorks.Kind.STONE, "石割り広場", Items.TUFF, "中の見えない原石を、売るか割るか"),
        new Goal(MetroWorks.Kind.TOIL, "ねじ工場", Items.IRON_NUGGET, "元手がなくなったら、ここで働ける"), new Goal(MetroWorks.Kind.WATCH, "夜警の詰所", Items.SHIELD, "夜警の仕事、落とし物、出頭"), new Goal(MetroWorks.Kind.LOUNGE, "空の港・会員ラウンジ", Items.AMETHYST_SHARD, "飲み物と、給仕の小声"),
        new Goal(MetroWorks.Kind.CAGE, "いちばん近い両替所", Items.GOLD_INGOT, "金とクラウンの両替"), new Goal(MetroWorks.Kind.SUITS, "色合わせの卓", Items.LIME_CONCRETE, "札遊びと、数字の上下"), new Goal(MetroWorks.Kind.KENO, "数字の家", Items.WHITE_CONCRETE, "40の玉から10"), new Goal(MetroWorks.Kind.CUP, "札の大会", Items.PLAYER_HEAD, "一対一の珠の取り合い"),
        new Goal(MetroWorks.Kind.DRAW, "大抽選", Items.CLOCK, "10分ごとの大抽選"), new Goal(MetroWorks.Kind.CROWN, "天運機関", Items.NETHER_STAR, "四つの関門"), new Goal(MetroWorks.Kind.RACE, "競走場の投票所", Items.SADDLE, "水上と、芝の競走"), new Goal(MetroWorks.Kind.BOUT, "闘技場の受付", Items.IRON_SWORD, "衛兵との稽古試合"),
        new Goal(MetroWorks.Kind.WHEEL, "大観覧車", Items.MINECART, "一周3分"), new Goal(MetroWorks.Kind.SUITE, "ホテルの受付", Items.OAK_DOOR, "自分の部屋と金庫"), new Goal(MetroWorks.Kind.DEED, "店と建物の売買窓口", Items.EMERALD_BLOCK, "店の主になる"), new Goal(MetroWorks.Kind.PAWN, "質屋", Items.ITEM_FRAME, "品を預けて借りる"),
        new Goal(MetroWorks.Kind.AUCTION, "競売場", Items.BELL, "その日の珍品"), new Goal(MetroWorks.Kind.RICH, "長者番付", Items.GOLDEN_HELMET, "街でいちばんの金持ちは")};

    private record Way(String name, BlockPos to, long until) {
    }

    private static final Map<UUID, Way> WAYS = new HashMap<>();
    private static final String[] ARROW = {"↑", "↗", "→", "↘", "↓", "↙", "←", "↖"};

    private MetroGuide() {
    }

    static void open(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < GOALS.length; i++) {
            Goal g = GOALS[i];
            BlockPos at = MetroWorks.nearest(p, g.kind);
            if (at == null) {
                continue;
            }
            MetroWorks.chose(q, 9 + i, new ItemStack(g.icon), "§e" + g.name + "　§7" + (int) Math.sqrt(at.distSqr(p.blockPosition())) + "マス", g.says + "\n押すと、矢印で道案内します", t -> {
                WAYS.put(t.getUUID(), new Way(g.name, at, l.getGameTime() + 6000));
                t.closeContainer();
                MetroHouse.bar(t, "§e" + g.name + "§f へご案内します");
                MetroHouse.sound(t, SoundEvents.NOTE_BLOCK_CHIME.value(), 1.3F);
            });
        }
        MetroWorks.chose(q, 4, new ItemStack(Items.RECOVERY_COMPASS), "§6街の案内", "どこへ行きますか？\n§c公認のしるしのない賭場には、お気をつけください", t -> {
        });
        if (WAYS.containsKey(p.getUUID())) {
            MetroWorks.chose(q, 8, new ItemStack(Items.BARRIER), "§7道案内をやめる", "", t -> {
                WAYS.remove(t.getUUID());
                open(t, l);
            });
        }
        MetroMenu.open(p, "街の案内所", 4, q);
    }

    /** Which way that is from where he looks. */
    static String arrow(float yaw, double dx, double dz) {
        float to = (float) Math.toDegrees(Math.atan2(-dx, dz));
        return ARROW[Math.floorMod(Math.round(Mth.wrapDegrees(to - yaw) / 45F), 8)];
    }

    static void tick(ServerLevel l) {
        if (WAYS.isEmpty() || l.getGameTime() % 10 != 2) {
            return;
        }
        WAYS.entrySet().removeIf(e -> {
            ServerPlayer p = MetroHouse.guest(l, e.getKey());
            Way w = e.getValue();
            if (p == null || l.getGameTime() > w.until) {
                return true;
            }
            double dx = w.to.getX() + .5 - p.getX(), dz = w.to.getZ() + .5 - p.getZ(), d = Math.hypot(dx, dz);
            if (d < 6 && Math.abs(w.to.getY() - p.getY()) < 6) {
                MetroHouse.bar(p, "§a" + w.name + " に着きました");
                MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_CHIME.value(), 1.8F);
                return true;
            }
            int up = w.to.getY() - p.getBlockY();
            MetroHouse.bar(p, "§e" + arrow(p.getYRot(), dx, dz) + " §f" + w.name + " まで " + (int) d + "マス" + (Math.abs(up) > 6 ? up > 0 ? "　§7（上）" : "　§7（下）" : ""));
            Vec3 s = p.position().add(dx / d * 2.2, .3, dz / d * 2.2);
            l.sendParticles(p, ParticleTypes.END_ROD, true, s.x, s.y, s.z, 2, .08, .02, .08, 0);
            return false;
        });
    }

    // ---- the false den

    static BlockPos den(MetroPlan plan, int shift) {
        RandomSource r = RandomSource.create(shift * 15485863L + 9);
        for (int i = 0; i < 300; i++) {
            BlockPos at = MetroWorks.ground(plan, (r.nextBoolean() ? 1 : -1) * (90 + r.nextInt(280)), -840 + r.nextInt(1800), false);
            if (at != null) {
                return at;
            }
        }
        return new BlockPos(-90, 97, 640);
    }

    static void fake(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            MetroWorks.chose(q, 11 + i * 2, new ItemStack(Items.FLOWER_POT), "§e" + new String[] {"左", "真ん中", "右"}[i] + "の椀（50枚）", "「珠の入った椀を当てたら、なんと10倍！」\n「だれでも3回に1回は当たる計算さ」", t -> {
                int had = MetroHouse.file(l, t.getUUID()).getInt("DenAt") == MetroHouse.shift(l) ? MetroHouse.file(l, t.getUUID()).getInt("DenLost") : 0;
                if (had >= 200) {                                       // (nobody is ruined by it)
                    MetroHouse.say(t, "§8胴元§f「お、おう。きょうはもう店じまいだ」§7――何かがおかしい");
                    return;
                }
                if (MetroChips.take(t, l, 50)) {
                    MetroHouse.file(l, t.getUUID()).putInt("DenAt", MetroHouse.shift(l));
                    MetroHouse.file(l, t.getUUID()).putInt("DenLost", had + 50);
                    MetroHouse.kept(l);
                    MetroHouse.sound(t, SoundEvents.DECORATED_POT_INSERT_FAIL, 1F);
                    MetroHouse.bar(t, "§7空っぽ……　§8「惜しい！ となりだったねえ」");
                }
            });
        }
        MetroWorks.chose(q, 4, new ItemStack(Items.SPYGLASS), "§f店をよく見る", "看板に、都の公認のしるしがない\n払い戻しの割合も、どこにも書かれていない\n椀を持ち上げるとき、袖が不自然にふくらんでいる", t -> {
        });
        MetroWorks.chose(q, 22, new ItemStack(Items.BELL), "§b夜警に知らせる", "公認のない賭場は、夜警が取り締まる", t -> {
            t.closeContainer();
            if (!MetroHouse.daily(l, t.getUUID(), "Den", 3) || MetroHouse.city(l).getInt("DenShut") == MetroHouse.shift(l)) {
                MetroHouse.bar(t, "§7もう、だれもいない……");
                return;
            }
            MetroHouse.city(l).putInt("DenShut", MetroHouse.shift(l));
            int lost = MetroHouse.file(l, t.getUUID()).getInt("DenAt") == MetroHouse.shift(l) ? MetroHouse.file(l, t.getUUID()).getInt("DenLost") : 0;
            MetroHouse.file(l, t.getUUID()).remove("DenLost");
            MetroChips.add(l, t.getUUID(), 300 + lost);
            MetroHouse.say(t, "§b夜警「ご協力に感謝します」§f　謝礼300枚" + (lost > 0 ? "と、だまし取られた" + lost + "枚" : "") + "を受け取った");
            MetroHouse.sound(t, SoundEvents.VILLAGER_YES, 1F);
            MetroWorks.relabel("格安！かならず当たる椀の店");
        });
        MetroMenu.open(p, "格安！かならず当たる椀の店", 3, q);
    }

    static boolean shut(ServerLevel l) {
        return MetroHouse.city(l).getInt("DenShut") == MetroHouse.shift(l);
    }

    static void over() {
        WAYS.clear();
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        open(p, l);
        if (MetroMenu.last.size() < GOALS.length + 1) {
            bad.add("the guide knows " + MetroMenu.last.size() + " of " + GOALS.length + " places");
        }
        String way = arrow(0, 0, 10) + arrow(0, -10, 0) + arrow(90, -10, 0) + arrow(0, 10, 0) + arrow(180, 0, 10);      // (south is ahead at 0, west at 90)
        if (!way.equals("↑→↑←↓")) {
            bad.add("the arrows point " + way);
        }
        int had = MetroChips.has(l, p.getUUID());
        MetroHouse.file(l, p.getUUID()).remove("DenLost");
        MetroHouse.file(l, p.getUUID()).remove("DenDay");
        MetroHouse.city(l).putInt("DenShut", -1);
        for (int i = 0; i < 6; i++) {
            fake(p, l);
            MetroMenu.last.get(0).does().accept(p);
        }
        int lost = had - MetroChips.has(l, p.getUUID());
        MetroMenu.last.get(4).does().accept(p);
        int after = MetroChips.has(l, p.getUUID()) - had;
        if (had >= 300 && (lost != 200 || after != 300 || !shut(l))) {
            bad.add("the den took " + lost + ", and after the watch came he has " + after + " more");
        }
        MetroHouse.city(l).putInt("DenShut", -1);
        WAYS.clear();
        return bad;
    }
}
