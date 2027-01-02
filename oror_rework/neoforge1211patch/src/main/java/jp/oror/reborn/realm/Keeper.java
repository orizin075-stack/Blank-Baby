package jp.oror.reborn.realm;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * (r113, "チェスト整理とかできてる？") The keeper of the store: he goes round the chests the place itself has built (never one a player has set), brings what lies in the
 * wrong one to its own, puts the halves of stacks together and each in its order, and marks on the chest what is in it. Nothing is ever out of a chest: what he carries
 * changes chests in the moment he stands before the second.
 */
final class Keeper {
    enum Sort {
        FOOD("食料"), WOOD("木材"), STONE("石と土"), METAL("鉱石と金属"), ARMS("道具と武器"), OTHER("雑貨");

        final String say;

        Sort(String say) {
            this.say = say;
        }
    }

    /** From one chest to another, one sort of thing; from == to: put in order. */
    private record Errand(BlockPos from, BlockPos to, Sort what) {
    }

    /** For the check: stacks that changed chests, rounds made. */
    static int carried, rounds;

    Crew.Hand hand;
    long next;
    private final ArrayDeque<Errand> errands = new ArrayDeque<>();
    private boolean picked;
    private int moved;

    void stop() {
        hand = null;
        errands.clear();
        picked = false;
    }

    void tick(ServerLevel l, Realm r, Crew crew, long now) {
        if (hand == null) {
            if (now < next || crew.hands.isEmpty()) {
                return;
            }
            // (r114, in the tests: while a wood was cleared all four went from tree to load and from load to tree; looked for every ten seconds, not one was ever found free, and nobody tidied the chests all day) whoever has his hands free first
            Crew.Hand free = null;
            for (Crew.Hand h : crew.hands) {
                if (h.load.isEmpty() && h.tree == null) {
                    free = h;
                }
            }
            if (free == null) {
                return;
            }
            next = now + 6000;
            plan(l, r);
            if (errands.isEmpty()) {
                return;
            }
            hand = free;
            moved = 0;
            hand.lost = 0;
            route(hand.mob.blockPosition());
        }
        if (hand.wait > 0) {
            hand.wait -= 5;
            return;
        }
        Errand e = errands.peek();
        if (e == null) {
            label(l, r);
            rounds++;
            Realms.LOG.info("REALM-TIDY {\"place\":\"{}\",\"chests\":{},\"stacksCarried\":{}}", Realms.name(l, r), chests(l, r).size(), moved);
            if (moved > 0) {
                Realms.tell(l, r, "倉番がチェストを整理しました", false);
            }
            Crew.bare(hand.mob);
            stop();
            return;
        }
        BlockPos to = picked || e.from.equals(e.to) ? e.to : e.from, foot = front(l, to);
        if (!Crew.there(hand.mob, foot, 2.4)) {
            Crew.walk(hand, foot);
            if (hand.lost > 300) {                                      // no way to that chest: it stays as it is, and he does not try it again this round
                errands.removeIf(x -> x.from.equals(to) || x.to.equals(to));
                picked = false;
                hand.lost = 0;
            }
            return;
        }
        hand.lost = 0;
        if (!(l.getBlockEntity(e.from) instanceof RandomizableContainerBlockEntity a) || !(l.getBlockEntity(e.to) instanceof RandomizableContainerBlockEntity b) || a.getLootTable() != null || b.getLootTable() != null) {
            errands.poll();
            picked = false;
            return;
        }
        if (ChestBlockEntity.getOpenCount(l, e.from) > 0 || ChestBlockEntity.getOpenCount(l, e.to) > 0) {
            hand.wait = 20;                                             // a player looks into it: he waits
            return;
        }
        hand.mob.getLookControl().setLookAt(to.getX() + .5, to.getY() + .5, to.getZ() + .5);
        hand.mob.swing(InteractionHand.MAIN_HAND, true);
        lid(l, to, true);
        lid(l, to, false);
        hand.wait = 20;
        if (e.from.equals(e.to)) {
            order(a);
            errands.poll();
        } else if (!picked) {
            ItemStack show = ItemStack.EMPTY;
            for (int i = 0; i < a.getContainerSize(); i++) {
                if (!a.getItem(i).isEmpty() && sort(a.getItem(i)) == e.what) {
                    show = a.getItem(i).copyWithCount(1);
                }
            }
            if (show.isEmpty()) {
                errands.poll();
                return;
            }
            Crew.tool(hand.mob, show);
            picked = true;
        } else {
            for (int i = 0; i < a.getContainerSize(); i++) {
                ItemStack st = a.getItem(i);
                if (!st.isEmpty() && sort(st) == e.what) {
                    ItemStack left = net.minecraft.world.level.block.entity.HopperBlockEntity.addItem(null, b, st.copy(), null);
                    if (left.getCount() < st.getCount()) {
                        moved++;
                        carried++;
                    }
                    a.setItem(i, left);
                }
            }
            a.setChanged();
            b.setChanged();
            Crew.bare(hand.mob);
            picked = false;
            errands.poll();
        }
    }

