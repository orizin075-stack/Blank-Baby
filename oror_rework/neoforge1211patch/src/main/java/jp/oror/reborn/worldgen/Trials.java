package jp.oror.reborn.worldgen;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeverBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.CommandBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

/**
 * (r113, the user: "たどり着くまでの試練が欲しい") The trials between the front of a god's holy ground and its seal
 * (tools/citadel/trials.py lays them out), run from the marks DungeonGates reads. Beside its closed fights and levers:
 * <ul>
 * <li>hazard: strips of the floor that burst one after another, each a second after it trembles; one runs through;</li>
 * <li>leap: stones over a pit, some of which give way under the foot and grow back;</li>
 * <li>order: levers thrown in the order the walls tell; a wrong one throws them all back and wakes something;</li>
 * <li>fires: all the fires burning at once, before the first goes out;</li>
 * <li>race: over the line and through to the end before the sand runs out;</li>
 * <li>hush: walk softly past the sleepers;</li>
 * <li>marks: opens when the marks it names have; the master of them holds the gate of the court and the god's seal.</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Trials {
    /** Marks looked at every tick while someone is near (their level, the block entity). */
    private record Quick(ServerLevel level, BlockEntity mark) {
    }

    private static final class Bar {
        final ServerBossEvent event;
        long at;

        Bar(ServerBossEvent event) {
            this.event = event;
        }
    }

    private static List<Quick> quick = new ArrayList<>(), coming = new ArrayList<>();
    private static final Map<BlockPos, Set<UUID>> TOLD = new HashMap<>();
    private static final Map<UUID, Vec3> LAST = new HashMap<>();
    private static final Map<BlockPos, float[]> NOISE = new HashMap<>();
    private static final Map<BlockPos, Bar> BARS = new HashMap<>();

    private Trials() {
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        quick = new ArrayList<>();
        coming = new ArrayList<>();
        TOLD.clear();
        LAST.clear();
        NOISE.clear();
        BARS.clear();
    }

    static boolean has(String kind) {
        return switch (kind) {
            case "hazard", "leap", "order", "fires", "race", "hush", "marks" -> true;
            default -> false;
        };
    }

    /** DungeonGates, every tenth tick: the marks near players. */
    static void scanned() {
        quick = coming;
        coming = new ArrayList<>();
        BARS.values().removeIf(b -> {
            if (b.at < System.currentTimeMillis() - 3000) {
                b.event.removeAllPlayers();
                return true;
            }
            return false;
        });
    }

    /** DungeonGates, every tick. */
    static void quick() {
        for (Quick q : quick) {
            if (q.mark.isRemoved()) {
                continue;
            }
            CompoundTag g = q.mark.getPersistentData().getCompound(DungeonGates.GATE);
            if (g.getBoolean("Open")) {
                continue;
            }
            switch (g.getString("Kind")) {
                case "hazard" -> hazard(q.level, q.mark, g);
                case "leap" -> leap(q.level, q.mark, g);
                case "hush" -> hush(q.level, q.mark, g);
                case "race" -> race(q.level, q.mark, g);
                default -> {
                }
            }
        }
    }

    /** One look at a mark of these kinds, every tenth tick. */
    static void run(ServerLevel l, BlockEntity mark, CompoundTag g) {
        switch (g.getString("Kind")) {
            case "order" -> order(l, mark, g);
            case "fires" -> fires(l, mark, g);
            case "marks" -> marks(l, mark, g);
            default -> coming.add(new Quick(l, mark));
        }
    }

    // ------------------------------------------------------------------------------------- words
    /** The trial's name and its hint, as one comes in. */
    static void greet(ServerLevel l, BlockEntity mark, CompoundTag g) {
        String title = g.getString("Title");
        if (title.isEmpty()) {
            return;
        }
        AABB room = DungeonGates.box(mark, g.getIntArray("Room"), 0);
        Set<UUID> told = TOLD.computeIfAbsent(mark.getBlockPos(), k -> new HashSet<>());
        for (ServerPlayer p : l.players()) {
            if (room.contains(p.position())) {
                if (told.add(p.getUUID())) {
                    title(p, title, g.getString("Hint"), ChatFormatting.GOLD);
                    p.displayClientMessage(Component.literal("【" + title + "】" + g.getString("Hint")).withStyle(ChatFormatting.GRAY), false);
                    l.playSound(null, p.blockPosition(), SoundEvents.BELL_RESONATE, SoundSource.BLOCKS, 1F, 0.6F);
                }
            } else if (!room.inflate(24).contains(p.position())) {
                told.remove(p.getUUID());
            }
        }
    }

    public static void title(ServerPlayer p, String title, String sub, ChatFormatting color) {
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 50, 14));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(sub).withStyle(ChatFormatting.WHITE)));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(title).withStyle(color)));
    }

    private static List<ServerPlayer> in(ServerLevel l, AABB box) {
        List<ServerPlayer> out = new ArrayList<>();
        for (ServerPlayer p : l.players()) {
            if (p.isAlive() && !p.isSpectator() && box.contains(p.position())) {
                out.add(p);
            }
        }
        return out;
    }

    /** Done: its way opens, for good. */
    static void done(ServerLevel l, BlockEntity mark, CompoundTag g) {
        g.putBoolean("Open", true);
        DungeonGates.keep(mark, g);
        if (g.contains("Door")) {
            AABB door = DungeonGates.box(mark, g.getIntArray("Door"), 0);
            DungeonGates.clear(l, door);
            l.playSound(null, BlockPos.containing(door.getCenter()), SoundEvents.VAULT_OPEN_SHUTTER, SoundSource.BLOCKS, 2F, 0.8F);
        }
        AABB room = g.contains("Room") ? DungeonGates.box(mark, g.getIntArray("Room"), 0) : new AABB(mark.getBlockPos()).inflate(24);
        for (ServerPlayer p : in(l, room.inflate(4))) {
            title(p, "試練突破", g.getString("Title"), ChatFormatting.GREEN);
            p.playNotifySound(SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 0.8F, 1F);
        }
        DungeonGates.LOG.info("TRIAL {} done at {}", g.getString("Kind"), mark.getBlockPos().toShortString());
    }

    private static boolean atEnd(ServerLevel l, BlockEntity mark, CompoundTag g) {
        return !in(l, DungeonGates.box(mark, g.getIntArray("End"), 0)).isEmpty();
    }

    // ------------------------------------------------------------------------------------- the hall of bursts
    private static void hazard(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] s = g.getIntArray("Strips");
        int n = s.length / 6, period = Math.max(40, g.getInt("Period")), on = g.getInt("On");
        long now = l.getGameTime();
        AABB hall = DungeonGates.box(mark, g.getIntArray("Room"), 0);
        List<ServerPlayer> here = in(l, hall.inflate(2));
        if (here.isEmpty()) {
            return;
        }
        String el = g.getString("Element");
        for (int i = 0; i < n; i++) {
            int q = (int) ((now + (long) i * period / n) % period);
            AABB b = DungeonGates.box(mark, s, i * 6);
            Vec3 c = b.getCenter();
            if (q >= period - 22) {                                    // it trembles
                if (q == period - 22) {
                    l.playSound(null, BlockPos.containing(c), SoundEvents.TRIAL_SPAWNER_ABOUT_TO_SPAWN_ITEM, SoundSource.BLOCKS, 0.9F, 0.7F);
                }
                if (q % 3 == 0) {
                    l.sendParticles(ParticleTypes.CRIT, c.x, b.minY + 0.1, c.z, 6, b.getXsize() / 2.4, 0.02, b.getZsize() / 2.4, 0.02);
                    l.sendParticles(ParticleTypes.SMOKE, c.x, b.minY + 0.1, c.z, 6, b.getXsize() / 2.4, 0.02, b.getZsize() / 2.4, 0.01);
                }
            } else if (q < on) {
                if (q == 0) {
                    l.playSound(null, BlockPos.containing(c), sound(el), SoundSource.BLOCKS, 1.1F, 0.9F + l.random.nextFloat() * 0.2F);
                }
                if (q % 2 == 0) {
                    l.sendParticles(particle(el), c.x, b.minY + 1.2, c.z, 26, b.getXsize() / 2.4, 1.1, b.getZsize() / 2.4, 0.03);
                }
                if (q % 10 == 0) {
                    for (ServerPlayer p : here) {
                        if (!p.isCreative() && b.intersects(p.getBoundingBox())) {
                            p.hurt(l.damageSources().magic(), Math.max(g.getInt("Damage"), p.getMaxHealth() * 0.14F));
                            touch(p, el);
                        }
                    }
                }
            }
        }
        if (now % 5 == 0 && atEnd(l, mark, g)) {
            done(l, mark, g);
        }
    }

    private static ParticleOptions particle(String el) {
        return switch (el) {
            case "frost" -> ParticleTypes.SNOWFLAKE;
            case "thunder" -> ParticleTypes.ELECTRIC_SPARK;
            case "blade" -> ParticleTypes.SWEEP_ATTACK;
            case "poison" -> ParticleTypes.ITEM_SLIME;
            case "light" -> ParticleTypes.END_ROD;
            case "void" -> ParticleTypes.REVERSE_PORTAL;
            case "water" -> ParticleTypes.SPLASH;
            case "sound" -> ParticleTypes.SCULK_SOUL;
            case "steam" -> ParticleTypes.CLOUD;
            case "curse" -> ParticleTypes.SOUL;
            case "petal" -> ParticleTypes.CHERRY_LEAVES;
            default -> ParticleTypes.FLAME;
        };
    }

    private static SoundEvent sound(String el) {
        return switch (el) {
            case "frost" -> SoundEvents.PLAYER_HURT_FREEZE;
            case "thunder" -> SoundEvents.TRIDENT_THUNDER.value();
            case "blade" -> SoundEvents.PLAYER_ATTACK_SWEEP;
            case "poison" -> SoundEvents.SLIME_SQUISH;
            case "light" -> SoundEvents.BEACON_ACTIVATE;
            case "void" -> SoundEvents.ENDERMAN_TELEPORT;
            case "water" -> SoundEvents.PLAYER_SPLASH_HIGH_SPEED;
            case "sound" -> SoundEvents.SCULK_SHRIEKER_SHRIEK;
            case "steam" -> SoundEvents.FIRE_EXTINGUISH;
            case "curse" -> SoundEvents.SOUL_ESCAPE.value();
            case "petal" -> SoundEvents.CHERRY_LEAVES_BREAK;
            default -> SoundEvents.BLAZE_SHOOT;
        };
    }

    private static void touch(LivingEntity p, String el) {
        switch (el) {
            case "frost" -> p.setTicksFrozen(Math.min(300, p.getTicksFrozen() + 120));
            case "poison" -> p.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 1));
            case "void" -> p.addEffect(new MobEffectInstance(MobEffects.WITHER, 50, 1));
            case "water" -> p.push(0, 0.5, 0);
            case "sound" -> p.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 60, 0));
            case "curse" -> p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 1));
            case "petal" -> p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0));
            case "flame", "steam" -> p.igniteForSeconds(2);
            default -> {
            }
        }
        p.hurtMarked = true;
    }

    // ------------------------------------------------------------------------------------- the leap
    private static void leap(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] s = g.getIntArray("Crumble");
        long now = l.getGameTime();
        if (!g.contains("Soft") && s.length >= 6) {
            BlockState st = l.getBlockState(DungeonGates.at(mark, s, 0));
            if (!st.isAir()) {
                g.put("Soft", NbtUtils.writeBlockState(st));
                g.putLongArray("Trod", new long[s.length / 6]);
                DungeonGates.keep(mark, g);
            }
        }
        long[] trod = g.getLongArray("Trod");
        List<ServerPlayer> here = in(l, DungeonGates.box(mark, g.getIntArray("Room"), 0).inflate(2));
        if (trod.length == s.length / 6) {
            for (int i = 0; i < trod.length; i++) {
                AABB b = DungeonGates.box(mark, s, i * 6);
                if (trod[i] == 0) {
                    AABB on = b.move(0, 0.6, 0).inflate(0.2, 0, 0.2);
                    for (ServerPlayer p : here) {
                        if (p.onGround() && !p.isCreative() && on.intersects(p.getBoundingBox())) {
                            trod[i] = now;
                            l.playSound(null, BlockPos.containing(b.getCenter()), SoundEvents.POINTED_DRIPSTONE_LAND, SoundSource.BLOCKS, 1F, 0.7F);
                            break;
                        }
                    }
                } else {
                    long t = now - trod[i];
                    if (t < 0 || t > 90) {
                        BlockState st = NbtUtils.readBlockState(l.holderLookup(Registries.BLOCK), g.getCompound("Soft"));
                        boolean clear = true;
                        for (ServerPlayer p : here) {
                            clear &= !b.intersects(p.getBoundingBox());
                        }
                        if (clear) {
                            each(b, q -> l.setBlock(q, st, Block.UPDATE_ALL));
                            trod[i] = 0;
                        }
                    } else if (t == 16) {
                        each(b, q -> l.destroyBlock(q, false));
                    } else if (t < 16 && t % 4 == 0) {
                        Vec3 c = b.getCenter();
                        l.sendParticles(ParticleTypes.ASH, c.x, b.minY - 0.1, c.z, 12, 0.7, 0.1, 0.7, 0.01);
                    }
                }
            }
            g.putLongArray("Trod", trod);
            if (now % 20 == 0) {
                DungeonGates.keep(mark, g);
            }
        }
        if (now % 5 == 0 && atEnd(l, mark, g)) {
            done(l, mark, g);
        }
    }

    private static void each(AABB b, java.util.function.Consumer<BlockPos> what) {
        for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(b.minX, b.minY, b.minZ), BlockPos.containing(b.maxX - 1, b.maxY - 1, b.maxZ - 1))) {
            what.accept(q.immutable());
        }
    }

    // ------------------------------------------------------------------------------------- the order of the signs
    private static void order(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] v = g.getIntArray("Levers");
        int n = v.length / 3, on = 0, first = 0;
        boolean straight = true;
        for (int i = 0; i < n; i++) {
            BlockState s = l.getBlockState(DungeonGates.at(mark, v, i * 3));
            boolean p = !(s.getBlock() instanceof LeverBlock) || s.getValue(BlockStateProperties.POWERED);
            on += p ? 1 : 0;
            if (p && straight) {
                first++;
            } else {
                straight = false;
            }
        }
        AABB room = DungeonGates.box(mark, g.getIntArray("Room"), 0);
        if (on > first) {
            for (int i = 0; i < n; i++) {
                BlockPos q = DungeonGates.at(mark, v, i * 3);
                BlockState s = l.getBlockState(q);
                if (s.getBlock() instanceof LeverBlock && s.getValue(BlockStateProperties.POWERED)) {
                    l.setBlock(q, s.setValue(BlockStateProperties.POWERED, false), Block.UPDATE_ALL);
                }
            }
            g.putInt("On", 0);
            DungeonGates.keep(mark, g);
            l.playSound(null, BlockPos.containing(room.getCenter()), SoundEvents.ELDER_GUARDIAN_CURSE, SoundSource.BLOCKS, 0.7F, 1.2F);
            for (ServerPlayer p : in(l, room)) {
                p.displayClientMessage(Component.literal("順番が違う――鍵がすべて戻り、何かが目を覚ました").withStyle(ChatFormatting.RED), false);
            }
            wake(l, mark, g, room, 3);
            return;
        }
        if (on != g.getInt("On")) {
            g.putInt("On", on);
            DungeonGates.keep(mark, g);
            l.playSound(null, BlockPos.containing(room.getCenter()), SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.BLOCKS, 2F, 0.7F + on * 0.15F);
        }
        if (on >= n) {
            done(l, mark, g);
        }
    }

    /** Something of the place's own kind comes, no more than eight at a time. */
    private static void wake(ServerLevel l, BlockEntity mark, CompoundTag g, AABB room, int n) {
        String id = mark.getBlockPos().asLong() + "";
        if (l.getEntitiesOfClass(Mob.class, room.inflate(8), m -> m.isAlive() && m.getPersistentData().getString(DungeonGates.FOE).equals(id)).size() >= 8) {
            return;
        }
        EntityType<?>[] who = switch (g.getString("Foe")) {
            case "spirit" -> new EntityType<?>[] {EntityType.VEX, EntityType.SKELETON};
            case "machine" -> new EntityType<?>[] {EntityType.SILVERFISH, EntityType.VINDICATOR};
            case "sea" -> new EntityType<?>[] {EntityType.DROWNED};
            case "wild" -> new EntityType<?>[] {EntityType.SPIDER, EntityType.BOGGED};
            case "nether" -> new EntityType<?>[] {EntityType.WITHER_SKELETON, EntityType.MAGMA_CUBE};
            case "ice" -> new EntityType<?>[] {EntityType.STRAY};
            default -> new EntityType<?>[] {EntityType.ZOMBIE, EntityType.SKELETON};
        };
        List<ServerPlayer> here = in(l, room);
        for (int i = 0; i < n; i++) {
            if (!(who[l.random.nextInt(who.length)].create(l) instanceof Mob m)) {
                continue;
            }
            for (int k = 0; k < 20; k++) {
                double x = room.minX + 1.5 + l.random.nextDouble() * (room.getXsize() - 3), z = room.minZ + 1.5 + l.random.nextDouble() * (room.getZsize() - 3);
                m.moveTo(x, Math.floor(room.minY + (g.getString("Kind").equals("leap") ? 9 : 0)), z, l.random.nextFloat() * 360F, 0F);
                boolean far = here.stream().allMatch(p -> p.distanceToSqr(m) > 16);
                if (l.noCollision(m) && far && !l.getBlockState(m.blockPosition().below()).isAir()) {
                    m.finalizeSpawn(l, l.getCurrentDifficultyAt(m.blockPosition()), MobSpawnType.STRUCTURE, null);
                    m.getPersistentData().putString(DungeonGates.FOE, id);
                    if (!here.isEmpty()) {
                        m.setTarget(here.get(l.random.nextInt(here.size())));
                    }
                    l.addFreshEntity(m);
                    l.sendParticles(ParticleTypes.SCULK_SOUL, x, m.getY() + 1, z, 16, 0.4, 0.6, 0.4, 0.02);
                    break;
                }
            }
        }
    }

    // ------------------------------------------------------------------------------------- the fires
    private static void fires(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] f = g.getIntArray("Fires");
        int n = f.length / 3, lit = 0;
        for (int i = 0; i < n; i++) {
            BlockState s = l.getBlockState(DungeonGates.at(mark, f, i * 3));
            lit += !s.hasProperty(BlockStateProperties.LIT) || s.getValue(BlockStateProperties.LIT) ? 1 : 0;
        }
        AABB room = DungeonGates.box(mark, g.getIntArray("Room"), 0);
        long now = l.getGameTime(), since = g.getLong("Since");
        if (lit >= n) {
            done(l, mark, g);
            return;
        }
        if (lit == 0) {
            if (since != 0) {
                g.putLong("Since", 0);
                g.putInt("On", 0);
                DungeonGates.keep(mark, g);
            }
            return;
        }
        if (since == 0 || since > now) {
            since = now;
            g.putLong("Since", now);
            DungeonGates.keep(mark, g);
        }
        long left = since + g.getInt("Window") - now;
        if (left <= 0) {
            for (int i = 0; i < n; i++) {
                BlockPos q = DungeonGates.at(mark, f, i * 3);
                BlockState s = l.getBlockState(q);
                if (s.hasProperty(BlockStateProperties.LIT) && s.getValue(BlockStateProperties.LIT)) {
                    l.setBlock(q, s.setValue(BlockStateProperties.LIT, false), Block.UPDATE_ALL);
                    l.sendParticles(ParticleTypes.LARGE_SMOKE, q.getX() + .5, q.getY() + .6, q.getZ() + .5, 12, .2, .2, .2, .02);
                }
            }
            g.putLong("Since", 0);
            g.putInt("On", 0);
            DungeonGates.keep(mark, g);
            l.playSound(null, BlockPos.containing(room.getCenter()), SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 1.5F, 0.6F);
            for (ServerPlayer p : in(l, room)) {
                p.displayClientMessage(Component.literal("篝火が燃え尽きた。もう一度").withStyle(ChatFormatting.RED), true);
            }
            return;
        }
        if (lit != g.getInt("On")) {
            g.putInt("On", lit);
            DungeonGates.keep(mark, g);
        }
        for (ServerPlayer p : in(l, room)) {
            p.displayClientMessage(Component.literal("篝火 " + lit + "／" + n + "　燃え尽きるまで " + left / 20 + " 秒").withStyle(ChatFormatting.GOLD), true);
        }
    }

    // ------------------------------------------------------------------------------------- the race
    private static void race(ServerLevel l, BlockEntity mark, CompoundTag g) {
        long now = l.getGameTime(), run = g.getLong("Run");
        AABB start = DungeonGates.box(mark, g.getIntArray("Start"), 0), room = DungeonGates.box(mark, g.getIntArray("Room"), 0);
        if (run == 0 || run > now) {
            List<ServerPlayer> at = in(l, start);
            boolean armed = !g.getBoolean("Spent");
            if (at.isEmpty()) {
                if (!armed) {
                    // back behind the line (or gone): it can be run again
                    boolean past = false;
                    AABB end = DungeonGates.box(mark, g.getIntArray("End"), 0);
                    for (ServerPlayer p : in(l, room)) {
                        past |= p.position().distanceToSqr(end.getCenter()) < p.position().distanceToSqr(start.getCenter()) + 400;
                    }
                    if (!past) {
                        g.putBoolean("Spent", false);
                    }
                }
                return;
            }
            g.putLong("Run", now);
            g.putBoolean("Spent", true);
            for (ServerPlayer p : at) {
                title(p, "走れ！", "", ChatFormatting.YELLOW);
            }
            l.playSound(null, BlockPos.containing(start.getCenter()), SoundEvents.RAID_HORN.value(), SoundSource.BLOCKS, 12F, 1.4F);
            return;
        }
        long left = run + g.getInt("Time") - now;
        if (now % 3 == 0 && atEnd(l, mark, g)) {
            done(l, mark, g);
            return;
        }
        if (left <= 0) {
            g.putLong("Run", 0);
            g.putBoolean("Spent", false);
            l.playSound(null, BlockPos.containing(room.getCenter()), SoundEvents.ANVIL_LAND, SoundSource.BLOCKS, 0.6F, 0.5F);
            for (ServerPlayer p : in(l, room)) {
                p.displayClientMessage(Component.literal("砂が落ちきった。金の線からもう一度").withStyle(ChatFormatting.RED), true);
                if (!p.isCreative()) {
                    // borne back to the line
                    Vec3 c = start.getCenter();
                    l.sendParticles(ParticleTypes.PORTAL, p.getX(), p.getY() + 1, p.getZ(), 30, .3, .6, .3, .2);
                    p.teleportTo(c.x, start.minY + 1.05, c.z);
                }
            }
            return;
        }
        if (now % 5 == 0) {
            int bars = (int) Math.ceil(left * 20.0 / g.getInt("Time"));
            Component c = Component.literal("⌛ " + "█".repeat(bars) + "░".repeat(20 - bars) + "  " + String.format(java.util.Locale.ROOT, "%.1f", left / 20.0)).withStyle(left < 100 ? ChatFormatting.RED : ChatFormatting.YELLOW);
            for (ServerPlayer p : in(l, room)) {
                p.displayClientMessage(c, true);
            }
            if (now % 20 == 0) {
                l.playSound(null, BlockPos.containing(room.getCenter()), SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.BLOCKS, 2F, left < 100 ? 1.6F : 1F);
            }
        }
    }

    // ------------------------------------------------------------------------------------- the sleepers
    private static void hush(ServerLevel l, BlockEntity mark, CompoundTag g) {
        AABB room = DungeonGates.box(mark, g.getIntArray("Room"), 0);
        float[] noise = NOISE.computeIfAbsent(mark.getBlockPos(), k -> new float[2]);   // the noise, and the ticks of quiet after an alarm
        List<ServerPlayer> here = in(l, room);
        long now = l.getGameTime();
        if (noise[1] > 0) {
            noise[1]--;
        }
        boolean loud = false;
        for (ServerPlayer p : here) {
            Vec3 at = p.position(), was = LAST.put(p.getUUID(), at);
            if (was == null || p.isCreative() || was.distanceToSqr(at) > 9) {
                continue;
            }
            double v = Math.hypot(at.x - was.x, at.z - was.z);
            float add = p.isSprinting() && v > 0.1 ? 3F : !p.isShiftKeyDown() && v > 0.05 ? 1.6F : 0F;
            if (at.y - was.y > 0.2 && !p.onGround()) {
                add += 4F;
            }
            noise[0] += add;
            loud |= add > 0;
        }
        if (!loud) {
            noise[0] = Math.max(0, noise[0] - 0.8F);
        }
        if (now % 5 == 0 && noise[0] > 4) {
            int k = Math.min(10, (int) (noise[0] / 6));
            for (ServerPlayer p : here) {
                p.displayClientMessage(Component.literal("物音 " + "■".repeat(k) + "□".repeat(10 - k)).withStyle(k > 6 ? ChatFormatting.RED : ChatFormatting.GRAY), true);
            }
        }
        if (noise[0] >= 60 && noise[1] <= 0) {
            noise[0] = 0;
            noise[1] = 120;
            l.playSound(null, BlockPos.containing(room.getCenter()), SoundEvents.SCULK_SHRIEKER_SHRIEK, SoundSource.BLOCKS, 2F, 0.8F);
            for (ServerPlayer p : here) {
                p.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 120, 0));
                p.displayClientMessage(Component.literal("眠りが破れた――").withStyle(ChatFormatting.DARK_RED), false);
            }
            wake(l, mark, g, room, 3);
        }
        if (now % 5 == 0 && atEnd(l, mark, g)) {
            done(l, mark, g);
        }
    }

    // ------------------------------------------------------------------------------------- the gates that wait for others
    private static BlockEntity other(ServerLevel l, BlockEntity mark, int[] m, int i) {
        BlockPos q = DungeonGates.at(mark, m, i);
        return l.isLoaded(q) ? l.getBlockEntity(q) : null;
    }

    /** How many of the marks this one waits for are open; -1 while the land is not all there. */
    static int count(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int[] m = g.getIntArray("Marks");
        int on = 0;
        for (int i = 0; i < m.length; i += 3) {
            if (!l.isLoaded(DungeonGates.at(mark, m, i))) {
                return -1;
            }
            BlockEntity be = other(l, mark, m, i);
            // a mark that is gone keeps no one out
            on += be == null || !be.getPersistentData().contains(DungeonGates.GATE) || be.getPersistentData().getCompound(DungeonGates.GATE).getBoolean("Open") ? 1 : 0;
        }
        return on;
    }

    private static void marks(ServerLevel l, BlockEntity mark, CompoundTag g) {
        int all = g.getIntArray("Marks").length / 3, on = count(l, mark, g);
        if (on < 0) {
            return;
        }
        int[] lamps = g.getIntArray("Lamps");
        if (on != g.getInt("On")) {
            g.putInt("On", on);
            DungeonGates.keep(mark, g);
            for (int i = 0; i < lamps.length; i += 3) {
                BlockPos q = DungeonGates.at(mark, lamps, i);
                BlockState s = l.getBlockState(q);
                if (s.hasProperty(BlockStateProperties.LIT)) {
                    l.setBlock(q, s.setValue(BlockStateProperties.LIT, i / 3 < on), Block.UPDATE_CLIENTS);
                }
            }
            if (g.getBoolean("Master") && on < all) {
                DungeonGates.sayAll(l, mark, "神域の門の灯りがともった（" + on + "／" + all + "）", ChatFormatting.LIGHT_PURPLE);
            }
        }
        if (on < all) {
            return;
        }
        g.putBoolean("Open", true);
        DungeonGates.keep(mark, g);
        int[] d = g.getIntArray("Doors");
        for (int i = 0; i + 5 < d.length; i += 6) {
            DungeonGates.clear(l, DungeonGates.box(mark, d, i));
        }
        l.playSound(null, mark.getBlockPos(), g.getBoolean("Master") ? SoundEvents.END_PORTAL_SPAWN : SoundEvents.VAULT_OPEN_SHUTTER, SoundSource.BLOCKS, 4F, 0.7F);
        DungeonGates.sayAll(l, mark, g.getString("Say"), ChatFormatting.GOLD);
        if (g.getBoolean("Master")) {
            for (ServerPlayer p : in(l, new AABB(mark.getBlockPos()).inflate(64, 64, 64))) {
                title(p, "神域の門", g.getString("Say"), ChatFormatting.GOLD);
            }
        }
        DungeonGates.LOG.info("TRIAL marks {} open at {}", all, mark.getBlockPos().toShortString());
    }

    // ------------------------------------------------------------------------------------- the guardian's bar
    static void bar(ServerLevel l, BlockEntity mark, List<Mob> foes, List<ServerPlayer> in) {
        Mob boss = null;
        for (Mob m : foes) {
            if (m.getCustomName() != null && (boss == null || m.getMaxHealth() > boss.getMaxHealth())) {
                boss = m;
            }
        }
        Bar b = BARS.get(mark.getBlockPos());
        if (boss == null) {
            if (b != null) {
                b.event.removeAllPlayers();
                BARS.remove(mark.getBlockPos());
            }
            return;
        }
        if (b == null) {
            b = new Bar(new ServerBossEvent(boss.getCustomName(), BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10));
            b.event.setDarkenScreen(true);
            BARS.put(mark.getBlockPos().immutable(), b);
        }
        b.at = System.currentTimeMillis();
        b.event.setName(boss.getCustomName());
        b.event.setProgress(Math.max(0, Math.min(1, boss.getHealth() / boss.getMaxHealth())));
        for (ServerPlayer p : List.copyOf(b.event.getPlayers())) {
            if (!in.contains(p)) {
                b.event.removePlayer(p);
            }
        }
        in.forEach(b.event::addPlayer);
    }

    // ------------------------------------------------------------------------------------- what holds until then
    /** The master of the marks round a place, if it is still shut (the seal's, the doors'). */
    static BlockEntity shut(ServerLevel l, BlockPos p, boolean master) {
        for (int cx = (p.getX() >> 4) - 5; cx <= (p.getX() >> 4) + 5; cx++) {
            for (int cz = (p.getZ() >> 4) - 5; cz <= (p.getZ() >> 4) + 5; cz++) {
                LevelChunk c = l.getChunkSource().getChunkNow(cx, cz);
                if (c == null) {
                    continue;
                }
                for (BlockEntity be : c.getBlockEntities().values()) {
                    if (!(be instanceof CommandBlockEntity) || !be.getPersistentData().contains(DungeonGates.GATE)) {
                        continue;
                    }
                    CompoundTag g = be.getPersistentData().getCompound(DungeonGates.GATE);
                    if (g.getBoolean("Open")) {
                        continue;
                    }
                    if (master) {
                        if (g.getBoolean("Master") && be.getBlockPos().distSqr(p) < 64 * 64) {
                            return be;
                        }
                    } else if (g.contains("Title")) {
                        int[] d = g.contains("Doors") ? g.getIntArray("Doors") : g.getIntArray("Door");
                        for (int i = 0; i + 5 < d.length; i += 6) {
                            if (DungeonGates.box(be, d, i).contains(Vec3.atCenterOf(p))) {
                                return be;
                            }
                        }
                    }
                }
            }
        }
        return null;
    }

    /** The god does not come while its trials stand (in creative it does). */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void seal(PlayerInteractEvent.RightClickBlock e) {
        if (!(e.getLevel() instanceof ServerLevel l) || e.getEntity().isCreative()) {
            return;
        }
        var id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(l.getBlockState(e.getPos()).getBlock());
        if (!id.getNamespace().equals("oror_supreme_bosses") || !id.getPath().endsWith("_boss_seal")) {
            return;
        }
        BlockEntity m = shut(l, e.getPos(), true);
        if (m == null) {
            return;
        }
        CompoundTag g = m.getPersistentData().getCompound(DungeonGates.GATE);
        e.setCanceled(true);
        e.getEntity().displayClientMessage(Component.literal("封印は微動だにしない。試練を越えた者だけに応える（" + Math.max(0, g.getInt("On")) + "／" + g.getIntArray("Marks").length / 3 + "）").withStyle(ChatFormatting.LIGHT_PURPLE), true);
        l.playSound(null, e.getPos(), SoundEvents.CHAIN_PLACE, SoundSource.BLOCKS, 1F, 0.5F);
    }

    /** The barriers of the trials are not to be dug through. */
    @SubscribeEvent
    public static void dig(BlockEvent.BreakEvent e) {
        if (!(e.getLevel() instanceof ServerLevel l) || e.getPlayer().isCreative()) {
            return;
        }
        BlockState s = e.getState();
        String n = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
        if ((n.endsWith("_stained_glass") || n.endsWith("copper_bulb") || s.is(Blocks.IRON_BARS)) && shut(l, e.getPos(), false) != null) {
            e.setCanceled(true);
            e.getPlayer().displayClientMessage(Component.literal("結界は砕けない。試練を越えるほかない").withStyle(ChatFormatting.LIGHT_PURPLE), true);
        }
    }

    // ------------------------------------------------------------------------------------- the CI
    /** Goes through a trial with no player there; what went wrong, or "". */
    static String trial(ServerLevel l, BlockEntity mark, CompoundTag g) {
        String kind = g.getString("Kind");
        String bad = "";
        switch (kind) {
            case "order" -> {
                int[] v = g.getIntArray("Levers");
                // the last first: it must be thrown back
                BlockPos wrong = DungeonGates.at(mark, v, v.length - 3);
                if (!(l.getBlockState(wrong).getBlock() instanceof LeverBlock w)) {
                    return "no lever at " + wrong.toShortString();
                }
                w.pull(l.getBlockState(wrong), l, wrong, null);
                order(l, mark, g);
                if (l.getBlockState(wrong).getValue(BlockStateProperties.POWERED)) {
                    bad += "a wrong lever stayed; ";
                }
                for (int i = 0; i < v.length; i += 3) {
                    BlockPos q = DungeonGates.at(mark, v, i);
                    if (!(l.getBlockState(q).getBlock() instanceof LeverBlock lever)) {
                        return bad + "no lever at " + q.toShortString();
                    }
                    lever.pull(l.getBlockState(q), l, q, null);
                    order(l, mark, g);
                }
            }
            case "fires" -> {
                int[] f = g.getIntArray("Fires");
                for (int i = 0; i < f.length; i += 3) {
                    BlockPos q = DungeonGates.at(mark, f, i);
                    BlockState s = l.getBlockState(q);
                    if (!s.hasProperty(BlockStateProperties.LIT)) {
                        return "no fire at " + q.toShortString();
                    }
                    if (s.getValue(BlockStateProperties.LIT)) {
                        bad += "a fire burns already; ";
                    }
                    l.setBlock(q, s.setValue(BlockStateProperties.LIT, true), Block.UPDATE_ALL);
                }
                fires(l, mark, g);
            }
            case "marks" -> marks(l, mark, g);
            default -> {
                if (g.getIntArray("End").length < 6) {
                    return "no end";
                }
                if (kind.equals("leap")) {
                    leap(l, mark, g);
                    if (!g.contains("Soft")) {
                        bad += "no soft stones; ";
                    }
                }
                done(l, mark, g);
            }
        }
        if (!g.getBoolean("Open")) {
            bad += kind + " did not open; ";
        }
        for (String k : new String[] {"Door", "Doors"}) {
            int[] d = g.getIntArray(k);
            for (int i = 0; i + 5 < d.length; i += 6) {
                if (DungeonGates.blocks(l, DungeonGates.box(mark, d, i)) > 0) {
                    bad += "the way still shut; ";
                }
            }
        }
        l.getEntitiesOfClass(Mob.class, new AABB(mark.getBlockPos()).inflate(40), m -> m.getPersistentData().getString(DungeonGates.FOE).equals(mark.getBlockPos().asLong() + "")).forEach(Mob::discard);
        return bad;
    }
}
