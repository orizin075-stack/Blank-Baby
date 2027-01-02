package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * (r121) The wells of daring: four stand each on a pillar of ore in a shaft of his own, and may take it away under his own feet, layer by layer, all at the same beat. One layer, the same for all four and known to none, is rotten: who steps down to it falls into the
 * water and has lost. Whoever stops lowest, and dry, takes the prize. (With rivals as they are the boldest sensible player gets 96 of a hundred back: counted through, not guessed.)
 */
final class MetroWell {
    static final int FIRST = 5, LAST = 18, WAIT = 200, BEAT = 70;
    private static final BlockState[] ORE = {Blocks.RAW_GOLD_BLOCK.defaultBlockState(), Blocks.DEEPSLATE_GOLD_ORE.defaultBlockState(), Blocks.DEEPSLATE_EMERALD_ORE.defaultBlockState(), Blocks.DEEPSLATE_DIAMOND_ORE.defaultBlockState(), Blocks.DEEPSLATE_LAPIS_ORE.defaultBlockState(),
        Blocks.DEEPSLATE_REDSTONE_ORE.defaultBlockState()};
    private static final String[] RIVAL = {"度胸のヤマさん", "二段のオキク", "鉄腹のゲン"};

    private static final class One {
        UUID who;
        String name;
        Entity man;
        int depth;
        boolean go, rests, fell;
    }

    private static final List<One> ROUND = new ArrayList<>();
    private static int stake, rotten, beats;
    private static long starts = -1, next, ends = -1;

    private MetroWell() {
    }

