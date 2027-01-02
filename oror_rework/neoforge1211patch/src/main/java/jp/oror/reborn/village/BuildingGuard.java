package jp.oror.reborn.village;

import jp.oror.reborn.VillageLedger;
import jp.oror.reborn.citadel.CitadelSites;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.ChunkPos;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityMobGriefingEvent;
import net.neoforged.neoforge.event.level.ExplosionEvent;

/**
 * (053) The buildings of the capital and of villages kept from their own people (the user: the palace's entrance and
 * villages broken).
 * <ul>
 * <li>The villagers' miners dig only underground: not a block open to the sky (a yard, a field, a path), nor where the
 * capital stands (above three blocks under its ground), and no longer calcite (the capital's white walls) nor grass
 * blocks (data/oror_supreme_bosses/tags/block/miner_tunnel.json); they were digging through what lay between their
 * workshop and a vein, up to two blocks above their workshop's floor (MinerGuardMixin).</li>
 * <li>Villagers build no huts in the capital (their 5 x 5 huts, begun wherever a ring round the village's middle
 * was clear: the palace's forecourt, the streets, before doors, and left half built while they waited for planks: the
 * entrances blocked and the buildings unfinished the user found), and in a village not within four blocks of a door, a
 * bell, a workstation or a path (VillagerBuildMixin); a hut begun in the capital is given up.</li>
 * <li>An explosion in the capital or in a village breaks no blocks unless a player or a monster made it: the
 * kingdom's turrets and tanks, the royals' and the villagers' guns and spells hurt what they hit, not the town they
 * defend (explosions break blocks elsewhere, as 049 asked).</li>
 * <li>(059f) No hostile mob takes a block of the capital (EntityMobGriefingEvent): an enderman carrying its blocks away,
 * a ravager trampling its hedges and crops, a zombie breaking its doors, a wither tearing through it, a silverfish in
 * its stone. The villagers' own work (their farmers' harvest) is as it was. No fire burns in it either
 * (CapitalFireMixin).</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class BuildingGuard {
    private BuildingGuard() {
    }

    /** Within the capital's footprint (any citadel's), above dy levels under its ground. */
    public static boolean inCapital(BlockPos p, int below) {
        CitadelSites.Site s = CitadelSites.nearest(p, 0);
        if (s == null) {
            return false;
        }
        ChunkPos c = new ChunkPos(p);
        return s.contains(c.x, c.z, 1) && p.getY() > s.ground() - below;
    }

    public static boolean inVillage(ServerLevel sl, BlockPos p) {
        VillageLedger.Village v = VillageLedger.get(sl).nearest(p);
        return v != null && v.contains(p);
    }

    private static final java.util.Map<Long, Boolean> SPARED = new java.util.HashMap<>();
    private static long sparedAt;

    /**
     * (r113, the wild raid on the capital: 5,277 blocks of its walls and 15,000 in all gone under the dragons' feet and breath in half a minute) What a beast's body and
     * breath leave whole: OROR's buildings and stages as before, and now the capital and the villages, as the guards' notes had long said.
     */
    public static boolean spared(net.minecraft.world.level.Level level, BlockPos pos) {
        if (jp.oror.reborn.worldgen.StructureGuard.insideOrUnder(level, pos)) {
            return true;
        }
        if (!(level instanceof ServerLevel sl) || !level.dimension().equals(net.minecraft.world.level.Level.OVERWORLD)) {
            return false;
        }
        long now = level.getGameTime();
        if (now != sparedAt) {
            sparedAt = now;
            SPARED.clear();
        }
        // asked for every block about a dragon: once a tick for each chunk
        return SPARED.computeIfAbsent(ChunkPos.asLong(pos.getX() >> 4, pos.getZ() >> 4), k -> inCapital(new BlockPos(pos.getX(), 4096, pos.getZ()), 0) || inVillage(sl, pos));
    }

    /** May villagers begin a 5 x 5 hut with this corner (before their own rules)? */
    public static boolean hutMay(ServerLevel sl, BlockPos corner) {
        if (inCapital(corner, 64)) {
            return false;
        }
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int x = -4; x <= 8; x++) {
            for (int z = -4; z <= 8; z++) {
                for (int y = -1; y <= 3; y++) {
                    net.minecraft.world.level.block.state.BlockState st = sl.getBlockState(q.set(corner.getX() + x, corner.getY() + y, corner.getZ() + z));
                    if (st.is(net.minecraft.tags.BlockTags.DOORS) || st.is(net.minecraft.world.level.block.Blocks.BELL)
                        || st.is(net.minecraft.world.level.block.Blocks.DIRT_PATH) || st.is(net.minecraft.tags.BlockTags.BEDS)
                        || st.is(net.minecraft.tags.BlockTags.FENCE_GATES) || workstation(st)) {
                        return false;
                    }
                    // (r84) a road's stones (gravel, cobbles, bricks) where the house would stand, or a block over it
                    if (x >= -1 && x <= 5 && z >= -1 && z <= 5 && y <= 0 && road(st)) {
                        jp.oror.reborn.village.HutKeeper.refused++;
                        return false;
                    }
                }
            }
        }
        // (r84) nor across another building or street the world generated (a village's own streets and houses, any
        // mod's structure): the houses were going up in their yards and on their roads
        net.minecraft.world.level.levelgen.structure.BoundingBox plot = new net.minecraft.world.level.levelgen.structure.BoundingBox(
            corner.getX() - 2, corner.getY() - 2, corner.getZ() - 2, corner.getX() + 6, corner.getY() + 5, corner.getZ() + 6);
        for (int cx = (corner.getX() - 2) >> 4; cx <= (corner.getX() + 6) >> 4; cx++) {
            for (int cz = (corner.getZ() - 2) >> 4; cz <= (corner.getZ() + 6) >> 4; cz++) {
                if (sl.getChunkSource().getChunkNow(cx, cz) == null) {
                    return false;
                }
                for (var start : sl.structureManager().startsForStructure(new ChunkPos(cx, cz), s -> true)) {
                    for (var piece : start.getPieces()) {
                        if (piece.getBoundingBox().intersects(plot)) {
                            jp.oror.reborn.village.HutKeeper.refused++;
                            return false;
                        }
                    }
                }
            }
        }
        return true;
    }

    /** What roads are laid with (a village's, a mod's, a player's). */
    private static boolean road(net.minecraft.world.level.block.state.BlockState st) {
        return st.is(net.minecraft.world.level.block.Blocks.GRAVEL) || st.is(net.minecraft.world.level.block.Blocks.COBBLESTONE)
            || st.is(net.minecraft.world.level.block.Blocks.MOSSY_COBBLESTONE) || st.is(net.minecraft.tags.BlockTags.STONE_BRICKS)
            || st.is(net.minecraft.world.level.block.Blocks.SMOOTH_SANDSTONE) || st.is(net.minecraft.world.level.block.Blocks.PACKED_MUD)
            || st.is(net.minecraft.world.level.block.Blocks.COARSE_DIRT) || st.is(net.minecraft.tags.BlockTags.SLABS)
            || st.is(net.minecraft.tags.BlockTags.STAIRS) || st.is(net.minecraft.world.level.block.Blocks.POLISHED_ANDESITE);
    }

    private static boolean workstation(net.minecraft.world.level.block.state.BlockState st) {
        return net.minecraft.world.entity.ai.village.poi.PoiTypes.forState(st).isPresent();
    }

    /** May a villager's miner dig here (before its own rules)? */
    public static boolean minerMay(ServerLevel sl, BlockPos p) {
        return !sl.canSeeSky(p.above()) && !inCapital(p, 3) && !jp.oror.reborn.realm.Realms.built(sl, p);   // (r114) nor under the houses their own town has built
    }

    private static boolean hostile(Entity e) {
        if (e instanceof Projectile pr && pr.getOwner() != null) {
            e = pr.getOwner();
        }
        return e instanceof Player || e instanceof Enemy;
    }

    public static int blastsStopped, blocksSpared, griefStopped, firesOut;

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void grief(EntityMobGriefingEvent e) {
        Entity who = e.getEntity();
        // (r66) no mob of any kind takes blocks from one of OROR's stages (Ice and Fire's fire dragons tore the chaos
        // citadel's floor up round its spawner: 208 blocks there at placing, 87 two seconds later, 11 dragons by it)
        if (e.canGrief() && who != null && !who.level().isClientSide && !(who instanceof Player) && who.level() instanceof ServerLevel
            // villagers farm and build in their own houses, and the capital has its own rule (above and CAPITAL-SHIELD)
            && !(who instanceof net.minecraft.world.entity.npc.AbstractVillager) && !inCapital(who.blockPosition(), 64)
            && (jp.oror.reborn.worldgen.StructureGuard.inside(who.level(), who.blockPosition()) || jp.oror.reborn.worldgen.StructureGuard.inside(who.level(), who.blockPosition().below(2)))) {
            e.setCanGrief(false);
            griefStopped++;
            if (GRIEF_SEEN.add(who.getType()) && stageGriefLogged++ < 20) {
                LOG.info("STAGE-GRIEF {\"by\":\"{}\",\"at\":\"{}\"}", who.getType().toShortString(), who.blockPosition().toShortString());
            }
            return;
        }
        if (!e.canGrief() || who == null || who.level().isClientSide || !(who instanceof Enemy || who instanceof net.minecraft.world.entity.boss.wither.WitherBoss)) {
            return;
        }
        if (inCapital(who.blockPosition(), 64)) {
            e.setCanGrief(false);
            griefStopped++;
        }
    }

    /**
     * (058) No explosion takes a block of the capital or of a village, whoever set it off, and none of a god's, the
     * king's or a rebel lord's takes a block anywhere (the user's broken buildings). Until now a player's or a hostile mob's explosion went
     * through (049), and one whose centre lay outside a town took the houses at its edge. Block by block now: what lies
     * in the capital or a village stays; the rest of the crater is as it was. What an explosion does to bodies is not
     * touched.
     */
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void blast(ExplosionEvent.Detonate e) {
        if (!(e.getLevel() instanceof ServerLevel sl) || e.getAffectedBlocks().isEmpty()) {
            return;
        }
        Entity direct = e.getExplosion().getDirectSourceEntity(), indirect = e.getExplosion().getIndirectSourceEntity();
        int before = e.getAffectedBlocks().size();
        if (ororBeing(direct) || ororBeing(indirect)) {
            e.getAffectedBlocks().clear();
        } else {
            Entity by = indirect != null ? indirect : direct;
            if (by instanceof net.minecraft.world.entity.Mob || by instanceof Projectile) {        // (r118) a country's own guns
                e.getAffectedBlocks().removeIf(p -> jp.oror.reborn.realm.Realms.ownShot(sl, p, by));
            }
            BlockPos at = BlockPos.containing(e.getExplosion().center());
            CitadelSites.Site site = CitadelSites.nearest(at, 0);
            VillageLedger.Village village = VillageLedger.get(sl).nearest(at);
            if (site != null || village != null) {
                e.getAffectedBlocks().removeIf(p -> inCapital(p, 64) || village != null && village.contains(p));
            }
            // (r66) nor a block of one of OROR's own stages (a god's citadel, the laboratory, the sanctum, the theatre):
            // the dungeon minions' blasts took the chaos citadel's floor round its spawner (GODS-RESULT, 165 blocks)
            int had = e.getAffectedBlocks().size();
            java.util.Map<Long, java.util.List<net.minecraft.world.level.levelgen.structure.StructureStart>> stages = new java.util.HashMap<>();
            e.getAffectedBlocks().removeIf(p -> stage(sl, p, stages));
            if ((e.getAffectedBlocks().size() < had || jp.oror.reborn.worldgen.StructureGuard.inside(sl, at)) && stageBlastsLogged++ < 20) {
                LOG.info("STAGE-BLAST {\"at\":\"{}\",\"by\":\"{}\",\"spared\":{}}", at.toShortString(),
                    direct == null ? (indirect == null ? "-" : indirect.getType().toShortString()) : direct.getType().toShortString(), had - e.getAffectedBlocks().size());
            }
        }
        int spared = before - e.getAffectedBlocks().size();
        if (spared > 0) {
            blastsStopped++;
            blocksSpared += spared;
        }
    }

    static int stageBlastsLogged, stageGriefLogged, dragonSpared;
    public static int shotsSpared;

    /** (r69) A block a Superb Warfare round breaks by itself (ShotBlockGuardMixin): kept if it is the capital's, a village's or a stage's. */
    public static boolean shotSpared(ServerLevel sl, BlockPos p) {
        if (!sl.getServer().isSameThread()) {
            return false;
        }
        // (r70) the place first (most blocks broken are nowhere guarded), the stack only for a guarded one
        if (!guarded(sl, p)) {
            return false;
        }
        String via = sbwVia();
        return via != null && keptFromShot(sl, p, via);
    }

    /** (r118) What flies now, on the server's own thread, if it is a shot. */
    private static Entity flying;

    /** (called by perf/EntityTickHub, last of all) */
    public static void flies(net.neoforged.neoforge.event.tick.EntityTickEvent.Pre e) {
        if (!e.getEntity().level().isClientSide) {
            flying = e.getEntity() instanceof Projectile ? e.getEntity() : null;
        }
    }

    /** The capital's, a village's or one of OROR's stages', or a country's own that its own gunner strikes. */
    private static boolean guarded(ServerLevel sl, BlockPos p) {
        if (inCapital(p, 64) || flying != null && jp.oror.reborn.realm.Realms.ownShot(sl, p, flying)) {
            return true;
        }
        VillageLedger.Village village = VillageLedger.get(sl).nearest(p);
        return village != null && village.contains(p) || stage(sl, p, new java.util.HashMap<>());
    }

    private static final java.util.Map<String, Integer> SHOT_VIA = new java.util.HashMap<>();
    private static int removalsLogged;
    /** (r111) the ways OROR's own code took a stage's block, each told once */
    private static final java.util.Set<String> OROR_REMOVERS = new java.util.HashSet<>();

    /**
     * (r69, second look) A block set to air or to a fluid on the server thread (ShotBlockGuardMixin): kept if Superb
     * Warfare's round, explosion or beam is taking it and it is the capital's, a village's or a stage's. In CI also logs
     * (STAGE-REMOVED, the first 30) whatever else takes a stage's block that is not a player, OROR itself or the world's
     * own ticking, so that the next hole has a name.
     */
    public static boolean removalSpared(ServerLevel sl, BlockPos p) {
        if (!sl.getServer().isSameThread()) {
            return false;
        }
        net.minecraft.world.level.block.state.BlockState old = sl.getBlockState(p);
        if (old.isAir() || old.getBlock() instanceof net.minecraft.world.level.block.LiquidBlock) {
            return false;
        }
        if (!guarded(sl, p)) {
            return false;
        }
        String via = sbwVia();
        if (via != null) {
            return keptFromShot(sl, p, via);
        }
        if (removalsLogged < 30 && CI && stage(sl, p, new java.util.HashMap<>())) {
            String who = StackWalker.getInstance().walk(f -> {
                java.util.List<String> fr = f.limit(64).map(s -> s.getClassName() + "." + s.getMethodName()).toList();
                // (r111) OROR's own code is told too, each way once (STAGE-REMOVED "oror"): the elseria citadel's floor
                // edge lost the ground under it by the gun post check's lanes, and nothing else had been named
                if (fr.stream().anyMatch(c -> c.startsWith("net.minecraft.server.level.ServerPlayerGameMode") || c.startsWith("net.minecraft.world.level.levelgen.")
                    || c.startsWith("net.minecraft.world.level.material.") || c.contains("randomTick") || c.contains("tickBlock") || c.contains("tickFluid"))
                    && fr.stream().noneMatch(c -> c.startsWith("net.minecraft.world.level.block.FireBlock"))) {
                    return null;
                }
                return String.join(" < ", fr.stream().filter(c -> !c.startsWith("java.") && !c.startsWith("jdk.") && !c.startsWith("jp.oror.reborn.village.BuildingGuard")
                    && !c.startsWith("jp.oror.reborn.mixin.ShotBlockGuardMixin")).limit(24).toList());
            });
            boolean ours = who != null && java.util.Arrays.stream(who.split(" < ")).anyMatch(c -> c.startsWith("jp.oror.") && !c.startsWith("jp.oror.reborn.mixin."));
            if (who != null && (!ours || OROR_REMOVERS.add(who.length() > 600 ? who.substring(0, 600) : who))) {
                removalsLogged++;
                LOG.info("STAGE-REMOVED {\"at\":\"{}\",\"block\":\"{}\",\"oror\":{},\"by\":\"{}\"}", p.toShortString(),
                    net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(old.getBlock()), ours, who);
            }
        }
        return false;
    }

    private static final boolean CI = !System.getProperty("oror.ci", "").isEmpty();

    /** The Superb Warfare round, explosion or beam taking a block now (its class and method), or null; a vehicle pushing through is not one. */
    private static String sbwVia() {
        return StackWalker.getInstance().walk(f -> {
            String found = null;
            for (StackWalker.StackFrame s : (Iterable<StackWalker.StackFrame>) f.limit(64)::iterator) {
                String c = s.getClassName();
                if (c.startsWith("com.atsuishio.superbwarfare.entity.vehicle.utils.VehicleMotionUtils")) {
                    return null;
                }
                if (found == null && (c.startsWith("com.atsuishio.superbwarfare.entity.projectile.") || c.startsWith("com.atsuishio.superbwarfare.tools.CustomExplosion")
                    || c.startsWith("com.atsuishio.superbwarfare.entity.vehicle.AnnihilatorEntity"))) {
                    found = c.substring(c.lastIndexOf('.') + 1) + "." + s.getMethodName();
                }
            }
            return found;
        });
    }

    private static boolean keptFromShot(ServerLevel sl, BlockPos p, String via) {
        int n = SHOT_VIA.merge(via, 1, Integer::sum);
        if (shotsSpared++ < 20 || n <= 3) {
            LOG.info("STAGE-SHOT {\"at\":\"{}\",\"block\":\"{}\",\"via\":\"{}\",\"spared\":{}}", p.toShortString(),
                net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(sl.getBlockState(p).getBlock()), via, shotsSpared);
        }
        return true;
    }

    /** (r66) A block of OROR's buildings an Ice and Fire dragon did not take (IafStageGuardMixin, IafDestructionStageMixin). */
    public static void dragonSpared(BlockPos pos) {
        if (dragonSpared++ % 200 == 0) {
            LOG.info("STAGE-DRAGON {\"spared\":{},\"at\":\"{}\"}", dragonSpared, pos.toShortString());
        }
    }
    private static final java.util.Set<net.minecraft.world.entity.EntityType<?>> GRIEF_SEEN = java.util.concurrent.ConcurrentHashMap.newKeySet();
    private static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger("OROR Buildings");

    /** In a piece of one of OROR's structures (but the capital and the villages, kept above, and the illagers' city)? */
    static boolean stage(ServerLevel sl, BlockPos p, java.util.Map<Long, java.util.List<net.minecraft.world.level.levelgen.structure.StructureStart>> cache) {
        net.minecraft.world.level.ChunkPos cp = new net.minecraft.world.level.ChunkPos(p);
        java.util.List<net.minecraft.world.level.levelgen.structure.StructureStart> starts = cache.computeIfAbsent(cp.toLong(), k -> {
            var reg = sl.registryAccess().registryOrThrow(net.minecraft.core.registries.Registries.STRUCTURE);
            return sl.structureManager().startsForStructure(cp, st -> {
                net.minecraft.resources.ResourceLocation id = reg.getKey(st);
                return id != null && id.getNamespace().equals("oror_supreme_bosses") && !id.getPath().equals("illager_city");
            });
        });
        // the pieces the world knows of here, or (a stage set out by hand, as the gods' check does) whose boxes StructureGuard holds
        // (r112) and the four blocks under one: Superb Warfare's shells took the dirt from under the elseria citadel's floor
        // edge (FootWatch: CannonShellEntity.afterHitBlock), which no box holds
        if (jp.oror.reborn.worldgen.StructureGuard.insideOrUnder(sl, p) && !inCapital(p, 64)) {
            return true;
        }
        for (net.minecraft.world.level.levelgen.structure.StructureStart start : starts) {
            for (net.minecraft.world.level.levelgen.structure.StructurePiece piece : start.getPieces()) {
                if (piece.getBoundingBox().isInside(p)) {
                    return true;
                }
            }
        }
        return false;
    }

    /** One of OROR's great beings (a god, the king, a rebel lord), or what it shot. */
    private static boolean ororBeing(Entity e) {
        if (e instanceof Projectile pr && pr.getOwner() != null) {
            e = pr.getOwner();
        }
        return e instanceof jp.oror.reborn.SupremeEntity
            || e instanceof jp.oror.reborn.royal.RoyalMob r && r.role() == jp.oror.reborn.royal.RoyalRole.KING
            || e != null && e.getPersistentData().getBoolean("OrorRebelLord");
    }

    // --------------------------------------------------------------------------------------------- the CI check

    public static volatile boolean shieldLogged;

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(net.minecraft.commands.Commands.literal("oror").then(net.minecraft.commands.Commands.literal("shield")
            .then(net.minecraft.commands.Commands.literal("test").requires(s -> s.hasPermission(2)).executes(c -> shieldTest(c.getSource())))));
    }

    /**
     * /oror shield test (059f): over the palace, a fire on a plank goes out at its first tick and the plank stays; a fire
     * on netherrack stays lit; a zombie there may not grief, a villager may as the game rule says, and a zombie far
     * outside the capital may as the rule says. Everything put back as it was. Logged as CAPITAL-SHIELD.
     */
    private static int shieldTest(net.minecraft.commands.CommandSourceStack src) {
        ServerLevel lv = src.getServer().overworld();
        CitadelSites.Site site = CitadelSites.capital();
        boolean rule = lv.getGameRules().getBoolean(net.minecraft.world.level.GameRules.RULE_MOBGRIEFING);
        String spotText = "none";
        boolean fireOut = false, plankKept = false, hearthLit = false, zombieIn = true, villagerIn = !rule, zombieOut = !rule;
        int firesBefore = firesOut, griefBefore = griefStopped;
        if (site != null) {
            BlockPos c = site.center();
            lv.getChunk(c.getX() >> 4, c.getZ() >> 4);
            BlockPos spot = null;
            for (int dy = 0; dy < 160 && spot == null; dy++) {
                BlockPos q = c.above(dy);
                if (lv.getBlockState(q).isAir() && lv.getBlockState(q.above()).isAir() && lv.getBlockState(q.above(2)).isAir()) {
                    spot = q;
                }
            }
            if (spot != null) {
                spotText = spot.toShortString();
                net.minecraft.world.level.block.state.BlockState was0 = lv.getBlockState(spot), was1 = lv.getBlockState(spot.above());
                BlockPos up = spot.above();
                lv.setBlock(spot, net.minecraft.world.level.block.Blocks.OAK_PLANKS.defaultBlockState(), 3);
                lv.setBlock(up, net.minecraft.world.level.block.Blocks.FIRE.defaultBlockState(), 3);
                lv.getBlockState(up).tick(lv, up, lv.random);
                fireOut = !lv.getBlockState(up).is(net.minecraft.world.level.block.Blocks.FIRE);
                plankKept = lv.getBlockState(spot).is(net.minecraft.world.level.block.Blocks.OAK_PLANKS);
                lv.setBlock(spot, net.minecraft.world.level.block.Blocks.NETHERRACK.defaultBlockState(), 3);
                lv.setBlock(up, net.minecraft.world.level.block.Blocks.FIRE.defaultBlockState(), 3);
                lv.getBlockState(up).tick(lv, up, lv.random);
                hearthLit = lv.getBlockState(up).is(net.minecraft.world.level.block.Blocks.FIRE);
                lv.setBlock(up, was1, 3);
                lv.setBlock(spot, was0, 3);
                net.minecraft.world.entity.monster.Zombie z = net.minecraft.world.entity.EntityType.ZOMBIE.create(lv);
                net.minecraft.world.entity.npc.Villager v = net.minecraft.world.entity.EntityType.VILLAGER.create(lv);
                if (z != null && v != null) {
                    z.moveTo(spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5);
                    v.moveTo(spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5);
                    zombieIn = net.neoforged.neoforge.event.EventHooks.canEntityGrief(lv, z);
                    villagerIn = net.neoforged.neoforge.event.EventHooks.canEntityGrief(lv, v);
                    z.moveTo(c.getX() + CitadelSites.SIZE * 16 + 400.5, spot.getY(), c.getZ() + 0.5);
                    zombieOut = net.neoforged.neoforge.event.EventHooks.canEntityGrief(lv, z);
                    z.discard();
                    v.discard();
                }
            }
        }
        boolean pass = site != null && fireOut && plankKept && hearthLit && !zombieIn && villagerIn == rule && zombieOut == rule;
        org.slf4j.LoggerFactory.getLogger("OROR Shield").info("CAPITAL-SHIELD {\"spot\":\"{}\",\"fireOut\":{},\"plankKept\":{},\"hearthLit\":{},"
            + "\"zombieGriefsIn\":{},\"villagerGriefsIn\":{},\"zombieGriefsOut\":{},\"rule\":{},\"firesOut\":{},\"griefStopped\":{},\"pass\":{}}",
            spotText, fireOut, plankKept, hearthLit, zombieIn, villagerIn, zombieOut, rule, firesOut - firesBefore, griefStopped - griefBefore, pass);
        shieldLogged = true;
        return 1;
    }
}