    // ------------------------------------------------------------------------------------- what is to be done
    private void plan(ServerLevel l, Realm r) {
        errands.clear();
        List<RandomizableContainerBlockEntity> all = chests(l, r);
        all.removeIf(c -> r.lots.stream().anyMatch(o -> o.plan.equals("workshop") && o.box(0).isInside(c.getBlockPos())));       // (r116: what lies there waits for the machines)
        if (all.isEmpty()) {
            return;
        }
        Map<Sort, BlockPos> home = homes(all);
        List<BlockPos> touched = new ArrayList<>();
        for (RandomizableContainerBlockEntity c : all) {
            boolean mess = loose(c);
            for (Sort s : Sort.values()) {
                BlockPos h = home.get(s);
                if (h != null && !h.equals(c.getBlockPos()) && holds(c, s)) {
                    errands.add(new Errand(c.getBlockPos(), h, s));
                    if (!touched.contains(h)) {
                        touched.add(h);
                    }
                    mess = true;
                }
            }
            if (mess && !touched.contains(c.getBlockPos())) {
                touched.add(c.getBlockPos());
            }
        }
        for (BlockPos p : touched) {
            errands.add(new Errand(p, p, null));
        }
    }

    /** (r114, the houses are four times as large) He takes what is nearest next, not what comes first in the list: first all that has to be carried, then the putting in order. */
    private void route(BlockPos at) {
        List<Errand> left = new ArrayList<>(errands);
        errands.clear();
        while (!left.isEmpty()) {
            Errand best = null;
            double far = Double.MAX_VALUE;
            for (Errand e : left) {
                double d = Math.abs(e.from.getX() - at.getX()) + Math.abs(e.from.getZ() - at.getZ()) + 4.0 * Math.abs(e.from.getY() - at.getY()) + (e.from.equals(e.to) ? 100000 : 0);
                if (d < far) {
                    far = d;
                    best = e;
                }
            }
            errands.add(best);
            left.remove(best);
            at = best.to;
        }
    }

    /** Each sort's chest: one of its own while there are enough of them, the last shared by the rest. */
    private static Map<Sort, BlockPos> homes(List<RandomizableContainerBlockEntity> all) {
        List<Sort> have = new ArrayList<>();
        for (Sort s : Sort.values()) {
            if (all.stream().anyMatch(c -> holds(c, s))) {
                have.add(s);
            }
        }
        Map<Sort, BlockPos> m = new EnumMap<>(Sort.class);
        for (int i = 0; i < have.size(); i++) {
            m.put(have.get(i), all.get(Math.min(i * Math.min(all.size(), have.size()) / have.size(), all.size() - 1)).getBlockPos());
        }
        return m;
    }

    private static boolean holds(RandomizableContainerBlockEntity c, Sort s) {
        for (int i = 0; i < c.getContainerSize(); i++) {
            if (!c.getItem(i).isEmpty() && sort(c.getItem(i)) == s) {
                return true;
            }
        }
        return false;
    }

    /** Two halves of one stack, a gap, or things out of their order. */
    private static boolean loose(RandomizableContainerBlockEntity c) {
        List<ItemStack> now = new ArrayList<>(), then = ordered(c);
        for (int i = 0; i < c.getContainerSize(); i++) {
            now.add(c.getItem(i));
        }
        for (int i = 0; i < now.size(); i++) {
            if (!ItemStack.matches(now.get(i), i < then.size() ? then.get(i) : ItemStack.EMPTY)) {
                return true;
            }
        }
        return false;
    }

    private static List<ItemStack> ordered(RandomizableContainerBlockEntity c) {
        List<ItemStack> out = new ArrayList<>();
        for (int i = 0; i < c.getContainerSize(); i++) {
            ItemStack st = c.getItem(i).copy();
            for (ItemStack o : out) {
                if (!st.isEmpty() && ItemStack.isSameItemSameComponents(o, st)) {
                    int n = Math.min(st.getCount(), o.getMaxStackSize() - o.getCount());
                    if (n > 0) {
                        o.grow(n);
                        st.shrink(n);
                    }
                }
            }
            if (!st.isEmpty()) {
                out.add(st);
            }
        }
        out.sort(Comparator.<ItemStack>comparingInt(s -> sort(s).ordinal()).thenComparing(s -> BuiltInRegistries.ITEM.getKey(s.getItem()).toString()).thenComparing(s -> -s.getCount()));
        return out;
    }

