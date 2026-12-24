package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.RealmBridge;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.VillagerProfession;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.level.levelgen.Heightmap;

/** (r113) Four people of a town on their way to found a new village: they walk out of sight, and come to it with its land. */
final class Trek {
    private static final int PARTY = 4;
    private final BlockPos goal;
    private final List<UUID> people = new ArrayList<>();
    private final ListTag gone = new ListTag();
    private int seconds;

    private Trek(BlockPos goal) {
        this.goal = goal;
    }

    static void leave(ServerLevel level, Realms db, Realm r, BlockPos goal, long now) {
        Trek t = new Trek(goal);
        List<Mob> all = db.people(level, r);
        // those without a trade first; never children, sleepers, gunners or people already away
        all.removeIf(m -> m.isBaby() || m.isSleeping() || m.isPassenger() || m.isNoAi() || m.getTarget() != null || m.getPersistentData().getBoolean("OrorWanderer")
            || m.getPersistentData().hasUUID("OrorParty") || m instanceof Villager v && v.isTrading());
        all.sort(java.util.Comparator.comparingInt(m -> m instanceof Villager v && v.getVillagerData().getProfession() != VillagerProfession.NONE ? 1 : 0));
        for (Mob m : all) {
            if (t.people.size() < PARTY) {
                t.people.add(m.getUUID());
            }
        }
        if (t.people.size() < 2) {
            r.nextFound = now + 6000;
            return;
        }
        r.trek = t;
        Realms.LOG.info("REALM-TREK {\"from\":\"{}\",\"people\":{},\"to\":\"{}\",\"blocks\":{}}", Realms.name(level, r), t.people.size(), goal.toShortString(), (int) Math.sqrt(r.center.distSqr(goal)));
        Realms.tell(level, r, t.people.size() + "人が新しい" + (r.dark ? "拠点" : "村") + "の場所を探しに旅立ちました（" + Realms.way(r.center, goal) + "へ）", false);
    }

