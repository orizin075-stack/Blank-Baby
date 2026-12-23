package jp.oror.reborn.citadel;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/** (r80) What the capital's update took out of a container it rebuilt, given back the next tick (CitadelKeepContentsMixin). */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class CitadelKeep {
    record Kept(ServerLevel level, BlockPos pos, List<ItemStack> items) {
    }

    private static final List<Kept> KEPT = new ArrayList<>();
    public static int kept, returned, dropped;

    private CitadelKeep() {
    }

    public static void keep(BlockEntity be, Container c) {
        if (!(be.getLevel() instanceof ServerLevel sl) || c.isEmpty()) {
            return;
        }
        List<ItemStack> items = new ArrayList<>();
        for (int i = 0; i < c.getContainerSize(); i++) {
            ItemStack s = c.getItem(i);
            if (!s.isEmpty()) {
                items.add(s.copy());
            }
        }
        synchronized (KEPT) {
            KEPT.add(new Kept(sl, be.getBlockPos().immutable(), items));
        }
        kept += items.size();
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        List<Kept> now;
        synchronized (KEPT) {
            if (KEPT.isEmpty()) {
                return;
            }
            now = new ArrayList<>(KEPT);
            KEPT.clear();
        }
        for (Kept k : now) {
            Container into = k.level().getBlockEntity(k.pos()) instanceof Container c ? c : null;
            List<Container> near = null;
            for (ItemStack s : k.items()) {
                ItemStack left = put(into, s);
                if (!left.isEmpty()) {
                    // (r80) no room where it stood: the nearest of the kingdom's containers round it (the same chunk, 12
                    // blocks), never over the streets (every updated chunk of a capital would spill its stock: the CI's
                    // CITADEL-UPDATE). What finds no room was the kingdom's stock, and goes as the update's old way did.
                    if (near == null) {
                        near = near(k);
                    }
                    for (int n = 0; n < near.size() && !left.isEmpty(); n++) {
                        left = put(near.get(n), left);
                    }
                }
                if (!left.isEmpty()) {
                    // (r80 debug) what finds no room anywhere is set down where its container stood, inside the building,
                    // not lost: a player's own things kept in a kingdom chest were deleted with it
                    dropped += left.getCount();
                    net.minecraft.world.entity.item.ItemEntity drop = new net.minecraft.world.entity.item.ItemEntity(k.level(),
                        k.pos().getX() + 0.5, k.pos().getY() + 0.5, k.pos().getZ() + 0.5, left);
                    drop.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
                    drop.setUnlimitedLifetime();
                    k.level().addFreshEntity(drop);
                } else {
                    returned++;
                }
            }
        }
    }

    /** What of s does not go into c (null: none). */
    private static ItemStack put(Container c, ItemStack s) {
        ItemStack left = s;
        if (c == null) {
            return left;
        }
        for (int i = 0; i < c.getContainerSize() && !left.isEmpty(); i++) {
            ItemStack there = c.getItem(i);
            if (there.isEmpty() && c.canPlaceItem(i, left)) {
                c.setItem(i, left);
                left = ItemStack.EMPTY;
            } else if (ItemStack.isSameItemSameComponents(there, left) && there.getCount() < there.getMaxStackSize()) {
                int move = Math.min(left.getCount(), there.getMaxStackSize() - there.getCount());
                there.grow(move);
                left.shrink(move);
            }
        }
        c.setChanged();
        return left;
    }

    private static List<Container> near(Kept k) {
        List<Container> out = new ArrayList<>();
        // (r113) the chunks round it too, and twenty-four blocks: where a hall's chests have moved next door nothing is set on the floor
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                net.minecraft.world.level.chunk.LevelChunk ch = k.level().getChunkSource().getChunkNow((k.pos().getX() >> 4) + dx, (k.pos().getZ() >> 4) + dz);
                if (ch == null) {
                    continue;
                }
                for (BlockEntity be : ch.getBlockEntities().values()) {
                    if (be instanceof Container c && !be.getBlockPos().equals(k.pos()) && be.getBlockPos().distSqr(k.pos()) <= 576) {
                        out.add(c);
                    }
                }
            }
        }
        out.sort(java.util.Comparator.comparingDouble(c -> ((BlockEntity) c).getBlockPos().distSqr(k.pos())));
        return out;
    }
}
