package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.IntUnaryOperator;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

/**
 * (r121, the user: "村人とかのNPCも賭博に参加してるように") The folk play too. Where somebody walks through a hall, a dozen of them sit at the machines and about the tables: each has a purse of his own, lays out of it, and wins or loses by the same wheels and the same dice as everybody;
 * glad or not, he shows it; with nothing left he goes home. Ten of them are regulars, whom one meets again, and who stand in the list of the rich. They sit: none of them thinks or walks, so that a hall full of them is lighter than a street.
 */
final class MetroGuests {
    private static final int EACH = 12, FAR = 26, ALL = 36;
    static final String[] REGULAR = {"タエさん", "大工のトメ", "夜更かしのリン", "蝶ネクタイのロク", "パン屋のゴンザ", "片眼鏡のサキ", "眠らないハル", "二度寝のケン", "赤帽子のミツ", "ささやきのヨネ"};

    private static final class Guest {
        Mob m;
        BlockPos seat, at;
        MetroTables.Table table;
        Direction looks;
        int purse, stake, spot, regular = -1;
        long next, leaves;
        int[] fell;
        long since = -1;
        List<Entity> reels = List.of();
        Entity laid;
    }

    /** stands: there is no stool, he plays on his feet. */
    private record Place(BlockPos seat, Direction looks, BlockPos at, MetroTables.Table table, boolean stands) {
    }

    private static final List<Guest> IN = new ArrayList<>();
    private static final Map<UUID, BlockPos> SEEN = new HashMap<>();
    private static final Map<UUID, List<Place>> FREE = new HashMap<>();
    private static final Map<BlockPos, Long> ROUND = new HashMap<>();

    private MetroGuests() {
    }

    // ---- where one can sit

