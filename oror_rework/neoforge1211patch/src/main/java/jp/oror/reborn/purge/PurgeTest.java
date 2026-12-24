package jp.oror.reborn.purge;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.ci.TestGround;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRegistry;
import jp.oror.reborn.royal.RoyalRole;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113) CI check "purge" (/oror purgetest, PURGE-RESULT): a camp of raiders is marked with the mark and the mark given to a guard; the army comes, with tanks,
 * helicopters and the general, against raiders at a fort's strength; the same is beaten off once; a scout looks and goes home, a second is caught.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class PurgeTest {
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        BlockPos at;
        int phase;
        long since;
        boolean marked, blankRefused, handed, again;
        int tanksUp, helisUp, sweeps, charges, slain;
        double drove, flew;
        final java.util.Map<UUID, Vec3> first = new java.util.HashMap<>();
        String battle = "", held = "", home = "", caught = "";
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
    }

    private PurgeTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("purgetest").requires(s -> s.hasPermission(2)).executes(c -> {
            resultLogged = false;
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            return 1;
        })));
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
            Purge.LOG.error("PURGE test", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            finish(r);
        }
    }

    private static void camp(Run r, int n) {
        for (int i = 0; i < n; i++) {
            Mob m = (i % 3 == 2 ? EntityType.VINDICATOR : EntityType.PILLAGER).create(r.level);
            int x = r.at.getX() + r.level.random.nextInt(17) - 8, z = r.at.getZ() + r.level.random.nextInt(17) - 8;
            m.moveTo(x + .5, r.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z + .5, 0, 0);
            m.finalizeSpawn(r.level, r.level.getCurrentDifficultyAt(r.at), MobSpawnType.EVENT, null);
            m.setPersistenceRequired();
            r.level.addFreshEntity(m);
        }
    }

    private static void sweep(Run r) {
        r.level.getEntitiesOfClass(Raider.class, new AABB(r.at).inflate(160, 100, 160)).forEach(Entity::discard);
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        switch (r.phase) {
            case 0 -> {
                r.at = TestGround.dry(l, -8600, 3400, 56, 170);
                for (int x = -8; x <= 8; x++) {
                    for (int z = -8; z <= 8; z++) {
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
                r.at = Den.ground(l, r.at);
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 1000);
                sweep(r);
                camp(r, 11);
                r.since = now;
                r.phase = 2;
            }
            case 2 -> {
                if (now - r.since < 20) {
                    return;
                }
                FakePlayer fp = new FakePlayer(l, new GameProfile(UUID.nameUUIDFromBytes("oror_purge_tester".getBytes()), "[Purge Tester]"));
                fp.moveTo(r.at.getX() + .5, r.at.getY(), r.at.getZ() + .5, 0F, 0F);
                RoyalMob guard = RoyalRegistry.TYPES.get(RoyalRole.GUARD).create(l);
                guard.moveTo(r.at.getX() + 60, r.at.getY(), r.at.getZ() + .5, 0F, 0F);
                ItemStack blank = new ItemStack(DenMark.MARK), mark = new ItemStack(DenMark.MARK);
                r.blankRefused = !DenMark.hand(l, fp, guard, blank) && blank.getCount() == 1;
                r.marked = DenMark.mark(l, fp, mark) != null && DenMark.target(mark) != null;
                r.handed = r.marked && DenMark.hand(l, fp, guard, mark) && Purge.now != null && mark.isEmpty();
                if (!r.handed) {
                    r.failed.add("the mark");
                    finish(r);
                    return;
                }
                r.again = Purge.refuse(l, Purge.now.den) != null;
                Purge.Op o = Purge.now;
                o.den = new Den(o.den.kind(), o.den.name(), o.den.center(), o.den.radius(), 2, null);
                o.waves = 3;
                o.forced = o.hell = true;
                o.march = now + 40;
                r.since = now;
                r.phase = 3;
            }
            case 3 -> {
                Purge.Op o = Purge.now;
                if (o == null) {
                    r.battle = Purge.last;
                    boolean ok = r.battle.contains("\"waves\":3") && r.tanksUp > 0 && r.helisUp > 0 && r.battle.contains("\"end\":\"kingdom\"") || r.battle.contains("\"end\":\"raiders\"") && r.tanksUp > 0 && r.helisUp > 0;
                    if (!ok) {
                        r.failed.add("the battle");
                    }
                    r.since = now;
                    r.phase = 4;
                    return;
                }
                if (now % 20 == 0) {
                    int t = 0, h = 0;
                    for (Entity v : o.machines) {
                        Vec3 f = r.first.computeIfAbsent(v.getUUID(), k -> v.position());
                        if (Purge.heli(v)) {
                            h++;
                            r.flew = Math.max(r.flew, v.getY() - l.getHeight(Heightmap.Types.MOTION_BLOCKING, v.getBlockX(), v.getBlockZ()));
                        } else {
                            t++;
                            r.drove = Math.max(r.drove, v.position().distanceTo(f));
                        }
                    }
                    r.tanksUp = Math.max(r.tanksUp, t);
                    r.helisUp = Math.max(r.helisUp, h);
                    for (General g : o.generals) {
                        r.sweeps = Math.max(r.sweeps, g.sweeps);
                        r.charges = Math.max(r.charges, g.charges);
                        r.slain = Math.max(r.slain, g.slain);
                    }
                }
                if (now % 200 == 0) {
                    Purge.LOG.info("PURGE-STEP {\"t\":{},\"wave\":{},\"army\":{},\"machines\":{},\"raiders\":{},\"fallenRaiders\":{},\"fallenArmy\":{},\"shells\":{},\"general\":\"{}\"}", now - r.since, o.wave, o.army.size(), o.machines.size(),
                        o.den.raiders(l).size(), o.fallenRaiders, o.fallenArmy, o.shells, o.generals.isEmpty() ? "-" : (int) o.generals.get(0).mob.getHealth() + "hp " + o.generals.get(0).slain + " slain");
                }
                if (now - r.since > 6000) {
                    r.failed.add("the battle went on too long");
                    Purge.end(o, "stopped");
                }
            }
            case 4 -> {
                if (now - r.since < 10) {
                    return;
                }
                int left = l.getEntitiesOfClass(Entity.class, new AABB(r.at).inflate(160, 160, 160), x -> x.getTags().contains(Purge.UNIT)).size();
                if (left > 0) {
                    r.failed.add(left + " of the army left behind");
                }
                // beaten off: every wave falls where it stands
                sweep(r);
                camp(r, 8);
                Purge.Op o = Purge.order(l, new Den("camp", "試しの野営", r.at, 36, 1, null), r.at.offset(200, 0, 0), null, 20);
                o.forced = true;
                r.since = now;
                r.phase = 5;
            }
            case 5 -> {
                Purge.Op o = Purge.now;
                if (o != null && now % 20 == 0 && o.on) {
                    new ArrayList<>(o.machines).forEach(v -> {
                        v.ejectPassengers();
                        v.discard();
                    });
                    new ArrayList<>(o.army).forEach(m -> m.discard());
                    o.nextWave = Math.min(o.nextWave, now + 20);
                }
                if (o == null || now - r.since > 2400) {
                    r.held = Purge.last;
                    if (o != null || !r.held.contains("\"end\":\"raiders\"")) {
                        r.failed.add("the raiders could not win");
                        if (o != null) {
                            Purge.end(o, "stopped");
                        }
                    }
                    int boxes = Spoils.chest(l, 3, 1).size();
                    if (boxes != 5) {
                        r.failed.add("spoils " + boxes);
                    }
                    Purge.Memory.get(l).rest.clear();
                    Scouts.last = "";
                    sweep(r);
                    camp(r, 6);
                    l.getEntitiesOfClass(Raider.class, new AABB(r.at).inflate(60)).forEach(x -> x.setNoAi(true));
                    if (!Scouts.send(l, new Den("camp", "試しの野営", r.at, 36, 1, null))) {
                        r.failed.add("no scout");
                    }
                    r.since = now;
                    r.phase = 6;
                }
            }
            case 6 -> {
                if (Scouts.last.isEmpty() && now - r.since < 4500 && !Scouts.OUT.isEmpty()) {
                    return;
                }
                r.home = Scouts.last + " after " + (now - r.since) + (Purge.now != null ? ", the army ordered" : ", no army");
                if (!Scouts.last.equals("home") || Purge.now == null) {
                    r.failed.add("the scout");
                }
                if (Purge.now != null) {
                    Purge.end(Purge.now, "stopped");
                }
                Purge.Memory.get(l).rest.clear();
                Scouts.clear();
                Scouts.last = "";
                Scouts.send(l, new Den("camp", "試しの野営", r.at, 36, 1, null));
                r.since = now;
                r.phase = 7;
            }
            default -> {
                if (now - r.since == 60 && !Scouts.OUT.isEmpty()) {
                    Scouts.OUT.get(0).who.kill();
                }
                if (now - r.since < 100) {
                    return;
                }
                r.caught = Scouts.last + (Purge.now == null ? ", no army" : ", the army came all the same");
                if (!Scouts.last.equals("caught") || Purge.now != null) {
                    r.failed.add("the caught scout");
                }
                finish(r);
            }
        }
    }

    private static void finish(Run r) {
        run = null;
        if (Purge.now != null) {
            Purge.end(Purge.now, "stopped");
        }
        if (r.at != null) {
            sweep(r);
        }
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        Purge.LOG.info("PURGE-RESULT {\"marked\":{},\"blankRefused\":{},\"handed\":{},\"onlyOneAtATime\":{},\"tanks\":{},\"helis\":{},\"drove\":{},\"flew\":{},\"generalSweeps\":{},\"generalCharges\":{},\"generalSlew\":{},\"battle\":{},\"beatenOff\":{},\"scout\":\"{}\",\"caught\":\"{}\",\"failed\":\"{}\",\"pass\":{}}",
            r.marked, r.blankRefused, r.handed, r.again, r.tanksUp, r.helisUp, (int) r.drove, (int) r.flew, r.sweeps, r.charges, r.slain, r.battle.isEmpty() ? "\"\"" : r.battle, r.held.isEmpty() ? "\"\"" : r.held, r.home, r.caught, String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
