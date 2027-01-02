package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/**
 * (r121) The bottomless mire: a machine as high as a house. Thirty balls in a minute fall through its pins, over three trays and a field of ice full of holes; the one with the gold rim pays all that has ever been lost in it. As the
 * house keeps it, no ball can come there (the fans blow it off: MireBall); but pins can be bent, balls cast smaller, the current cut, and there is one spot the watch does not see. Whoever finds out how wins what nobody has won. What a turn is worth as the
 * machine stands is told before one pays.
 */
final class MetroMire {
    static final int ENTRY = 500, BALLS = 30, FIRST = 20000, KEEPS = 72000;
    /** Of ten thousand turns (thirty balls each) so many win, by what has been done: 1 pins, 2 small balls, 4 still air, 8 struck from the dark spot. (Counted out with the ball's own physics; the trial counts again.) */
    private static final int[] WINS = {0, 0, 0, 0, 250, 790, 960, 3770, 0, 0, 0, 5, 360, 1320, 1910, 6260};

    private static final class Ball {
        MireBall b;
        Entity e;
    }

    private static final class Turn {
        UUID who;
        long since;
        int shot, lost, knocks;
        final List<Ball> balls = new ArrayList<>();
    }

    private static Turn turn;
    private static long still = -1, shut = -1;
    private static final Random R = new Random();

    private MetroMire() {
    }

    static MetroHouse house(MetroPlan plan) {
        return MetroHouse.of(plan, "mire_desk", 0, 1, 15);
    }

    private static CompoundTag book(ServerLevel l) {
        CompoundTag c = MetroHouse.city(l);
        if (!c.contains("Mire")) {
            CompoundTag n = new CompoundTag();
            n.putInt("Pot", FIRST);
            c.put("Mire", n);
        }
        return c.getCompound("Mire");
    }

    static int pot(ServerLevel l) {
        return book(l).getInt("Pot");
    }

    /** The pins stay bent, the balls small, until somebody wins or the house looks the machine over (three days). */
    static boolean has(ServerLevel l, String what) {
        return book(l).getLong(what) > l.getGameTime();
    }

    static void done(ServerLevel l, String what) {
        book(l).putLong(what, l.getGameTime() + KEEPS);
        MetroHouse.kept(l);
    }

    static boolean fansOff(ServerLevel l) {
        return still > l.getGameTime();
    }

    private static MireBall.Case now(ServerLevel l, int knocks) {
        return new MireBall.Case(has(l, "Pins"), has(l, "Small"), fansOff(l), knocks);
    }

    static double chance(MireBall.Case c) {
        return WINS[(c.pins() ? 1 : 0) + (c.small() ? 2 : 0) + (c.still() ? 4 : 0) + (c.knocks() > 1 ? 8 : 0)] / 100.0;
    }

