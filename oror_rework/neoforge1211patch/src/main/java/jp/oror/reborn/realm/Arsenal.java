package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import jp.oror.reborn.vehicle.RoyalPilots;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.hoglin.Hoglin;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * (r113, the user: "戦車や獣は発展すれば自分たちで作ったよね") What a realm makes for itself as it grows. The villagers' smithies had the metal for guns and never for a tank (in every check of
 * a kingdom's growth there was none), and the illagers' pens stood empty. Now a day's work out of the realm's own store: from a castle town on, a tank of the country's kind, then more of them and
 * a helicopter; from a camp of some size on, beasts in the pens, and later a machine or two of their own. The beasts are let out on whoever comes against the camp.
 */
final class Arsenal {
    static final String BEAST = "oror_realm_beast", MACHINE = "oror_realm_machine";

    private Arsenal() {
    }

    /** So many tanks and helicopters at each stage; and beasts to a pen. */
    static int tanks(Realm r) {
        return r.dark ? r.stage() >= 5 ? 3 : r.stage() >= 4 ? 2 : r.stage() >= 3 ? 1 : 0 : r.stage() >= 5 ? 4 : r.stage() >= 4 ? 3 : r.stage() >= 3 ? 2 : 0;
    }

    static int helis(Realm r) {
        return r.dark ? 0 : r.stage() >= 5 ? 2 : r.stage() >= 4 ? 1 : 0;
    }

    static boolean flies(Entity v) {
        return "HELICOPTER".equals(Sbw.engine(v)) || "AIRCRAFT".equals(Sbw.engine(v));
    }

    static List<Entity> machines(ServerLevel l, Realm r) {
        int h = r.half + 90;
        return l.getEntities((Entity) null, new AABB(r.center).inflate(h, 120, h), x -> x.getTags().contains(MACHINE) && r.id.equals(id(x)) && x.isAlive() && !Sbw.wreck(x));
    }

    static List<Mob> beasts(ServerLevel l, Realm r) {
        int h = r.half + 60;
        return l.getEntitiesOfClass(Mob.class, new AABB(r.center).inflate(h, 60, h), x -> x.isAlive() && x.getTags().contains(BEAST) && r.id.equals(id(x)));
    }

    private static UUID id(Entity x) {
        CompoundTag d = x.getPersistentData();
        return d.hasUUID(Realms.KEY) ? d.getUUID(Realms.KEY) : null;
    }

    /** Once a second while its land is there. */
    static void second(ServerLevel l, Realm r, long now) {
        boolean fast = Realms.hurry;
        if (r.dark) {
            loose(l, r);
        }
        if (now < r.nextMade) {
            return;
        }
        r.nextMade = now + (fast ? 60 : 18000);
        if (r.dark && r.stage() >= 2 && r.store >= (fast ? 0 : 150)) {
            for (Realm.Lot pen : r.lots) {
                if (pen.plan.equals("field") && pen.done) {
                    long in = beasts(l, r).stream().filter(b -> pen.middle().closerThan(b.blockPosition(), 14)).count();
                    if (in < 2 && beasts(l, r).size() < 5) {
                        breed(l, r, pen);
                        return;
                    }
                }
            }
        }
        if (!r.has("forge") || r.store < (fast ? 0 : 200) || !Sbw.present()) {
            return;
        }
        List<Entity> have = machines(l, r);
        long air = have.stream().filter(Arsenal::flies).count(), ground = have.size() - air;
        Style s = Style.of(r);
        if (ground >= Needs.tanks(r) && air >= Needs.helis(r)) {
            return;
        }
        // (r116) with plates and alloy from the workshop the next is ready in half the time, and for half of what it takes else
        boolean parts = !fast && Workshop.parts(l, r, false);
        if (!parts && r.store < (fast ? 0 : 400)) {
            return;
        }
        int made = r.made;
        if (!Needs.air(r, ground, air)) {                               // (r116) what they are most short of, by what has come against them
            build(l, r, pick(l, s.tanks()), 3, false);
        } else {
            build(l, r, pick(l, s.helis()), 4, true);
        }
        if (parts && r.made > made) {
            Workshop.parts(l, r, true);
            r.store += 200;
            r.nextMade = now + 9000;
            Realms.LOG.info("REALM-MACHINE-PARTS {\"place\":\"{}\",\"made\":{}}", Realms.name(l, r), r.made);
        }
    }

