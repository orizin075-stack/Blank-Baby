package jp.oror.reborn.raid;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import jp.oror.reborn.CharacterSpec;
import jp.oror.reborn.EncounterRules;
import jp.oror.reborn.OrorReborn;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "ボスが村人王国を襲撃したらどうなるかとか") A god's raid on a town: /oror godraid start &lt;god&gt; (operators)
 * brings the god down 48 blocks from where the command is given, and it goes for the people there. A god by itself never
 * looks for villagers or guards (most only strike back), and the kingdom's guards do not see a god as an enemy until it
 * has hurt them, so without this the two stood side by side. While the raid is on:
 * <ul>
 * <li>once a second the god, if it has nobody to fight, takes the nearest of the people within 64 blocks (else it makes
 * for the town's middle); whoever strikes it is still its first target, as always;</li>
 * <li>the guards, the king's people and the golems within 64 blocks who have no other enemy take up arms against it.</li>
 * </ul>
 * It ends when the god falls, when nobody is left within 96 blocks of the middle, or after ten minutes: the god leaves.
 * Kept with the god (OrorInvasion), so it goes on after a restart. Nothing here is looked at in a world without one.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class GodInvasion {
    public static final String KEY = "OrorInvasion";
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    private static final int SIGHT = 64, TOWN = 96, LASTS = 12000;
    private static final Set<SupremeEntity> ACTIVE = new LinkedHashSet<>();
    /** How the last raid ended (for the check): god id and "repelled", "ruined", "left" or "stopped". */
    public static volatile String lastEnd = "";

    private GodInvasion() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("godraid").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").then(Commands.argument("god", StringArgumentType.word())
                .suggests((c, b) -> SharedSuggestionProvider.suggest(CharacterSpec.ALL.keySet(), b))
                .executes(c -> command(c.getSource(), StringArgumentType.getString(c, "god")))))
            .then(Commands.literal("stop").executes(c -> stop(c.getSource())))));
    }

    private static int command(CommandSourceStack src, String id) {
        if (!CharacterSpec.ALL.containsKey(id)) {
            src.sendFailure(Component.literal("その神はいません: " + id + "（/ororboss list で一覧）"));
            return 0;
        }
        ServerLevel level = src.getLevel();
        BlockPos at = BlockPos.containing(src.getPosition());
        if (residents(level, at, TOWN).isEmpty()) {
            src.sendFailure(Component.literal("近く（96ブロック以内）に村人も衛兵もいません。村や王国の中で実行してください"));
            return 0;
        }
        SupremeEntity god = begin(level, id, at);
        if (god == null) {
            src.sendFailure(Component.literal("神の降りる場所がありません"));
            return 0;
        }
        return 1;
    }

    private static int stop(CommandSourceStack src) {
        int n = 0;
        for (SupremeEntity g : new ArrayList<>(ACTIVE)) {
            if (g.isAlive()) {
                end(g, "stopped", "§e【神の襲来】" + g.spec.name + "は去っていった");
                n++;
            }
        }
        int k = n;
        src.sendSuccess(() -> Component.literal("神の襲来を止めました: " + k), true);
        return n;
    }

    /** The god comes down some 48 blocks from the middle; null if it finds no place at all. */
    public static SupremeEntity begin(ServerLevel level, String id, BlockPos middle) {
        SupremeEntity god = null;
        double turn = level.random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 8 && god == null; i++) {
            double a = turn + i * Math.PI / 4;
            BlockPos p = middle.offset((int) (Math.cos(a) * 48), 0, (int) (Math.sin(a) * 48));
            if (level.hasChunkAt(p)) {
                god = EncounterRules.spawn(level, id, p, 8);
            }
        }
        if (god == null) {
            // a god of the sea on dry land, or a town with no gap for its size: over the roofs
            god = (SupremeEntity) OrorReborn.TYPES.get(id).get().create(level);
            if (god == null) {
                return null;
            }
            BlockPos p = middle.offset((int) (Math.cos(turn) * 48), 0, (int) (Math.sin(turn) * 48));
            god.moveTo(p.getX() + 0.5, level.getHeight(Heightmap.Types.MOTION_BLOCKING, p.getX(), p.getZ()) + 1, p.getZ() + 0.5, 0F, 0F);
            if (!level.addFreshEntity(god)) {
                return null;
            }
        }
        CompoundTag t = new CompoundTag();
        t.putLong("Middle", middle.asLong());
        t.putLong("Until", level.getGameTime() + LASTS);
        god.getPersistentData().put(KEY, t);
        // in earnest: a guardian god spares villagers and players otherwise
        god.arena = true;
        god.setPersistenceRequired();
        ACTIVE.add(god);
        lastEnd = "";
        tell(level, middle, "§4【神の襲来】§c" + god.spec.name + "が襲ってきた！ 衛兵は迎え撃て！");
        LOG.info("GOD-INVASION {} at {} on {}", id, god.blockPosition().toShortString(), middle.toShortString());
        return god;
    }

    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide && e.getEntity() instanceof SupremeEntity g && g.getPersistentData().contains(KEY)) {
            ACTIVE.add(g);
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        ACTIVE.clear();
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (ACTIVE.isEmpty() || e.getServer().getTickCount() % 20 != 0) {
            return;
        }
        for (SupremeEntity g : new ArrayList<>(ACTIVE)) {
            if (!(g.level() instanceof ServerLevel level) || !g.getPersistentData().contains(KEY)) {
                ACTIVE.remove(g);
            } else if (g.isRemoved() || !g.isAlive()) {
                ACTIVE.remove(g);
                if (!g.isAlive() && g.getRemovalReason() != net.minecraft.world.entity.Entity.RemovalReason.UNLOADED_TO_CHUNK) {
                    lastEnd = g.spec.id + " repelled";
                    tell(level, middle(g), "§6【神の襲来】" + g.spec.name + "を討ち取った！ 町は守られた");
                }
            } else {
                drive(level, g);
            }
        }
    }

    private static BlockPos middle(SupremeEntity g) {
        return BlockPos.of(g.getPersistentData().getCompound(KEY).getLong("Middle"));
    }

    private static void drive(ServerLevel level, SupremeEntity god) {
        CompoundTag t = god.getPersistentData().getCompound(KEY);
        BlockPos middle = middle(god);
        if (level.getGameTime() > t.getLong("Until")) {
            end(god, "left", "§e【神の襲来】" + god.spec.name + "は飽きて去っていった");
            return;
        }
        LivingEntity target = god.getTarget();
        if (target == null || !god.validEnemy(target)) {
            LivingEntity near = null;
            double best = Double.MAX_VALUE;
            for (LivingEntity r : residents(level, god.blockPosition(), SIGHT)) {
                double d = r.distanceToSqr(god);
                if (d < best && god.validEnemy(r)) {
                    best = d;
                    near = r;
                }
            }
            if (near != null) {
                god.setTarget(near);
            } else if (residents(level, middle, TOWN).isEmpty()) {
                end(god, "ruined", "§4【神の襲来】町に立っている者はもういない……" + god.spec.name + "は去っていった");
                return;
            } else {
                god.getNavigation().moveTo(middle.getX() + 0.5, middle.getY(), middle.getZ() + 0.5, 1.0);
                if (god.spec.airborne()) {
                    net.minecraft.world.phys.Vec3 to = net.minecraft.world.phys.Vec3.atCenterOf(middle).subtract(god.position());
                    if (to.lengthSqr() > 64) {
                        god.setDeltaMovement(to.normalize().scale(0.6));
                    }
                }
            }
        }
        for (LivingEntity r : residents(level, god.blockPosition(), SIGHT)) {
            if (r instanceof Mob m && defender(m) && !m.isNoAi() && (m.getTarget() == null || !m.getTarget().isAlive()) && m.canAttack(god)) {
                m.setTarget(god);
            }
        }
    }

    private static void end(SupremeEntity god, String how, String line) {
        ACTIVE.remove(god);
        lastEnd = god.spec.id + " " + how;
        if (god.level() instanceof ServerLevel level) {
            tell(level, middle(god), line);
            level.sendParticles(ParticleTypes.REVERSE_PORTAL, god.getX(), god.getY(0.5), god.getZ(), 120, 0.8, 1.2, 0.8, 0.2);
        }
        god.discard();
    }

    /** Those who fight for the town: the king's people, the guards, the golems. */
    public static boolean defender(LivingEntity e) {
        return e instanceof RoyalMob || e instanceof IronGolem || RoyalMob.civilian(e) && !(e instanceof net.minecraft.world.entity.npc.Villager);
    }

    /** The town's people: villagers, guards, golems, the king's people. */
    public static List<LivingEntity> residents(ServerLevel level, BlockPos at, int radius) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(at).inflate(radius), x -> x.isAlive() && RoyalMob.civilian(x));
    }

    private static void tell(Level level, BlockPos at, String line) {
        for (var p : level.players()) {
            if (p instanceof ServerPlayer && p.blockPosition().distSqr(at) < 256 * 256) {
                p.displayClientMessage(Component.literal(line), false);
            }
        }
    }

    /** The raids going on (for the check). */
    public static boolean active(UUID god) {
        return ACTIVE.stream().anyMatch(g -> g.getUUID().equals(god));
    }
}