    static void open(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        MireBall.Case c = now(l, 0);
        MetroWorks.chose(q, 4, new ItemStack(Items.GOLD_BLOCK), "§6沼のたまり金　§e§l" + pot(l) + "枚", "金の縁の穴に一球でも入れば、すべてあなたのもの\nまだ開いたことは " + book(l).getInt("Won") + "回", t -> {
        });
        MetroWorks.chose(q, 11, new ItemStack(Items.LIME_CONCRETE), turn != null ? "§7ほかの人が打っています" : "§a打つ（" + ENTRY + "枚・1分・玉" + BALLS + "個）", "いまの台で、1回に当たる見込み §e" + String.format(Locale.ROOT, "%.1f", chance(c)) + "％\n"
            + (chance(c) == 0 ? "§c――この台は、このままでは決して入りません" : "§6――何かが、いつもと違う"), t -> begin(t, l));
        MetroWorks.chose(q, 13, new ItemStack(Items.SPYGLASS), "§f台を眺める", (has(l, "Pins") ? "§a釘の間が、わずかに開いている" : "釘の間は、玉一つぶんもない") + "\n" + (has(l, "Small") ? "§a玉が、ほんの少し小さい" : "玉は、穴よりわずかに大きく見える") + "\n"
            + (c.still() ? "§a風の音がしない" : "金の穴のまわりから、かすかに風の音がする") + "\n§8床に古いしみがある", t -> {
            });
        MetroWorks.chose(q, 15, new ItemStack(Items.BOOK), "§f決まり", "払った" + ENTRY + "枚のうち" + ENTRY * 7 / 10 + "枚が、たまり金になる\n玉は本当に転がり、落ちたところがそのまま結果になる\n当たりが出るか三日たつと、店が台を直す", t -> {
        });
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, "底なし沼", 3, q);
    }

    static boolean begin(ServerPlayer p, ServerLevel l) {
        if (turn != null) {
            MetroHouse.bar(p, "§7いまは、ほかの人の番です");
            return false;
        }
        if (!MetroChips.stake(p, l, ENTRY)) {
            return false;
        }
        CompoundTag b = book(l);
        b.putInt("Pot", b.getInt("Pot") + ENTRY * 7 / 10);
        b.putInt("Turns", b.getInt("Turns") + 1);
        MetroHouse.kept(l);
        turn = new Turn();
        turn.who = p.getUUID();
        turn.since = l.getGameTime();
        p.closeContainer();
        MetroHouse.title(p, "§6底なし沼", "§7玉" + BALLS + "個、1分", 30);
        MetroHouse.sound(p, SoundEvents.TRIAL_SPAWNER_OPEN_SHUTTER, 1F);
        return true;
    }

    /** Somebody has bent low there: on the old stain, behind the post, nobody of the house sees him strike the case. */
    static void knock(ServerPlayer p, ServerLevel l) {
        MetroPlan plan = MetroHouse.plan(l);
        MetroHouse h = plan == null || turn == null ? null : house(plan);
        if (h == null || p.position().distanceToSqr(h.out(4.5, 1, 15.5)) > 2.2 || !turn.who.equals(p.getUUID())) {
            return;
        }
        if (turn.knocks >= 3) {
            MetroHouse.bar(p, "§7これ以上たたけば、気づかれる");
            return;
        }
        turn.knocks++;
        for (Ball b : turn.balls) {
            b.b.vx -= Math.signum(b.b.x) * .05;
        }
        MetroHouse.sound(l, h.out(0, 2, 10), SoundEvents.ANVIL_LAND, .7F, .6F);
        MetroHouse.bar(p, "§6台が、わずかに傾いた（" + turn.knocks + "/3）");
    }

    /** At the beam that holds the pins, in the room below: with screws as thin as a hair they stand a little apart. */
    static void pins(ServerPlayer p, ServerLevel l) {
        if (has(l, "Pins")) {
            MetroHouse.bar(p, "§7釘はもう、細いねじで留め直してある");
        } else if (MetroDealer.bag(l, p.getUUID(), "Thin") <= 0) {
            MetroHouse.bar(p, "§f釘を留めている梁だ。§7（もっと細いねじがあれば、釘の間が開きそうだ）");
        } else {
            MetroDealer.bag(l, p.getUUID(), "Thin", -1);
            done(l, "Pins");
            MetroHouse.say(p, "§6釘を、髪の毛ほど細いねじで留め直した。§f盤の上の口が、少しだけ広い");
            MetroHouse.sound(p, SoundEvents.SMITHING_TABLE_USE, 1.5F);
            if (l.getRandom().nextInt(4) == 0) {
                MetroDealer.noise(p, l);
            }
        }
    }

    /** The lever in the room below: the fans of the machine stand still for a minute; then the house's own current comes. */
    static void cut(ServerPlayer p, ServerLevel l) {
        long now = l.getGameTime();
        if (shut > now) {
            MetroHouse.bar(p, "§7予備の電源に切り替わっている（あと" + MetroHouse.time(shut - now) + "）");
            return;
        }
        still = now + 1300;
        shut = now + 12000;
        MetroPlan plan = MetroHouse.plan(l);
        MetroHouse h = house(plan);
        Vec3 c = h.out(0, 8, 0);
        for (ServerPlayer o : l.players()) {
            if (o.position().distanceToSqr(c) < 220 * 220) {
                o.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 70, 0, false, false));
                MetroHouse.sound(o, SoundEvents.BEACON_DEACTIVATE, .6F);
                MetroHouse.bar(o, "§7街の灯が、ひと呼吸だけ落ちた……");
            }
        }
        MetroHouse.say(p, "§6送風機が止まった。§f予備の電源が入るまで、1分あまり");
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        if (still > 0 && l.getGameTime() > still) {
            still = -1;
            MetroHouse h = house(plan);
            MetroHouse.sound(l, h.out(0, 5, 0), SoundEvents.BEACON_ACTIVATE, 2F, .7F);
        }
        if (turn == null) {
            return;
        }
        long t = l.getGameTime() - turn.since;
        if (t < 0 || t > 4000) {
            end(l, null);
            return;
        }
        MetroHouse h = house(plan);
        ServerPlayer p = MetroHouse.guest(l, turn.who);
        if (t >= 40 && t % 40 == 0 && turn.shot < BALLS) {
            Ball b = new Ball();
            b.b = new MireBall(R);
            float s = has(l, "Small") ? .42F : .58F;
            Vec3 at = h.out(b.b.x, b.b.y, b.b.z);
            b.e = MetroTaboo.show(l, MetroTaboo.block("iron_block", -s / 2, -s / 2, -s / 2, s, s, s, 2).replace("teleport_duration:20", "teleport_duration:2"), at.x, at.y, at.z);
            turn.balls.add(b);
            turn.shot++;
            MetroHouse.sound(l, at, SoundEvents.DISPENSER_LAUNCH, 1.5F, 1.5F);
        }
        if (t % 2 != 0) {
            return;
        }
        MireBall.Case c = now(l, turn.knocks);
        for (Ball b : List.copyOf(turn.balls)) {
            int was = b.b.stage, is = b.b.step(R, c);
            Vec3 at = h.out(b.b.x, b.b.y, b.b.z);
            if (b.e != null) {
                b.e.setPos(at.x, at.y, at.z);
            }
            if (is == MireBall.GOLD) {
                won(l, h, p);
                return;
            }
            if (is == MireBall.LOST) {
                turn.balls.remove(b);
                turn.lost++;
                if (b.e != null) {
                    b.e.discard();
                }
                MetroHouse.sparks(l, ParticleTypes.SMOKE, at, 4, .1, .01);
                MetroHouse.sound(l, at, SoundEvents.DECORATED_POT_INSERT_FAIL, 1F, was == MireBall.FIELD ? .6F : 1F);
                if (was == MireBall.FIELD && b.b.z > 4 && Math.abs(b.b.x) < 3) {
                    MetroHouse.sound(l, h.out(0, 1, 8), SoundEvents.NOTE_BLOCK_DIDGERIDOO.value(), 2F, .6F);
                    MetroHouse.bar(p, "§c金の穴の、すぐ手前で――");
                }
            } else if (is != was) {
                MetroHouse.sound(l, at, is == MireBall.FIELD ? SoundEvents.NOTE_BLOCK_CHIME.value() : SoundEvents.NOTE_BLOCK_BELL.value(), 2F, .7F + is * .2F);
            } else if (is == MireBall.BOARD && b.b.vy > .05) {
                l.playSound(null, at.x, at.y, at.z, SoundEvents.NOTE_BLOCK_HAT.value(), net.minecraft.sounds.SoundSource.BLOCKS, .6F, 1.7F);
            }
        }
        if (t % 20 == 0 && p != null) {
            long ice = turn.balls.stream().filter(b -> b.b.stage == MireBall.FIELD).count();
            MetroHouse.bar(p, "§6沼　§f残り" + (BALLS - turn.shot) + "球　転がっている " + turn.balls.size() + (ice > 0 ? "　§b氷の上 " + ice : "") + "　§e" + pot(l) + "枚");
        }
        if (turn.shot >= BALLS && turn.balls.isEmpty()) {
            MetroAudit.note(l, turn.who, "MIRE", ENTRY, 0, "すべて沼へ");
            MetroHouse.title(p, "§7沼に呑まれた", "§8たまり金 " + pot(l) + "枚", 40);
            MetroHouse.sound(p, SoundEvents.AMBIENT_UNDERWATER_EXIT, .6F);
            end(l, p);
        }
    }

    private static void won(ServerLevel l, MetroHouse h, ServerPlayer p) {
        CompoundTag b = book(l);
        int pot = b.getInt("Pot");
        UUID id = turn.who;
        MetroChips.won(l, id, pot);
        MetroAudit.note(l, id, "MIRE", ENTRY, pot, "金の穴！");
        b.putInt("Pot", FIRST);
        b.putInt("Won", b.getInt("Won") + 1);
        b.remove("Pins");
        b.remove("Small");
        still = -1;
        CompoundTag f = MetroHouse.file(l, id);
        f.putInt("Mires", f.getInt("Mires") + 1);
        MetroHouse.kept(l);
        end(l, p);
        Vec3 g = h.out(0, 0, 8);
        MetroHouse.sparks(l, ParticleTypes.TOTEM_OF_UNDYING, g.add(0, 1, 0), 240, 1.2, .5);
        for (int i = 0; i < 10; i++) {
            Vec3 a = h.out(-20 + i * 4.4, 40, 30 + i % 3 * 3);
            MetroTaboo.show(l, "{id:\"minecraft:firework_rocket\",Life:0,LifeTime:" + (16 + i * 4) + ",FireworksItem:{id:\"minecraft:firework_rocket\",count:1,components:{\"minecraft:fireworks\":{flight_duration:1b,explosions:[{shape:\"large_ball\",colors:[I;" + (i % 2 == 0 ? "16766720,16777215" : "16711808,65535") + "],has_trail:1b,has_twinkle:1b}]}}}}", a.x, a.y, a.z);
        }
        MetroHouse.sound(l, g, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, 4F, .8F);
        String name = p == null ? "だれか" : p.getGameProfile().getName();
        for (ServerPlayer o : l.players()) {
            MetroHouse.title(o, "§6§l沼、陥落", "§e" + name + "§f が " + pot + "枚をさらった", 80);
        }
        l.getServer().getPlayerList().broadcastSystemMessage(Component.literal("§6§l【底なし沼】§r§e" + name + "§f が金の穴に玉を沈め、§6" + pot + "枚§fのたまり金を手に入れました！"), false);
        if (p != null) {
            MetroWorks.give(p, MetroMenu.icon(new ItemStack(Items.HEAVY_CORE), "§6沼の主の玉", "底なし沼を破った者だけが持つ", "「入らない台など、ない」"));
            MetroPlay.points(p, l, 6);
        }
    }

    private static void end(ServerLevel l, ServerPlayer p) {
        turn.balls.forEach(b -> {
            if (b.e != null) {
                b.e.discard();
            }
        });
        turn = null;
    }

    static void over() {
        turn = null;
        still = shut = -1;
    }

    // ---- the checks

    /** A whole turn with the machine as the house keeps it, and one with all four things done; what is wrong with them. */
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        for (int i = 0; i < 16; i++) {
            long[] q = MireBall.odds(121 + i, 30000, new MireBall.Case((i & 1) > 0, (i & 2) > 0, (i & 4) > 0, (i & 8) > 0 ? 3 : 0));
            double runs = 100 * (1 - Math.pow(1 - q[0] / 1e6, BALLS));
            if (Math.abs(runs - WINS[i] / 100.0) > 2 + WINS[i] / 1000.0 || q[1] > 950) {
                bad.add("the mire " + i + ": " + runs + " of a hundred turns, told " + WINS[i] / 100.0);
            }
        }
        MetroHouse h = house(plan);
        BlockPos gold = h.block(0, -2, 7), stain = h.block(4, 0, 15), lever = h.block(-15, -7, -21), door = h.block(-23, 1, -1);
        if (!l.getBlockState(gold).is(net.minecraft.world.level.block.Blocks.GOLD_BLOCK) || !l.getBlockState(stain).is(net.minecraft.world.level.block.Blocks.BROWN_CONCRETE) || !l.getBlockState(lever).is(net.minecraft.world.level.block.Blocks.LEVER) || !l.getBlockState(door).is(net.minecraft.world.level.block.Blocks.IRON_DOOR)) {
            bad.add("the mire is not where it should be: " + l.getBlockState(gold) + ", " + l.getBlockState(stain) + ", " + l.getBlockState(lever) + ", " + l.getBlockState(door));
        }
        over();
        for (int k = 0; k < 2; k++) {
            int had = MetroChips.has(l, p.getUUID()), pot = pot(l);
            if (k == 1) {
                done(l, "Pins");
                done(l, "Small");
            }
            MetroChips.add(l, p.getUUID(), ENTRY);
            if (!begin(p, l) || pot(l) != pot + ENTRY * 7 / 10) {
                bad.add("the mire does not begin");
                break;
            }
            Turn t = turn;
            t.knocks = k * 3;
            still = k == 0 ? -1 : l.getGameTime() + 10000;
            long real = l.getGameTime();
            int n = 0;
            for (int i = 1; i < 3900 && turn == t; i++) {
                t.since = real - i;
                tick(l, plan);
                n = Math.max(n, t.balls.size());
            }
            int now = MetroChips.has(l, p.getUUID());
            boolean won = now > had;
            if (turn != null || t.shot < (won ? 1 : BALLS) || t.balls.stream().anyMatch(b -> !b.e.isRemoved()) || k == 0 && won || won && (now != had + pot + ENTRY * 7 / 10 || pot(l) != FIRST || has(l, "Pins")) || n > 12) {
                bad.add("the mire, turn " + k + ": shot " + t.shot + ", had " + had + ", has " + now + ", pot " + pot + " -> " + pot(l) + ", at once " + n);
            }
        }
        over();
        book(l).remove("Pins");
        book(l).remove("Small");
        return bad;
    }
}