    static void open(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        boolean busy = starts == 0, in = ROUND.stream().anyMatch(o -> p.getUUID().equals(o.who));
        int[] s = stake > 0 && !busy ? new int[] {stake} : new int[] {50, 250, 1000};
        for (int i = 0; i < s.length; i++) {
            int n = s[i];
            MetroWorks.chose(q, s.length == 1 ? 13 : 11 + i * 2, new ItemStack(busy || in ? Items.GRAY_DYE : Items.RAW_GOLD, i + 1), busy ? "§7いまは勝負の最中" : in ? "§7もう申し込んでいる" : "§e" + n + "枚で降りる", "四人で、足もとの鉱石を一段ずつ抜いていく\nどこか一段（" + FIRST + "〜" + LAST + "段目）が腐っていて、そこへ降りた者は水の底\n乾いたまま、いちばん深く降りた者が 賭けの3.2倍（同じ深さなら分ける）\nしゃがむ：降りる　　何もしない：そこで止まる", t -> enter(t, l, n));
        }
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, "度胸の井戸", 3, q);
    }

    static boolean enter(ServerPlayer p, ServerLevel l, int n) {
        if (starts == 0 || ROUND.size() >= 4 || ROUND.stream().anyMatch(o -> p.getUUID().equals(o.who)) || stake > 0 && stake != n || n > MetroChips.most(p, l) || !MetroChips.stake(p, l, n)) {
            return false;
        }
        One o = new One();
        o.who = p.getUUID();
        o.name = p.getGameProfile().getName();
        ROUND.add(o);
        stake = n;
        if (starts < 0) {
            starts = l.getGameTime() + WAIT;
            MetroHouse.all(l, "§6《度胸の井戸》§e" + o.name + "§f が" + n + "枚で申し込みました。§7" + WAIT / 20 + "秒のうちなら、あと3人まで");
        }
        p.closeContainer();
        return true;
    }

    /** (the pictures) He alone, at once. */
    static void now(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        if (starts < 0 && enter(p, l, 50)) {
            begin(l, plan);
            ROUND.forEach(o -> o.go = true);
        }
    }

    private static BlockPos top(MetroPlan plan, int i) {
        int[] m = plan.mark("wells_tops");
        return new BlockPos(m[1 + i * 3], m[2 + i * 3], m[3 + i * 3]);
    }

    private static void pillar(ServerLevel l, MetroPlan plan, int i) {
        BlockPos t = top(plan, i).below();
        for (int k = 0; k < 24; k++) {
            if (!l.getBlockState(t.below(k)).is(ORE[k % 6].getBlock())) {
                l.setBlock(t.below(k), ORE[k % 6], Block.UPDATE_CLIENTS);
            }
        }
    }

    private static void begin(ServerLevel l, MetroPlan plan) {
        ROUND.removeIf(o -> MetroHouse.guest(l, o.who) == null && !MetroTaboo.trial);
        if (ROUND.isEmpty()) {
            over();
            return;
        }
        starts = 0;
        beats = 0;
        ends = -1;
        rotten = FIRST + l.getRandom().nextInt(LAST - FIRST + 1);
        next = l.getGameTime() + BEAT + 40;
        for (int i = 0; i < 4; i++) {
            pillar(l, plan, i);
            BlockPos t = top(plan, i);
            if (i >= ROUND.size()) {
                One o = new One();
                o.name = RIVAL[i - 1];
                o.man = MetroTaboo.show(l, "{id:\"minecraft:villager\",Silent:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,CustomName:'\"" + o.name + "\"',VillagerData:{type:\"minecraft:desert\",profession:\"minecraft:nitwit\",level:1},Attributes:[]}", t.getX() + .5, t.getY(), t.getZ() + .5);
                if (o.man instanceof net.minecraft.world.entity.Mob m) {
                    m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED).setBaseValue(0);
                }
                ROUND.add(o);
            } else {
                ServerPlayer p = MetroHouse.guest(l, ROUND.get(i).who);
                if (p != null) {
                    p.stopRiding();
                    p.teleportTo(l, t.getX() + .5, t.getY(), t.getZ() + .5, p.getYRot(), 0);
                    MetroHouse.title(p, "§6度胸の井戸", "§fしゃがむ＝一段降りる　§7何もしない＝止まる", 50);
                }
            }
        }
    }

    /** How likely one of the house's rivals stops where he stands. */
    static double stops(int depth) {
        return Math.clamp(.02 * (depth - 3), 0, .95);
    }

    static void sneak(ServerPlayer p, ServerLevel l) {
        if (starts != 0) {
            return;
        }
        for (One o : ROUND) {
            if (p.getUUID().equals(o.who) && !o.rests && !o.fell && !o.go && ends < 0) {
                o.go = true;
                MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_BASS.value(), 1.2F);
                MetroHouse.bar(p, "§6……降りる");
            }
        }
    }

    private static void beat(ServerLevel l, MetroPlan plan) {
        RandomSource r = l.getRandom();
        beats++;
        for (int i = 0; i < 4; i++) {
            One o = ROUND.get(i);
            if (o.rests || o.fell) {
                continue;
            }
            if (o.who == null) {
                boolean alone = ROUND.stream().noneMatch(q -> q != o && !q.rests && !q.fell), best = ROUND.stream().filter(q -> q != o && q.rests).allMatch(q -> q.depth < o.depth);
                o.go = alone ? !best : r.nextDouble() >= stops(o.depth);
            }
            if (!o.go) {
                o.rests = true;
                say(l, o, "§a" + o.name + "§f は" + o.depth + "段目で止まった");
                continue;
            }
            o.go = false;
            o.depth++;
            BlockPos t = top(plan, i).below(o.depth);
            Vec3 c = Vec3.atCenterOf(t);
            if (o.depth == rotten) {
                o.fell = true;
                for (int k = o.depth; k <= 24; k++) {
                    l.setBlock(top(plan, i).below(k), Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
                }
                l.setBlock(top(plan, i).below(24), Blocks.WATER.defaultBlockState(), Block.UPDATE_CLIENTS);
                MetroHouse.sparks(l, ParticleTypes.LARGE_SMOKE, c, 20, .4, .05);
                MetroHouse.sound(l, c, SoundEvents.DECORATED_POT_SHATTER, 2F, .6F);
                MetroHouse.sound(l, c, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 1F, .8F);
                say(l, o, "§c" + o.name + "§f は" + o.depth + "段目を踏み抜いた！");
                MetroHouse.title(o.who == null ? null : MetroHouse.guest(l, o.who), "§c底が抜けた", "", 30);
            } else {
                MetroHouse.sparks(l, new BlockParticleOption(ParticleTypes.BLOCK, l.getBlockState(t)), c, 14, .3, .1);
                l.setBlock(t, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS);
                MetroHouse.sound(l, c, SoundEvents.DEEPSLATE_BREAK, 1F, 1.2F - o.depth * .04F);
            }
        }
    }

    private static void say(ServerLevel l, One of, String s) {
        for (One o : ROUND) {
            if (o.who != null) {
                MetroHouse.say(MetroHouse.guest(l, o.who), s);
            }
        }
    }

    private static void settle(ServerLevel l, MetroPlan plan) {
        int deep = ROUND.stream().filter(o -> !o.fell).mapToInt(o -> o.depth).max().orElse(-1);
        List<One> won = ROUND.stream().filter(o -> !o.fell && o.depth == deep && deep > 0).toList();
        for (One o : ROUND) {
            if (o.who == null) {
                continue;
            }
            int pays = won.contains(o) ? stake * 16 / 5 / won.size() : 0;
            MetroChips.won(l, o.who, pays);
            MetroAudit.note(l, o.who, "WELL", stake, pays, o.fell ? o.depth + "段目で底が抜けた" : o.depth + "段");
            ServerPlayer p = MetroHouse.guest(l, o.who);
            MetroHouse.title(p, pays > 0 ? "§6§l最深！" : "§7" + (o.fell ? "水の底" : o.depth + "段"), pays > 0 ? "§e+" + pays + "枚　§7腐っていたのは " + rotten + "段目" : "§7腐っていたのは " + rotten + "段目", 60);
            MetroHouse.sound(p, pays > 0 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.NOTE_BLOCK_DIDGERIDOO.value(), 1F);
            if (p != null && pays > 0) {
                MetroPlay.points(p, l, 3);
            }
        }
        ends = l.getGameTime() + 60;
    }

    private static void close(ServerLevel l, MetroPlan plan) {
        int[] d = plan.mark("wells_desk");
        for (int i = 0; i < ROUND.size(); i++) {
            One o = ROUND.get(i);
            ServerPlayer p = o.who == null ? null : MetroHouse.guest(l, o.who);
            if (p != null && p.distanceToSqr(Vec3.atCenterOf(top(plan, i))) < 40 * 40) {
                p.teleportTo(l, d[1] + .5 + i, d[2], d[3] + .5, p.getYRot(), 0);
                p.fallDistance = 0;
            }
            if (o.man != null) {
                o.man.discard();
            }
            pillar(l, plan, i);
        }
        ROUND.clear();
        stake = 0;
        starts = ends = -1;
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        if (starts < 0) {
            return;
        }
        long now = l.getGameTime();
        if (starts > 0) {
            if (now >= starts || starts - now > WAIT || ROUND.size() == 4) {
                begin(l, plan);
            } else if ((starts - now) % 20 == 0) {
                ROUND.forEach(o -> MetroHouse.bar(MetroHouse.guest(l, o.who), "§6まもなく勝負――あと" + (starts - now) / 20 + "秒　§7" + ROUND.size() + "/4人"));
            }
            return;
        }
        if (ends >= 0) {
            if (now >= ends || ends - now > 200) {
                close(l, plan);
            }
            return;
        }
        for (int i = 0; i < 4; i++) {                                   // each keeps to his own pillar
            One o = ROUND.get(i);
            ServerPlayer p = o.who == null ? null : MetroHouse.guest(l, o.who);
            BlockPos t = top(plan, i);
            if (p != null && !o.fell && (Math.hypot(p.getX() - t.getX() - .5, p.getZ() - t.getZ() - .5) > .55 || p.getY() > t.getY() - o.depth + 1.4)) {
                p.teleportTo(l, t.getX() + .5, t.getY() - o.depth, t.getZ() + .5, java.util.Set.of(), p.getYRot(), p.getXRot());
            }
            if (p == null && o.who != null && !MetroTaboo.trial) {
                o.rests = true;                                         // (gone: he stands where he stood)
            }
        }
        if (now % 10 == 0) {
            for (One o : ROUND) {
                if (o.who != null) {
                    MetroHouse.bar(MetroHouse.guest(l, o.who), o.fell || o.rests ? "§7ほかの人を待っている……" : "§6" + o.depth + "段目　" + (o.go ? "§a降りる" : "§fしゃがめば降りる") + "　§7あと" + Math.max(0, (next - now) / 20 + 1) + "秒　まだ立っている " + ROUND.stream().filter(q -> !q.rests && !q.fell).count() + "人");
                }
            }
        }
        if (now >= next || next - now > 400) {
            beat(l, plan);
            next = now + BEAT;
            if (ROUND.stream().allMatch(o -> o.rests || o.fell)) {
                settle(l, plan);
            }
        }
    }

    static void over() {
        ROUND.forEach(o -> {
            if (o.man != null) {
                o.man.discard();
            }
        });
        ROUND.clear();
        stake = 0;
        starts = ends = -1;
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        UUID id = p.getUUID();
        over();
        for (int i = 0; i < 4; i++) {
            for (int k = 1; k <= 23; k++) {
                if (!l.getBlockState(top(plan, i).below(k)).is(ORE[(k - 1) % 6].getBlock())) {
                    bad.add("well " + i + ", layer " + k + ": " + l.getBlockState(top(plan, i).below(k)));
                    break;
                }
            }
        }
        for (int q = 0; q < 6; q++) {
            MetroChips.add(l, id, 50);
            int had = MetroChips.has(l, id);
            if (!enter(p, l, 50)) {
                bad.add("nobody may enter the wells");
                return bad;
            }
            begin(l, plan);
            int n = 0, want = 3 + q * 3;
            while (ends < 0 && ++n < 60) {
                One me = ROUND.get(0);
                me.go = me.depth < want && !me.rests && !me.fell;
                beat(l, plan);
                if (ROUND.stream().allMatch(o -> o.rests || o.fell)) {
                    settle(l, plan);
                }
            }
            One me = ROUND.get(0);
            int deep = ROUND.stream().filter(o -> !o.fell).mapToInt(o -> o.depth).max().orElse(-1), same = (int) ROUND.stream().filter(o -> !o.fell && o.depth == deep).count(), now = MetroChips.has(l, id);
            int due = had - 50 + (!me.fell && me.depth == deep && deep > 0 ? 160 / same : 0);
            if (n >= 60 || now != due || me.fell != (me.depth == rotten) || ROUND.size() != 4) {
                bad.add("the wells: " + n + " beats, rotten " + rotten + ", at " + me.depth + (me.fell ? " fallen" : "") + ", deepest " + deep + ", has " + now + " due " + due);
            }
            close(l, plan);
            if (!l.getBlockState(top(plan, 0).below(9)).is(ORE[8 % 6].getBlock())) {
                bad.add("the pillar is not set up again");
            }
        }
        return bad;
    }
}
