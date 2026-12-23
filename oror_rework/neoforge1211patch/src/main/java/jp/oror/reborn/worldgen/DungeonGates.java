package jp.oror.reborn.worldgen;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeverBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.CommandBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "ダンジョンとしてどうよ") What the rebuilt dungeons' great doors and closed fights run on. A command block
 * of the template (never powered, no command: a mark, as the forbidden vault's) carries OrorGate in its NeoForgeData; its
 * places are offsets from it in the template's own directions, turned as the mark itself was (it faces north there).
 * <ul>
 * <li>Kind "seals": Levers (three ints each); once all are thrown the Door (a box, six ints) is gone for good;</li>
 * <li>Kind "fight": a living player inside Room shuts the Doors (boxes of iron bars), and the Waves come one after another
 * (each a list of {Id, Count, Name, Nbt} at the Spots); when the last has fallen the doors open, for good. If everyone in
 * the room is dead or gone the fight is called off and begins anew with the next who enters.</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class DungeonGates {
    static final Logger LOG = LoggerFactory.getLogger("OROR Structures");
    public static final String GATE = "OrorGate", FOE = "OrorGateFoe";
    private static final int EVERY = 10;

    private DungeonGates() {
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Trials.quick();
        if (e.getServer().getTickCount() % EVERY != 3) {
            return;
        }
        for (ServerLevel l : e.getServer().getAllLevels()) {
            if (l.players().isEmpty()) {
                continue;
            }
            java.util.Set<BlockPos> seen = new java.util.HashSet<>();
            for (ServerPlayer p : List.copyOf(l.players())) {
                int cx = p.getBlockX() >> 4, cz = p.getBlockZ() >> 4;
                for (int dx = -3; dx <= 3; dx++) {
                    for (int dz = -3; dz <= 3; dz++) {
                        LevelChunk c = l.getChunkSource().getChunkNow(cx + dx, cz + dz);
                        if (c == null) {
                            continue;
                        }
                        for (BlockEntity be : List.copyOf(c.getBlockEntities().values())) {
                            if (be instanceof CommandBlockEntity && be.getPersistentData().contains(GATE) && seen.add(be.getBlockPos())) {
                                run(l, be);
                            }
                        }
                    }
                }
            }
        }
        Trials.scanned();
    }

    /** One look at a gate (also the CI's way in). */
    public static void run(ServerLevel l, BlockEntity mark) {
        CompoundTag g = mark.getPersistentData().getCompound(GATE);
        if (g.getBoolean("Open")) {
            return;
        }
        try {
            Trials.greet(l, mark, g);
            if (Trials.has(g.getString("Kind"))) {
                Trials.run(l, mark, g);
            } else if (g.getString("Kind").equals("seals")) {
                seals(l, mark, g);
            } else {
                fight(l, mark, g);
            }
        } catch (RuntimeException ex) {
            LOG.warn("DUNGEON-GATE at {}", mark.getBlockPos().toShortString(), ex);
            g.putBoolean("Open", true);
            keep(mark, g);
        }
    }

    static void keep(BlockEntity mark, CompoundTag g) {
        mark.getPersistentData().put(GATE, g);
        mark.setChanged();
    }

    private static Rotation turned(BlockEntity mark) {
        BlockState s = mark.getBlockState();
        Direction d = s.hasProperty(BlockStateProperties.FACING) ? s.getValue(BlockStateProperties.FACING) : Direction.NORTH;
        return switch (d) {
            case EAST -> Rotation.CLOCKWISE_90;
            case SOUTH -> Rotation.CLOCKWISE_180;
            case WEST -> Rotation.COUNTERCLOCKWISE_90;
            default -> Rotation.NONE;
        };
    }

    public static BlockPos at(BlockEntity mark, int[] a, int i) {
        return mark.getBlockPos().offset(new BlockPos(a[i], a[i + 1], a[i + 2]).rotate(turned(mark)));
    }

    public static AABB box(BlockEntity mark, int[] a, int i) {
        BlockPos p = at(mark, a, i), q = at(mark, a, i + 3);
        return new AABB(Math.min(p.getX(), q.getX()), Math.min(p.getY(), q.getY()), Math.min(p.getZ(), q.getZ()),
            Math.max(p.getX(), q.getX()) + 1, Math.max(p.getY(), q.getY()) + 1, Math.max(p.getZ(), q.getZ()) + 1);
    }

    private static void say(ServerLevel l, AABB near, String text, ChatFormatting color) {
        if (text.isEmpty()) {
            return;
        }
        for (ServerPlayer p : l.players()) {
            if (near.inflate(48).contains(p.position())) {
                p.displayClientMessage(Component.literal(text).withStyle(color), false);
            }
        }
    }

    // ------------------------------------------------------------------------------------------------ the great doors
    private static void seals(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] levers = g.getIntArray("Levers");
        int on = 0, all = levers.length / 3;
        for (int i = 0; i < levers.length; i += 3) {
            BlockPos q = at(mark, levers, i);
            if (!l.isLoaded(q)) {
                return;
            }
            BlockState s = l.getBlockState(q);
            // a lever broken off counts as thrown: no one is locked out by it
            on += !(s.getBlock() instanceof LeverBlock) || s.getValue(BlockStateProperties.POWERED) ? 1 : 0;
        }
        AABB door = box(mark, g.getIntArray("Door"), 0);
        if (on != g.getInt("On")) {
            g.putInt("On", on);
            keep(mark, g);
            if (on > 0 && on < all) {
                BlockPos q = BlockPos.containing(door.getCenter());
                l.playSound(null, q, SoundEvents.IRON_DOOR_OPEN, SoundSource.BLOCKS, 3F, 0.5F);
                sayAll(l, mark, "封印がひとつ解けた（" + on + "／" + all + "）", ChatFormatting.LIGHT_PURPLE);
            }
        }
        if (on < all) {
            return;
        }
        clear(l, door);
        g.putBoolean("Open", true);
        keep(mark, g);
        l.playSound(null, BlockPos.containing(door.getCenter()), SoundEvents.END_PORTAL_SPAWN, SoundSource.BLOCKS, 2F, 0.6F);
        sayAll(l, mark, g.getString("Say"), ChatFormatting.GOLD);
        LOG.info("DUNGEON-GATE seals {} open at {}", all, mark.getBlockPos().toShortString());
    }

    static void sayAll(ServerLevel l, BlockEntity mark, String text, ChatFormatting color) {
        say(l, new AABB(mark.getBlockPos()).inflate(48), text, color);
    }

    static void clear(ServerLevel l, AABB box) {
        for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(box.minX, box.minY, box.minZ), BlockPos.containing(box.maxX - 1, box.maxY - 1, box.maxZ - 1))) {
            if (!l.getBlockState(q).isAir()) {
                l.sendParticles(ParticleTypes.POOF, q.getX() + 0.5, q.getY() + 0.5, q.getZ() + 0.5, 2, 0.3, 0.3, 0.3, 0.01);
                l.setBlock(q, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            }
        }
    }

    private static void shut(ServerLevel l, AABB box) {
        BlockState bars = Blocks.IRON_BARS.defaultBlockState();
        for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(box.minX, box.minY, box.minZ), BlockPos.containing(box.maxX - 1, box.maxY - 1, box.maxZ - 1))) {
            if (l.getBlockState(q).isAir()) {
                l.setBlock(q, Block.updateFromNeighbourShapes(bars, l, q), Block.UPDATE_ALL);
            }
        }
    }

    /** (r113) A fight called off: the bars it let down go up again; what else shuts a way (a trial's barrier) stays. */
    private static void unbar(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] d = g.getIntArray("Doors");
        for (int i = 0; i + 5 < d.length; i += 6) {
            AABB b = box(mark, d, i);
            for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(b.minX, b.minY, b.minZ), BlockPos.containing(b.maxX - 1, b.maxY - 1, b.maxZ - 1))) {
                if (l.getBlockState(q).is(Blocks.IRON_BARS)) {
                    l.setBlock(q, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                }
            }
        }
        l.playSound(null, mark.getBlockPos(), SoundEvents.IRON_DOOR_OPEN, SoundSource.BLOCKS, 2F, 0.6F);
    }

    private static void doors(ServerLevel l, BlockEntity mark, CompoundTag g, boolean closed) {
        int[] d = g.getIntArray("Doors");
        for (int i = 0; i + 5 < d.length; i += 6) {
            AABB b = box(mark, d, i);
            if (closed) {
                shut(l, b);
            } else {
                clear(l, b);
            }
            l.playSound(null, BlockPos.containing(b.getCenter()), closed ? SoundEvents.IRON_DOOR_CLOSE : SoundEvents.IRON_DOOR_OPEN, SoundSource.BLOCKS, 2F, 0.6F);
        }
    }

    // ------------------------------------------------------------------------------------------------ the closed fights
    private static void fight(ServerLevel l, BlockEntity mark, CompoundTag g) {
        AABB room = box(mark, g.getIntArray("Room"), 0);
        List<ServerPlayer> in = l.players().stream().filter(p -> p.isAlive() && !p.isSpectator() && !p.isCreative() && room.contains(p.position())).toList();
        int wave = g.getInt("Wave");
        String id = mark.getBlockPos().asLong() + "";
        if (wave == 0) {
            if (in.isEmpty()) {
                return;
            }
            doors(l, mark, g, true);
            say(l, room, g.getString("Begin"), ChatFormatting.RED);
            call(l, mark, g, 0, id);
            return;
        }
        List<Mob> foes = l.getEntitiesOfClass(Mob.class, room.inflate(24), m -> m.isAlive() && m.getPersistentData().getString(FOE).equals(id));
        if (g.getBoolean("Boss")) {
            Trials.bar(l, mark, foes, in);
        }
        if (in.isEmpty()) {
            // dead or gone: the doors open again and those who came with it go
            int gone = g.getInt("Gone") + 1;
            g.putInt("Gone", gone);
            if (gone * EVERY >= 200) {
                foes.forEach(Entity::discard);
                unbar(l, mark, g);
                g.putInt("Wave", 0);
                g.putInt("Gone", 0);
            }
            keep(mark, g);
            return;
        }
        g.putInt("Gone", 0);
        if (!foes.isEmpty()) {
            for (Mob m : foes) {
                if (m.getTarget() == null || !m.getTarget().isAlive()) {
                    m.setTarget(in.get(l.random.nextInt(in.size())));
                }
                if (!room.inflate(3).contains(m.position())) {
                    // knocked or strayed out through a wall: back to the fight, so that it can be ended
                    BlockPos q = spot(l, mark, g);
                    m.teleportTo(q.getX() + 0.5, q.getY(), q.getZ() + 0.5);
                }
            }
            return;
        }
        if (wave < g.getList("Waves", 9).size()) {
            call(l, mark, g, wave, id);
            return;
        }
        g.putBoolean("Open", true);
        keep(mark, g);
        doors(l, mark, g, false);
        say(l, room, g.getString("Say"), ChatFormatting.GOLD);
        l.playSound(null, BlockPos.containing(room.getCenter()), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1F);
        LOG.info("DUNGEON-GATE fight won at {}", mark.getBlockPos().toShortString());
    }

    private static BlockPos spot(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] s = g.getIntArray("Spots");
        return at(mark, s, l.random.nextInt(s.length / 3) * 3);
    }

    private static void call(ServerLevel l, BlockEntity mark, CompoundTag g, int n, String id) {
        ListTag waves = g.getList("Waves", 9);
        int made = 0;
        if (n < waves.size()) {
            ListTag w = waves.getList(n);
            for (int i = 0; i < w.size(); i++) {
                CompoundTag f = w.getCompound(i);
                EntityType<?> type = EntityType.byString(f.getString("Id")).orElse(null);
                for (int k = 0; k < Math.max(1, f.getInt("Count")) && type != null; k++) {
                    if (!(type.create(l) instanceof Mob m)) {
                        break;
                    }
                    BlockPos q = spot(l, mark, g);
                    m.moveTo(q.getX() + 0.5 + l.random.nextDouble() - 0.5, q.getY(), q.getZ() + 0.5 + l.random.nextDouble() - 0.5, l.random.nextFloat() * 360F, 0F);
                    m.finalizeSpawn(l, l.getCurrentDifficultyAt(q), MobSpawnType.STRUCTURE, null);
                    if (f.contains("Nbt")) {
                        CompoundTag all = m.saveWithoutId(new CompoundTag());
                        all.merge(f.getCompound("Nbt").copy());
                        m.load(all);
                        m.moveTo(q.getX() + 0.5, q.getY(), q.getZ() + 0.5, 0F, 0F);
                        m.setHealth(m.getMaxHealth());
                    }
                    if (f.contains("Name")) {
                        m.setCustomName(Component.literal(f.getString("Name")));
                        m.setCustomNameVisible(true);
                    }
                    m.setPersistenceRequired();
                    m.getPersistentData().putString(FOE, id);
                    if (l.addFreshEntity(m)) {
                        made++;
                        l.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, m.getX(), m.getY() + 1, m.getZ(), 24, 0.4, 0.8, 0.4, 0.02);
                    }
                }
            }
        }
        l.playSound(null, mark.getBlockPos(), SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE, 0.6F, 1.4F);
        g.putInt("Wave", n + 1);
        keep(mark, g);
        LOG.info("DUNGEON-GATE wave {} of {}: {} at {}", n + 1, waves.size(), made, mark.getBlockPos().toShortString());
    }

    /**
     * For the CI, no player there: a closed fight's doors shut, its waves called one after another and sent away, its doors
     * opened; the seals' door by its levers. What went wrong, or "" if nothing did.
     */
    public static String trial(ServerLevel l, BlockEntity mark) {
        CompoundTag g = mark.getPersistentData().getCompound(GATE);
        if (Trials.has(g.getString("Kind"))) {
            return Trials.trial(l, mark, g);
        }
        if (g.getString("Kind").equals("seals")) {
            int[] levers = g.getIntArray("Levers");
            AABB door = box(mark, g.getIntArray("Door"), 0);
            int before = blocks(l, door);
            for (int i = 0; i < levers.length; i += 3) {
                BlockPos q = at(mark, levers, i);
                BlockState s = l.getBlockState(q);
                if (!(s.getBlock() instanceof LeverBlock lever)) {
                    return "no lever at " + q.toShortString();
                }
                lever.pull(s, l, q, null);
                run(l, mark);
                if (i + 3 < levers.length && blocks(l, door) < before) {
                    return "open too early";
                }
            }
            return before < (g.contains("Title") ? 12 : 20) ? "a door of " + before + " blocks" : blocks(l, door) > 0 ? "the door still stands" : "";
        }
        AABB room = box(mark, g.getIntArray("Room"), 0);
        String id = mark.getBlockPos().asLong() + "";
        doors(l, mark, g, true);
        int[] d = g.getIntArray("Doors");
        for (int i = 0; i + 5 < d.length; i += 6) {
            AABB b = box(mark, d, i);
            if (blocks(l, b) < b.getXsize() * b.getYsize() * b.getZsize()) {
                return "doorway " + (i / 6) + " not shut";
            }
        }
        StringBuilder bad = new StringBuilder();
        ListTag waves = g.getList("Waves", 9);
        for (int n = 0; n < waves.size(); n++) {
            call(l, mark, g, n, id);
            int want = 0;
            for (int i = 0; i < waves.getList(n).size(); i++) {
                want += waves.getList(n).getCompound(i).getInt("Count");
            }
            List<Mob> foes = l.getEntitiesOfClass(Mob.class, room.inflate(8), m -> m.getPersistentData().getString(FOE).equals(id));
            if (foes.size() != want) {
                bad.append("wave ").append(n + 1).append(": ").append(foes.size()).append(" of ").append(want).append("; ");
            }
            for (Mob m : foes) {
                if (!l.noBlockCollision(m, m.getBoundingBox().deflate(0.1))) {
                    bad.append(EntityType.getKey(m.getType()).getPath()).append(" in the wall at ").append(m.blockPosition().toShortString()).append("; ");
                }
                m.discard();
            }
        }
        doors(l, mark, g, false);
        g.putInt("Wave", 0);
        if (g.contains("Title")) {
            g.putBoolean("Open", true);                                // (a holy ground's: the gate that waits for it is tried next)
        }
        keep(mark, g);
        return bad.toString();
    }

    static int blocks(ServerLevel l, AABB box) {
        int n = 0;
        for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(box.minX, box.minY, box.minZ), BlockPos.containing(box.maxX - 1, box.maxY - 1, box.maxZ - 1))) {
            n += l.getBlockState(q).isAir() ? 0 : 1;
        }
        return n;
    }

    /** Every gate in a box, for the CI. */
    public static List<BlockEntity> in(ServerLevel l, net.minecraft.world.level.levelgen.structure.BoundingBox bb) {
        List<BlockEntity> out = new ArrayList<>();
        for (int cx = bb.minX() >> 4; cx <= bb.maxX() >> 4; cx++) {
            for (int cz = bb.minZ() >> 4; cz <= bb.maxZ() >> 4; cz++) {
                LevelChunk c = l.getChunkSource().getChunkNow(cx, cz);
                if (c != null) {
                    for (BlockEntity be : c.getBlockEntities().values()) {
                        if (be instanceof CommandBlockEntity && be.getPersistentData().contains(GATE) && bb.isInside(be.getBlockPos())) {
                            out.add(be);
                        }
                    }
                }
            }
        }
        return out;
    }
}
