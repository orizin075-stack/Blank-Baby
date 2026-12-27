package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/**
 * (r113, the user: "村人が王国作るときは木の伐採や地面の整地とかきちんと自分で行うように 建築やチェスト整理とかできてる？") The hands of a growing place. Until now three of
 * its people walked to the building and swung their arms while the work went on by itself. Now it goes on by them alone: up to six leave what they were at, take the
 * tool for it, walk there, and every stroke is one of theirs - the trees cut one by one and the wood carried to the store, the ground dug and filled, block set on
 * block, the path laid; where nobody stands, nothing is built. Without material they go out beyond the wall for trees, and set a sapling for each. One of them keeps
 * the store: he goes from chest to chest and puts like to like (Keeper). By day only, the villagers; the illagers whenever it suits them.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
final class Crew {
    private static final String MARK = "OrorCrewTool";
    private static final int MOST = 6, EVERY = 5;
    /** What was done by hand, for the check: blocks set, earth moved, trees cut, logs carried in, steps of path, and what no hand could reach. */
    static int laid, moved, felled, hauled, paved, gathered, afar, pulled;

    /** One of them at work. */
    static final class Hand {
        final Mob mob;
        BlockPos tree;
        int bites, wait, lost;
        boolean out;                                                    // the tree is one beyond the wall, for its wood
        ItemStack load = ItemStack.EMPTY;
        BlockPos chest;
        /** The block he has taken on, and of which building. */
        Works.Step own;
        Works of;
        /** Blocks he found no way to; how often in a row he found none. */
        final java.util.Set<Integer> skip = new java.util.HashSet<>();
        int tries;
        /** Where he goes and how near he has come to it: only who comes no nearer is lost. */
        BlockPos goal;
        double best;
        /** Up a bank or down it to there, where no path leads, and for how long already. */
        BlockPos climb;
        int climbed;
        /** The house his place is in, if it is in one: there nobody climbs over what stands in it. */
        net.minecraft.world.level.levelgen.structure.BoundingBox indoors;

        Hand(Mob mob) {
            this.mob = mob;
        }
    }

    final List<Hand> hands = new ArrayList<>();
    final Keeper keeper = new Keeper();
    private long stroke;
    private Works at;

    // ------------------------------------------------------------------------------------- the day's work
    /** Every fifth tick. True when what was being built stands. */
    boolean tick(ServerLevel l, Realm r, Realms db, long now) {
        boolean hours = r.dark || l.isDay();
        Keeper.shut(l, now);
        if (now % 40 < EVERY || !hours) {
            muster(l, r, hours);
        }
        if (hands.isEmpty()) {
            stroke = now;
            return false;
        }
        keeper.tick(l, r, this, now);
        Works site = r.site;
        if (site == null || site != at) {                               // a work's first minute is its own: the rest between two of them was taken for being stuck, and the trees fell before anyone was there
            at = site;
            stroke = now;
        }
        for (int i = 0; i < hands.size(); i++) {
            Hand h = hands.get(i);
            if (h == keeper.hand) {
                continue;
            }
            if (h.wait > 0) {
                h.wait -= EVERY;
                continue;
            }
            if (!h.load.isEmpty()) {
                haul(l, r, h);
                continue;
            }
            if (h.tree != null) {
                cut(l, r, h, now);
                continue;
            }
            Works.Step s = site == null ? null : site.next(l, r);
            for (int k = 0; k < 6 && s != null && s.kind() == Works.Kind.LOOK; k++) {
                site.act(l, r, s, false);
                s = site.next(l, r);
            }
            if (site != null && s == null) {
                return true;
            }
            if (s == null || s.kind() == Works.Kind.LOOK) {
                idle(l, r, h, s == null);
                continue;
            }
            if (s.kind() == Works.Kind.FELL) {
                BlockPos t = site.claim(l);
                if (t == null) {
                    site.gone();
                    idle(l, r, h, false);
                } else {
                    h.tree = t;
                    h.out = false;
                    h.bites = h.lost = 0;
                }
                continue;
            }
            if (r.store < (s.kind() == Works.Kind.WALL ? 10 : 1) && s.kind() != Works.Kind.EARTH && s.kind() != Works.Kind.ROAD) {
                idle(l, r, h, true);
                continue;
            }
            if (s.kind() == Works.Kind.LAY) {                           // each a block of his own, the nearest: they stand all round the building
                if (h.own == null || h.of != site || l.getBlockState(h.own.at()) == h.own.block()) {
                    java.util.Set<Integer> taken = new java.util.HashSet<>(h.skip);
                    for (Hand q : hands) {
                        if (q != h && q.own != null && q.of == site) {
                            taken.add(q.own.part());
                        }
                    }
                    h.own = site.lay(h.mob.position(), taken);
                    h.of = site;
                }
                if (h.own == null) {
                    h.wait = 10;
                    h.skip.clear();
                    continue;
                }
                s = h.own;
            } else {
                h.own = null;
            }
            work(l, r, h, s, i, now);
        }
        // no way to it for a minute (an island, a pit): one of them does it from where he stands, a stroke a second, so that the place does not stop for ever
        if (site != null && now - stroke > 1200 && now % 20 < EVERY) {
            Works.Step s = site.next(l, r);
            if (s != null && s.kind() == Works.Kind.FELL) {
                BlockPos t = site.claim(l);
                if (t != null) {
                    r.store += Land.fell(l, t).getCount() * 2;
                }
                site.gone();
                afar++;
            } else if (s != null && site.act(l, r, s, true) > 0) {
                afar++;
            }
        }
        return false;
    }

    /** (r114) A castle of ninety thousand blocks: with cranes and carts, eight stones to a stroke, or it would take them a year. */
    private static boolean big(Realm r) {
        return r.work != null && r.work.plan.equals("keep") && r.work.w > 60;
    }

    private void work(ServerLevel l, Realm r, Hand h, Works.Step s, int i, long now) {
        // (r116, seen: the west's ship stood without the top of her gas-bag for a whole day: forty blocks over the quay no hand reached it, and one of them put it there from below, a block a second) up there it goes by the
        // crane of the dock: who stands beside her on the quay hoists it up
        boolean big = big(r), hoist = big || r.work != null && r.work.plan.equals(SkyDock.SHIP);
        BlockPos at = s.at(), foot = beside(l, r.work, r, at, i, h.tries);
        tool(h.mob, s.kind() == Works.Kind.LAY && s.block().getBlock().asItem() != Items.AIR ? new ItemStack(s.block().getBlock()) : forBlock(s.block(), s.kind()));
        if (!there(h.mob, foot, 2.6) && !(flat(h.mob, at) < (big ? 16 : hoist ? 12 : 5.2) && Math.abs(h.mob.getY() - at.getY()) < (hoist ? 60 : 9))) {
            walk(h, foot);
            if (h.lost > 300) {                                         // not even by climbing: from another side, or another block
                h.lost = 0;
                h.tries++;
                if (h.tries >= 3 && pull(l, h, foot)) {                 // in a pit under an overhang: the others haul him out by a rope, to where the work is
                    pulled++;
                    h.tries = 0;
                    return;
                }
                if (h.own != null) {
                    h.skip.add(h.own.part());
                    h.own = null;
                }
                if (h.mob instanceof Villager v) {
                    v.getBrain().eraseMemory(MemoryModuleType.WALK_TARGET);
                }
            }
            return;
        }
        h.mob.getLookControl().setLookAt(at.getX() + .5, at.getY() + .5, at.getZ() + .5);
        h.mob.swing(InteractionHand.MAIN_HAND, true);
        Works.Kind first = s.kind();
        int crane = Math.max(8, Math.min(40, r.site.size() / 11000));               // (a palace four times as large is not four times as long in building)
        int many = big ? crane : r.site.stones(), n = big ? s.kind() == Works.Kind.EARTH ? 3 * crane : crane : s.kind() == Works.Kind.EARTH ? 8 * many : s.kind() == Works.Kind.ROAD ? 5 : many, took = 0;
        for (int k = 0; k < n && s != null && s.kind() != Works.Kind.LOOK && s.kind() != Works.Kind.FELL; k++) {
            int c = r.site.act(l, r, s, true);
            if (c < 0) {
                break;
            }
            took += c;
            h.own = null;
            switch (s.kind()) {
                case EARTH -> moved++;
                case ROAD -> paved++;
                default -> laid++;
            }
            Works.Kind was = s.kind();
            if (was == Works.Kind.LAY) {
                if (many < 2) {
                    break;
                }
                s = r.site.lay(net.minecraft.world.phys.Vec3.atCenterOf(at), java.util.Set.of());
                if (s == null || s.at().distSqr(at) > (big ? 100 : many > 7 ? 64 : 30)) {
                    break;
                }
                continue;
            }
            s = r.site.next(l, r);
            if (s != null && (s.kind() != was || s.at().distSqr(at) > (big ? 400 : many > 7 ? 144 : 36))) {
                break;
            }
        }
        if (took > 0) {
            stroke = now;
            h.lost = h.tries = 0;
            h.skip.clear();
            h.wait = big ? 20 : Math.max(EVERY, Math.min(60, took * 5 / 6 / (first == Works.Kind.ROAD ? 1 : first == Works.Kind.EARTH ? 2 * many : many)));       // two blocks a second
        } else {
            h.wait = 20;
        }
    }

    /** Nothing for these hands at the site: out for wood when it is short, else they stand by. */
    private void idle(ServerLevel l, Realm r, Hand h, boolean wood) {
        h.wait = 20;
        if (!wood || r.store > 400 && r.site == null || r.store > 1500) {
            return;
        }
        for (int k = 0; k < 24; k++) {
            int d = r.half + 8 + l.random.nextInt(40), o = l.random.nextInt(2 * d + 1) - d, side = l.random.nextInt(4);
            int x = r.center.getX() + (side == 0 ? d : side == 1 ? -d : o), z = r.center.getZ() + (side == 2 ? d : side == 3 ? -d : o);
            if (!l.isPositionEntityTicking(new BlockPos(x, r.center.getY(), z))) {
                continue;
            }
            BlockPos t = Works.trunk(l, x, z);
            if (t != null && Math.abs(t.getY() - r.center.getY()) < 24 && hands.stream().noneMatch(q -> t.equals(q.tree))) {
                h.tree = t;
                h.out = true;
                h.bites = h.lost = h.wait = 0;
                return;
            }
        }
    }

    // ------------------------------------------------------------------------------------- the wood
    private void cut(ServerLevel l, Realm r, Hand h, long now) {
        BlockState s = l.getBlockState(h.tree);
        if (!s.is(BlockTags.LOGS)) {
            leave(r, h);
            return;
        }
        tool(h.mob, new ItemStack(Items.IRON_AXE));
        BlockPos foot = at(l, h.tree);
        if (!there(h.mob, foot, 2.4)) {
            walk(h, foot);
            if (h.lost == 300 && pull(l, h, foot)) {                    // on the far side of a stream, on a ledge: hauled over to it
                pulled++;
                h.lost = 0;
                return;
            }
            if (h.lost > 400) {                                         // no way there: it stays, or another finds one
                if (h.out) {
                    h.tree = null;
                } else {
                    r.store += Land.fell(l, h.tree).getCount() * 2;
                    afar++;
                    leave(r, h);
                }
                h.lost = 0;
            }
            return;
        }
        h.lost = 0;
        h.mob.getLookControl().setLookAt(h.tree.getX() + .5, h.tree.getY() + 1, h.tree.getZ() + .5);
        h.mob.swing(InteractionHand.MAIN_HAND, true);
        l.playSound(null, h.tree, SoundEvents.WOOD_HIT, SoundSource.BLOCKS, 0.9F, 0.8F);
        Works.show(l, h.tree, s);
        int need = 7;
        l.destroyBlockProgress(h.mob.getId(), h.tree, Math.min(9, ++h.bites * 10 / need));
        h.wait = 10;
        stroke = now;
        if (h.bites < need) {
            return;
        }
        l.destroyBlockProgress(h.mob.getId(), h.tree, -1);
        BlockPos t = h.tree;
        ItemStack wood = Land.fell(l, t);
        boolean out = h.out;
        leave(r, h);
        if (wood.isEmpty()) {
            return;
        }
        felled++;
        l.playSound(null, t, SoundEvents.WOOD_BREAK, SoundSource.BLOCKS, 1.4F, 0.6F);
        if (out) {
            gathered++;
            plant(l, t, s);
        }
        // half to the building, half on his shoulder to the store
        int keep = wood.getCount() / 2;
        r.store += (wood.getCount() - keep) * 4;
        if (keep > 0) {
            h.load = wood.copyWithCount(keep);
            h.chest = null;
            h.lost = 0;
        }
    }

    private static void leave(Realm r, Hand h) {
        if (!h.out && r.site != null && h.tree != null) {
            r.site.gone();
        }
        h.tree = null;
        h.bites = 0;
    }

    /** A sapling of the same wood where it stood. */
    private static void plant(ServerLevel l, BlockPos at, BlockState log) {
        String n = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(log.getBlock()).toString().replace("stripped_", "");
        if (n.endsWith("_log")) {
            BlockState s = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getOptional(net.minecraft.resources.ResourceLocation.parse(n.substring(0, n.length() - 4) + "_sapling")).orElse(Blocks.AIR).defaultBlockState();
            if (!s.isAir() && l.getBlockState(at).isAir() && s.canSurvive(l, at)) {
                l.setBlock(at, s, Block.UPDATE_ALL);
            }
        }
    }

    private void haul(ServerLevel l, Realm r, Hand h) {
        if (h.chest == null) {
            for (RandomizableContainerBlockEntity c : Keeper.chests(l, r)) {
                if (Keeper.room(c, h.load)) {
                    h.chest = c.getBlockPos();
                    break;
                }
            }
            if (h.chest == null) {                                      // no store yet: it lies ready at the building
                r.store += h.load.getCount() * 4;
                h.load = ItemStack.EMPTY;
                return;
            }
        }
        tool(h.mob, h.load.copyWithCount(1));
        BlockPos foot = Keeper.front(l, h.chest);
        if (!there(h.mob, foot, 2.4)) {
            walk(h, foot);
            if (h.lost > 500) {
                r.store += h.load.getCount() * 4;
                h.load = ItemStack.EMPTY;
                h.lost = 0;
            }
            return;
        }
        if (l.getBlockEntity(h.chest) instanceof RandomizableContainerBlockEntity c) {
            int before = h.load.getCount();
            Keeper.lid(l, h.chest, true);
            h.load = net.minecraft.world.level.block.entity.HopperBlockEntity.addItem(null, c, h.load, null);
            hauled += before - h.load.getCount();
            Keeper.lid(l, h.chest, false);
        }
        h.chest = null;                                                 // what found no room goes to the next
        h.lost = 0;
        h.wait = 15;
        h.mob.swing(InteractionHand.MAIN_HAND, true);
    }

    // ------------------------------------------------------------------------------------- who, and how they go
    private void muster(ServerLevel l, Realm r, boolean hours) {
        for (Iterator<Hand> it = hands.iterator(); it.hasNext(); ) {
            Hand h = it.next();
            if (!hours || !fit(h.mob, r) || !r.about(h.mob.getX(), h.mob.getZ(), 70)) {
                drop(l, r, h);
                it.remove();
            }
        }
        int want = hours ? Math.max(1, Math.min(big(r) ? MOST + 4 : MOST, (r.head + 1) / 2)) : 0;
        if (hands.size() >= want) {
            return;
        }
        BlockPos near = r.site == null ? r.center : r.site.last;
        List<Mob> people = Realms.get(l).people(l, r);
        people.removeIf(m -> !fit(m, r) || r.shop.has(m) || r.works.has(m) || r.pit.has(m) || hands.stream().anyMatch(h -> h.mob == m));
        people.sort(java.util.Comparator.comparingDouble(m -> m.distanceToSqr(near.getX(), near.getY(), near.getZ())));
        for (int i = 0; i < people.size() && hands.size() < want; i++) {
            hands.add(new Hand(people.get(i)));
        }
    }

    static boolean fit(Mob m, Realm r) {
        if (!m.isAlive() || m.isRemoved() || m.isNoAi() || m.isPassenger() || m.getTarget() != null || m.isSleeping() || m.isBaby() || m.hurtTime > 0) {
            return false;
        }
        // the armed keep their arms and stand guard; the traders go on trading
        return r.dark ? m instanceof Raider : m instanceof Villager v && !v.isTrading() && !v.getPersistentData().getBoolean("OrorWanderer") && (m.getMainHandItem().isEmpty() || marked(m.getMainHandItem()));
    }

    private void drop(ServerLevel l, Realm r, Hand h) {
        if (h.tree != null) {
            l.destroyBlockProgress(h.mob.getId(), h.tree, -1);
            if (!h.out && r.site != null) {
                r.site.back(h.tree);
            }
            h.tree = null;
        }
        if (!h.load.isEmpty()) {
            r.store += h.load.getCount() * 4;
            h.load = ItemStack.EMPTY;
        }
        if (keeper.hand == h) {
            keeper.stop();
        }
        bare(h.mob);
    }

    /** The place is given up, or its land goes out of the world. */
    void disband(ServerLevel l, Realm r) {
        for (Hand h : hands) {
            drop(l, r, h);
        }
        hands.clear();
    }

    static void walk(Hand h, BlockPos to) {
        double d = flat(h.mob, to) + Math.abs(h.mob.getY() - to.getY());
        if (h.goal == null || !h.goal.closerThan(to, 3)) {
            h.goal = to;
            h.best = d;
        }
        if (d < h.best - 0.7) {                                         // on his way, however far it is
            h.best = d;
            h.lost = 0;
        } else {
            h.lost += EVERY;
        }
        if (h.climb != null) {
            return;
        }
        if (h.lost >= 40 && h.lost % 100 == 40) {                       // two seconds no nearer: a bank, a ditch. Up it, or down
            if (h.indoors != null && h.indoors.isInside(h.mob.blockPosition()) && h.mob.getY() - to.getY() < 1.6) {       // on the floor of it: round the machines, by himself
                if (h.mob instanceof Villager v) {
                    v.getBrain().eraseMemory(MemoryModuleType.CANT_REACH_WALK_TARGET_SINCE);
                    v.getBrain().eraseMemory(MemoryModuleType.WALK_TARGET);
                }
                h.mob.getNavigation().stop();
                h.mob.getNavigation().moveTo(to.getX() + .5, to.getY(), to.getZ() + .5, 0.75);
                return;
            }
            h.climb = to;
            h.climbed = 0;
            return;
        }
        if (h.mob instanceof Villager v) {
            var had = v.getBrain().getMemory(MemoryModuleType.WALK_TARGET);
            if (had.isEmpty() || !had.get().getTarget().currentBlockPosition().closerThan(to, 1.5)) {
                v.getBrain().setMemory(MemoryModuleType.WALK_TARGET, new WalkTarget(to, 0.75F, 0));
            }
        } else if (h.mob.getNavigation().isDone() || h.lost % 40 == 0) {
            h.mob.getNavigation().moveTo(to.getX() + .5, to.getY(), to.getZ() + .5, 1.0);
        }
    }

    /** Every tick: who found no path goes straight, climbing what is before him and letting himself down what is under him. */
    void climb() {
        for (Hand h : hands) {
            climb(h);
        }
    }

    static void climb(Hand h) {
        if (h.climb == null) {
            return;
        }
        Mob m = h.mob;
        double dx = h.climb.getX() + .5 - m.getX(), dz = h.climb.getZ() + .5 - m.getZ(), d = Math.hypot(dx, dz);
        if (d < 1.2 || ++h.climbed > 160 || !m.isAlive()) {
            h.climb = null;
            return;
        }
        m.getNavigation().stop();
        if (m instanceof Villager v) {
            v.getBrain().eraseMemory(MemoryModuleType.WALK_TARGET);
        }
        m.getLookControl().setLookAt(h.climb.getX() + .5, h.climb.getY() + 1, h.climb.getZ() + .5);
        // (r116, seen: those of the workshop climbed the machines that stood in their way as a carpenter does a wall, and sat on the tie beams till evening) indoors no higher than over a bench
        boolean may = h.indoors == null || !h.indoors.isInside(m.blockPosition()) || m.getY() < h.climb.getY() + 1.2;
        double up = m.horizontalCollision && may ? 0.24 : m.isInWater() ? 0.12 : Math.max(-0.35, m.getDeltaMovement().y);
        m.setDeltaMovement(dx / d * 0.17, up, dz / d * 0.17);
        m.hasImpulse = true;
        m.resetFallDistance();
    }

    /** To the work, if there is room to stand there. */
    private static boolean pull(ServerLevel l, Hand h, BlockPos to) {
        Mob m = h.mob;
        for (int up = 0; up <= 2; up++) {
            BlockPos p = to.above(up);
            if (l.noCollision(m, m.getDimensions(m.getPose()).makeBoundingBox(p.getX() + .5, p.getY(), p.getZ() + .5)) && l.getFluidState(p).isEmpty()) {
                h.climb = null;
                m.getNavigation().stop();
                m.teleportTo(p.getX() + .5, p.getY(), p.getZ() + .5);
                m.resetFallDistance();
                l.playSound(null, p, SoundEvents.LEASH_KNOT_PLACE, SoundSource.NEUTRAL, 1F, 1F);
                return true;
            }
        }
        return false;
    }

    static boolean there(Mob m, BlockPos p, double within) {
        return flat(m, p) < within && Math.abs(m.getY() - p.getY()) < 4;
    }

    private static double flat(Mob m, BlockPos p) {
        return Math.hypot(m.getX() - p.getX() - .5, m.getZ() - p.getZ() - .5);
    }

    /** Beside a trunk, on the ground. */
    private static BlockPos at(ServerLevel l, BlockPos tree) {
        BlockPos best = tree;
        for (net.minecraft.core.Direction d : net.minecraft.core.Direction.Plane.HORIZONTAL) {
            BlockPos p = tree.relative(d);
            for (int y = 1; y >= -2; y--) {
                BlockPos q = p.above(y);
                if (l.getBlockState(q).getCollisionShape(l, q).isEmpty() && l.getBlockState(q.above()).getCollisionShape(l, q.above()).isEmpty() && !l.getBlockState(q.below()).getCollisionShape(l, q.below()).isEmpty()) {
                    return q;
                }
            }
        }
        return best;
    }

    /** On the ground outside the building's walls, as near the block as can be; along the wall, on its inside. */
    static BlockPos beside(ServerLevel l, Lot lot, Realm r, BlockPos at, int i, int tries) {
        int off = i % 3 - 1;
        if (lot.bare()) {
            int dx = r.center.getX() - at.getX(), dz = r.center.getZ() - at.getZ();
            boolean alongX = Math.abs(dz) >= Math.abs(dx);
            return ground(l, at.getX() + (alongX ? off : Integer.signum(dx) * 4), at.getZ() + (alongX ? Integer.signum(dz) * 4 : off));
        }
        if (lot.w > 60 && tries < 2) {                                  // a castle's yard: on its open floor, not far from the place
            for (int q = 2; q <= 14; q += 3) {
                for (int k = 0; k < 8; k++) {
                    double a = (k + i) * Math.PI / 4;
                    BlockPos g = ground(l, at.getX() + (int) Math.round(Math.cos(a) * q), at.getZ() + (int) Math.round(Math.sin(a) * q));
                    if (Math.abs(g.getY() - lot.y - 1) <= 2 && l.getBlockState(g).getFluidState().isEmpty()) {
                        return g;
                    }
                }
            }
        }
        int w = at.getX() - lot.x, e = lot.x + lot.w - 1 - at.getX(), n = at.getZ() - lot.z, s = lot.z + lot.d - 1 - at.getZ();
        int[][] ways = {{w, lot.x - 2, at.getZ() + off}, {e, lot.x + lot.w + 1, at.getZ() + off}, {n, at.getX() + off, lot.z - 2}, {s, at.getX() + off, lot.z + lot.d + 1}};
        java.util.Arrays.sort(ways, java.util.Comparator.comparingInt(q -> q[0]));
        if (ways[0][0] < -1) {                                          // the slope round it, or the path: by the place itself
            return ground(l, at.getX() + off, at.getZ() + 1);
        }
        if (tries % 2 == 1 && at.getY() <= lot.y + 3) {                 // on the floor itself, next to it
            return ground(l, at.getX() + (i % 2 == 0 ? 1 : -1), at.getZ() + (tries % 4 == 1 ? 1 : -1));
        }
        for (int k = 0; k < 4; k++) {
            int[] q = ways[(k + tries / 2) % 4];
            int g = Land.ground(l, q[1], q[2]);
            if (g != Land.WET && g != Land.BUILT && Math.abs(g - lot.y) < 7) {
                return new BlockPos(q[1], g + 1, q[2]);
            }
        }
        return ground(l, ways[0][1], ways[0][2]);
    }

    private static BlockPos ground(ServerLevel l, int x, int z) {
        return new BlockPos(x, l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
    }

    // ------------------------------------------------------------------------------------- what they hold
    private static ItemStack forBlock(BlockState s, Works.Kind k) {
        return new ItemStack(k == Works.Kind.ROAD || s.is(BlockTags.MINEABLE_WITH_SHOVEL) ? Items.IRON_SHOVEL : s.is(BlockTags.MINEABLE_WITH_AXE) ? Items.IRON_AXE : Items.IRON_PICKAXE);
    }

    private static boolean marked(ItemStack st) {
        CustomData d = st.get(DataComponents.CUSTOM_DATA);
        return d != null && d.contains(MARK);
    }

    /** In the hand that is free; it is the village's, and drops from nobody. */
    static void tool(Mob m, ItemStack st) {
        EquipmentSlot slot = m.getMainHandItem().isEmpty() || marked(m.getMainHandItem()) ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND;
        ItemStack had = m.getItemBySlot(slot);
        if (!had.isEmpty() && !marked(had) || had.is(st.getItem())) {
            return;
        }
        CompoundTag t = new CompoundTag();
        t.putBoolean(MARK, true);
        st.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
        m.setItemSlot(slot, st);
        m.setDropChance(slot, 0F);
        m.getPersistentData().putBoolean(MARK, true);
    }

    static void bare(Mob m) {
        for (EquipmentSlot s : new EquipmentSlot[] {EquipmentSlot.MAINHAND, EquipmentSlot.OFFHAND}) {
            if (marked(m.getItemBySlot(s))) {
                m.setItemSlot(s, ItemStack.EMPTY);
                m.setDropChance(s, 0.085F);
            }
        }
        m.getPersistentData().remove(MARK);
    }

    /** Who went out of the world with the tool in hand comes back without it. */
    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide && e.getEntity() instanceof Mob m && m.getPersistentData().getBoolean(MARK)) {
            bare(m);
        }
    }
}