    private static void order(RandomizableContainerBlockEntity c) {
        List<ItemStack> to = ordered(c);
        if (to.size() > c.getContainerSize()) {
            return;
        }
        for (int i = 0; i < c.getContainerSize(); i++) {
            c.setItem(i, i < to.size() ? to.get(i) : ItemStack.EMPTY);
        }
        c.setChanged();
    }

    /** On each chest's lid, what is in it. */
    private static void label(ServerLevel l, Realm r) {
        for (RandomizableContainerBlockEntity c : chests(l, r)) {
            List<String> in = new ArrayList<>();
            for (Sort s : Sort.values()) {
                if (holds(c, s)) {
                    in.add(s.say);
                }
            }
            if (in.isEmpty()) {
                continue;
            }
            CompoundTag t = c.saveWithoutMetadata(l.registryAccess());
            String name = Component.Serializer.toJson(Component.literal("倉：" + String.join("・", in)), l.registryAccess());
            if (!name.equals(t.getString("CustomName"))) {
                t.putString("CustomName", name);
                c.loadWithComponents(t, l.registryAccess());
                c.setChanged();
            }
        }
    }

    static Sort sort(ItemStack st) {
        String id = BuiltInRegistries.ITEM.getKey(st.getItem()).toString();
        if (st.has(DataComponents.FOOD) || st.is(ItemTags.VILLAGER_PLANTABLE_SEEDS) || st.is(Items.WHEAT) || st.is(Items.HAY_BLOCK) || st.is(Items.SUGAR) || st.is(Items.EGG) || id.endsWith("_seeds")) {
            return Sort.FOOD;
        }
        if (st.isDamageableItem() || st.is(ItemTags.ARROWS) || id.startsWith("superbwarfare:") || id.startsWith("tacz:") || id.startsWith("jeg:")) {
            return Sort.ARMS;
        }
        if (st.is(ItemTags.LOGS) || st.is(ItemTags.PLANKS) || st.is(ItemTags.SAPLINGS) || st.is(ItemTags.WOODEN_STAIRS) || st.is(ItemTags.WOODEN_SLABS) || st.is(ItemTags.WOODEN_FENCES) || st.is(Items.STICK) || st.is(Items.BAMBOO)) {
            return Sort.WOOD;
        }
        if (id.contains("ingot") || id.contains("nugget") || id.contains("_ore") || id.contains("raw_") || id.contains("dust") || st.is(Items.COAL) || st.is(Items.CHARCOAL) || st.is(Items.GUNPOWDER) || st.is(Items.REDSTONE)
            || st.is(Items.EMERALD) || st.is(Items.DIAMOND) || st.is(Items.LAPIS_LAZULI) || st.is(Items.QUARTZ) || st.is(Items.AMETHYST_SHARD) || st.is(Items.FLINT)) {
            return Sort.METAL;
        }
        if (st.getItem() instanceof BlockItem b) {
            BlockState s = b.getBlock().defaultBlockState();
            if (s.is(BlockTags.MINEABLE_WITH_AXE)) {
                return Sort.WOOD;
            }
            if (s.is(BlockTags.MINEABLE_WITH_PICKAXE) || s.is(BlockTags.MINEABLE_WITH_SHOVEL)) {
                return Sort.STONE;
            }
        }
        return Sort.OTHER;
    }

