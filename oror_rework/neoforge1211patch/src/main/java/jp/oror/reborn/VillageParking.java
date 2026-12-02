package jp.oror.reborn;

import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r86, the user: "陸上にも置いてねきちんと") A village's or kingdom's tank and jet stand on its land, where they can be seen,
 * not kept out of the world until a fight.
 * <p>
 * VillageVehicles (v0.17.15) kept a village's machines "in its motor pool": not in the world at all; a tank or jet was made
 * at the pool when something serious came, and put away (taken out of the world) when the fight was over. And the pool
 * was any patch the right size and level near the village's middle, whatever it was: a flat roof, a road, a field (crops
 * are replaceable), a dock's planks. Now:
 * <ul>
 * <li>the motor pool is a patch of the land itself: natural ground (grass, dirt, sand, stone, snow; no road, no field, no
 * planks or anything built), level, dry, open to the sky, with nothing built within two blocks of it, 10 to 40 blocks
 * from the village's middle and at most 6 above or below it; once a machine stands there, that is the pool;</li>
 * <li>between fights the village's tank stands at its pool, its jet (when there is room: a level open patch fifteen
 * across) beside it, facing out from the village; no one aboard; a player cannot board them or break them;</li>
 * <li>when the village sends a machine out, the one standing is taken away as the crewed one appears in its place (the
 * same spot), and it is back when the machine is put away again.</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class VillageParking {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Village");
    public static final String TAG = "oror_village_parked";
    private static final String[] TANKS = {"m_1a_2", "t_90a", "ztz_99a"};
    private static final String[] JETS = {"j_16", "a_10a"};
    /** For CI: machines put at their pools, taken away for a sortie, pools chosen, pools refused. */
    public static int parked, lifted, chosen, refused;

    private VillageParking() {
    }

    private static EntityType<?> type(String[] ids) {
        for (String id : ids) {
            ResourceLocation rl = ResourceLocation.fromNamespaceAndPath("superbwarfare", id);
            if (BuiltInRegistries.ENTITY_TYPE.containsKey(rl)) {
                return BuiltInRegistries.ENTITY_TYPE.get(rl);
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the ground

    /** Ground a machine may stand on: the land's own. */
    static boolean natural(BlockState s) {
        return (s.is(BlockTags.DIRT) && !s.is(Blocks.FARMLAND) && !s.is(Blocks.DIRT_PATH) && !s.is(Blocks.MUD))
            || s.is(BlockTags.SAND) || s.is(BlockTags.BASE_STONE_OVERWORLD) || s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.CLAY)
            || s.is(Blocks.COARSE_DIRT) || s.is(Blocks.PODZOL) || s.is(Blocks.MYCELIUM);
    }

    /** Open air or what grows on the ground (grass, flowers, snow): a machine stands in it. */
    private static boolean open(BlockState s) {
        return s.isAir() || (s.canBeReplaced() && s.getFluidState().isEmpty() && !s.is(BlockTags.CROPS));
    }

    /** A pool for a machine half `r` across at p (p's y: the first block above the ground). */
    static boolean good(ServerLevel sl, BlockPos p, int r) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = -r - 2; x <= r + 2; x++) {
            for (int z = -r - 2; z <= r + 2; z++) {
                boolean in = Math.abs(x) <= r && Math.abs(z) <= r;
                int top = sl.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getX() + x, p.getZ() + z);
                if (in) {
                    if (Math.abs(top - p.getY()) > 1) {
                        return false;
                    }
                    BlockState ground = sl.getBlockState(m.set(p.getX() + x, top - 1, p.getZ() + z));
                    if (!natural(ground) || !sl.getFluidState(m).isEmpty()) {
                        return false;
                    }
                }
                // nothing built over it or beside it (a house's wall, a fence, a lamp post), up to five blocks
                for (int y = 0; y < 5; y++) {
                    BlockState s = sl.getBlockState(m.set(p.getX() + x, top + y, p.getZ() + z));
                    if (!open(s) && !s.is(BlockTags.LEAVES) && !s.is(BlockTags.LOGS)) {
                        return false;
                    }
                    if (in && !open(s)) {
                        return false;
                    }
                }
                if (in && !sl.canSeeSky(m.set(p.getX() + x, top, p.getZ() + z))) {
                    return false;
                }
            }
        }
        return true;
    }

    /** The village's motor pool: where its machine stands already, else the land's best patch near its middle. */
    static BlockPos pool(ServerLevel sl, VillageWork.Survey s) {
        Entity standing = standing(sl, s.village, "tank");
        if (standing != null) {
            BlockPos at = standing.blockPosition();
            s.pool = at;
            return at;
        }
        if (s.pool != null && good(sl, s.pool, 2)) {
            return s.pool;
        }
        BlockPos c = s.village.center;
        for (int d = 10; d <= 40; d += 3) {
            int steps = Math.max(8, d / 2);
            for (int i = 0; i < steps; i++) {
                double a = (i + (d % 7) * 0.13) * Math.PI * 2.0 / steps;
                int x = c.getX() + (int) Math.round(Math.cos(a) * d), z = c.getZ() + (int) Math.round(Math.sin(a) * d);
                if (!sl.hasChunkAt(new BlockPos(x, 0, z))) {
                    continue;
                }
                BlockPos p = new BlockPos(x, sl.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
                if (Math.abs(p.getY() - c.getY()) <= 6 && good(sl, p, 2)) {
                    s.pool = p;
                    chosen++;
                    return p;
                }
            }
        }
        // no such patch of the land (a village built over stone or on its own paving): a level dry patch on what is not a
        // roof, a floor of planks or a field, as before (VillageFlights.clear), open to the sky
        for (int d = 10; d <= 40; d += 3) {
            for (int i = 0; i < 16; i++) {
                double a = i * Math.PI / 8.0;
                int x = c.getX() + (int) Math.round(Math.cos(a) * d), z = c.getZ() + (int) Math.round(Math.sin(a) * d);
                if (!sl.hasChunkAt(new BlockPos(x, 0, z))) {
                    continue;
                }
                BlockPos p = new BlockPos(x, sl.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
                BlockState ground = sl.getBlockState(p.below());
                if (Math.abs(p.getY() - c.getY()) <= 6 && VillageFlights.clear(sl, p) && sl.canSeeSky(p) && ground.isSolid()
                    && !ground.is(BlockTags.PLANKS) && !ground.is(BlockTags.SLABS) && !ground.is(BlockTags.STAIRS) && !ground.is(BlockTags.LOGS)
                    && !ground.is(BlockTags.LEAVES) && !ground.is(BlockTags.WOOL) && !ground.is(Blocks.FARMLAND) && !ground.is(BlockTags.TERRACOTTA)) {
                    s.pool = p;
                    chosen++;
                    return p;
                }
            }
        }
        refused++;
        return null;
    }

    /** Where the jet stands: a level open patch fifteen across beside the pool. */
    private static BlockPos apron(ServerLevel sl, VillageWork.Survey s, BlockPos pool) {
        Entity standing = standing(sl, s.village, "jet");
        if (standing != null) {
            return standing.blockPosition();
        }
        for (int d = 12; d <= 36; d += 4) {
            for (int i = 0; i < 12; i++) {
                double a = i * Math.PI / 6.0;
                int x = pool.getX() + (int) Math.round(Math.cos(a) * d), z = pool.getZ() + (int) Math.round(Math.sin(a) * d);
                if (!sl.hasChunkAt(new BlockPos(x, 0, z))) {
                    continue;
                }
                BlockPos p = new BlockPos(x, sl.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
                if (Math.abs(p.getY() - pool.getY()) <= 4 && good(sl, p, 7)) {
                    return p;
                }
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the machines standing

    static List<Entity> standingAll(ServerLevel sl, VillageLedger.Village v) {
        return sl.getEntities((Entity) null, new AABB(v.center).inflate(64.0, 32.0, 64.0),
            e -> e.getTags().contains(TAG) && v.id.equals(e.getPersistentData().hasUUID("OrorParkedVillage")
                ? e.getPersistentData().getUUID("OrorParkedVillage") : null));
    }

    static Entity standing(ServerLevel sl, VillageLedger.Village v, String kind) {
        for (Entity e : standingAll(sl, v)) {
            if (kind.equals(e.getPersistentData().getString("OrorParkedKind"))) {
                return e;
            }
        }
        return null;
    }

    /** After the village's review: what it has stands at its pool; what it has no more, or has out, does not. */
    static void review(ServerLevel sl, VillageWork.Survey s, VillageProgress.Record r) {
        if (!VillageVehicles.present() || r == null || s == null || s.village == null) {
            return;
        }
        String vehicles = r.vehicles == null ? "" : r.vehicles;
        String out = r.sortie != null ? r.sortie.getString("Kind") : "";
        java.util.Set<String> seen = new java.util.HashSet<>();
        for (Entity e : standingAll(sl, s.village)) {
            String kind = e.getPersistentData().getString("OrorParkedKind");
            if (!vehicles.contains(kind + ",") || kind.equals(out) || !seen.add(kind)) {
                e.discard();
            }
        }
        BlockPos pool = null;
        for (String kind : new String[] {"tank", "jet"}) {
            if (!vehicles.contains(kind + ",") || kind.equals(out) || seen.contains(kind)) {
                continue;
            }
            if (pool == null) {
                pool = pool(sl, s);
                if (pool == null) {
                    return;
                }
            }
            BlockPos at = kind.equals("tank") ? pool : apron(sl, s, pool);
            if (at != null) {
                park(sl, s.village, kind, at);
            }
        }
    }

    private static void park(ServerLevel sl, VillageLedger.Village v, String kind, BlockPos at) {
        EntityType<?> type = type(kind.equals("jet") ? JETS : TANKS);
        if (type == null) {
            return;
        }
        Entity e = type.create(sl);
        if (e == null) {
            return;
        }
        // facing out from the village's middle
        double dx = at.getX() - v.center.getX(), dz = at.getZ() - v.center.getZ();
        float yaw = dx * dx + dz * dz < 1 ? 0F : (float) (Math.atan2(dz, dx) * 180.0 / Math.PI) - 90.0F;
        e.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, yaw, 0F);
        e.addTag(TAG);
        e.getPersistentData().putUUID("OrorParkedVillage", v.id);
        e.getPersistentData().putString("OrorParkedKind", kind);
        e.setInvulnerable(true);
        if (sl.addFreshEntity(e)) {
            parked++;
            if (parked <= 4) {
                LOG.info("VILLAGE-PARKED {\"kind\":\"{}\",\"at\":\"{}\",\"ground\":\"{}\",\"village\":\"{}\"}", kind, at.toShortString(),
                    BuiltInRegistries.BLOCK.getKey(sl.getBlockState(at.below()).getBlock()).getPath(), v.center.toShortString());
            }
        }
    }

    /** The village sends a machine out: the one standing goes as the crewed one comes in its place. */
    static void leaving(ServerLevel sl, VillageWork.Survey s, String kind) {
        if (s == null || s.village == null) {
            return;
        }
        Entity e = standing(sl, s.village, kind);
        if (e != null) {
            e.discard();
            lifted++;
        }
    }

    /** A machine standing at a pool is the village's: no player boards it. */
    @SubscribeEvent
    public static void interact(PlayerInteractEvent.EntityInteract e) {
        if (e.getTarget().getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void interactAt(PlayerInteractEvent.EntityInteractSpecific e) {
        if (e.getTarget().getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    /** The jet's or tank's id that would stand, for CI. */
    static String kindOf(Entity e) {
        return e.getPersistentData().getString("OrorParkedKind");
    }

    static UUID villageOf(Entity e) {
        return e.getPersistentData().hasUUID("OrorParkedVillage") ? e.getPersistentData().getUUID("OrorParkedVillage") : null;
    }
}
