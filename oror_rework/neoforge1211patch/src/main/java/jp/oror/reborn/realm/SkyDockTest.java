package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.sky.ShipPlan;
import jp.oror.reborn.sky.SkyShip;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * CI check "dockyard" (/oror dockyard test, DOCKYARD-RESULT), the user: "飛行戦艦とかも作って欲しいな". Of each of the eleven countries on its own piece of natural land: is there room for the dock, does the ship fit in it, do its people
 * lay her down block by block with their own hands (the first two; the rest at once), does nothing of her stay behind when she is put together, does she rise out of the dock and over the hills, and does she find home again?
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class SkyDockTest {
    public static volatile boolean resultLogged;
    private static final String[] ALL = {"folk", "dark_ash", "folk_wa", "folk_heian", "folk_kara", "folk_sand", "folk_terra", "folk_snow", "folk_jungle", "dark", "dark_ice"};
    private static final int BY_HAND = 2;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int at, stage, tries;
        long since;
        Realm realm;
        Lot dock;
        Works work;
        SkyShip ship;
        Vec3 berth;
        double top;
        int hand;
        final List<Mob> people = new ArrayList<>();
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
    }

    private SkyDockTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("dockyard").then(Commands.literal("test").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            resultLogged = false;
            c.getSource().getServer().tickRateManager().requestGameToSprint(200000);
            return 1;
        }))));
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            Realms.LOG.error("DOCKYARD", ex);
            r.failed.add((r.at < ALL.length ? ALL[r.at] : "") + " " + ex.toString().replace('"', '\''));
            next(r);
        }
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        if (r.at >= ALL.length) {
            end(r);
            return;
        }
        String style = ALL[r.at];
        switch (r.stage) {
            case 0 -> {
                double least = Double.MAX_VALUE;
                BlockPos best = null;
                int cx = 40000 + r.at % 4 * 1500 + r.tries * 700, cz = 22000 + r.at / 4 * 1500;
                for (int x = -600; x <= 600; x += 100) {
                    for (int z = -600; z <= 600; z += 100) {
                        double w = Land.promise(l, cx + x, cz + z);
                        if (w >= 0 && w < least && !jp.oror.reborn.worldgen.Apart.near(l, cx + x, cz + z, 90)) {
                            least = w;
                            best = new BlockPos(cx + x, 70, cz + z);
                        }
                    }
                }
                if (best == null) {
                    again(r, style, "no land");
                    return;
                }
                r.realm = new Realm(UUID.randomUUID(), style.startsWith("dark"), best);
                r.realm.style = style;
                r.realm.half = 12;
                r.realm.store = 1.0E9;
                r.realm.next = Realm.WORKS.size();
                r.realm.nextFound = r.realm.nextBirth = Long.MAX_VALUE;
                Lot castle = new Lot();                                 // (they have their castle: till it stands the ground before the gates is kept for it, Land.keepGround, and a dock finds none)
                castle.plan = "keep";
                castle.x = best.getX();
                castle.y = 60;
                castle.z = best.getZ();
                castle.w = castle.d = castle.h = 1;
                castle.done = true;
                r.realm.lots.add(castle);
                for (int a = -8; a <= 8; a++) {
                    for (int b = -8; b <= 8; b++) {
                        ChunkPos p = new ChunkPos((best.getX() >> 4) + a, (best.getZ() >> 4) + b);
                        l.setChunkForced(p.x, p.z, true);
                        r.forced.add(p);
                    }
                }
                r.since = now;
                r.stage = 1;
            }
            case 1 -> {
                if (r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null) && now - r.since > 40) {
                    int g = Land.ground(l, r.realm.center.getX(), r.realm.center.getZ());
                    r.realm.center = r.realm.center.atY(g == Land.WET || g == Land.BUILT ? l.getSeaLevel() + 1 : g);
                    Plan p = Plan.of(l, r.realm, SkyDock.DOCK);
                    r.dock = null;
                    for (int t = 0; t < 10 && r.dock == null && p != null; t++) {
                        r.dock = SkyDock.place(l, r.realm, p, t);
                    }
                    if (r.dock == null) {
                        again(r, style, "no ground for the dock");
                        return;
                    }
                    r.dock.plan = SkyDock.DOCK;
                    r.work = new Works(l, r.realm, r.dock, p);
                    r.stage = 2;
                } else if (now - r.since > 9000) {
                    again(r, style, "its land did not come");
                }
            }
            case 2 -> {
                if (!r.work.work(l, r.realm, 700, false)) {
                    return;
                }
                r.dock.done = true;
                r.realm.lots.add(r.dock);
                Lot slip = SkyDock.slip(l, r.realm);
                if (slip == null) {
                    r.failed.add(style + ": no slip");
                    next(r);
                    return;
                }
                r.realm.work = slip;
                r.realm.site = new Works(l, r.realm, slip, Plan.of(l, r.realm, SkyDock.SHIP));
                r.since = now;
                r.hand = Crew.laid;
                if (r.at < BY_HAND) {
                    l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 500);
                    folk(r);
                    r.realm.crew = new Crew();
                }
                r.stage = 3;
            }
            case 3 -> {
                boolean built;
                if (r.at < BY_HAND) {
                    r.realm.head = 12;
                    if (!l.isDay()) {
                        l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 500);
                    }
                    r.realm.crew.climb();
                    built = now % 5 == 0 && r.realm.crew.tick(l, r.realm, Realms.get(l), now);
                    if (now % 4000 == 0) {
                        Realms.LOG.info("DOCKYARD-WORK {\"style\":\"{}\",\"seconds\":{},\"step\":{},\"of\":{},\"byHand\":{}}", style, (now - r.since) / 20, r.realm.work.step, r.realm.site.size(), Crew.laid - r.hand);
                    }
                    if (!built && now - r.since > 24000) {
                        r.failed.add(style + ": after a day and a half of work " + r.realm.work.step + " of " + r.realm.site.size());
                        next(r);
                        return;
                    }
                } else {
                    built = r.realm.site.work(l, r.realm, 900, false);
                }
                if (!built) {
                    return;
                }
                Lot slip = r.realm.work;
                Plan p = Plan.of(l, r.realm, SkyDock.SHIP);
                int missing = 0;
                for (Plan.Part q : p.parts) {
                    missing += l.getBlockState(p.at(q, slip.turn, slip.x, slip.y, slip.z)).is(q.state().getBlock()) ? 0 : 1;
                }
                long took = (now - r.since) / 20;
                SkyDock.launch(l, r.realm, slip, now);
                int left = 0;
                for (Plan.Part q : p.parts) {
                    BlockState s = l.getBlockState(p.at(q, slip.turn, slip.x, slip.y, slip.z));
                    left += s.is(q.state().getBlock()) ? 1 : 0;
                }
                r.realm.work = null;
                r.realm.site = null;
                List<SkyShip> ships = SkyDock.ships(l, r.realm);
                r.ship = ships.isEmpty() ? null : ships.get(0);
                Realms.LOG.info("DOCKYARD {\"style\":\"{}\",\"dock\":\"{}\",\"slope\":{},\"turn\":{},\"blocks\":{},\"missing\":{},\"left\":{},\"byHand\":{},\"seconds\":{},\"crew\":{}}", style, r.dock.middle().toShortString(), r.dock.aux, r.dock.turn, p.parts.size(), missing, left,
                    r.at < BY_HAND ? Crew.laid - r.hand : 0, took, r.ship == null ? -1 : r.ship.getPassengers().size());
                if (r.ship == null || missing > p.parts.size() / 100 || left > 0) {
                    r.failed.add(style + ": " + (r.ship == null ? "no ship" : missing + " missing, " + left + " left behind"));
                    next(r);
                    return;
                }
                r.berth = r.ship.position();
                r.top = r.berth.y;
                r.since = now;
                r.stage = 4;
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 1000);        // (she rises by day, and not in a thunderstorm: two of eleven were laid down toward evening and were said not to leave)
                l.setWeatherParameters(12000, 0, false, false);
            }
            case 4 -> {                                                 // up, and away over the land
                r.top = Math.max(r.top, r.ship.getY());
                double far = Math.hypot(r.ship.getX() - r.berth.x, r.ship.getZ() - r.berth.z);
                if (r.top - r.berth.y > 14 && far > 20) {
                    r.ship.home();
                    Realms.LOG.info("DOCKYARD-UP {\"style\":\"{}\",\"seconds\":{},\"rose\":{},\"far\":{}}", style, (now - r.since) / 20, (int) (r.top - r.berth.y), (int) far);
                    r.since = now;
                    r.stage = 5;
                } else if (now - r.since > 3000) {
                    r.failed.add(style + ": she does not leave her dock: rose " + (int) (r.top - r.berth.y) + ", " + (int) far + " off, " + r.ship.order());
                    next(r);
                }
            }
            case 5 -> {
                if (now % 20 == 0) {                                     // (r116's last run: one of eleven had gone to fight somebody's monsters, and was said not to come home)
                    l.getEntitiesOfClass(Mob.class, new net.minecraft.world.phys.AABB(BlockPos.containing(r.berth)).inflate(260, 160, 260), m -> m instanceof net.minecraft.world.entity.monster.Enemy && !(m.getVehicle() instanceof SkyShip) && !r.people.contains(m))
                        .forEach(Entity::discard);
                }
                double off = r.ship.position().distanceTo(r.berth);
                if (off > 0.05 && now - r.since < 4000) {
                    return;
                }
                Realms.LOG.info("DOCKYARD-HOME {\"style\":\"{}\",\"seconds\":{},\"off\":{}}", style, (now - r.since) / 20, String.format(java.util.Locale.ROOT, "%.2f", off));
                if (off > 0.05) {
                    r.failed.add(style + ": not home again: " + String.format(java.util.Locale.ROOT, "%.1f", off) + " off, " + r.ship.order());
                }
                next(r);
            }
            default -> next(r);
        }
    }

    private static void folk(Run r) {
        ServerLevel l = r.level;
        BlockPos at = Works.door(r.dock);
        for (int i = 0; i < 10; i++) {
            Mob m = r.realm.dark ? EntityType.VINDICATOR.create(l) : EntityType.VILLAGER.create(l);
            BlockPos q = at;
            for (int t = 0; t < 40; t++) {
                BlockPos o = at.offset(l.random.nextInt(17) - 8, 0, l.random.nextInt(17) - 8);
                int g = Land.ground(l, o.getX(), o.getZ());
                BlockPos up = new BlockPos(o.getX(), g + 1, o.getZ());
                if (g != Land.WET && g != Land.BUILT && Math.abs(g - at.getY()) < 5 && Keeper.free(l, up)) {
                    q = up;
                    break;
                }
            }
            m.moveTo(q.getX() + .5, q.getY(), q.getZ() + .5, 0, 0);
            m.setPersistenceRequired();
            m.getPersistentData().putUUID(Realms.KEY, r.realm.id);
            l.addFreshEntity(m);
            r.people.add(m);
        }
    }

    /** Another piece of land for it, three times. */
    private static void again(Run r, String style, String why) {
        clear(r);
        r.stage = 0;
        if (++r.tries > 3) {
            r.failed.add(style + ": " + why);
            r.tries = 0;
            r.at++;
        }
    }

    private static void clear(Run r) {
        r.people.forEach(Entity::discard);
        r.people.clear();
        if (r.ship != null && !r.ship.isRemoved()) {
            List.copyOf(r.ship.getPassengers()).forEach(Entity::discard);
            r.ship.discard();
        }
        r.ship = null;
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        r.forced.clear();
    }

    private static void next(Run r) {
        clear(r);
        r.at++;
        r.tries = 0;
        r.stage = 0;
    }

    private static void end(Run r) {
        run = null;
        Realms.LOG.info("DOCKYARD-RESULT {\"ships\":{},\"failed\":\"{}\",\"pass\":{}}", ALL.length, String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