    // ------------------------------------------------------------------------------------- the chests
    /** The chests that stand where the place's own plans have set them, the store's first; none that has not been opened since it was filled for a finder. */
    static List<RandomizableContainerBlockEntity> chests(ServerLevel l, Realm r) {
        List<RandomizableContainerBlockEntity> out = new ArrayList<>();
        for (int pass = 0; pass < 2; pass++) {
            for (Lot lot : r.lots) {
                // (the barrels beside a stall or a well are no store: a hundred of them, and nobody would come to an end of his round)
                if (lot.bare() || Infill.any(lot.plan) || lot.plan.equals("store") != (pass == 0) || !l.isLoaded(lot.middle())) {
                    continue;
                }
                Plan p = Plan.of(l, r, Realms.planName(lot.plan));
                if (p == null) {
                    continue;
                }
                if (!Rampart.fits(p, lot)) {                            // built by an earlier version's plans: what stands in it, wherever
                    for (int cx = lot.x >> 4; cx <= lot.x + lot.w - 1 >> 4; cx++) {
                        for (int cz = lot.z >> 4; cz <= lot.z + lot.d - 1 >> 4; cz++) {
                            var chunk = l.getChunkSource().getChunkNow(cx, cz);
                            if (chunk != null) {
                                chunk.getBlockEntities().forEach((at, be) -> {
                                    if (lot.box(0).isInside(at) && !desk(r, at) && be instanceof RandomizableContainerBlockEntity c && c.getLootTable() == null && !desk(c)) {
                                        out.add(c);
                                    }
                                });
                            }
                        }
                    }
                    continue;
                }
                for (Plan.Part q : p.parts) {
                    if (q.state().getBlock() instanceof ChestBlock || q.state().is(net.minecraft.world.level.block.Blocks.BARREL)) {
                        BlockPos at = p.at(q, lot.turn, lot.x, lot.y, lot.z);
                        if (!desk(r, at) && l.isLoaded(at) && l.getBlockEntity(at) instanceof RandomizableContainerBlockEntity c && c.getLootTable() == null && !desk(c)) {
                            out.add(c);
                        }
                    }
                }
            }
        }
        return out;
    }

    /**
     * (r118, seen in the works' trial: the woodcutters laid their logs into the box for orders, and the works made sixty-four logs out of sixty-four logs, and again, all day, and nothing anybody had asked for) The two boxes of the
     * works' desk are the guests', and no store.
     */
    private static boolean desk(Realm r, BlockPos at) {
        return at.equals(r.works.orders) || at.equals(r.works.goods);
    }

    /** (by their names, till the works have looked about them after the world was loaded) */
    private static boolean desk(RandomizableContainerBlockEntity c) {
        String n = c.getCustomName() == null ? "" : c.getCustomName().getString();
        return n.startsWith("国の注文箱") || n.equals("受け取り箱");
    }

    static boolean room(RandomizableContainerBlockEntity c, ItemStack st) {
        for (int i = 0; i < c.getContainerSize(); i++) {
            ItemStack s = c.getItem(i);
            if (s.isEmpty() || ItemStack.isSameItemSameComponents(s, st) && s.getCount() < s.getMaxStackSize()) {
                return true;
            }
        }
        return false;
    }

    /** Where one stands to open it. */
    static BlockPos front(ServerLevel l, BlockPos chest) {
        BlockState s = l.getBlockState(chest);
        if (s.hasProperty(ChestBlock.FACING)) {
            BlockPos p = chest.relative(s.getValue(ChestBlock.FACING));
            if (free(l, p)) {
                return p;
            }
        }
        for (Direction d : Direction.Plane.HORIZONTAL) {
            if (free(l, chest.relative(d))) {
                return chest.relative(d);
            }
        }
        return chest;
    }

    static boolean free(ServerLevel l, BlockPos p) {
        return l.getBlockState(p).getCollisionShape(l, p).isEmpty() && l.getBlockState(p.above()).getCollisionShape(l, p.above()).isEmpty();
    }

    /** The lid goes up; a little later, down (shut). */
    static void lid(ServerLevel l, BlockPos chest, boolean open) {
        BlockState s = l.getBlockState(chest);
        if (open) {
            if (s.getBlock() instanceof ChestBlock) {
                l.blockEvent(chest, s.getBlock(), 1, 1);
            }
            l.playSound(null, chest, s.getBlock() instanceof ChestBlock ? SoundEvents.CHEST_OPEN : SoundEvents.BARREL_OPEN, SoundSource.BLOCKS, 0.4F, 1F);
        } else {
            LIDS.add(new Lid(chest, l.getGameTime() + 14));
        }
    }

    private record Lid(BlockPos at, long when) {
    }

    private static final List<Lid> LIDS = new ArrayList<>();

    static void shut(ServerLevel l, long now) {
        for (int i = LIDS.size() - 1; i >= 0; i--) {
            Lid d = LIDS.get(i);
            if (now < d.when && d.when - now < 100) {
                continue;
            }
            LIDS.remove(i);
            BlockState q = l.isLoaded(d.at) ? l.getBlockState(d.at) : net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
            if (q.getBlock() instanceof ChestBlock && ChestBlockEntity.getOpenCount(l, d.at) == 0) {
                l.blockEvent(d.at, q.getBlock(), 1, 0);
                l.playSound(null, d.at, SoundEvents.CHEST_CLOSE, SoundSource.BLOCKS, 0.4F, 1F);
            }
        }
    }

    /** All in its place (the check asks). */
    boolean tidy(ServerLevel l, Realm r) {
        plan(l, r);
        boolean t = errands.isEmpty();
        errands.clear();
        return t;
    }
}
