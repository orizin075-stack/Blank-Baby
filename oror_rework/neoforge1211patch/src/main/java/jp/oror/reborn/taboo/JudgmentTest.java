package jp.oror.reborn.taboo;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.EventsTest;
import jp.oror.reborn.ci.TestGround;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRegistry;
import jp.oror.reborn.royal.RoyalRole;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.CommonHooks;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113) CI check "judgment" (/oror judgmenttest, JUDGMENT-RESULT): one who slaughters twenty villagers is found by himself, judged and killed; three come for
 * him, and nothing but finishing techniques from the first; one who opens the book is overtaken when he runs, the town he stands in takes up arms, and with the gods dead a
 * box for each is his; one under the ground is waited for, and five come the second time.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class JudgmentTest {
    public static volatile boolean resultLogged;
    private static Run run;

    /** One who can be hurt and die, though no one plays him. */
    public static final class Stand extends FakePlayer {
        public Stand(ServerLevel level) {
            super(level, new GameProfile(UUID.nameUUIDFromBytes("oror-judgment-test".getBytes()), "[OROR Sinner]"));
        }

        @Override
        public boolean isInvulnerableTo(DamageSource s) {
            return false;
        }

        /** The first is to die; the one who runs is to live long enough to run. */
        public boolean tough;

        @Override
        public void die(DamageSource s) {
            if (!tough) {
                CommonHooks.onLivingDeath(this, s);
            }
        }
    }

    private static final class Run {
        ServerLevel level;
        BlockPos at;
        Stand p;
        int phase;
        long since;
        String one = "", two = "", three = "";
        boolean guards;
        double nearest = 1e9;
        int slain, n;
        long t0;
        double sum, worst;
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
    }

    private JudgmentTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("judgmenttest").requires(s -> s.hasPermission(2)).executes(c -> {
            resultLogged = false;
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            return 1;
        })));
    }

    private static int traced;

    /** Who takes their target from them: only the first of them ever had one. */
    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.LOWEST, receiveCanceled = true)
    public static void aimed(net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent e) {
        if (run == null || run.phase < 3 || traced >= 60 || !e.getEntity().getTags().contains(Judgment.TAG)) {
            return;
        }
        traced++;
        StringBuilder b = new StringBuilder();
        for (StackTraceElement st : Thread.currentThread().getStackTrace()) {
            String c = st.getClassName();
            if (b.length() < 420 && !c.startsWith("java.") && !c.startsWith("jdk.") && !c.contains("eventbus") && !c.contains("JudgmentTest") && !c.contains("CommonHooks") && !c.contains("EventHooks")) {
                b.append(c.substring(c.lastIndexOf('.') + 1)).append('.').append(st.getMethodName()).append(':').append(st.getLineNumber()).append(" < ");
            }
        }
        var to = e.getNewAboutToBeSetTarget();
        Judgment.LOG.info("JUDGMENT-AIM {} -> {} canceled {} far {} by {}", ((jp.oror.reborn.SupremeEntity) e.getEntity()).spec.id, to == null ? "null" : to.getType().toShortString(), e.isCanceled(), run.p == null ? -1 : (int) run.p.distanceTo(e.getEntity()), b);
    }

    @SubscribeEvent
    public static void before(ServerTickEvent.Pre e) {
        if (run != null) {
            run.t0 = System.nanoTime();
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
                r.p.invulnerableTime = 0;                                // nobody ticks him
                if (r.p.tough) {
                    r.p.setHealth(r.p.getMaxHealth());
                }
            }
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            Judgment.LOG.error("JUDGMENT test", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            finish(r);
        }
    }

    private static BlockPos top(ServerLevel l, int x, int z) {
        return new BlockPos(x, l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
    }

    private static void put(Run r, BlockPos p) {
        r.p.moveTo(p.getX() + .5, p.getY(), p.getZ() + .5, 0F, 0F);
        r.level.getChunkSource().move(r.p);
    }

    private static void fail(Run r, String why) {
        r.failed.add(why);
        Judgment.LOG.info("JUDGMENT-FAILED {} op {}", why, Judgment.now == null ? "none, last " + Judgment.last : Judgment.now.sent + " there " + Judgment.now.gods.size() + " waiting " + Judgment.now.waiting);
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        Judgment.Op o = Judgment.now;
        switch (r.phase) {
            case 0 -> {
                r.at = TestGround.dry(l, -11200, 3400, 56, 170);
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
                r.at = top(l, r.at.getX(), r.at.getZ());
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 1000);
                r.p = new Stand(l);
                r.p.moveTo(r.at.getX() + .5, r.at.getY(), r.at.getZ() + .5, 0F, 0F);
                EventsTest.wire(r.p, true);
                try {
                    l.addNewPlayer(r.p);
                } catch (RuntimeException ex) {
                    Judgment.LOG.warn("the stand-in's arrival was not taken well", ex);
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
                    Judgment.LOG.warn("spawnInvulnerableTime", ex);
                }
                r.p.tickCount = 2000;
                Taboo.clear(r.p);
                for (int i = 0; i < 20; i++) {
                    Villager v = EntityType.VILLAGER.create(l);
                    v.moveTo(r.at.getX() + .5 + i % 5, r.at.getY(), r.at.getZ() + 3.5 + i / 5, 0F, 0F);
                    l.addFreshEntity(v);
                    v.setHealth(1F);
                    v.hurt(l.damageSources().playerAttack(r.p), 1000F);
                    r.slain += v.isAlive() ? 0 : 1;
                }
                r.p.tickCount = 6000;                                    // a good while later
                Judgment.LOG.info("JUDGMENT-SLAUGHTER {\"slain\":{},\"points\":{}}", r.slain, (int) Taboo.points(r.p));
                r.since = now;
                r.phase = 2;
            }
            case 2 -> {                                                  // found by himself, judged, killed
                if (o != null && o.gods.isEmpty() && o.comes > now + 100) {
                    o.comes = now + 100;
                }
                if (o != null) {
                    o.gods.forEach(g -> r.nearest = Math.min(r.nearest, g.distanceTo(r.p)));
                }
                boolean done = o == null && Judgment.last.contains("\"end\":\"sinner\"");
                if (done || now - r.since > 3600) {
                    boolean clean = Taboo.points(r.p) == 0;
                    r.one = "{\"slain\":" + r.slain + ",\"judged\":" + (Judgment.last.isEmpty() ? "{}" : Judgment.last) + ",\"nearest\":" + (int) r.nearest + ",\"after\":" + (now - r.since) + ",\"sinsGone\":" + clean + "}";
                    if (!done || !clean || !Judgment.last.contains("savior") || !Judgment.last.contains("\"came\":3")) {
                        fail(r, "the slaughterer");
                    }
                    if (o != null) {
                        Judgment.end(o, "stopped");
                    }
                    r.p.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1.0E6);
                    r.p.setHealth(1.0E6F);
                    r.p.tough = true;
                    if (!TabooBook.open(l, r.p)) {
                        fail(r, "the book");
                        finish(r);
                        return;
                    }
                    Judgment.now.comes = now + 60;
                    r.since = now;
                    r.phase = 3;
                }
            }
            case 3 -> {                                                  // he runs
                if (o == null || now - r.since > 1200) {
                    fail(r, "the book's god");
                    finish(r);
                    return;
                }
                if (!o.gods.isEmpty()) {
                    jp.oror.reborn.waza.WazaEngine.furies = 0;
                    r.p.setHealth(r.p.getMaxHealth());
                    put(r, top(l, r.at.getX() + 100, r.at.getZ() + 40));
                    for (int i = 0; i < 9; i++) {
                        BlockPos q = top(l, r.at.getX() + 96 + i % 3 * 2, r.at.getZ() + 44 + i / 3 * 2);
                        Entity x = i < 6 ? EntityType.VILLAGER.create(l) : RoyalRegistry.TYPES.get(RoyalRole.GUARD).create(l);
                        x.moveTo(q.getX() + .5, q.getY(), q.getZ() + .5, 0F, 0F);
                        l.addFreshEntity(x);
                    }
                    r.since = now;
                    r.phase = 4;
                }
            }
            case 4 -> {                                                  // overtaken, among the villagers; the guards stand up
                if (o == null) {
                    fail(r, "the hunt broke off");
                    finish(r);
                    return;
                }
                r.p.setHealth(r.p.getMaxHealth());
                double ms = (System.nanoTime() - r.t0) / 1e6;
                r.sum += ms;
                r.worst = Math.max(r.worst, ms);
                r.n++;
                r.guards |= !l.getEntitiesOfClass(RoyalMob.class, r.p.getBoundingBox().inflate(80), m -> m.getTarget() != null && m.getTarget().getTags().contains(Judgment.TAG)).isEmpty();
                if (now % 15 == 0 && now - r.since < 300) {
                    o.gods.forEach(g -> Judgment.LOG.info("JUDGMENT-STATE {} {} {}", now - r.since, g.spec.id, jp.oror.reborn.waza.WazaEngine.state(g)));
                }
                if (now - r.since < 600 || o.gods.isEmpty()) {
                    return;
                }
                int furies = jp.oror.reborn.waza.WazaEngine.furies;
                boolean over = o.overtaken > 0, hit = o.hits > 0, town = o.sheltered;
                o.helpers.add(r.p.getUUID());
                for (var g : List.copyOf(o.gods)) {                      // one that will not stay dead: that is Raid's matter, not this check's
                    g.setHealth(0F);
                    g.remove(Entity.RemovalReason.KILLED);
                }
                r.two = "{\"overtaken\":" + over + ",\"hitHim\":" + hit + ",\"townWarned\":" + town + ",\"guardsStoodUp\":" + r.guards + ",\"finishersIn30s\":" + furies + String.format(java.util.Locale.ROOT, ",\"msAvg\":%.1f,\"msMax\":%.0f", r.sum / Math.max(1, r.n), r.worst);
                if (!over || !hit || !town || !r.guards || furies < 20) {
                    fail(r, "the runner");
                }
                r.since = now;
                r.phase = 5;
            }
            case 5 -> {                                                  // the spoils
                if (o != null && now - r.since < 100) {
                    return;
                }
                int boxes = 0;
                for (ItemStack s : r.p.getInventory().items) {
                    boxes += s.is(Items.PURPLE_SHULKER_BOX) ? 1 : 0;
                }
                boolean won = Judgment.last.contains("\"end\":\"gods\"") && boxes == 3 && Taboo.points(r.p) == 0 && Taboo.of(r.p).getInt("Judged") == 1;
                r.two += ",\"won\":" + won + ",\"boxes\":" + boxes + ",\"end\":" + Judgment.last + "}";
                if (!won) {
                    fail(r, "the spoils");
                }
                if (o != null) {
                    Judgment.end(o, "stopped");
                }
                BlockPos hole = r.at.below(40);
                for (BlockPos q : BlockPos.betweenClosed(hole.offset(-2, -1, -2), hole.offset(2, 3, 2))) {
                    boolean wall = Math.abs(q.getX() - hole.getX()) == 2 || Math.abs(q.getZ() - hole.getZ()) == 2 || q.getY() == hole.getY() - 1 || q.getY() == hole.getY() + 3;
                    l.setBlock(q, (wall ? Blocks.STONE : Blocks.AIR).defaultBlockState(), 2);
                }
                put(r, hole);
                TabooBook.open(l, r.p);
                if (Judgment.now != null) {
                    Judgment.now.comes = now + 20;
                }
                r.since = now;
                r.phase = 6;
            }
            case 6 -> {                                                  // under the ground
                r.p.setHealth(r.p.getMaxHealth());
                if (now - r.since < 200) {
                    return;
                }
                boolean waited = o != null && o.gods.isEmpty() && o.waiting;
                r.three = "{\"waitedFor\":" + waited + ",\"gods\":\"" + (o == null ? "-" : o.sent) + "\",\"five\":" + (o != null && o.sent.size() == 5);
                if (!waited || o.sent.size() != 5) {
                    fail(r, "the burrower");
                }
                put(r, r.at);
                r.since = now;
                r.phase = 7;
            }
            default -> {
                r.p.setHealth(r.p.getMaxHealth());
                boolean came = o != null && o.gods.size() >= 4;
                if (!came && now - r.since < 300) {
                    return;
                }
                r.three += ",\"cameAbove\":" + came + "}";
                if (!came) {
                    fail(r, "above");
                }
                if (o != null) {
                    Judgment.end(o, "stopped");
                }
                finish(r);
            }
        }
    }

    private static void finish(Run r) {
        run = null;
        if (r.p != null) {
            r.level.removePlayerImmediately(r.p, Entity.RemovalReason.DISCARDED);
            EventsTest.wire(r.p, false);
        }
        for (ChunkPos p : r.forced) {
            r.level.setChunkForced(p.x, p.z, false);
        }
        Judgment.LOG.info("JUDGMENT-RESULT {\"slaughterer\":{},\"runner\":{},\"burrower\":{},\"failed\":\"{}\",\"pass\":{}}", r.one.isEmpty() ? "{}" : r.one, r.two.endsWith("}") ? r.two : "{}", r.three.endsWith("}") ? r.three : "{}", String.join("; ", r.failed),
            r.failed.isEmpty());
        resultLogged = true;
    }
}