    static String pick(ServerLevel l, String[] of) {
        List<String> can = new ArrayList<>();
        for (String x : of) {
            if (Sbw.has(x)) {
                can.add(x);
            }
        }
        return can.isEmpty() ? null : can.get(l.random.nextInt(can.size()));
    }

    /** Rolled out before the wall, where the land is level; its crew aboard. */
    private static void build(ServerLevel l, Realm r, String kind, int room, boolean air) {
        if (kind == null) {
            return;
        }
        for (int i = 0; i < 80; i++) {
            double a = l.random.nextDouble() * Math.PI * 2, d = r.half + 10 + l.random.nextDouble() * (18 + i * 0.4);
            int x = r.center.getX() + (int) (Math.cos(a) * d), z = r.center.getZ() + (int) (Math.sin(a) * d);
            if (!l.isPositionEntityTicking(new BlockPos(x, 0, z))) {
                continue;
            }
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            boolean good = Math.abs(y - r.center.getY()) < 20;
            for (int dx = -room; dx <= room && good; dx += room) {
                for (int dz = -room; dz <= room && good; dz += room) {
                    int g = Land.ground(l, x + dx, z + dz);
                    good = g != Land.WET && g != Land.BUILT && Math.abs(g + 1 - y) <= 1 && l.getHeight(Heightmap.Types.MOTION_BLOCKING, x + dx, z + dz) <= y + 1;
                }
            }
            Vec3 at = new Vec3(x + .5, y, z + .5);
            if (!good || !l.getEntities((Entity) null, new AABB(at, at).inflate(room + 3, 4, room + 3), q -> q.getTags().contains(RoyalPilots.CREWED)).isEmpty()) {
                continue;
            }
            float yaw = (float) Math.toDegrees(Math.atan2(-(x - r.center.getX()), z - r.center.getZ()));
            Entity v = RoyalPilots.deploy(l, at, yaw, kind, r.dark ? 0 : 2, m -> m.getPersistentData().putUUID(Realms.KEY, r.id));
            if (v == null) {
                return;
            }
            v.addTag(MACHINE);
            v.getPersistentData().putUUID(Realms.KEY, r.id);
            CompoundTag p = v.getPersistentData().getCompound(RoyalPilots.KEY);
            p.putInt("Rev", 1_000_000);
            if (r.dark) {
                p.putBoolean("Illagers", true);
                v.getPersistentData().put(RoyalPilots.KEY, p);
                Mob m = Realms.recruit(l, r, BlockPos.containing(at));
                if (!(m instanceof Raider c) || !c.startRiding(v, true)) {
                    v.discard();
                    return;
                }
                c.setNoAi(true);
                c.addTag(jp.oror.reborn.vehicle.TurretCare.GUNNER);
            } else {
                v.getPersistentData().put(RoyalPilots.KEY, p);
            }
            r.store -= Realms.hurry ? 0 : 400;
            r.made++;
            l.playSound(null, v.blockPosition(), SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 2F, 0.6F);
            l.sendParticles(ParticleTypes.LARGE_SMOKE, x + .5, y + 2, z + .5, 20, 1.5, .8, 1.5, 0.02);
            Realms.tell(l, r, (r.dark ? "闇の工房" : "軍需工房") + "で" + (air ? "ヘリ" : "戦闘車両") + "「" + v.getType().getDescription().getString() + "」が完成しました", false);
            Realms.LOG.info("REALM-MACHINE {\"place\":\"{}\",\"kind\":\"{}\",\"air\":{},\"at\":\"{}\",\"made\":{}}", Realms.name(l, r), kind, air, v.blockPosition().toShortString(), r.made);
            return;
        }
    }

