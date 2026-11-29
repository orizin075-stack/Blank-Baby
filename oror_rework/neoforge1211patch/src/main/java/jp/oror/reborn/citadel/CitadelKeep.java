package jp.oror.reborn.citadel;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.Containers;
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
            for (ItemStack s : k.items()) {
                ItemStack left = s;
                if (into != null) {
                    for (int i = 0; i < into.getContainerSize() && !left.isEmpty(); i++) {
                        ItemStack there = into.getItem(i);
                        if (there.isEmpty() && into.canPlaceItem(i, left)) {
                            into.setItem(i, left);
                            left = ItemStack.EMPTY;
                        } else if (ItemStack.isSameItemSameComponents(there, left) && there.getCount() < there.getMaxStackSize()) {
                            int move = Math.min(left.getCount(), there.getMaxStackSize() - there.getCount());
                            there.grow(move);
                            left.shrink(move);
                        }
                    }
                }
                if (!left.isEmpty()) {
                    Containers.dropItemStack(k.level(), k.pos().getX() + 0.5, k.pos().getY() + 1.0, k.pos().getZ() + 0.5, left);
                    dropped += left.getCount();
                } else {
                    returned++;
                }
            }
            if (into != null) {
                into.setChanged();
            }
        }
    }
}
