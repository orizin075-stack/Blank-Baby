package jp.oror.reborn.movie;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.worldgen.DungeonGates;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.CommandBlockEntity;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "専用ムービーとかもほしいかな　情報ネットいあると思うし調べてみて") The films of the gods: its coming, when its seal is
 * touched; its fall; the opening of its gate; the opening of a domain (Domains). What the mods that do it well have in
 * common (Boss Intros, Cinematic Cataclysm) is kept to:
 * <ul>
 * <li>the camera flies, then the name; it can be skipped at any time (jump or sneak held), and switched off for good;</li>
 * <li>while it plays nobody who watches can be hurt, and the god does not begin without them;</li>
 * <li>the same film does not come again for the same player within five minutes: only the name is shown then;</li>
 * <li>a god met in the wild, or come upon a village, shows its name only: the camera is not taken from one in a fight.</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Movies {
    static final Logger LOG = LoggerFactory.getLogger("OROR Movie");
    private static final double SEEN_FROM = 56;
    private static final long AGAIN = 6000;

    /** A film under way: who watches, and whom it holds still. */
    private static final class Scene {
        LivingEntity held;
        boolean noAi, invulnerable;
        long until;
        final Set<UUID> viewers = new HashSet<>();
    }

    private static final List<Scene> SCENES = new ArrayList<>();
    private static final Map<String, Long> SHOWN = new HashMap<>();
    private static final Map<UUID, Integer> PHASE = new HashMap<>();
    private static final Set<UUID> MET = new HashSet<>();
    public static int played, cards, skips;

    /** How long they are, where one has no film of real blocks (Reels). */
    static final int INTRO = 160, FALL = 100, ART = 112;

    private Movies() {
    }

    /** (r117) Nothing but the sky: over all within so many blocks it is that one's, for so many ticks. */
    public static void sky(ServerLevel level, String who, Vec3 at, double reach, int ticks, ServerPlayer but) {
        for (ServerPlayer p : level.players()) {
            if (p != but && !(p instanceof FakePlayer) && p.position().distanceToSqr(at) < reach * reach) {
                PacketDistributor.sendToPlayer(p, new MovieNet.Play("sky", who, -1, at.x, at.y, at.z, (float) Math.toDegrees(Math.atan2(-(at.x - p.getX()), at.z - p.getZ())), 2, 1, ticks));
            }
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        for (Scene s : List.copyOf(SCENES)) {
            release(s);
        }
        SCENES.clear();
        SHOWN.clear();
        PHASE.clear();
        MET.clear();
    }

    public static String who(LivingEntity e) {
        return BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath();
    }

    /**
     * Plays a film to those near. camera: kinds that take it; those who have seen this one lately get the name only. hold: the
     * one it is about stands still, and cannot be hurt, until it is over for all.
     */
    public static void film(ServerLevel level, String kind, String who, LivingEntity about, Vec3 at, float yaw, int length, boolean hold) {
        long now = level.getGameTime();
        float tall = about == null ? 2 : about.getBbHeight(), wide = about == null ? 1 : about.getBbWidth();
        Scene s = new Scene();
        s.until = now + length;
        for (ServerPlayer p : level.players()) {
            if (p instanceof FakePlayer || p.position().distanceToSqr(at) > SEEN_FROM * SEEN_FROM) {
                continue;
            }
            String key = p.getUUID() + ":" + kind + ":" + who;
            Long last = SHOWN.get(key);
            boolean again = last != null && now - last < AGAIN && last <= now;
            boolean card = again && !kind.equals("awake");
            PacketDistributor.sendToPlayer(p, new MovieNet.Play(card ? "card" : kind, who, about == null ? -1 : about.getId(), at.x, at.y, at.z, yaw, tall, wide, card ? 70 : length));
            if (card) {
                cards++;
            } else if (!kind.equals("awake") && !kind.equals("card")) {
                SHOWN.put(key, now);
                s.viewers.add(p.getUUID());
                played++;
            }
        }
        if (s.viewers.isEmpty()) {
            return;
        }
        if (hold && about instanceof Mob m) {
            s.held = m;
            s.noAi = m.isNoAi();
            s.invulnerable = m.isInvulnerable();
            m.setNoAi(true);
            m.setInvulnerable(true);
            m.setDeltaMovement(Vec3.ZERO);
        }
        SCENES.add(s);
        LOG.info("MOVIE {\"kind\":\"{}\",\"who\":\"{}\",\"viewers\":{},\"ticks\":{}}", kind, who, s.viewers.size(), length);
    }

    /**
     * (r117, the user: "武器のモーションやエフェクトや動画") The crowning attack of a legend's weapon, seen from without: only he who strikes sees it, the first time in five minutes (else he sees it with his own eyes). who: the
     * character and the weapon's name; reach: how far off what he strikes is.
     */
    public static boolean art(ServerPlayer p, String character, String title, double reach) {
        ServerLevel level = p.serverLevel();
        long now = level.getGameTime();
        String key = p.getUUID() + ":art:" + title;
        Long last = SHOWN.get(key);
        if (p instanceof FakePlayer || last != null && now - last < AGAIN && last <= now) {
            return false;
        }
        SHOWN.put(key, now);
        String who = character + "|" + title;
        PacketDistributor.sendToPlayer(p, new MovieNet.Play("art", who.length() > 60 ? who.substring(0, 60) : who, p.getId(), p.getX(), p.getY(), p.getZ(), p.getYRot(), p.getBbHeight(), (float) Math.max(5, Math.min(30, reach)), ART));
        Scene s = new Scene();
        s.until = now + ART;
        s.viewers.add(p.getUUID());
        SCENES.add(s);
        played++;
        LOG.info("MOVIE {\"kind\":\"art\",\"who\":\"{}\",\"viewers\":1,\"ticks\":{}}", who, ART);
        return true;
    }

    public static boolean watching(ServerPlayer p) {
        for (Scene s : SCENES) {
            if (s.viewers.contains(p.getUUID())) {
                return true;
            }
        }
        return false;
    }

    static void skipped(ServerPlayer p, int entity) {
        for (Scene s : SCENES) {
            if (s.viewers.remove(p.getUUID())) {
                skips++;
                if (s.viewers.isEmpty()) {
                    s.until = Math.min(s.until, p.level().getGameTime() + 10);
                }
            }
        }
    }

    private static void release(Scene s) {
        if (s.held instanceof Mob m && m.isAlive()) {
            m.setNoAi(s.noAi);
            m.setInvulnerable(s.invulnerable);
        }
        s.held = null;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (SCENES.isEmpty()) {
            return;
        }
        long now = e.getServer().overworld().getGameTime();
        for (Iterator<Scene> it = SCENES.iterator(); it.hasNext();) {
            Scene s = it.next();
            if (now >= s.until || s.until - now > 1200) {
                release(s);
                it.remove();
            }
        }
    }

    /** Nobody is hurt while they cannot see themselves. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void hurt(LivingIncomingDamageEvent e) {
        if (!SCENES.isEmpty() && e.getEntity() instanceof ServerPlayer p && watching(p) && !e.getSource().is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            e.setCanceled(true);
        }
    }

    // ------------------------------------------------------------------------------------- when they play
    /** A god's seal touched, and the god is there (LegacyContent's handler has made it): its coming. */
    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    public static void seal(PlayerInteractEvent.RightClickBlock e) {
        if (!e.isCanceled() || !(e.getLevel() instanceof ServerLevel level) || e.getEntity() instanceof FakePlayer || !level.getBlockState(e.getPos()).isAir()) {
            return;
        }
        for (SupremeEntity god : level.getEntitiesOfClass(SupremeEntity.class, new net.minecraft.world.phys.AABB(e.getPos()).inflate(3, 4, 3), x -> x.tickCount <= 1)) {
            intro(level, god, facing(level, e.getPos(), e.getEntity().position()));
            return;
        }
    }

    /** It looks to its gate: the way the marks of its ground are turned; without them, to the player. */
    private static float facing(ServerLevel level, BlockPos seal, Vec3 player) {
        for (int cx = (seal.getX() >> 4) - 3; cx <= (seal.getX() >> 4) + 3; cx++) {
            for (int cz = (seal.getZ() >> 4) - 3; cz <= (seal.getZ() >> 4) + 3; cz++) {
                LevelChunk c = level.getChunkSource().getChunkNow(cx, cz);
                if (c == null) {
                    continue;
                }
                for (BlockEntity be : c.getBlockEntities().values()) {
                    if (be instanceof CommandBlockEntity && be.getPersistentData().getCompound(DungeonGates.GATE).getBoolean("Master")) {
                        return be.getBlockState().getOptionalValue(BlockStateProperties.FACING).orElse(Direction.NORTH).getOpposite().toYRot();
                    }
                }
            }
        }
        return (float) Math.toDegrees(Math.atan2(-(player.x - seal.getX() - .5), player.z - seal.getZ() - .5));
    }

    public static void intro(ServerLevel level, LivingEntity god, float yaw) {
        god.setYRot(yaw);
        god.setYBodyRot(yaw);
        god.setYHeadRot(yaw);
        MET.add(god.getUUID());
        film(level, "intro", who(god), god, god.position(), yaw, Reels.ticks("intro", who(god), INTRO), true);
    }

    /** A god met otherwise shows its name once; one that passes into its next phase, a jolt and its name. */
    public static void second(SupremeEntity god, ServerLevel level) {
        if (god.owner != null || god.arena || Cast.of(who(god)) == null) {
            return;
        }
        if (god.getTarget() instanceof ServerPlayer && MET.add(god.getUUID())) {
            film(level, "card", who(god), god, god.position(), god.getYRot(), 70, false);
        }
        int phase = god.phase();
        Integer was = PHASE.put(god.getUUID(), phase);
        if (was != null && phase > was) {
            film(level, "awake", who(god), god, god.position(), god.getYRot(), 50, false);
        }
        if (PHASE.size() > 400) {
            PHASE.clear();
        }
    }

    /** (called by perf/EntityTickHub) */
    public static void gods(net.neoforged.neoforge.event.tick.EntityTickEvent.Post e) {
        if (e.getEntity() instanceof SupremeEntity god && god.tickCount % 5 == 2 && !god.level().isClientSide) {
            fights(god);
        }
        if (e.getEntity() instanceof SupremeEntity god && god.tickCount % 20 == 7 && god.level() instanceof ServerLevel level && !level.players().isEmpty()) {
            second(god, level);
        }
    }

    /**
     * (r117, seen: with their foe before them six gods had no sign open, and the sword god stood with his blade in its scabbard between two blows) Those who look on are told that he fights for as long as he has somebody to
     * fight, not only while a blow of his is under way: the flag is the game's own, and nobody had ever set it for them. It goes down a while after his last foe.
     */
    private static void fights(SupremeEntity god) {
        LivingEntity foe = god.getTarget();
        boolean yes = god.isAlive() && foe != null && foe.isAlive() && foe.level() == god.level() && god.distanceToSqr(foe) < 72 * 72;
        if (yes && !god.isAggressive()) {
            god.setAggressive(true);
        } else if (!yes && god.isAggressive() && god.tickCount % 40 == 2 && god.tickCount - god.getLastHurtByMobTimestamp() > 60) {
            god.setAggressive(false);
        }
    }

    /** Its fall, to those who were there. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void fall(LivingDeathEvent e) {
        if (e.getEntity() instanceof SupremeEntity god && god.level() instanceof ServerLevel level && god.owner == null && !god.arena) {
            PHASE.remove(god.getUUID());
            film(level, "fall", who(god), god, god.position(), god.getYRot(), FALL, false);
        }
    }

    /** The three trials are done (Trials.marks): the gate at the stair's head opens. */
    public static void gate(ServerLevel level, BlockEntity mark, Vec3 gate) {
        Direction d = mark.getBlockState().getOptionalValue(BlockStateProperties.FACING).orElse(Direction.NORTH).getOpposite();
        String god = "";
        for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(gate).offset(-24, -2, -24), BlockPos.containing(gate).offset(24, 2, 24))) {
            var id = BuiltInRegistries.BLOCK.getKey(level.getBlockState(q).getBlock());
            if (id.getPath().endsWith("_boss_seal")) {
                god = id.getPath().substring(0, id.getPath().length() - "_boss_seal".length());
                break;
            }
        }
        film(level, "gate", god, null, gate, d.toYRot(), 90, false);
    }
}