    private static void breed(ServerLevel l, Realm r, Realm.Lot pen) {
        String[] of = Style.of(r).beasts();
        if (of.length == 0) {
            return;
        }
        EntityType<?> t = EntityType.byString("minecraft:" + of[l.random.nextInt(of.length)]).orElse(EntityType.RAVAGER);
        if (!(t.create(l) instanceof Mob m)) {
            return;
        }
        BlockPos c = pen.middle();
        m.moveTo(c.getX() + .5, pen.y + 1, c.getZ() + .5, l.random.nextFloat() * 360, 0);
        m.finalizeSpawn(l, l.getCurrentDifficultyAt(c), MobSpawnType.BREEDING, null);
        m.setPersistenceRequired();
        m.addTag(BEAST);
        m.getPersistentData().putUUID(Realms.KEY, r.id);
        if (m instanceof Hoglin h) {
            h.setImmuneToZombification(true);
        }
        if (m instanceof Raider x) {
            x.setCanJoinRaid(false);
        }
        var life = m.getAttribute(Attributes.MAX_HEALTH);
        if (life != null) {
            life.setBaseValue(life.getBaseValue() * (1.2 + 0.25 * r.stage()));
            m.setHealth(m.getMaxHealth());
        }
        m.restrictTo(c, 5);
        l.addFreshEntity(m);
        r.store -= Realms.hurry ? 0 : 150;
        r.bred++;
        l.sendParticles(ParticleTypes.HEART, m.getX(), m.getY(1.1), m.getZ(), 6, .6, .4, .6, 0);
        Realms.tell(l, r, "獣の檻で「" + t.getDescription().getString() + "」が育ちました", false);
        Realms.LOG.info("REALM-BEAST {\"place\":\"{}\",\"kind\":\"{}\",\"at\":\"{}\",\"bred\":{}}", Realms.name(l, r), EntityType.getKey(t).getPath(), m.blockPosition().toShortString(), r.bred);
    }

    /** Someone has come against them: the pens are opened. */
    private static void loose(ServerLevel l, Realm r) {
        List<Mob> beasts = beasts(l, r);
        if (beasts.isEmpty()) {
            return;
        }
        LivingEntity foe = null;
        for (Mob m : Realms.get(l).people(l, r)) {
            if (m.getTarget() != null && m.getTarget().isAlive() && m.getTarget().distanceToSqr(m) < 40 * 40 && !m.getTarget().getTags().contains(BEAST)) {
                foe = m.getTarget();
                break;
            }
        }
        if (foe == null) {
            return;
        }
        boolean opened = false;
        for (Mob b : beasts) {
            if (b.distanceToSqr(foe) > 72 * 72) {
                continue;
            }
            b.clearRestriction();
            if (b.canAttack(foe)) {
                b.setTarget(foe);
            }
        }
        for (Realm.Lot pen : r.lots) {
            if (!pen.plan.equals("field")) {
                continue;
            }
            for (BlockPos p : BlockPos.betweenClosed(pen.x, pen.y + 1, pen.z, pen.x + pen.w - 1, pen.y + 2, pen.z + pen.d - 1)) {
                BlockState s = l.getBlockState(p);
                if (s.getBlock() instanceof FenceGateBlock && !s.getValue(FenceGateBlock.OPEN)) {
                    l.setBlock(p, s.setValue(FenceGateBlock.OPEN, true), 3);
                    opened = true;
                }
            }
        }
        if (opened) {
            l.playSound(null, foe.blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 4F, 0.9F);
            Realms.LOG.info(String.format(Locale.ROOT, "REALM-BEASTS-LOOSE {\"place\":\"%s\",\"beasts\":%d}", Realms.name(l, r), beasts.size()));
        }
    }
}
