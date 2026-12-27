package jp.oror.reborn.sky;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * CI check "skyship" (/oror shiptest, SKYSHIP-RESULT), the user: "飛行戦艦とかも作って欲しいな". A ship of the western country over natural land: does it keep its ring and its height over the hills; does it bring
 * its guns to bear on ravagers on the ground and on what flies; is a god's blow no more than a scratch, and many of them its end; does it come down and leave something; and what a ship costs the server.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class SkyShipTest {
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        BlockPos home;
        SkyShip ship;
        final List<SkyShip> more = new ArrayList<>();
        final List<Mob> foes = new ArrayList<>();
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
        int stage, low = 999, killed;
        long since, from, sum, count;
        double way, with, without;
        Vec3 last;
        final StringBuilder said = new StringBuilder(), fleet = new StringBuilder();
        SkyShip enemy;
        int shotsThen;
    }

    private SkyShipTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("shiptest").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            resultLogged = false;
            return 1;
        })));
    }

    @SubscribeEvent
    public static void before(ServerTickEvent.Pre e) {
        if (run != null) {
            run.from = System.nanoTime();
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        r.sum += System.nanoTime() - r.from;
        r.count++;
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            ShipPlan.LOG.error("SKYSHIP-TEST", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static int ground(ServerLevel l, Vec3 at) {
        return l.getHeight(Heightmap.Types.MOTION_BLOCKING, (int) Math.floor(at.x), (int) Math.floor(at.z));
    }

    private static void foes(Run r, EntityType<? extends Mob> t, int n, double life, int up) {
        ServerLevel l = r.level;
        for (int i = 0; i < n; i++) {
            Mob m = t.create(l);
            int x = r.home.getX() + 30 + i * 5, z = r.home.getZ() + 20 - i * 6;
            m.moveTo(x + .5, l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) + up, z + .5, 0, 0);
            m.setPersistenceRequired();
            m.getAttribute(Attributes.MAX_HEALTH).setBaseValue(life);
            m.setHealth((float) life);
            if (up > 0) {
                m.setNoGravity(true);
                m.setNoAi(true);
            }
            l.addFreshEntity(m);
            r.foes.add(m);
        }
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        SkyShip s = r.ship;
        switch (r.stage) {
            case 0 -> {
                r.home = new BlockPos(31000, 70, 9000);
                for (int x = -9; x <= 9; x++) {
                    for (int z = -9; z <= 9; z++) {
                        ChunkPos p = new ChunkPos((r.home.getX() >> 4) + x, (r.home.getZ() >> 4) + z);
                        l.setChunkForced(p.x, p.z, true);
                        r.forced.add(p);
                    }
                }
                r.since = now;
                r.stage = 1;
            }
            case 1 -> {
                if (r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null) && now - r.since > 200) {
                    r.home = r.home.atY(ground(l, Vec3.atCenterOf(r.home)));
                    r.sum = r.count = 0;
                    r.since = now;
                    r.stage = 2;
                } else if (now - r.since > 9000) {
                    r.failed.add("its land did not come");
                    end(r);
                }
            }
            case 2 -> {                                                 // the land without ships
                if (now - r.since < 400) {
                    return;
                }
                r.without = r.sum / 1.0E6 / r.count;
                r.ship = SkyFleet.launch(l, "folk", Vec3.atCenterOf(r.home).add(0, 60, 40), 90, r.home, null);
                if (r.ship == null || r.ship.getPassengers().size() < 5) {
                    r.failed.add(r.ship == null ? "no ship" : "a crew of " + r.ship.getPassengers().size());
                    end(r);
                    return;
                }
                r.last = r.ship.position();
                r.since = now;
                r.stage = 3;
            }
            case 3 -> {                                                 // the watch: forty seconds
                r.way += s.position().distanceTo(r.last);
                r.last = s.position();
                if (now - r.since > 200) {
                    r.low = Math.min(r.low, (int) (s.getY() - s.plan().mid.y - ground(l, s.position())));
                }
                if (now - r.since < 800) {
                    return;
                }
                double far = Math.hypot(s.getX() - r.home.getX(), s.getZ() - r.home.getZ());
                r.said.append(String.format(java.util.Locale.ROOT, "\"way\":%.0f,\"keelOverGround\":%d,\"fromHome\":%.0f,", r.way, r.low, far));
                if (r.way < 60 || r.low < 6 || far > 200) {
                    r.failed.add("the watch: way " + (int) r.way + ", keel " + r.low + " over the ground, " + (int) far + " from home");
                }
                foes(r, EntityType.RAVAGER, 5, 900, 0);
                r.since = now;
                r.stage = 4;
            }
            case 4, 5 -> {
                if (now - r.since < 60) {                                // (the pack makes a beast now and then three times as strong: here all five are alike)
                    r.foes.stream().filter(m -> m.isAlive() && m.getHealth() > (r.stage == 4 ? 900 : 150)).forEach(m -> m.setHealth(r.stage == 4 ? 900 : 150));
                }
                long left = r.foes.stream().filter(Mob::isAlive).count();
                if (left > 0 && now - r.since < 1800) {
                    return;
                }
                r.said.append(String.format(java.util.Locale.ROOT, "\"%s\":{\"left\":%d,\"seconds\":%d,\"shots\":%d,\"flak\":%d,\"bombs\":%d,\"hurt\":\"%s\"},", r.stage == 4 ? "ravagers" : "flying", left, (now - r.since) / 20, s.shots, s.flak, s.bombs,
                    r.foes.stream().map(m -> String.valueOf((int) m.getHealth())).toList()));
                if (r.stage == 4 && s.bombs == 0) {
                    r.failed.add("no bomb fell on the ravagers");
                }
                if (left > 2 || (r.stage == 4 ? s.shots + s.bombs : s.flak) < 5) {
                    r.failed.add((r.stage == 4 ? "ravagers" : "flying") + ": " + left + " left, shots " + s.shots + " flak " + s.flak + " bombs " + s.bombs);
                }
                r.foes.forEach(Entity::discard);
                r.foes.clear();
                r.since = now;
                if (r.stage == 4) {
                    foes(r, EntityType.PHANTOM, 4, 150, 45);
                }
                r.stage++;
            }
            case 6 -> {                                                 // one of the other side comes: they fight each other
                if (r.enemy == null) {
                    Vec3 mid = Vec3.atCenterOf(r.home), way = mid.subtract(s.position()).multiply(1, 0, 1);       // (over the test's own ground: once she lay a hundred blocks beyond it, where nothing moves)
                    way = way.lengthSqr() < 100 ? new Vec3(1, 0, 0) : way.normalize();
                    r.enemy = SkyFleet.launch(l, "dark", new Vec3(mid.x + way.x * 50, s.getY() + 6, mid.z + way.z * 50), 200, r.home, null);
                    r.shotsThen = s.shots + s.flak;
                    r.since = now;
                    return;
                }
                boolean fought = r.enemy.life() < SkyShip.MOST * .85F && s.life() < SkyShip.MOST * .95F;
                if (!fought && now - r.since < 2400) {
                    return;
                }
                r.said.append(String.format(java.util.Locale.ROOT, "\"shipToShip\":{\"seconds\":%d,\"folk\":%.0f,\"dark\":%.0f,\"shots\":%d,\"theirs\":%d},", (now - r.since) / 20, s.life(), r.enemy.life(), s.shots + s.flak - r.shotsThen, r.enemy.shots + r.enemy.flak));
                if (!fought) {
                    r.failed.add("the ships do not hurt each other: " + (int) s.life() + " and " + (int) r.enemy.life());
                }
                gone(r.enemy);
                // and home, to where it is told it lies
                s.berth(Vec3.atCenterOf(r.home).add(20, 22, -30), 180, 100);
                r.since = now;
                r.stage = 7;
            }
            case 7 -> {
                double off = s.position().distanceTo(Vec3.atCenterOf(r.home).add(20, 22, -30));
                if (off > 0.1 && now - r.since < 3600) {
                    return;
                }
                r.said.append(String.format(java.util.Locale.ROOT, "\"dock\":{\"seconds\":%d,\"off\":%.2f,\"yaw\":%.1f,\"order\":\"%s\"},", (now - r.since) / 20, off, s.getYRot(), s.order()));
                if (off > 0.1 || Math.abs(net.minecraft.util.Mth.wrapDegrees(s.getYRot() - 180)) > 1) {
                    r.failed.add("not in its dock: " + String.format(java.util.Locale.ROOT, "%.1f", off) + " off, " + s.order());
                }
                List<String> all = new ArrayList<>(ShipPlan.ALL);
                all.add(ShipPlan.ROYAL);
                for (String c : all) {                          // each country's goes up
                    SkyShip q = SkyFleet.launch(l, c, Vec3.atCenterOf(r.home).add(0, 90, 60), 90, r.home, null);
                    int men = q == null ? 0 : q.getPassengers().size(), parts = 0;
                    double wide = 0;
                    if (q != null) {
                        for (SkyPart p : q.getParts()) {
                            parts += p.getBbHeight() > 1 ? 1 : 0;
                            wide = Math.max(wide, p.getBbWidth());
                        }
                        r.fleet.append(c).append(' ').append(q.plan().side.size()).append('/').append(q.plan().up.size()).append('/').append(q.plan().under.size()).append('/').append(q.plan().main.size()).append(" men ").append(men).append(" lengths ").append(parts).append("; ");
                        gone(q);
                    }
                    if (men < 6 || parts < 8 || wide < 5) {
                        r.failed.add(c + ": men " + men + " lengths " + parts + " wide " + wide);
                    }
                }
                s.berth(null, 0, 60);
                r.since = now;
                r.stage = 8;
            }
            case 8 -> {                                                 // three more, and what the four of them cost
                if (r.more.isEmpty()) {
                    for (int i = 0; i < 3; i++) {
                        r.more.add(SkyFleet.launch(l, "folk", Vec3.atCenterOf(r.home).add(30 * i - 30, 70 + 12 * i, -30), 120 * i, r.home, null));
                    }
                }
                if (now - r.since == 100) {
                    r.sum = r.count = 0;
                }
                if (now - r.since < 500) {
                    return;
                }
                r.with = r.sum / 1.0E6 / r.count;
                r.more.forEach(q -> {
                    List.copyOf(q.getPassengers()).forEach(Entity::discard);
                    q.discard();
                });
                for (int i = 0; i < 400 && s.ward.stands(); i++) {      // (r117: her ward first)
                    s.hurt(l.damageSources().magic(), 1.0E9F);
                }
                float was = s.life();
                s.hurt(l.damageSources().magic(), 1.0E9F);
                float took = was - s.life();
                r.said.append(String.format(java.util.Locale.ROOT, "\"godsBlow\":%.0f,", took));
                if (took <= 0 || took > SkyShip.MOST * .06F) {
                    r.failed.add("a blow of a thousand million took " + took);
                }
                r.since = now;
                r.stage = 9;
            }
            case 9 -> {
                if (s.isRemoved()) {
                    int things = l.getEntitiesOfClass(ItemEntity.class, s.getBoundingBox().inflate(40, 90, 40)).size();
                    long men = l.getEntitiesOfClass(Mob.class, s.getBoundingBox().inflate(120, 160, 120), m -> net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).getPath().equals("kingdom_guard") && m.isAlive()).size();
                    r.said.append(String.format(java.util.Locale.ROOT, "\"lostAfter\":%d,\"things\":%d,\"menAlive\":%d,", (now - r.since) / 20, things, men));
                    if (things == 0) {
                        r.failed.add("nothing left of her");
                    }
                    if (men < 5) {
                        r.failed.add("only " + men + " of her men came down alive");
                    }
                    end(r);
                } else if (now - r.since > 3000) {
                    r.failed.add("she does not come down: " + s.order() + " " + s.life());
                    end(r);
                } else {
                    s.hurt(l.damageSources().magic(), 1.0E9F);
                }
            }
            default -> {
            }
        }
    }

    private static void gone(SkyShip q) {
        List.copyOf(q.getPassengers()).forEach(Entity::discard);
        q.discard();
    }

    private static void end(Run r) {
        ShipPlan.LOG.info("SKYSHIP-FLEET {\"all\":\"{}\"}", r.fleet);
        if (r.enemy != null && !r.enemy.isRemoved()) {
            gone(r.enemy);
        }
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        r.foes.forEach(Entity::discard);
        if (r.ship != null && !r.ship.isRemoved()) {
            List.copyOf(r.ship.getPassengers()).forEach(Entity::discard);
            r.ship.discard();
        }
        run = null;
        ShipPlan.LOG.info("SKYSHIP-RESULT {{}\"msWithout\":{},\"msWithFour\":{},\"failed\":\"{}\",\"pass\":{}}", r.said, String.format(java.util.Locale.ROOT, "%.3f", r.without), String.format(java.util.Locale.ROOT, "%.3f", r.with),
            String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
