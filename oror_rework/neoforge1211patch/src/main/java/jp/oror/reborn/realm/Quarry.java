package jp.oror.reborn.realm;

import java.util.Comparator;
import java.util.List;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FallingBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * (r117, the user: "大体のアイテムを採掘生産できるように") The quarry: a shaft of nine by nine under a head-frame (tools/mc/factory.py), and in it a rig of casings with drills beneath, on four chains. While somebody turns the winch it goes down, a layer
 * at a time, and what was really there comes up: stone, gravel, clay, coal, and every ore any mod has laid in that ground. The walls are lined where water, sand or a cave would come in, and lamps let into them. It stops above the
 * bedrock, and where somebody has built or hidden something; then another is opened elsewhere. What comes up lies ready for the works (Factory).
 */
final class Quarry {
    static final String PLAN = "quarry";
    private static final int EVERY = 5, HALF = 4, STROKES = 9, MOST = 4096;
    private Lot lot;
    private BlockPos mid, winch;
    private int seen = -1, part;
    private long mustered, wait;
    Crew.Hand hand;
    /** For the checks. */
    static int layers, blocks;

    static boolean wants(Realm r, long now) {
        return r.stage() >= 4 && r.has("workshop") && !Land.keepGround(r) && now >= r.nextPit && r.pitTries < 8 && Workshop.present() && r.lots.stream().noneMatch(o -> o.plan.equals(PLAN) && o.aux >= 0)
            && r.lots.stream().filter(o -> o.plan.equals(PLAN)).count() < 4;
    }

    static Lot place(ServerLevel l, Realm r, Plan p, int miss) {
        return Land.find(l, r, PLAN, p, r.half + 12 + Math.min(p.w, p.d) / 2, r.half + 60 + 12 * Mth.clamp(miss - 3, 0, 4), 4 + 3 * Math.min(miss, 4));
    }

    boolean has(Mob m) {
        return hand != null && hand.mob == m;
    }

    void climb() {
        if (hand != null) {
            Crew.climb(hand);
        }
    }

    void disband() {
        if (hand != null) {
            Crew.bare(hand.mob);
            hand = null;
        }
    }

    private void survey(ServerLevel l, Realm r) {
        lot = null;
        mid = winch = null;
        for (Lot o : r.lots) {
            if (o.done && o.plan.equals(PLAN) && o.aux >= 0) {
                lot = o;
            }
        }
        Plan p = lot == null ? null : Plan.of(l, r, PLAN);
        if (p == null || !Rampart.fits(p, lot)) {
            lot = null;
            return;
        }
        double x = 0, z = 0;
        int n = 0;
        for (Plan.Part q : p.parts) {
            String id = Workshop.id(q.state());
            BlockPos at = p.at(q, lot.turn, lot.x, lot.y, lot.z);
            if (id.equals("create:large_cogwheel")) {                    // the two over the shaft: its middle lies between them
                x += at.getX();
                z += at.getZ();
                n++;
            } else if (id.equals("create:hand_crank")) {
                winch = at;
            }
        }
        mid = n == 0 ? null : new BlockPos((int) Math.round(x / n), lot.y, (int) Math.round(z / n));
    }

