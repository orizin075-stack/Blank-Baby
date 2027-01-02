package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityTeleportEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import org.joml.Vector3f;

/**
 * (r119, SG-E03 E08 E11) The lamps of the End's citadel are the net its people leap by. In peace a guest lights one with his hand and may go from any he has lit to any other for a pearl; when the alarm is up they turn red and the
 * soldiers come along them, from lamp to lamp, a thread of light before each leap; five blows put one out for three quarters of a minute. From the third alarm on those who do not fight are led away. About the king's palace a lattice lies
 * that tears up every leap that is not its own, until its three pillars are struck down.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
final class MetroBeacons {
    static final String[] NAME = {"南正門", "真珠商業区", "黒曜居住区", "異相工房区", "虚数学府", "練兵区", "虚空港", "王城前・南", "王城前・西", "王城前・東"};
    static final int[][] WHERE = {{20, 930}, {-360, 180}, {-230, 600}, {420, 400}, {-230, -470}, {520, -70}, {740, 140}, {30, 330}, {-330, -40}, {330, 20}};
    private static final String TAG = "oror_metro_beacon_";
    /** From here on the pillars of the lattice: they stand by the last three lamps. */
    private static final int PILLARS = 7;

    private static final Map<Integer, BlockPos> AT = new HashMap<>();
    private static final Map<Integer, List<Entity>> STAND = new HashMap<>();
    private static final Map<Integer, Long> OUT = new HashMap<>();
    private static final Map<Integer, Integer> HITS = new HashMap<>();
    private static final List<Leap> LEAPS = new ArrayList<>();
    private static long next;
    /** (the checks) */
    static int leapt, led, torn;
    static ServerPlayer tester;

    private record Leap(UUID who, Vec3 from, Vec3 to, long when) {
    }

    private MetroBeacons() {
    }

    static BlockPos at(MetroPlan plan, int i) {
        return AT.computeIfAbsent(i, k -> MetroWorks.at(plan, new MetroWorks.Work(Metro.TERMINUS, MetroWorks.Kind.LINES, "灯" + k, WHERE[k][0], WHERE[k][1], "lamp")));
    }

    static boolean lit(ServerLevel l, int i) {
        return OUT.getOrDefault(i, 0L) <= l.getGameTime();
    }

    /** The lattice stands while one of its three lamps does (each put out for five minutes counts). */
    static boolean lattice(ServerLevel l) {
        int down = 0;
        for (int i = PILLARS; i < NAME.length; i++) {
            down += lit(l, i) ? 0 : 1;
        }
        return down < 3;
    }

    private static List<ServerPlayer> here(ServerLevel l) {
        return tester != null ? List.of(tester) : l.players();
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        long now = l.getGameTime();
        leaps(l, now);
        if (now % 20 != 17) {
            return;
        }
        int alarm = MetroLaw.of(l).alarm();
        for (int i = 0; i < NAME.length; i++) {
            BlockPos p = at(plan, i);
            List<Entity> have = STAND.computeIfAbsent(i, k -> new ArrayList<>());
            have.removeIf(Entity::isRemoved);
            boolean near = p != null && l.isLoaded(p) && here(l).stream().anyMatch(q -> q.blockPosition().closerThan(p, 80)), on = lit(l, i);
            String lamp = !on ? "tinted_glass" : alarm > 0 ? "pearlescent_froglight" : "amethyst_block", tag = "lamp:" + lamp;
            if (!near || !have.isEmpty() && !have.get(0).getTags().contains(tag)) {
                have.forEach(Entity::discard);
                have.clear();
            }
            if (!near) {
                continue;
            }
            double x = p.getX() + .5, y = p.getY(), z = p.getZ() + .5;
            if (have.isEmpty()) {
                have.add(MetroTaboo.show(l, MetroTaboo.block("obsidian", -.5F, 0, -.5F, 1, .5F, 1, 1), x, y, z));
                have.get(0).addTag(tag);
                have.add(MetroTaboo.show(l, MetroTaboo.block("crying_obsidian", -.3F, .5F, -.3F, .6F, 3.2F, .6F, 1), x, y, z));
                have.add(MetroTaboo.show(l, MetroTaboo.block(lamp, -.45F, 3.7F, -.45F, .9F, .9F, .9F, 1), x, y, z));
                have.add(MetroTaboo.show(l, MetroTaboo.block("end_rod", -.4F, 4.6F, -.4F, .8F, 1.2F, .8F, 1), x, y, z));
                have.add(MetroTaboo.show(l, MetroTaboo.text((i < PILLARS ? "§d座標灯　" : "§5格子の柱　") + NAME[i], .7F), x, y + 2.5, z));
                Entity hand = MetroTaboo.show(l, "{id:\"minecraft:interaction\",width:1.4f,height:4.6f,response:1b}", x, y, z);
                hand.addTag(TAG + i);
                have.add(hand);
            }
            l.sendParticles(on ? alarm > 0 ? new DustParticleOptions(new Vector3f(1F, .1F, .5F), 1.5F) : ParticleTypes.REVERSE_PORTAL : ParticleTypes.ASH, x, y + 4.2, z, on ? 10 : 24, .5, .5, .5, .02);
        }
        if (alarm > 0 && now >= next) {
            reinforce(l, plan);
        }
        if (alarm > 2) {
            lead(l);
        }
    }

    // ---- by hand

    @SubscribeEvent
    public static void touch(PlayerInteractEvent.EntityInteract e) {
        int i = e.getEntity() instanceof ServerPlayer && e.getHand() == net.minecraft.world.InteractionHand.MAIN_HAND ? of(e.getTarget()) : -1;
        if (i >= 0) {
            open((ServerPlayer) e.getEntity(), ((ServerPlayer) e.getEntity()).serverLevel(), i);
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void struck(AttackEntityEvent e) {
        int i = e.getEntity() instanceof ServerPlayer ? of(e.getTarget()) : -1;
        if (i >= 0) {
            strike((ServerPlayer) e.getEntity(), ((ServerPlayer) e.getEntity()).serverLevel(), i);
            e.setCanceled(true);
        }
    }

    private static int of(Entity t) {
        if (t.getType() == EntityType.INTERACTION) {
            for (String s : t.getTags()) {
                if (s.startsWith(TAG)) {
                    return Integer.parseInt(s.substring(TAG.length()));
                }
            }
        }
        return -1;
    }

    static void open(ServerPlayer p, ServerLevel l, int i) {
        MetroLaw law = MetroLaw.of(l);
        if (!lit(l, i) || law.alarm() > 0 || law.sought(l, p.getUUID())) {
            p.displayClientMessage(Component.literal(lit(l, i) ? "§c警報のあいだ、灯は軍だけのもの" : "§7灯は消えている"), true);
            return;
        }
        CompoundTag f = law.file(p.getUUID());
        int known = f.getInt("Lamps");
        if ((known & 1 << i) == 0) {
            f.putInt("Lamps", known |= 1 << i);
            law.setDirty();
            l.playSound(null, p.blockPosition(), SoundEvents.RESPAWN_ANCHOR_CHARGE, SoundSource.PLAYERS, .9F, 1.4F);
            p.sendSystemMessage(Component.literal("§d座標灯《" + NAME[i] + "》§fに印を刻んだ（" + Integer.bitCount(known) + "/" + NAME.length + "）――刻んだ灯どうしは、真珠1つで行き来できる"));
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int k = 0; k < NAME.length; k++) {
            int to = k;
            boolean can = (known & 1 << k) != 0;
            MetroWorks.chose(q, 2 + k % 5 + k / 5 * 9, new ItemStack(k == i ? Items.AMETHYST_CLUSTER : can ? Items.ENDER_EYE : Items.GRAY_DYE), (can ? "§d" : "§8") + NAME[k], k == i ? "いまいる灯" : can ? "真珠1つで飛ぶ" : "まだ印を刻んでいない", t -> {
                if (to != i && can) {
                    go(t, l, to);
                }
            });
        }
        MetroMenu.open(p, "座標灯《" + NAME[i] + "》", 3, q);
    }

    static boolean go(ServerPlayer t, ServerLevel l, int to) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        BlockPos q = at(plan, to);
        if (q == null || !lit(l, to) || !MetroWorks.pay(t, Metro.TERMINUS, 1)) {
            return false;
        }
        t.closeContainer();
        l.sendParticles(ParticleTypes.REVERSE_PORTAL, t.getX(), t.getY() + 1, t.getZ(), 50, .4, .9, .4, .1);
        if (t == tester) {
            t.setPos(q.getX() + 2.5, q.getY(), q.getZ() + .5);
        } else {
            t.teleportTo(l, q.getX() + 2.5, q.getY(), q.getZ() + .5, t.getYRot(), 0);
        }
        l.playSound(null, q, SoundEvents.PLAYER_TELEPORT, SoundSource.PLAYERS, 1F, 1.1F);
        return true;
    }

    static void strike(ServerPlayer p, ServerLevel l, int i) {
        if (!lit(l, i)) {
            return;
        }
        int n = HITS.merge(i, 1, Integer::sum);
        l.playSound(null, p.blockPosition(), SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.BLOCKS, 1.4F, .7F + n * .1F);
        if (n < 5) {
            p.displayClientMessage(Component.literal("§d灯の核にひび " + "▮".repeat(n) + "▯".repeat(5 - n)), true);
            return;
        }
        HITS.remove(i);
        OUT.put(i, l.getGameTime() + (i < PILLARS ? 900 : 6000));
        l.playSound(null, p.blockPosition(), SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.BLOCKS, 2F, .6F);
        if (!p.isCreative()) {
            MetroLaw.of(l).crime(l, Metro.TERMINUS, p, false);
        }
        p.sendSystemMessage(Component.literal(i < PILLARS ? "§d座標灯《" + NAME[i] + "》が消えた§f――45秒、ここからの増援は来ない" : lattice(l) ? "§5格子の柱が沈黙した§f（5分）" : "§5三本の柱がすべて沈黙し、王城の転移抑止格子が消えた§f"));
    }

    // ---- the soldiers' way

    /** One who stands idle by a lamp comes to the lamp that is nearest to an enemy of the city. */
    private static void reinforce(ServerLevel l, MetroPlan plan) {
        next = l.getGameTime() + 100;
        for (ServerPlayer p : here(l)) {
            if (p.isCreative() && p != tester || p.isSpectator() || !MetroLaw.of(l).sought(l, p.getUUID())) {
                continue;
            }
            int to = -1;
            for (int i = 0; i < NAME.length; i++) {
                BlockPos q = at(plan, i);
                if (q != null && lit(l, i) && q.closerThan(p.blockPosition(), 60) && l.isLoaded(q) && (to < 0 || q.distSqr(p.blockPosition()) < at(plan, to).distSqr(p.blockPosition()))) {
                    to = i;
                }
            }
            if (to < 0) {
                continue;
            }
            Vec3 at = Vec3.atBottomCenterOf(at(plan, to)).add(1.6, 0, 0);
            Mob b = MetroLife.all(l).stream().filter(q -> q.getTags().contains(MetroLife.GUARD) && q.getTarget() == null && q.position().distanceToSqr(at) > 20 * 20).findFirst().orElse(null);
            if (b != null) {
                LEAPS.add(new Leap(b.getUUID(), b.position(), at, l.getGameTime() + 12));
                l.playSound(null, BlockPos.containing(at), SoundEvents.BEACON_POWER_SELECT, SoundSource.HOSTILE, 1.6F, 1.5F);
            }
        }
    }

    private static void leaps(ServerLevel l, long now) {
        LEAPS.removeIf(j -> {
            if (!(l.getEntity(j.who) instanceof Mob b) || !b.isAlive()) {
                return true;
            }
            if (now < j.when) {
                for (int k = 0; k < 16; k++) {                          // (the last stretch of the thread, where it can be seen)
                    l.sendParticles(ParticleTypes.END_ROD, j.to.x, j.to.y + k * .28, j.to.z, 1, 0, 0, 0, 0);
                }
                return false;
            }
            l.sendParticles(ParticleTypes.REVERSE_PORTAL, b.getX(), b.getY() + 1, b.getZ(), 30, .4, .9, .4, .1);
            b.teleportTo(j.to.x, j.to.y, j.to.z);
            b.getNavigation().stop();
            l.playSound(null, b.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, 1.2F, .8F);
            leapt++;
            here(l).stream().filter(p -> MetroLife.foe(b, p) && p.distanceToSqr(b) < 64 * 64).findFirst().ifPresent(b::setTarget);
            return true;
        });
    }

    /** Those who do not fight are led away, a few at a time: a blue line on the ground, then they are gone. */
    private static void lead(ServerLevel l) {
        int n = 0;
        for (Mob b : MetroLife.all(l)) {
            if (b.getTags().contains(MetroLife.GUARD) || b.getTags().contains("oror_metro_raider") || b.getTarget() != null || n++ > 1) {
                continue;
            }
            for (int k = 0; k < 12; k++) {
                l.sendParticles(new DustParticleOptions(new Vector3f(.2F, .5F, 1F), 1.6F), b.getX() + k * .5, b.getY() + .1, b.getZ(), 1, 0, 0, 0, 0);
            }
            l.sendParticles(ParticleTypes.PORTAL, b.getX(), b.getY() + 1, b.getZ(), 40, .4, .9, .4, .3);
            l.playSound(null, b.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.NEUTRAL, .5F, 1.4F);
            b.discard();
            led++;
        }
    }

    // ---- the lattice

    /** Is that place within the palace's bounds (the great isle over the city)? */
    static boolean within(ServerLevel l, double x, double y, double z) {
        if (Metro.at(l) != Metro.TERMINUS || !(l.getChunkSource().getGenerator() instanceof MetroGenerator g)) {
            return false;
        }
        int[] k = g.plan().mark("king");
        return Math.hypot(x - k[0], z - k[2]) < 190 && y > k[1] - 110;
    }

    @SubscribeEvent
    public static void leap(EntityTeleportEvent e) {
        if (!(e instanceof EntityTeleportEvent.EnderPearl || e instanceof EntityTeleportEvent.ChorusFruit) || !(e.getEntity() instanceof LivingEntity b) || !(b.level() instanceof ServerLevel l)
            || !within(l, e.getTargetX(), e.getTargetY(), e.getTargetZ()) || !lattice(l)) {
            return;
        }
        torn++;
        e.setCanceled(true);
        l.sendParticles(ParticleTypes.ELECTRIC_SPARK, e.getTargetX(), e.getTargetY() + 1, e.getTargetZ(), 50, 1, 1, 1, .2);
        l.playSound(null, b.blockPosition(), SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(), SoundSource.PLAYERS, 1F, 1.5F);
        if (b instanceof ServerPlayer p) {
            p.displayClientMessage(Component.literal("§5［転移制限域］§f 王城の格子が転移を引き裂いた――三本の柱を止めるか、歩いて入る"), true);
        }
    }
}
