package jp.oror.reborn.ci;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import com.mojang.datafixers.util.Pair;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.pieces.PiecesContainer;
import net.minecraft.world.level.levelgen.structure.pools.StructurePoolElement;
import net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool;
import net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.levelgen.structure.pools.SinglePoolElement;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r63) The 41 gods' citadels, rebuilt (the user: "神々の城塞も点検し直し 多分ひどいから"), as the game builds them: none
 * was ever near enough for the structure audit to find one, so each is started here with the game's own jigsaw
 * generation (its own height rule, rotation and biome rule) at a place of one of its biomes far out in its own
 * dimension, its chunks generated in full and the structure placed in them as /place does. (Run 194 started them all
 * at one row of chunks with any biome let through, and the game gave no start for any; now the reason is logged, and
 * a stage the world would not make is still set out by hand to be looked at, but the test fails.) Then StructureAudit's audit
 * (missing blocks, ground inside, floating columns, dark places to stand) and the god's seal: a player right-clicks it
 * and the god must rise over it (the seal only gives the god up if there is room for it). The god is sent away again.
 * One STRUCT-AUDIT and one GOD-SEAL line for each, then GODS-RESULT.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class GodCitadelTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");
    public static volatile boolean resultLogged;
    private static final int CHUNKS_PER_TICK = 6;
    private static final int SETTLE = 40;
    private static State state;

    private GodCitadelTest() {
    }

    private static final class State {
        int diagnosed;
        final StructureAudit.Run audit = new StructureAudit.Run();
        final List<ResourceKey<Structure>> keys = new ArrayList<>();
        int index;
        int phase;
        int wait;
        List<ChunkPos> chunks = new ArrayList<>();
        int done;
        int placed, sealsRisen, sealsTried;
        String gapsAtPlacing = "";
        java.util.Map<BlockPos, Integer> spawnersAtPlacing = new java.util.LinkedHashMap<>();
        final List<String> failed = new ArrayList<>();
        final List<String> notMade = new ArrayList<>();
        int made, naturals, rest;
        boolean natural;
        MinecraftServer server;
        long startedAt;
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("structures").then(Commands.literal("gods")
            .requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource().getServer().overworld())))));
    }

    private static int start(ServerLevel level) {
        if (state != null) {
            return 0;
        }
        State s = new State();
        s.audit.level = level;
        s.server = level.getServer();
        Registry<Structure> reg = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (ResourceKey<Structure> k : reg.registryKeySet()) {
            if (k.location().getNamespace().equals("oror_supreme_bosses") && k.location().getPath().endsWith("_citadel")) {
                s.keys.add(k);
            }
        }
        s.keys.sort((a, b) -> a.location().toString().compareTo(b.location().toString()));
        s.startedAt = level.getGameTime();
        resultLogged = false;
        state = s;
        LOG.info("GODS-START {\"citadels\":{}}", s.keys.size());
        return 1;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        State s = state;
        if (s == null) {
            return;
        }
        try {
            step(s);
        } catch (Throwable t) {
            LOG.error("GODS failed at {}", s.audit.current, t);
            s.failed.add(String.valueOf(s.audit.current) + " (error " + t + ")");
            release(s);
            s.phase = 0;
            s.index++;
        }
        if (s.index >= s.keys.size() && s.phase == 0) {
            StructureAudit.Run a = s.audit;
            boolean pass = s.made == s.keys.size() && s.placed == s.keys.size() && s.sealsRisen == s.keys.size() && a.floatingTotal == 0
                && s.failed.isEmpty();
            LOG.info("GODS-RESULT {\"citadels\":{},\"made\":{},\"notMade\":\"{}\",\"placed\":{},\"sealsTried\":{},\"godsRisen\":{},\"missing\":{},\"intruding\":{},\"floatingColumns\":{},"
                    + "\"asTheWorldDoes\":{},\"indoor\":{},\"dark\":{},\"failed\":\"{}\",\"ticks\":{},\"pass\":{}}",
                s.keys.size(), s.made, String.join("; ", s.notMade).replace('"', '\''), s.placed, s.sealsTried, s.sealsRisen, a.missingTotal, a.intrudingTotal, a.floatingTotal, s.naturals, a.indoorTotal, a.darkTotal,
                String.join("; ", s.failed).replace('"', '\''), a.level.getGameTime() - s.startedAt, pass);
            resultLogged = true;
            state = null;
        }
    }

    /** (r66) The stage's spawners, each with the solid blocks within six of it. */
    static java.util.Map<BlockPos, Integer> spawners(ServerLevel level, BoundingBox bb) {
        java.util.Map<BlockPos, Integer> out = new java.util.LinkedHashMap<>();
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = bb.minX(); x <= bb.maxX(); x++) {
            for (int z = bb.minZ(); z <= bb.maxZ(); z++) {
                for (int y = bb.minY(); y <= bb.maxY(); y++) {
                    if (level.getBlockState(m.set(x, y, z)).is(net.minecraft.world.level.block.Blocks.SPAWNER)) {
                        out.put(m.immutable(), solidAround(level, m.immutable()));
                    }
                }
            }
        }
        return out;
    }

    static int solidAround(ServerLevel level, BlockPos c) {
        int n = 0;
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-6, -2, -6), c.offset(6, 4, 6))) {
            if (!level.getBlockState(p).isAir()) {
                n++;
            }
        }
        return n;
    }

    /**
     * (r66) Under the floor of each of the stage's pieces (the piece's own height): where the floor stands and the cell under
     * it is air or water, up to eight places. Taken right after placing and again at the audit, to tell a footing never
     * laid from one taken away after.
     */
    static String floorGaps(ServerLevel level, StructureStart start) {
        StringBuilder b = new StringBuilder();
        int n = 0;
        for (net.minecraft.world.level.levelgen.structure.StructurePiece piece : start.getPieces()) {
            if (!(piece instanceof net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece pe)) {
                continue;
            }
            int y = pe.getPosition().getY();
            BoundingBox bb = piece.getBoundingBox();
            BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
            for (int x = bb.minX(); x <= bb.maxX(); x++) {
                for (int z = bb.minZ(); z <= bb.maxZ(); z++) {
                    BlockState floor = level.getBlockState(m.set(x, y, z));
                    if (floor.isAir() || !floor.isCollisionShapeFullBlock(level, m)) {
                        continue;
                    }
                    BlockState under = level.getBlockState(m.set(x, y - 1, z));
                    if (under.isAir() || under.is(net.minecraft.world.level.block.Blocks.WATER)) {
                        n++;
                        if (n <= 8) {
                            b.append(b.length() > 0 ? "; " : "").append(x).append(' ').append(y).append(' ').append(z).append(' ')
                                .append(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(under.getBlock()).getPath());
                        }
                    }
                }
            }
        }
        return n == 0 ? "" : n + ": " + b;
    }

    private static void step(State s) {
        ServerLevel level = s.audit.level;
        switch (s.phase) {
            case 0 -> {
                if (s.index >= s.keys.size()) {
                    return;
                }
                ResourceKey<Structure> key = s.keys.get(s.index);
                s.audit.current = key;
                begin(s, key);
                if (s.audit.start == null) {
                    s.index++;
                    return;
                }
                level = s.audit.level;                                 // (its own dimension: the End, the Nether)
                StructureStart start = s.audit.start;
                BoundingBox bb = start.getBoundingBox();
                s.chunks.clear();
                // (r113) as the world does it: the start is in its chunk before the land is made, so that the land is made to
                // fit it (TerrainFit) and the building comes with the chunks' own features; set down on land made
                // without it, a holy ground stood in a gorge no real one has
                var home = level.getChunk(start.getChunkPos().x, start.getChunkPos().z, net.minecraft.world.level.chunk.status.ChunkStatus.STRUCTURE_STARTS);
                s.natural = home != null && !home.getPersistedStatus().isOrAfter(net.minecraft.world.level.chunk.status.ChunkStatus.NOISE);
                if (s.natural) {
                    home.setStartForStructure(level.registryAccess().registryOrThrow(Registries.STRUCTURE).getOrThrow(key), start);
                    s.naturals++;
                    // half of them left alone for two seconds first: the start's chunk is saved half made and read again, as at
                    // the edge of what has been explored
                    s.rest = s.index % 2 == 0 ? 40 : 0;
                    if (s.rest == 0) {
                        level.setChunkForced(start.getChunkPos().x, start.getChunkPos().z, true);
                        level.getChunk(start.getChunkPos().x, start.getChunkPos().z);
                    }
                }
                for (int x = (bb.minX() >> 4) - 2; x <= (bb.maxX() >> 4) + 2; x++) {
                    for (int z = (bb.minZ() >> 4) - 2; z <= (bb.maxZ() >> 4) + 2; z++) {
                        s.chunks.add(new ChunkPos(x, z));
                    }
                }
                s.done = 0;
                s.phase = 1;
            }
            case 1 -> {
                if (s.rest > 0) {
                    s.rest--;
                    return;
                }
                for (int i = 0; i < CHUNKS_PER_TICK && s.done < s.chunks.size(); i++, s.done++) {
                    ChunkPos p = s.chunks.get(s.done);
                    level.setChunkForced(p.x, p.z, true);
                    level.getChunk(p.x, p.z);
                }
                if (s.done >= s.chunks.size()) {
                    s.phase = 2;
                }
            }
            case 2 -> {
                StructureStart start = s.audit.start;
                ChunkGenerator gen = level.getChunkSource().getGenerator();
                BoundingBox bb = start.getBoundingBox();
                for (int x = bb.minX() >> 4; x <= bb.maxX() >> 4 && !s.natural; x++) {
                    for (int z = bb.minZ() >> 4; z <= bb.maxZ() >> 4; z++) {
                        ChunkPos cp = new ChunkPos(x, z);
                        start.placeInChunk(level, level.structureManager(), gen, level.getRandom(),
                            new BoundingBox(cp.getMinBlockX(), level.getMinBuildHeight(), cp.getMinBlockZ(), cp.getMaxBlockX(), level.getMaxBuildHeight(), cp.getMaxBlockZ()), cp);
                    }
                }
                // where it was lost, if it was
                Structure own = level.registryAccess().registryOrThrow(Registries.STRUCTURE).getOrThrow(s.audit.current);
                StructureStart kept = level.getChunk(start.getChunkPos().x, start.getChunkPos().z).getStartForStructure(own);
                int refs = 0, of = 0;
                for (int x = bb.minX() >> 4; x <= bb.maxX() >> 4; x++) {
                    for (int z = bb.minZ() >> 4; z <= bb.maxZ() >> 4; z++) {
                        of++;
                        refs += level.getChunk(x, z).getReferencesForStructure(own).isEmpty() ? 0 : 1;
                    }
                }
                LOG.info("GOD-NATURAL {\"id\":\"{}\",\"rested\":{},\"startKept\":{},\"pieces\":{},\"box\":\"{}\",\"wanted\":\"{}\",\"references\":{},\"of\":{}}", s.audit.current.location(), s.index % 2 == 0,
                    kept != null && kept.isValid(), kept == null ? 0 : kept.getPieces().size(), kept == null || !kept.isValid() ? "-" : kept.getBoundingBox(), bb, refs, of);
                s.placed++;
                s.gapsAtPlacing = floorGaps(level, start);
                s.spawnersAtPlacing = spawners(level, start.getBoundingBox());
                s.wait = SETTLE;
                s.phase = 3;
            }
            case 3 -> {
                // the light engine catches up with the new blocks
                if (--s.wait > 0) {
                    return;
                }
                String now = floorGaps(level, s.audit.start);
                if (!now.isEmpty() || !s.gapsAtPlacing.isEmpty()) {
                    LOG.info("GOD-FLOOR {\"id\":\"{}\",\"gapsAtPlacing\":\"{}\",\"gapsAtAudit\":\"{}\"}", s.audit.current.location(), s.gapsAtPlacing, now);
                }
                StringBuilder lost = new StringBuilder();
                for (java.util.Map.Entry<BlockPos, Integer> sp : s.spawnersAtPlacing.entrySet()) {
                    int was = sp.getValue(), is = solidAround(level, sp.getKey());
                    if (is < was) {
                        java.util.Map<String, Integer> near = new java.util.TreeMap<>();
                        for (net.minecraft.world.entity.Entity en : level.getEntities((net.minecraft.world.entity.Entity) null,
                            new net.minecraft.world.phys.AABB(sp.getKey()).inflate(16), x -> true)) {
                            near.merge(net.minecraft.world.entity.EntityType.getKey(en.getType()).toString(), 1, Integer::sum);
                        }
                        lost.append(lost.length() > 0 ? "; " : "").append(sp.getKey().toShortString()).append(' ').append(was).append("->").append(is)
                            .append(' ').append(near);
                    }
                }
                if (lost.length() > 0) {
                    LOG.info("GOD-SPAWNER-AREA {\"id\":\"{}\",\"lost\":\"{}\"}", s.audit.current.location(), lost);
                }
                StructureAudit.audit(s.audit);
                WorldShot.take(level, s.audit.current.location().getPath(), s.audit.start.getBoundingBox(), 26);
                seal(s);
                release(s);
                s.phase = 0;
                s.index++;
            }
            default -> s.phase = 0;
        }
    }

    /**
     * The citadel's start as the world makes it: in the dimension its biomes are of, at a place of one of its biomes
     * (each god its own stretch of land, three thousand blocks apart), with the biome rule the world uses. If the game
     * gives no start there, the reason is looked for and the stage is set out by hand from its pool (so it is still
     * looked at), and the god is counted among those the world would not make.
     */
    private static void begin(State s, ResourceKey<Structure> key) {
        MinecraftServer server = s.server;
        Holder<Structure> holder = server.registryAccess().registryOrThrow(Registries.STRUCTURE).getHolderOrThrow(key);
        Structure structure = holder.value();
        ServerLevel level = server.overworld();
        for (ServerLevel l : server.getAllLevels()) {
            if (l.getChunkSource().getGenerator().getBiomeSource().possibleBiomes().stream().anyMatch(structure.biomes()::contains)) {
                level = l;
                break;
            }
        }
        s.audit.level = level;
        ChunkGenerator gen = level.getChunkSource().getGenerator();
        var randomState = level.getChunkSource().randomState();
        int cx = 20000 + 3000 * (s.index % 7), cz = 20000 + 3000 * (s.index / 7);
        int y = level.dimension() == Level.NETHER ? 34 : 64;
        Pair<BlockPos, Holder<Biome>> found = gen.getBiomeSource().findBiomeHorizontal(cx, y, cz, 1400, 32, structure.biomes()::contains,
            level.getRandom(), true, randomState.sampler());
        if (found == null) {
            // (run 198) the badlands and the windswept hills were not within 1400 blocks of the god's stretch
            found = gen.getBiomeSource().findBiomeHorizontal(cx, y, cz, 8000, 128, structure.biomes()::contains, level.getRandom(), true,
                randomState.sampler());
        }
        String biome = found == null ? "none" : found.getSecond().unwrapKey().map(k -> k.location().toString()).orElse("?");
        ChunkPos at = found == null ? new ChunkPos(cx >> 4, cz >> 4) : new ChunkPos(found.getFirst());
        String path = key.location().getPath();
        StructureStart start = structure.generate(level.registryAccess(), gen, gen.getBiomeSource(), randomState, level.getStructureManager(),
            level.getSeed(), at, 0, level, structure.biomes()::contains);
        // (run 198) the biome is tested where the stage's middle stands, 27 blocks from the chunk the biome was found in, and
        // at the ground's height: the world tries chunk after chunk, so the test tries those round the place too
        for (int r = 1; r <= 7 && (start == null || !start.isValid()); r++) {
            for (int dx = -r; dx <= r && (start == null || !start.isValid()); dx++) {
                for (int dz = -r; dz <= r; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != r) {
                        continue;
                    }
                    ChunkPos c = new ChunkPos(at.x + dx, at.z + dz);
                    StructureStart t = structure.generate(level.registryAccess(), gen, gen.getBiomeSource(), randomState, level.getStructureManager(),
                        level.getSeed(), c, 0, level, structure.biomes()::contains);
                    if (t != null && t.isValid()) {
                        start = t;
                        at = c;
                        break;
                    }
                }
            }
        }
        String why = "";
        if (start == null || !start.isValid()) {
            StructureStart any = structure.generate(level.registryAccess(), gen, gen.getBiomeSource(), randomState, level.getStructureManager(),
                level.getSeed(), at, 0, level, b -> true);
            why = any != null && any.isValid() ? "biome refused" : "jigsaw gave nothing";
            if (!(any != null && any.isValid()) && s.diagnosed++ < 2) {
                LOG.info("GOD-WHY {}", diagnose(level, structure, at));
            }
            start = any != null && any.isValid() ? any : byHand(level, structure, path, at);
            if (start == null) {
                why += ", by hand nothing";
            }
            s.notMade.add(path + " (" + why + ", " + biome + ")");
        } else {
            s.made++;
        }
        LOG.info("GOD-START {\"id\":\"{}\",\"dim\":\"{}\",\"biome\":\"{}\",\"chunk\":[{},{}],\"made\":{},\"why\":\"{}\",\"pool\":\"{}\"}", path,
            level.dimension().location(), biome, at.x, at.z, why.isEmpty(), why, why.isEmpty() ? "" : poolInfo(level, path));
        if (start == null) {
            s.failed.add(path + " (no start)");
            LOG.info("STRUCT-AUDIT {\"id\":\"{}\",\"found\":false,\"start\":false}", key.location());
        }
        s.audit.start = start;
    }

    /**
     * Run 196: the game gave no start for any of the 41 though its biome and its pool were right and the stage set by hand
     * stood and its seal gave the god up. In vanilla 1.21.1 a jigsaw with a one-element pool and no start jigsaw name
     * always gives its start piece, so: which mods' mixins sit on the structure classes, what the jigsaw's own fields are,
     * whether its own findGenerationPoint gives a point, and where the start piece would stand.
     */
    private static String diagnose(ServerLevel level, Structure structure, ChunkPos at) {
        StringBuilder b = new StringBuilder("{\"type\":\"").append(structure.getClass().getName()).append('"');
        String[] classes = {"net/minecraft/world/level/levelgen/structure/Structure",
            "net/minecraft/world/level/levelgen/structure/structures/JigsawStructure",
            "net/minecraft/world/level/levelgen/structure/pools/JigsawPlacement",
            "net/minecraft/world/level/levelgen/structure/pools/JigsawPlacement$Placer",
            "net/minecraft/world/level/levelgen/structure/pools/StructureTemplatePool",
            "net/minecraft/world/level/levelgen/structure/pools/SinglePoolElement",
            "net/minecraft/world/level/levelgen/structure/pools/StructurePoolElement",
            "net/minecraft/world/level/levelgen/structure/PoolElementStructurePiece",
            "net/minecraft/world/level/levelgen/structure/StructureStart",
            "net/minecraft/world/level/levelgen/structure/StructurePiece",
            "net/minecraft/world/level/levelgen/structure/pieces/StructurePiecesBuilder",
            "net/minecraft/world/level/levelgen/structure/templatesystem/StructureTemplate",
            "net/minecraft/world/level/levelgen/structure/templatesystem/StructureTemplateManager",
            "net/minecraft/world/level/chunk/ChunkGenerator",
            "net/minecraft/world/level/levelgen/NoiseBasedChunkGenerator",
            "net/minecraft/world/level/levelgen/heightproviders/ConstantHeight",
            "net/minecraft/world/level/levelgen/VerticalAnchor$Absolute"};
        b.append(",\"mixins\":{");
        try {
            Class<?> ci = Class.forName("org.spongepowered.asm.mixin.transformer.ClassInfo");
            Class<?> mi = Class.forName("org.spongepowered.asm.mixin.extensibility.IMixinInfo");
            Class<?> mc = Class.forName("org.spongepowered.asm.mixin.extensibility.IMixinConfig");
            for (String c : classes) {
                Object info = ci.getMethod("forName", String.class).invoke(null, c);
                if (info == null) {
                    continue;
                }
                java.util.Collection<?> applied = (java.util.Collection<?>) ci.getMethod("getAppliedMixins").invoke(info);
                if (applied == null || applied.isEmpty()) {
                    continue;
                }
                b.append('"').append(c.substring(c.lastIndexOf('/') + 1)).append("\":\"");
                for (Object m : applied) {
                    Object cfg = mi.getMethod("getConfig").invoke(m);
                    b.append(mi.getMethod("getClassName").invoke(m)).append(" (").append(cfg == null ? "?" : mc.getMethod("getName").invoke(cfg)).append(") ");
                }
                b.append("\",");
            }
        } catch (Throwable ex) {
            b.append("\"error\":\"").append(String.valueOf(ex).replace('"', '\'')).append("\"");
        }
        b.append('}');
        // the jigsaw's own fields
        b.append(",\"fields\":\"");
        for (Class<?> c = structure.getClass(); c != null && c != Object.class; c = c.getSuperclass()) {
            for (java.lang.reflect.Field f : c.getDeclaredFields()) {
                if (java.lang.reflect.Modifier.isStatic(f.getModifiers())) {
                    continue;
                }
                try {
                    f.setAccessible(true);
                    String v = String.valueOf(f.get(structure));
                    b.append(f.getName()).append('=').append(v.length() > 120 ? v.substring(0, 120) : v).append("; ");
                } catch (Throwable ex) {
                    b.append(f.getName()).append("=?; ");
                }
            }
        }
        b.append('"');
        // its own findGenerationPoint, and the start piece as the jigsaw would set it
        ChunkGenerator gen = level.getChunkSource().getGenerator();
        try {
            Object ctx = null;
            for (java.lang.reflect.Constructor<?> k : Structure.GenerationContext.class.getConstructors()) {
                if (k.getParameterCount() == 9) {
                    ctx = k.newInstance(level.registryAccess(), gen, gen.getBiomeSource(), level.getChunkSource().randomState(),
                        level.getStructureManager(), level.getSeed(), at, level, (java.util.function.Predicate<Holder<Biome>>) h -> true);
                }
            }
            b.append(",\"context\":").append(ctx != null);
            if (ctx != null) {
                for (String name : new String[] {"findGenerationPoint", "findValidGenerationPoint"}) {
                    java.lang.reflect.Method m = null;
                    for (Class<?> c = structure.getClass(); c != null && m == null; c = c.getSuperclass()) {
                        try {
                            m = c.getDeclaredMethod(name, Structure.GenerationContext.class);
                        } catch (NoSuchMethodException ignored) {
                        }
                    }
                    if (m == null) {
                        b.append(",\"").append(name).append("\":\"no method\"");
                        continue;
                    }
                    m.setAccessible(true);
                    Object r = m.invoke(structure, ctx);
                    String got = r instanceof java.util.Optional<?> o ? (o.isPresent() ? "point " + ((Structure.GenerationStub) o.get()).position() : "empty") : String.valueOf(r);
                    b.append(",\"").append(name).append("\":\"").append(got).append('"');
                    if (r instanceof java.util.Optional<?> o && o.isPresent()) {
                        var pieces = ((Structure.GenerationStub) o.get()).getPiecesBuilder().build();
                        b.append(",\"").append(name).append("Pieces\":").append(pieces.pieces().size());
                    }
                }
            }
        } catch (Throwable ex) {
            Throwable t = ex instanceof java.lang.reflect.InvocationTargetException ite && ite.getCause() != null ? ite.getCause() : ex;
            b.append(",\"threw\":\"").append(String.valueOf(t).replace('"', '\'')).append(" at ");
            for (StackTraceElement e : t.getStackTrace()) {
                b.append(e.getClassName()).append('.').append(e.getMethodName()).append(':').append(e.getLineNumber()).append(' ');
                if (e.getClassName().startsWith("jp.oror.reborn.ci")) {
                    break;
                }
            }
            b.append('"');
        }
        b.append(",\"build\":[").append(level.getMinBuildHeight()).append(',').append(level.getMaxBuildHeight()).append(']');
        b.append(",\"ground\":").append(gen.getFirstFreeHeight(at.getMinBlockX() + 27, at.getMinBlockZ() + 27, Heightmap.Types.WORLD_SURFACE_WG, level,
            level.getChunkSource().randomState()));
        return b.append('}').toString();
    }

    private static String poolInfo(ServerLevel level, String path) {
        try {
            StructureTemplatePool pool = level.registryAccess().registryOrThrow(Registries.TEMPLATE_POOL)
                .get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", path + "/start_pool"));
            var t = level.getStructureManager().get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", path));
            return "elements=" + (pool == null ? "no pool" : String.valueOf(pool.size())) + " template="
                + t.map(x -> x.getSize().toShortString()).orElse("none");
        } catch (RuntimeException ex) {
            return String.valueOf(ex).replace('"', '\'');
        }
    }

    /** The stage set out from its pool's element at the ground, as the jigsaw would with no turn. */
    private static StructureStart byHand(ServerLevel level, Structure structure, String path, ChunkPos at) {
        StructureTemplatePool pool = level.registryAccess().registryOrThrow(Registries.TEMPLATE_POOL)
            .get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", path + "/start_pool"));
        if (pool == null || pool.size() == 0) {
            return null;
        }
        StructurePoolElement el = pool.getRandomTemplate(RandomSource.create(level.getSeed()));
        int x = at.getMinBlockX(), z = at.getMinBlockZ();
        int y = level.dimension() == Level.NETHER ? 34 : level.getChunkSource().getGenerator().getFirstFreeHeight(x + 27, z + 27,
            Heightmap.Types.WORLD_SURFACE_WG, level, level.getChunkSource().randomState());
        BlockPos pos = new BlockPos(x, y, z);
        PoolElementStructurePiece piece = new PoolElementStructurePiece(level.getStructureManager(), el, pos, el.getGroundLevelDelta(), Rotation.NONE,
            el.getBoundingBox(level.getStructureManager(), pos, Rotation.NONE), LiquidSettings.APPLY_WATERLOGGING);
        StructureStart start = new StructureStart(structure, at, 0, new PiecesContainer(List.<StructurePiece>of(piece)));
        return start.isValid() ? start : null;
    }

    /** The halls' trials, their gate, the guardian, the master of them all. */
    private static int order(net.minecraft.world.level.block.entity.BlockEntity b) {
        var g = b.getPersistentData().getCompound(jp.oror.reborn.worldgen.DungeonGates.GATE);
        return g.getBoolean("Master") ? 3 : g.getBoolean("Boss") ? 2 : g.getString("Kind").equals("marks") ? 1 : 0;
    }

    private static void release(State s) {
        for (ChunkPos p : s.chunks) {
            s.audit.level.setChunkForced(p.x, p.z, false);
        }
        s.chunks.clear();
        s.audit.start = null;
    }

    /** The seal of the citadel, right-clicked by a player: the god must rise over it. */
    private static void seal(State s) {
        ServerLevel level = s.audit.level;
        String god = s.audit.current.location().getPath().replace("_citadel", "");
        BlockPos at = null;
        BlockState sealState = null;
        for (StructurePiece piece : s.audit.start.getPieces()) {
            if (!(piece instanceof PoolElementStructurePiece pe) || !(pe.getElement() instanceof SinglePoolElement el)) {
                continue;
            }
            try {
                StructureTemplate t = StructureAudit.template(el, level.getStructureManager());
                StructurePlaceSettings settings = new StructurePlaceSettings().setRotation(pe.getRotation());
                for (StructureTemplate.StructureBlockInfo info : StructureAudit.blocks(t)) {
                    if (BuiltInRegistries.BLOCK.getKey(info.state().getBlock()).getPath().endsWith("_boss_seal")) {
                        at = StructureTemplate.calculateRelativePosition(settings, info.pos()).offset(pe.getPosition());
                        sealState = info.state();
                    }
                }
            } catch (ReflectiveOperationException ex) {
                LOG.warn("GODS reflection", ex);
            }
        }
        if (at == null) {
            s.failed.add(god + " (no seal in the template)");
            LOG.info("GOD-SEAL {\"god\":\"{}\",\"seal\":false}", god);
            return;
        }
        s.sealsTried++;
        boolean inWorld = level.getBlockState(at).is(sealState.getBlock());
        FakePlayer p = FakePlayerFactory.get(level, new GameProfile(UUID.nameUUIDFromBytes("oror-gods-test".getBytes()), "[OROR Gods]"));
        p.moveTo(at.getX() + 0.5, at.getY() + 1, at.getZ() + 3.5);
        // (r113) the trials stand between: the seal must not answer before they are done; then each is gone through, in order
        PlayerInteractEvent.RightClickBlock early = new PlayerInteractEvent.RightClickBlock(p, InteractionHand.MAIN_HAND, at,
            new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false));
        NeoForge.EVENT_BUS.post(early);
        boolean locked = early.isCanceled() && level.getBlockState(at).is(sealState.getBlock());
        List<net.minecraft.world.level.block.entity.BlockEntity> gates = jp.oror.reborn.worldgen.DungeonGates.in(level, s.audit.start.getBoundingBox());
        gates.sort(java.util.Comparator.comparingInt(b -> order(b)));
        StringBuilder faults = new StringBuilder(), kinds = new StringBuilder();
        for (net.minecraft.world.level.block.entity.BlockEntity g : gates) {
            String kind = g.getPersistentData().getCompound(jp.oror.reborn.worldgen.DungeonGates.GATE).getString("Kind"), wrong = jp.oror.reborn.worldgen.DungeonGates.trial(level, g);
            kinds.append(kinds.length() > 0 ? "," : "").append(kind);
            if (!wrong.isEmpty()) {
                faults.append(kind).append(": ").append(wrong).append(' ');
            }
        }
        LOG.info("GOD-TRIALS {\"god\":\"{}\",\"gates\":{},\"kinds\":\"{}\",\"locked\":{},\"faults\":\"{}\"}", god, gates.size(), kinds, locked, faults);
        if (!locked || gates.size() != 5 || faults.length() > 0) {
            s.failed.add(god + " (trials: " + gates.size() + " gates" + (locked ? "" : ", seal not locked") + " " + faults + ")");
        }
        PlayerInteractEvent.RightClickBlock ev = new PlayerInteractEvent.RightClickBlock(p, InteractionHand.MAIN_HAND, at,
            new BlockHitResult(Vec3.atCenterOf(at), Direction.UP, at, false));
        NeoForge.EVENT_BUS.post(ev);
        boolean gone = !level.getBlockState(at).is(sealState.getBlock());
        List<Entity> risen = level.getEntities((Entity) null, new AABB(at).inflate(8), x -> {
            var k = BuiltInRegistries.ENTITY_TYPE.getKey(x.getType());
            return k.getNamespace().equals("oror_supreme_bosses") && k.getPath().equals(god);
        });
        boolean ok = inWorld && gone && !risen.isEmpty();
        if (ok) {
            s.sealsRisen++;
        } else {
            s.failed.add(god + " (seal " + (inWorld ? "" : "not in world, ") + (gone ? "" : "kept, ") + risen.size() + " risen)");
        }
        LOG.info(String.format(Locale.ROOT, "GOD-SEAL {\"god\":\"%s\",\"at\":\"%d %d %d\",\"sealInWorld\":%s,\"sealTaken\":%s,\"risen\":%d,\"bossAt\":\"%s\",\"ok\":%s}",
            god, at.getX(), at.getY(), at.getZ(), inWorld, gone, risen.size(),
            risen.isEmpty() ? "" : String.format(Locale.ROOT, "%.1f %.1f %.1f", risen.get(0).getX(), risen.get(0).getY(), risen.get(0).getZ()), ok));
        for (Entity x : risen) {
            x.discard();
        }
    }
}