    /** Every stool before a machine and about a table, as far as one sees in a hall. */
    private static List<Place> places(ServerLevel l, MetroPlan plan, BlockPos p) {
        List<Place> a = new ArrayList<>();
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int x = -FAR; x <= FAR; x++) {
            for (int z = -FAR; z <= FAR; z++) {
                if (!l.hasChunk(p.getX() + x >> 4, p.getZ() + z >> 4)) {
                    continue;
                }
                for (int y = -2; y <= 3; y++) {
                    BlockState s = l.getBlockState(q.set(p.getX() + x, p.getY() + y, p.getZ() + z));
                    if (s.is(Blocks.OBSERVER) || s.is(Blocks.DISPENSER)) {
                        Direction f = s.getValue(BlockStateProperties.FACING);
                        BlockPos seat = q.below().relative(f);
                        if (f.getAxis().isHorizontal() && MetroPlay.machine(l, q)) {
                            boolean stool = l.getBlockState(seat).getBlock() instanceof StairBlock;
                            if (stool || stands(l, seat)) {
                                a.add(new Place(seat, f.getOpposite(), q.immutable(), null, !stool));
                            }
                        }
                    }
                }
            }
        }
        for (MetroTables.Table t : MetroTables.near(plan, p, FAR)) {
            int had = a.size();
            for (int x = -5; x <= 5; x++) {
                for (int z = -5; z <= 5; z++) {
                    BlockPos seat = t.at().offset(x, -1, z);
                    BlockState s = l.getBlockState(seat);
                    if (s.getBlock() instanceof StairBlock && l.getBlockState(seat.above()).isAir()) {
                        Direction f = s.getValue(StairBlock.FACING).getOpposite();
                        int dx = -x, dz = -z;                           // (he must look at it)
                        if (f.getStepX() * dx + f.getStepZ() * dz > 1) {
                            a.add(new Place(seat, f, null, t, false));
                        }
                    }
                }
            }
            boolean stools = a.size() > had;
            for (Direction f : Direction.Plane.HORIZONTAL) {            // (in the tower there are no stools: they stand about it)
                for (int k = 2; k <= 4 && !stools; k++) {
                    BlockPos seat = t.at().relative(f, k).below();
                    if (stands(l, seat) && !l.getBlockState(seat.relative(f.getOpposite())).getCollisionShape(l, seat.relative(f.getOpposite())).isEmpty()) {
                        a.add(new Place(seat, f.getOpposite(), null, t, true));
                        break;
                    }
                }
            }
        }
        return a;
    }

    /** Free floor for one on his feet (a carpet does not mind). */
    private static boolean stands(ServerLevel l, BlockPos q) {
        return l.getBlockState(q).getCollisionShape(l, q).max(Direction.Axis.Y) < .1 && l.getBlockState(q.above()).getCollisionShape(l, q.above()).isEmpty() && l.getBlockState(q.below()).isFaceSturdy(l, q.below(), Direction.UP);
    }

    private static Guest sits(ServerLevel l, MetroPlan plan, Place p) {
        Mob m = MetroLife.folk(l, Metro.JACKPOT, plan, p.seat);
        if (!(m instanceof Villager v) || v.isBaby()) {
            if (m != null) {
                m.discard();
            }
            return null;
        }
        RandomSource r = l.getRandom();
        Guest g = new Guest();
        g.m = m;
        g.seat = p.seat;
        g.at = p.at;
        g.table = p.table;
        g.looks = p.looks;
        g.purse = 300 + r.nextInt(1500);
        int k = r.nextInt(REGULAR.length);
        if (r.nextInt(3) == 0 && IN.stream().noneMatch(q -> q.regular == k) && regular(l, k) > 50) {
            g.regular = k;
            g.purse = regular(l, k);
            m.setCustomName(Component.literal(REGULAR[k]));
            m.setCustomNameVisible(true);
        }
        g.next = l.getGameTime() + 20 + r.nextInt(120);
        g.leaves = l.getGameTime() + 2400 + r.nextInt(4800);
        m.setNoAi(true);
        m.setNoGravity(true);
        float yaw = p.looks.toYRot();
        Vec3 c = Vec3.atBottomCenterOf(p.seat);
        m.moveTo(c.x + p.looks.getStepX() * .08, c.y + (p.stands ? Math.max(0, l.getBlockState(p.seat).getCollisionShape(l, p.seat).max(Direction.Axis.Y)) : -.22), c.z + p.looks.getStepZ() * .08, yaw, 0);
        m.setYBodyRot(yaw);
        m.setYHeadRot(yaw);
        IN.add(g);
        return g;
    }

    /** He gets up: a step back from his stool, and walks on as anybody in the street. */
    private static void up(ServerLevel l, Guest g, boolean walks) {
        clear(g);
        if (g.regular >= 0) {
            regular(l, g.regular, g.purse);
        }
        if (g.m.isRemoved()) {
            return;
        }
        BlockPos to = g.seat.relative(g.looks.getOpposite());
        if (!walks || !l.getBlockState(to).getCollisionShape(l, to).isEmpty()) {
            g.m.discard();
            return;
        }
        g.m.setNoGravity(false);
        g.m.setNoAi(false);
        g.m.moveTo(to.getX() + .5, to.getY(), to.getZ() + .5, g.looks.getOpposite().toYRot(), 0);
    }

    private static void clear(Guest g) {
        g.reels.forEach(Entity::discard);
        g.reels = List.of();
        if (g.laid != null) {
            g.laid.discard();
            g.laid = null;
        }
        g.since = -1;
    }

    /** One of the folk sits at that machine: he makes room. */
    static boolean rises(ServerLevel l, BlockPos at) {
        for (Guest g : IN) {
            if (at.equals(g.at)) {
                up(l, g, true);
                IN.remove(g);
                return true;
            }
        }
        return false;
    }

    /** Who plays there; null nobody of them. */
    static String at(BlockPos at) {
        for (Guest g : IN) {
            if (at.equals(g.at)) {
                return g.regular >= 0 ? "常連の" + REGULAR[g.regular] : "街の人";
            }
        }
        return null;
    }

    // ---- the regulars, and what they have

    static int regular(ServerLevel l, int k) {
        CompoundTag c = MetroHouse.city(l);
        int[] a = c.getIntArray("Regulars");
        if (a.length != REGULAR.length) {
            a = new int[REGULAR.length];
            RandomSource r = RandomSource.create(121);
            for (int i = 0; i < a.length; i++) {
                a[i] = (int) (400 * Math.pow(1.75, i) * (.8 + r.nextDouble() * .5));
            }
            c.putIntArray("Regulars", a);
            MetroHouse.kept(l);
        }
        return a[k];
    }

    private static void regular(ServerLevel l, int k, int has) {
        regular(l, k);
        int[] a = MetroHouse.city(l).getIntArray("Regulars").clone();
        a[k] = Math.clamp(has, 0, 2_000_000);
        MetroHouse.city(l).putIntArray("Regulars", a);
        MetroHouse.kept(l);
    }

    /** They play while nobody looks, too: every ten minutes a little more or less; who has nothing has been at the screw works. */
    private static void nights(ServerLevel l) {
        CompoundTag c = MetroHouse.city(l);
        int s = MetroHouse.shift(l);
        if (c.getInt("RegularAt") == s) {
            return;
        }
        c.putInt("RegularAt", s);
        RandomSource r = l.getRandom();
        for (int k = 0; k < REGULAR.length; k++) {
            int n = k;
            if (IN.stream().noneMatch(g -> g.regular == n)) {
                int has = regular(l, k);
                regular(l, k, has < 60 ? 400 + r.nextInt(400) : (int) (has * (.94 + r.nextGaussian() * .12) + r.nextInt(120)));
            }
        }
    }

    // ---- they play

    private static void glad(ServerLevel l, Guest g, int won) {
        RandomSource r = l.getRandom();
        Vec3 h = g.m.position().add(0, 1.9, 0);
        g.purse += won;
        boolean more = won > g.stake;
        if (more) {
            l.sendParticles(ParticleTypes.HAPPY_VILLAGER, h.x, h.y, h.z, won >= g.stake * 8 ? 14 : 5, .3, .2, .3, 0);
            l.playSound(null, g.seat, won >= g.stake * 8 ? SoundEvents.VILLAGER_CELEBRATE : SoundEvents.VILLAGER_YES, SoundSource.NEUTRAL, .6F, .9F + r.nextFloat() * .25F);
            if (g.at != null) {
                MetroCoin.spill(l, Vec3.atCenterOf(g.at).add(-g.looks.getStepX() * .7, .2, -g.looks.getStepZ() * .7), won);
            }
        } else if (won == 0 && g.m instanceof Villager v) {
            v.setUnhappyCounter(24);                                    // (he shakes his head)
            if (r.nextInt(5) == 0) {
                l.playSound(null, g.seat, SoundEvents.VILLAGER_NO, SoundSource.NEUTRAL, .4F, .9F + r.nextFloat() * .2F);
            }
        }
        if (won >= g.stake * 50) {                                      // the whole row looks round
            l.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, h.x, h.y, h.z, 40, .4, .5, .4, .2);
            l.playSound(null, g.seat, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.NEUTRAL, .7F, 1.2F);
            for (Guest o : IN) {
                if (o != g && o.m.distanceToSqr(g.m) < 100) {
                    o.m.setYHeadRot((float) Math.toDegrees(Math.atan2(g.m.getZ() - o.m.getZ(), g.m.getX() - o.m.getX())) - 90);
                }
            }
        }
    }

    private static boolean plays(ServerLevel l, Guest g, long now) {
        RandomSource r = l.getRandom();
        if (g.at != null) {
            if (g.since < 0) {
                if (now < g.next) {
                    return true;
                }
                g.stake = Math.min(MetroMachines.coin(l, g.at), 250);
                if (g.purse < g.stake) {
                    return false;
                }
                g.purse -= g.stake;
                g.since = now;
                g.fell = new int[] {MetroPlay.turn(r), MetroPlay.turn(r), MetroPlay.turn(r)};
                g.m.setYHeadRot(g.looks.toYRot());
                if (l.getBlockState(g.at).is(Blocks.OBSERVER) && l.players().stream().anyMatch(p -> p.distanceToSqr(g.m) < 11 * 11) && IN.stream().filter(o -> !o.reels.isEmpty()).count() < 5) {
                    g.reels = MetroMachines.signs(l, g.at, g.looks.getOpposite());
                }
                return true;
            }
            int t = (int) (now - g.since);
            if (t % 3 == 0 && t <= 30) {
                for (int i = 0; i < g.reels.size(); i++) {
                    int stop = 12 + i * 9;
                    if (t <= stop) {
                        MetroMachines.sign(g.reels.get(i), t == stop ? g.fell[i] : (t / 3 * 2 + i * 3) % 5);
                    }
                }
            }
            if (t == 32) {
                glad(l, g, MetroPlay.machine(g.fell) * g.stake);
            }
            if (t >= 56 || t < 0) {
                clear(g);
                g.next = now + 30 + r.nextInt(110);
                if (r.nextInt(3) == 0) {                                // (a look at what the others do)
                    g.m.setYHeadRot(g.looks.toYRot() + (r.nextBoolean() ? 1 : -1) * (20 + r.nextInt(50)));
                }
            }
            return true;
        }
        Long round = ROUND.get(g.table.at());
        if (round == null) {
            ROUND.put(g.table.at(), now + 40 + r.nextInt(160));
        } else if (now >= round && g.since < 0) {
            List<Guest> all = IN.stream().filter(o -> g.table.equals(o.table)).toList();
            ROUND.put(g.table.at(), now + 220 + r.nextInt(160));
            if (!MetroTables.folk(l, g.table, g.looks.getOpposite(), 50 * all.size())) {
                return true;
            }
            int n = g.table.kind().game == null ? 1 : g.table.kind().game.spots.length;
            for (Guest o : all) {
                o.stake = Math.min(o.purse, new int[] {10, 20, 50, 50, 100, 250}[r.nextInt(6)]);
                o.purse -= o.stake;
                o.spot = r.nextInt(n);
                o.since = now;
                o.m.setYHeadRot(o.looks.toYRot());
                Vec3 c = Vec3.atBottomCenterOf(o.seat).add(o.looks.getStepX() * 1.25, 1.12, o.looks.getStepZ() * 1.25);
                o.laid = MetroTaboo.show(l, MetroTaboo.block(o.stake >= 100 ? "black_concrete" : o.stake >= 50 ? "blue_concrete" : "red_concrete", -.13F, 0, -.13F, .26F, .05F + .02F * Math.min(8, o.stake / 20), .26F, .6F), c.x, c.y, c.z);
            }
        }
        return g.purse > 0 || g.since >= 0;
    }

    /** A round of theirs has fallen: each gets what lay on his field. */
    static void fell(ServerLevel l, MetroTables.Table t, IntUnaryOperator back) {
        for (Guest g : IN) {
            if (t.equals(g.table) && g.since >= 0) {
                glad(l, g, (int) ((long) g.stake * back.applyAsInt(g.spot) / 100));
                clear(g);
            }
        }
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        long now = l.getGameTime();
        if (!IN.isEmpty()) {
            for (Guest g : List.copyOf(IN)) {
                boolean far = now % 40 == 7 && l.players().stream().noneMatch(p -> p.distanceToSqr(g.m) < 46 * 46), goes = now > g.leaves && g.since < 0 || g.since >= 0 && now - g.since > 400;
                if (g.m.isRemoved() || !g.m.isAlive() || far || goes || !plays(l, g, now)) {
                    IN.remove(g);
                    up(l, g, !far);
                }
            }
        }
        if (now % 600 == 11) {
            nights(l);
            ROUND.values().removeIf(t -> t < now - 1200);
        }
        if (now % 40 != 21) {
            return;
        }
        SEEN.keySet().removeIf(id -> MetroHouse.guest(l, id) == null);
        FREE.keySet().retainAll(SEEN.keySet());
        for (ServerPlayer p : l.players()) {
            if (!p.isSpectator()) {
                fill(l, plan, p.getUUID(), p.blockPosition());
            }
        }
    }

    /** About him, two or three more of them sit down, till the hall is as full as it should be. */
    private static void fill(ServerLevel l, MetroPlan plan, UUID id, BlockPos p) {
        BlockPos was = SEEN.get(id);
        if (was == null || was.distSqr(p) > 64) {
            SEEN.put(id, p);
            FREE.put(id, places(l, plan, p));
        }
        List<Place> free = FREE.get(id);
        if (free.isEmpty() || IN.size() >= ALL) {
            return;
        }
        long here = IN.stream().filter(g -> g.seat.distSqr(p) < FAR * FAR).count();
        int want = (int) Math.min(EACH, free.size() / 3) - (int) here;
        RandomSource r = l.getRandom();
        for (int i = 0; i < 12 && want > 0; i++) {
            Place q = free.get(r.nextInt(free.size()));
            double d = q.seat.distSqr(p);
            if (d < 25 || d > FAR * FAR || IN.stream().anyMatch(g -> g.seat.equals(q.seat)) || l.getBlockState(q.seat.above()).isSolid()) {
                continue;
            }
            if (q.table != null && IN.stream().filter(g -> q.table.equals(g.table)).count() >= 3) {
                continue;
            }
            want -= sits(l, plan, q) != null ? 1 : 0;
        }
    }

    static int seated() {
        return IN.size();
    }

    static void over() {
        IN.forEach(g -> {
            clear(g);
            g.m.discard();
        });
        IN.clear();
        SEEN.clear();
        FREE.clear();
        ROUND.clear();
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        over();
        StringBuilder told = new StringBuilder();
        int reels = 0;
        for (Map.Entry<MetroTables.Kind, MetroTables.Table> e : MetroTables.samples(plan).entrySet()) {
            MetroTables.Table t = e.getValue();
            l.getChunk(t.at());
            List<Place> all = places(l, plan, t.at()).stream().filter(q -> t.equals(q.table)).toList();
            if (all.isEmpty()) {
                bad.add("nobody can sit at the table of " + e.getKey() + " at " + t.at().toShortString());
                continue;
            }
            Guest g = null;
            for (int i = 0; i < 20 && g == null; i++) {
                g = sits(l, plan, all.get(0));
            }
            if (g == null) {
                bad.add("nobody sits down at " + e.getKey());
                continue;
            }
            g.purse = 1000;
            g.regular = -1;
            ROUND.put(t.at(), 0L);
            plays(l, g, l.getGameTime());
            int laid = g.stake, left = g.purse;
            MetroTables.folkThrough(t);
            told.append(e.getKey()).append(' ').append(g.purse - 1000).append(' ');
            if (laid <= 0 || left != 1000 - laid || g.since >= 0 || g.laid != null || g.purse < left) {
                bad.add("the folk at " + e.getKey() + ": laid " + laid + ", left " + left + ", has " + g.purse + ", since " + g.since);
            }
            IN.remove(g);
            up(l, g, false);
        }
        if (MetroTables.shown() != 0) {
            bad.add("the folk leave things on the tables: " + MetroTables.shown());
        }
        BlockPos hall = new BlockPos(150, 98, 720);                     // (the floor of the emerald house)
        for (int x = -2; x <= 2; x++) {
            for (int z = -2; z <= 2; z++) {
                l.getChunk((hall.getX() >> 4) + x, (hall.getZ() >> 4) + z);
            }
        }
        List<Place> there = places(l, plan, hall), m = there.stream().filter(q -> q.at != null && l.getBlockState(q.at).is(Blocks.OBSERVER)).toList();
        told.append("places ").append(there.size()).append(" on stools ").append(there.stream().filter(q -> !q.stands).count()).append(' ');
        if (m.size() < 12 || there.stream().filter(q -> q.table != null && !q.stands).count() < 6) {
            bad.add("in the emerald house there are " + m.size() + " machines to sit at, of " + there.size() + " places");
        } else {
            Guest g = null;
            for (int i = 0; i < 20 && g == null; i++) {
                g = sits(l, plan, m.get(0));
            }
            if (g != null) {
                g.purse = 100000;
                long now = l.getGameTime();
                int n = 0;
                for (int k = 0; k < 40; k++) {
                    g.next = 0;
                    for (int i = 0; i <= 60; i++) {
                        plays(l, g, now + i);
                    }
                    n++;
                }
                if (g.purse == 100000 || g.since >= 0) {
                    bad.add("one of the folk turns the reels forty times and has " + g.purse);
                }
                told.append("reels ").append(g.purse - 100000);
                if (at(g.at) == null || !rises(l, g.at) || at(g.at) != null) {
                    bad.add("he does not rise for a guest");
                }
                g.m.discard();
            }
        }
        int before = regular(l, 3);
        regular(l, 3, before + 77);
        if (regular(l, 3) != before + 77 || regular(l, 9) < 100) {
            bad.add("the regulars: " + before + " -> " + regular(l, 3) + ", the last has " + regular(l, 9));
        }
        regular(l, 3, before);
        org.slf4j.LoggerFactory.getLogger("OROR Metro").info("METRO-GUESTS {} stools at machines {}", told, m.size());
        over();
        return bad;
    }
}