    void tick(ServerLevel l, Realm r, long now) {
        int n = (int) r.lots.stream().filter(o -> o.done && o.plan.equals(PLAN)).count();
        if (n != seen) {
            disband();
            survey(l, r);
            seen = n;
            part = 0;
            if (lot != null && mid != null && lot.aux == 0) {
                rig(l, 0, true);
            }
        }
        if (lot == null || mid == null || winch == null || lot.aux < 0 || !l.isPositionEntityTicking(mid)) {
            disband();
            return;
        }
        boolean hours = r.dark || l.isDay();
        if (now - mustered >= 40 || !hours) {
            mustered = now;
            if (hand != null && (!hours || !Crew.fit(hand.mob, r))) {
                disband();
            }
            if (hand == null && hours && r.head >= 6) {
                List<Mob> people = Realms.get(l).people(l, r);
                people.removeIf(m -> !Crew.fit(m, r) || Factory.busy(r, m));
                Mob m = people.stream().min(Comparator.comparingDouble(q -> q.distanceToSqr(winch.getX(), winch.getY(), winch.getZ()))).orElse(null);
                hand = m == null ? null : new Crew.Hand(m);
            }
        }
        if (hand == null || now < wait) {
            return;
        }
        BlockPos foot = foot(l);
        if (!Crew.there(hand.mob, foot, 2.2)) {
            Crew.walk(hand, foot);
            if (hand.lost > 600) {
                disband();
                mustered = now + 600;
            }
            return;
        }
        hand.lost = 0;
        hand.mob.getNavigation().stop();
        hand.mob.getLookControl().setLookAt(winch.getX() + .5, winch.getY() + .5, winch.getZ() + .5);
        Workshop.crank(l, winch, false);
        if (now % 10 < EVERY) {
            hand.mob.swing(net.minecraft.world.InteractionHand.MAIN_HAND, true);
        }
        if (now % 25 < EVERY) {
            stroke(l, r, now);
        }
    }

    private BlockPos foot(ServerLevel l) {
        BlockPos on = new BlockPos(winch.getX(), lot.y + 1, winch.getZ()), best = on;
        double least = -1;
        for (BlockPos q : BlockPos.betweenClosed(on.offset(-2, 0, -2), on.offset(2, 0, 2))) {
            double far = q.distSqr(mid) - 3 * q.distSqr(on);             // (on the outer side of it, not at the edge)
            if (q.distSqr(on) > 0 && Keeper.free(l, q) && (least == -1 || far > least)) {
                least = far;
                best = q.immutable();
            }
        }
        return best;
    }

    /** Where the rig's casings lie after so many layers. */
    private int top(int dug) {
        return lot.y + 2 - dug;
    }