    void second(ServerLevel level, Realms db, Realm r, long now) {
        seconds++;
        double dx = goal.getX() - r.center.getX(), dz = goal.getZ() - r.center.getZ(), n = Math.max(1, Math.sqrt(dx * dx + dz * dz));
        int left = 0;
        for (UUID id : new ArrayList<>(people)) {
            if (!(level.getEntity(id) instanceof Mob m) || !m.isAlive()) {
                people.remove(id);
                continue;
            }
            if (m.blockPosition().distSqr(r.center) > (r.half + 4) * (r.half + 4) || seconds > (Realms.hurry ? 3 : 50)) {
                pack(m);
                people.remove(id);
                continue;
            }
            left++;
            int x = (int) (m.getX() + dx / n * 14), z = (int) (m.getZ() + dz / n * 14);
            BlockPos to = new BlockPos(x, level.isLoaded(new BlockPos(x, 0, z)) ? level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) : m.getBlockY(), z);
            if (m instanceof Villager v) {
                v.getBrain().setMemory(MemoryModuleType.WALK_TARGET, new WalkTarget(to, 0.7F, 2));
            } else {
                m.getNavigation().moveTo(x + .5, to.getY(), z + .5, 1.0);
            }
        }
        if (left > 0) {
            return;
        }
        r.trek = null;
        if (gone.size() < 2) {
            // too few got away: whoever did is back
            unpack(level, r, gone);
            r.nextFound = now + 12000;
            db.setDirty();
            return;
        }
        Realm c = new Realm(UUID.randomUUID(), r.dark, goal);
        c.parent = r.id;
        c.born = c.seen = now;
        c.head = gone.size();
        c.store = 400;
        c.arrivals = gone;
        c.arriveAt = now + (Realms.hurry ? 20 : (long) (n / 2.5 * 20));
        c.nextFound = now + 96000;
        db.all.add(c);
        r.daughters++;
        db.setDirty();
        Realms.LOG.info("REALM-FOUND {\"from\":\"{}\",\"dark\":{},\"at\":\"{}\",\"people\":{}}", Realms.name(level, r), r.dark, goal.toShortString(), gone.size());
        Realms.tell(level, r, Realms.way(r.center, goal) + "へ" + (int) n + "ブロックの地に、新しい" + (r.dark ? "野営地" : "開拓地") + "を開くことにしました", !r.dark);
    }

    /** Out of the world for the way: homes and trades here are given back. */
    private void pack(Mob m) {
        if (m instanceof Villager v) {
            for (MemoryModuleType<GlobalPos> k : List.of(MemoryModuleType.HOME, MemoryModuleType.JOB_SITE, MemoryModuleType.POTENTIAL_JOB_SITE, MemoryModuleType.MEETING_POINT)) {
                v.releasePoi(k);
                v.getBrain().eraseMemory(k);
            }
        }
        m.getPersistentData().remove("OrorVillage");
        m.clearRestriction();
        CompoundTag t = new CompoundTag();
        if (m.save(t)) {
            gone.add(t);
            m.discard();
        }
    }

    private static int unpack(ServerLevel level, Realm r, ListTag people) {
        int n = 0;
        for (Tag t : people) {
            var e = EntityType.loadEntityRecursive((CompoundTag) t, level, x -> x);
            if (e instanceof Mob m) {
                if (!Realms.spot(level, r, m)) {
                    m.moveTo(r.center.getX() + .5, r.center.getY() + 1, r.center.getZ() + .5, 0, 0);
                }
                if (r.dark) {
                    m.getPersistentData().putUUID(Realms.KEY, r.id);
                    m.restrictTo(r.center, r.half);
                    if (m instanceof Raider x) {
                        x.setCanJoinRaid(false);
                    }
                } else if (r.village != null) {
                    m.getPersistentData().putUUID("OrorVillage", r.village);
                }
                n += level.tryAddFreshEntityWithPassengers(m) ? 1 : 0;
            }
        }
        return n;
    }

    /** The land is there: its middle is set on level natural ground, the people come. */
    static void arrive(ServerLevel level, Realms db, Realm r, long now) {
        if (!r.settled) {
            Plan p = Plan.of(level, r.dark, "square");
            Lot best = null;
            if (p != null) {
                for (int tolerance = 2; tolerance <= 8 && best == null; tolerance += 3) {
                    for (int q = 0; q <= 32 && best == null; q += 4) {
                        for (int dx = -q; dx <= q; dx += 4) {
                            for (int dz = -q; dz <= q; dz += 4) {
                                if (Math.max(Math.abs(dx), Math.abs(dz)) != q) {
                                    continue;
                                }
                                Lot l = new Lot();
                                l.plan = "square";
                                if (Land.fits(level, r, l, p, r.center.getX() + dx, r.center.getZ() + dz, tolerance) && (best == null || l.aux < best.aux)) {
                                    best = l;
                                }
                            }
                        }
                    }
                }
            }
            if (best == null) {
                // no ground here after all: they look on, 60 blocks away
                Realms.LOG.info("REALM-MOVES-ON {\"dark\":{},\"at\":\"{}\"}", r.dark, r.center.toShortString());
                double a = level.random.nextDouble() * Math.PI * 2;
                r.center = r.round != null ? r.round.offset((int) (Math.cos(a) * 44), 0, (int) (Math.sin(a) * 44)) : r.center.offset((int) (Math.cos(a) * 64), 0, (int) (Math.sin(a) * 64));
                r.arriveAt = now + 200;
                if (++r.tries > 8) {
                    db.remove(r);
                }
                db.setDirty();
                return;
            }
            r.tries = 0;
            r.center = new BlockPos(best.x + best.w / 2, best.y + 1, best.z + best.d / 2);
            r.settled = true;
            r.work = best;
            if (!r.dark) {
                r.village = RealmBridge.register(level, r.center);
            }
        }
        boolean here = r.arrivals.isEmpty() && r.round != null;         // they are there already: they walk over
        if (here && !r.dark && r.village != null) {
            for (Mob m : db.people(level, r)) {
                m.getPersistentData().putUUID("OrorVillage", r.village);
            }
        }
        int n = here ? r.head : unpack(level, r, r.arrivals);
        r.head = n;
        r.births = n;
        r.arrivals = new ListTag();
        r.nextBirth = now + 6000;
        db.setDirty();
        Realms.LOG.info("REALM-SETTLED {\"place\":\"{}\",\"dark\":{},\"at\":\"{}\",\"people\":{}}", Realms.name(level, r), r.dark, r.center.toShortString(), n);
        Realms.tell(level, r, n + "人がこの地に着き、" + (r.dark ? "野営地" : "新しい村") + "を築きはじめました", false);
    }
}
