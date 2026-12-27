package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.common.Tags;

/**
 * (r117, the user: "防衛で邪悪は移動略奪") What the raiders of the air (sky/SkyRaid) may know of a place and take from it: a share of what its people have laid up for building, and out of the chests of its own store the
 * harvest, the wood, the stone, the metal. Never a chest a player has set, never the treasure of a castle, never anything else that lies in the store.
 */
public final class Booty {
    public record Town(UUID id, BlockPos mid, int half, int stage, String style, String name, BlockPos store, AABB castle) {
    }

    private Booty() {
    }

    private static Town town(ServerLevel l, Realm r) {
        BlockPos store = null;
        for (Lot o : r.lots) {
            if (o.done && o.plan.equals("store")) {
                store = o.middle();
            }
        }
        Lot k = r.castle();
        AABB castle = k == null || !k.done ? null : new AABB(k.x, k.y, k.z, k.x + k.w, k.y + k.h, k.z + k.d);
        return new Town(r.id, r.center, r.half, r.stage(), Style.of(r).id(), Realms.name(l, r), store, castle);
    }

    private static Realm realm(ServerLevel l, UUID id) {
        for (Realm r : Realms.get(l).all()) {
            if (r.id.equals(id)) {
                return r;
            }
        }
        return null;
    }

    /** The villagers' places that have come so far. */
    public static List<Town> folk(ServerLevel l, int stage) {
        List<Town> out = new ArrayList<>();
        for (Realm r : Realms.get(l).all()) {
            if (!r.dark && r.settled && r.stage() >= stage) {
                out.add(town(l, r));
            }
        }
        return out;
    }

    public static Town of(ServerLevel l, UUID id) {
        Realm r = id == null ? null : realm(l, id);
        return r == null ? null : town(l, r);
    }

    /** The chests of its store, where they stand open to whoever comes in. */
    public static List<BlockPos> chests(ServerLevel l, UUID id) {
        Realm r = realm(l, id);
        List<BlockPos> out = new ArrayList<>();
        if (r != null) {
            for (RandomizableContainerBlockEntity c : Keeper.chests(l, r)) {
                for (Lot o : r.lots) {
                    if (o.plan.equals("store") && o.box(1).isInside(c.getBlockPos())) {
                        out.add(c.getBlockPos());
                        break;
                    }
                }
            }
        }
        return out;
    }

    private static boolean goods(ItemStack s) {
        return s.is(Tags.Items.CROPS) || s.is(Tags.Items.FOODS) || s.is(Tags.Items.INGOTS) || s.is(Tags.Items.RAW_MATERIALS) || s.is(Tags.Items.NUGGETS) || s.is(ItemTags.COALS) || s.is(ItemTags.LOGS)
            || s.is(ItemTags.PLANKS) || s.is(Tags.Items.COBBLESTONES) || s.is(Tags.Items.STONES) || s.is(Tags.Items.SEEDS) || s.is(Tags.Items.LEATHERS) || s.is(ItemTags.WOOL) || s.is(Tags.Items.GEMS_EMERALD);
    }

    /** One man's armful out of that chest. */
    public static List<ItemStack> take(ServerLevel l, BlockPos chest, int stacks) {
        List<ItemStack> out = new ArrayList<>();
        if (l.isLoaded(chest) && l.getBlockEntity(chest) instanceof RandomizableContainerBlockEntity c && c.getLootTable() == null) {
            Keeper.lid(l, chest, true);
            for (int i = 0; i < c.getContainerSize() && out.size() < stacks; i++) {
                if (goods(c.getItem(i))) {
                    out.add(c.removeItemNoUpdate(i));
                }
            }
            c.setChanged();
            Keeper.lid(l, chest, false);
        }
        return out;
    }

    /** Out of what they have laid up for building: so great a part of it. */
    public static int stores(ServerLevel l, UUID id, double part, int most) {
        Realm r = realm(l, id);
        if (r == null || Realms.hurry) {
            return 0;
        }
        int n = (int) Math.min(most, r.store * part);
        r.store -= n;
        Realms.get(l).setDirty();
        return n;
    }

    public static void give(ServerLevel l, UUID id, int points, List<ItemStack> goods) {
        Realm r = id == null ? null : realm(l, id);
        if (r != null) {
            r.store += points;
            for (ItemStack s : goods) {
                r.store += s.getCount();
            }
            Realms.get(l).setDirty();
        }
    }

    public static void tell(ServerLevel l, UUID id, String text, boolean everyone) {
        Realm r = id == null ? null : realm(l, id);
        if (r != null) {
            Realms.tell(l, r, text, everyone);
        }
    }

    /** Where that country's ship lies when she is at home; null: it has no dock any more. */
    public static BlockPos dock(ServerLevel l, UUID id) {
        Realm r = id == null ? null : realm(l, id);
        Lot d = r == null ? null : SkyDock.dock(r);
        return d == null ? null : d.middle();
    }
}