    /** One ninth of a layer; after the last the rig goes down by one. */
    void stroke(ServerLevel l, Realm r, long now) {
        int y = top(lot.aux) - 2;
        if (y <= l.getMinBuildHeight() + 6) {
            end(l, r, now, "the bottom");
            return;
        }
        if (part == 0 && !clear(l, y)) {
            end(l, r, now, "something stands there");
            return;
        }
        ItemStack pick = new ItemStack(Items.DIAMOND_PICKAXE);
        int z = mid.getZ() - HALF + part;
        BlockState last = Blocks.STONE.defaultBlockState();
        for (int x = mid.getX() - HALF; x <= mid.getX() + HALF; x++) {
            BlockPos at = new BlockPos(x, y, z);
            BlockState s = l.getBlockState(at);
            if (s.isAir()) {
                continue;
            }
            if (s.getFluidState().isEmpty()) {
                last = s;
                for (ItemStack d : Block.getDrops(s, l, at, null, null, pick)) {
                    r.pile.merge(d.getItem(), d.getCount(), (a, b) -> Math.min(MOST, a + b));
                }
                blocks++;
            }
            l.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS);
        }
        l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, last), mid.getX() + .5, y + 1, z + .5, 24, 3, .3, .4, 0);
        l.playSound(null, mid.getX(), y, mid.getZ(), last.getSoundType().getBreakSound(), SoundSource.BLOCKS, 1.4F, .7F);
        if (++part < STROKES) {
            return;
        }
        part = 0;
        line(l, y);
        rig(l, lot.aux, false);
        lot.aux++;
        rig(l, lot.aux, true);
        layers++;
        r.store += 2;
        l.playSound(null, mid, SoundEvents.CHAIN_PLACE, SoundSource.BLOCKS, 1.2F, .7F);
        Realms.get(l).setDirty();
    }

    /** Nothing of anybody's in the layer: no chest, no spawner, nothing that cannot be broken. */
    private boolean clear(ServerLevel l, int y) {
        for (BlockPos q : BlockPos.betweenClosed(mid.getX() - HALF, y, mid.getZ() - HALF, mid.getX() + HALF, y, mid.getZ() + HALF)) {
            BlockState s = l.getBlockState(q);
            if (s.hasBlockEntity() || s.getDestroySpeed(l, q) < 0) {
                return false;
            }
        }
        return true;
    }

    /** The wall about that layer: stone where there was none or where it would run in; every ninth a lamp on each side. */
    private void line(ServerLevel l, int y) {
        int o = HALF + 1;
        for (int a = -o; a <= o; a++) {
            for (int k = 0; k < 4; k++) {
                BlockPos at = new BlockPos(mid.getX() + (k < 2 ? a : k == 2 ? o : -o), y, mid.getZ() + (k < 2 ? k == 0 ? o : -o : a));
                BlockState s = l.getBlockState(at);
                boolean lamp = a == 0 && lot.aux % 9 == 6;
                if (lamp && !s.hasBlockEntity() && s.getDestroySpeed(l, at) >= 0) {
                    l.setBlock(at, Blocks.PEARLESCENT_FROGLIGHT.defaultBlockState(), Block.UPDATE_CLIENTS);
                } else if (!s.getFluidState().isEmpty() || s.getBlock() instanceof FallingBlock || s.isAir() || s.canBeReplaced()) {
                    l.setBlock(at, (y < 0 ? Blocks.COBBLED_DEEPSLATE : Blocks.COBBLESTONE).defaultBlockState(), Block.UPDATE_CLIENTS);
                }
            }
        }
    }

    private static BlockState create(String path) {
        return BuiltInRegistries.BLOCK.get(ResourceLocation.fromNamespaceAndPath("create", path)).defaultBlockState();
    }

    /** The rig as it stands after so many layers: a cross and a rim of casing, thirteen drills under it, four chains up to the crown. */
    private void rig(ServerLevel l, int dug, boolean there) {
        BlockState air = Blocks.AIR.defaultBlockState(), rim = create("brass_casing"), bar = create("andesite_casing"), drill = create("mechanical_drill");
        for (var p : drill.getProperties()) {
            if (p.getName().equals("facing") && p instanceof net.minecraft.world.level.block.state.properties.DirectionProperty f) {
                drill = drill.setValue(f, net.minecraft.core.Direction.DOWN);
            }
        }
        int y = top(dug), flags = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;
        for (int a = -HALF; a <= HALF; a++) {
            for (int b = -HALF; b <= HALF; b++) {
                boolean e = Math.max(Math.abs(a), Math.abs(b)) == HALF, beam = e || a == 0 || b == 0;
                BlockPos at = new BlockPos(mid.getX() + a, y, mid.getZ() + b);
                if (beam) {
                    l.setBlock(at, there ? e ? rim : bar : air, flags);
                    if ((a + b) % 4 == 0 && (a % 2 == 0)) {
                        l.setBlock(at.below(), there ? drill : air, flags);
                    }
                }
            }
        }
        if (there) {                                                     // (the chains only grow)
            BlockState chain = Blocks.CHAIN.defaultBlockState();
            for (int[] c : new int[][] {{3, 0}, {-3, 0}, {0, 3}, {0, -3}}) {
                for (int up = dug == 0 ? lot.y + 14 : y + 1; up > y; up--) {
                    l.setBlock(new BlockPos(mid.getX() + c[0], up, mid.getZ() + c[1]), chain, flags);
                }
            }
        }
    }

    private void end(ServerLevel l, Realm r, long now, String why) {
        Realms.LOG.info("QUARRY-DONE {\"place\":\"{}\",\"layers\":{},\"why\":\"{}\",\"pile\":{}}", Realms.name(l, r), lot.aux, why, r.pile.values().stream().mapToInt(Integer::intValue).sum());
        Realms.tell(l, r, "採掘場は掘り尽くしました（深さ" + lot.aux + "）。いずれ別の場所に新しい採掘場を開きます", false);
        lot.aux = -Math.max(1, lot.aux);
        lot = null;
        r.nextPit = now + 72000;
        r.pitTries = 0;
        disband();
        Realms.get(l).setDirty();
    }

    int depth() {
        return lot == null ? -1 : lot.aux;
    }
}
