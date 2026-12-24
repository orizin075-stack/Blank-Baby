package jp.oror.reborn.raid;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.EventsTest;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.ci.TestGround;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.taboo.JudgmentTest;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113) CI check "assault" (/oror assaulttest, ASSAULT-RESULT): two of the seven come at random to a player in a hamlet of ten: both are there, the people fall, then he is struck
 * himself; the gods down, a box for each is his, and the slain are back.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class AssaultTest {
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        BlockPos at;
        JudgmentTest.Stand p;
        int phase, hits, fewest = 99, came;
        long since;
        String gods = "";
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
    }

    private AssaultTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("assaulttest").requires(s -> s.hasPermission(2)).executes(c -> {
            resultLogged = false;
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            return 1;
        })));
    }

    @SubscribeEvent
    public static void hurt(LivingDamageEvent.Post e) {
        if (run != null && e.getEntity() == run.p && e.getSource().getEntity() instanceof SupremeEntity) {
            run.hits++;
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            if (r.p != null) {
                r.p.invulnerableTime = 0;
                r.p.setHealth(r.p.getMaxHealth());
            }
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            org.slf4j.LoggerFactory.getLogger("OROR Raid").error("ASSAULT test", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            finish(r, 0, 0);
        }
    }

    private static int folk(Run r) {
        return r.level.getEntitiesOfClass(Villager.class, new AABB(r.at).inflate(90, 60, 90), Villager::isAlive).size();
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        switch (r.phase) {
            case 0 -> {
                r.at = TestGround.dry(l, -12800, 5200, 56, 170);
                for (int x = -9; x <= 9; x++) {
                    for (int z = -9; z <= 9; z++) {
                        ChunkPos p = new ChunkPos((r.at.getX() >> 4) + x, (r.at.getZ() >> 4) + z);
                        if (l.setChunkForced(p.x, p.z, true)) {
                            r.forced.add(p);
                        }
                    }
                }
                r.since = now;
                r.phase = 1;
            }
            case 1 -> {
                if (now - r.since < 200 || !l.isPositionEntityTicking(r.at)) {
                    return;
                }
                r.at = new BlockPos(r.at.getX(), l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, r.at.getX(), r.at.getZ()), r.at.getZ());
                l.getEntitiesOfClass(Villager.class, new AABB(r.at).inflate(100, 80, 100)).forEach(Entity::discard);
                l.getEntitiesOfClass(RoyalMob.class, new AABB(r.at).inflate(100, 80, 100)).forEach(Entity::discard);
                for (int i = 0; i < 10; i++) {
                    Villager v = EntityType.VILLAGER.create(l);
                    v.moveTo(r.at.getX() + .5 + i % 5 * 2, r.at.getY(), r.at.getZ() + 6.5 + i / 5 * 2, 0F, 0F);
                    v.setPersistenceRequired();
                    l.addFreshEntity(v);
                }
                r.p = new JudgmentTest.Stand(l);
                r.p.tough = true;
                r.p.moveTo(r.at.getX() + .5, r.at.getY(), r.at.getZ() + .5, 0F, 0F);
                EventsTest.wire(r.p, true);
                try {
                    l.addNewPlayer(r.p);
                } catch (RuntimeException ex) {
                    if (!l.players().contains(r.p)) {
                        l.players().add(r.p);
                    }
                }
                r.p.setGameMode(GameType.SURVIVAL);
                try {
                    var f = ServerPlayer.class.getDeclaredField("spawnInvulnerableTime");
                    f.setAccessible(true);
                    f.setInt(r.p, 0);
                } catch (ReflectiveOperationException ex) {
                    r.failed.add("spawnInvulnerableTime");
                }
                r.p.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1.0E6);
                Calamity.hurry = true;
                GodAssault.last = List.of();
                GodAssault.Coming c = GodAssault.begin(l, r.p, 2, 60);
                r.gods = c == null ? "none" : c.gods.toString();
                if (c == null || c.gods.size() != 2 || !c.gods.stream().allMatch(id -> java.util.Arrays.stream(Calamity.SEVEN).anyMatch(s -> s[0].equals(id)))) {
                    r.failed.add("not two of the seven");
                }
                r.since = now;
                r.phase = 2;
            }
            case 2 -> {
                r.fewest = Math.min(r.fewest, folk(r));
                r.came = Math.max(r.came, GodAssault.last.size());
                if (now - r.since < 3000 && (r.fewest > 0 || r.hits == 0)) {
                    return;
                }
                if (r.came < 2 || r.fewest > 5 || r.hits == 0) {
                    r.failed.add("the raid");
                }
                for (SupremeEntity g : GodAssault.last) {
                    if (g.isAlive()) {
                        CompoundFighter.add(g, r.p);
                        g.setHealth(0F);
                        g.remove(Entity.RemovalReason.KILLED);
                    }
                }
                r.since = now;
                r.phase = 3;
            }
            default -> {
                int back = folk(r), boxes = 0;
                for (ItemStack s : r.p.getInventory().items) {
                    boxes += s.is(Items.RED_SHULKER_BOX) ? 1 : 0;
                }
                if (now - r.since < 600 && (back < 10 || boxes < 2)) {
                    return;
                }
                if (back < 9) {
                    r.failed.add("not made good");
                }
                if (boxes < 1) {
                    r.failed.add("no box");
                }
                finish(r, back, boxes);
            }
        }
    }

    /** As if he had struck it. */
    private static final class CompoundFighter {
        static void add(SupremeEntity g, ServerPlayer p) {
            var t = g.getPersistentData().getCompound(GodInvasion.KEY);
            var f = t.getCompound("Fighters");
            f.putBoolean(p.getUUID().toString(), true);
            t.put("Fighters", f);
        }
    }

    private static void finish(Run r, int back, int boxes) {
        run = null;
        Calamity.hurry = false;
        if (r.p != null) {
            r.level.removePlayerImmediately(r.p, Entity.RemovalReason.DISCARDED);
            EventsTest.wire(r.p, false);
        }
        for (ChunkPos p : r.forced) {
            r.level.setChunkForced(p.x, p.z, false);
        }
        org.slf4j.LoggerFactory.getLogger("OROR Raid").info("ASSAULT-RESULT {\"gods\":\"{}\",\"came\":{},\"people\":10,\"fewest\":{},\"hitsOnPlayer\":{},\"boxes\":{},\"back\":{},\"failed\":\"{}\",\"pass\":{}}", r.gods, r.came, r.fewest, r.hits, boxes, back,
            String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
