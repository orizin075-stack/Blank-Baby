package jp.oror.reborn.vehicle;

import java.util.List;
import java.util.function.Consumer;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRegistry;
import jp.oror.reborn.royal.RoyalRole;
import jp.oror.reborn.royal.RoyalSovereign;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * Royal soldiers crew Superb Warfare vehicles and fight with them on their own. Superb Warfare already lets a mob in a
 * seat aim that seat's turret or weapon station at the vehicle's AI target and fire when on target; this class is the
 * driver and the pilot it lacks (its loiter autopilot runs on a player's client).
 *
 * Tanks and other ground vehicles drive at the crew's target to a stand-off distance and hold there while the gunner
 * fires, back off when an enemy is too close, work themselves free when stuck, and return to their post when there is
 * nothing to fight. Aircraft wait on their runway; with an enemy about they take off along it, climb, attack in diving
 * runs (pulling up early enough), and when the sky has been clear for half a minute they fly back, line up with the
 * runway, glide down, touch down, brake and park. Everything a vehicle needs to remember (mode, post, runway, flight
 * log) is in its persistent data, so it survives saving.
 */
public final class RoyalPilots {
    public static final String CREWED = "oror_crewed";
    public static final String KEY = "OrorPilot";
    private static final double STANDOFF = 26, TOO_CLOSE = 10, CRUISE = 45, GLIDE = 0.1, GATE = 200;

    private RoyalPilots() {
    }

    /** A vehicle of the given Superb Warfare id at a place, facing yaw, charged and armed, with seats royal soldiers aboard. */
    public static Entity deploy(ServerLevel level, Vec3 at, float yaw, String id, int seats, Consumer<Mob> crewSink) {
        if (!Sbw.present() || !Sbw.has(id)) {
            return null;
        }
        Entity v = BuiltInRegistries.ENTITY_TYPE.get(Sbw.id(id)).create(level);
        if (v == null) {
            return null;
        }
        v.moveTo(at.x, at.y, at.z, yaw, 0F);
        if (!level.addFreshEntity(v)) {
            return null;
        }
        v.addTag(CREWED);
        CompoundTag p = new CompoundTag();
        p.putLong("Home", BlockPos.containing(at).asLong());
        p.putFloat("Heading", yaw);
        p.putDouble("RunwayY", at.y);
        p.putString("Mode", "ground");
        // which version stood it here: one from before the capital's update whose post is gone is retired (CitadelUpdate)
        p.putInt("Rev", jp.oror.reborn.citadel.CitadelUpdate.REVISION);
        v.getPersistentData().put(KEY, p);
        Supply.stock(v);
        for (int i = 0; i < seats; i++) {
            RoyalMob m = RoyalRegistry.TYPES.get(i == 0 ? RoyalRole.IMPERIAL : RoyalRole.GUARD).create(level);
            if (m == null) {
                continue;
            }
            m.moveTo(at.x, at.y, at.z, yaw, 0F);
            m.setPersistenceRequired();
            level.addFreshEntity(m);
            m.startRiding(v, true);
            if (crewSink != null) {
                crewSink.accept(m);
            }
        }
        if ("AIRCRAFT".equals(Sbw.engine(v))) {
            p.putString("Mode", runway(level, at, yaw) ? "parked" : "launch");
        }
        return v;
    }

    /** True if there is a straight, level strip of 150 blocks ahead to take off from (and land on). */
    public static boolean runway(ServerLevel level, Vec3 at, float yaw) {
        Vec3 f = Vec3.directionFromRotation(0, yaw);
        Vec3 side = new Vec3(-f.z, 0, f.x);
        int y = Mth.floor(at.y);
        for (int d = 0; d <= 150; d += 3) {
            for (int s = -2; s <= 2; s += 2) {
                Vec3 q = at.add(f.scale(d)).add(side.scale(s));
                if (!level.hasChunk(Mth.floor(q.x) >> 4, Mth.floor(q.z) >> 4)) {
                    continue;           // not loaded yet: a built runway is taken on trust
                }
                int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(q.x), Mth.floor(q.z));
                if (top > y + 1 || top < y - 3) {
                    return false;
                }
            }
        }
        return true;
    }

    public static void tick(EntityTickEvent.Post e) {
        Entity v = e.getEntity();
        if (v.level().isClientSide || !v.getTags().contains(CREWED) || !v.isAlive()) {
            return;
        }
        CompoundTag p = v.getPersistentData().getCompound(KEY);
        VehicleWatch.watch(v, p);
        if (Sbw.wreck(v)) {
            v.getPersistentData().put(KEY, p);
            return;
        }
        if (v.tickCount % 40 == 13 && v.level() instanceof ServerLevel sl) {
            // the post's charging station and depot, not a top-up from nowhere (Supply)
            Vec3 post = Vec3.atBottomCenterOf(BlockPos.of(p.getLong("Home")));
            String engine = Sbw.engine(v);
            boolean atPost = engine.equals("FIXED") || engine.equals("EMPTY") || engine.isEmpty()
                || v.position().subtract(post).horizontalDistance() < (engine.equals("AIRCRAFT") ? 6 : 5) && v.onGround();
            Supply.tick(sl, v, p, atPost);
        }
        log(v, p);
        if (v.level() instanceof ServerLevel care) {
            String kind = Sbw.engine(v);
            if (kind.equals("FIXED") || kind.equals("EMPTY") || kind.isEmpty()) {
                // (058) a turret stays on its post and keeps a gunner
                TurretCare.tick(care, v, p);
            }
        }
        Mob driver = v.getFirstPassenger() instanceof Mob m ? m : null;
        if (driver == null && v.tickCount % 10 == 3) {
            // (r114, in the tests: its pilot was shot out of his seat, and the helicopter hung in the air with its gunner until the war was over) the next man takes the stick
            for (Entity x : List.copyOf(v.getPassengers())) {
                if (x instanceof Mob m && m.isAlive() && Boolean.TRUE.equals(Sbw.call(v, "changeSeat", m, 0))) {
                    driver = v.getFirstPassenger() instanceof Mob n ? n : null;
                    VehicleWatch.event(v, "VEHICLE-NEW-DRIVER {\"vehicle\":\"" + Supply.kind(v) + "\",\"mode\":\"" + p.getString("Mode") + "\"}");
                    break;
                }
            }
        }
        if (driver == null) {
            Sbw.keys(v, false, false, false, false, false, "AIRCRAFT".equals(Sbw.engine(v)) && v.onGround());
            Sbw.mouse(v, 0, 0);
            return;
        }
        LivingEntity seen = target(v, p);
        if (seen != null && !ANTI_AIR.contains(Supply.kind(v))) {
            String kind = Sbw.engine(v);
            if (kind.equals("FIXED") || kind.equals("EMPTY") || kind.isEmpty()) {
                // (r113) a gun on its post takes one it can hit over one it cannot (GunSight)
                seen = GunSight.sighted(v, p, seen, p.getBoolean(FortArms.SIDE) ? Math.min(96, FortArms.REACH) : 96, 64);
            }
        }
        // short of power or shells it breaks off for its post: its gunner still fires at what he sees on the way
        LivingEntity target = p.getBoolean("Resupply") ? null : seen;
        if (v.tickCount % 10 == 0) {
            // a ground vehicle holds its fire while the line to the target runs into the ground or a wall: its shells
            // would only blast a crater at its own tracks
            Sbw.aim(v, seen != null && (Sbw.engine(v).equals("AIRCRAFT") || lineOfFire(v, seen)) ? seen : null);
            for (Entity rider : v.getPassengers()) {
                if (rider instanceof Mob m && seen != null && m.getTarget() != seen) {
                    m.setTarget(seen);
                }
            }
        }
        String engine = Sbw.engine(v);
        // (059g) the field guns, the Mk 42 and the TOW fire only when the one aboard presses fire: their gunner does (GunLayer)
        if (seen != null && (engine.equals("FIXED") || engine.equals("EMPTY") || engine.isEmpty()) && !ANTI_AIR.contains(Supply.kind(v))) {
            if (driver.isNoAi()) {
                GunLayer.watch(driver, seen);
            }
            if ("tow".equals(Supply.kind(v))) {
                GunLayer.layBarrel(v, seen);
            }
            if (v.tickCount % 5 == 2) {
                GunLayer.lay(v, p, driver, seen);
            }
        }
        if (engine.equals("AIRCRAFT")) {
            fly(v, p, target);
        } else if (engine.equals("HELICOPTER")) {
            hover(v, p, target);
        } else if (!engine.equals("HELICOPTER") && !engine.equals("FIXED") && !engine.equals("EMPTY") && !engine.isEmpty()) {
            drive(v, p, target);
        }
        v.getPersistentData().put(KEY, p);
    }

    /**
     * The crew's enemy: any rider's living target, else the one the vehicle went after last (a soldier drops a target
     * beyond his own follow range, the vehicle keeps it while it lives, stays within reach and was seen in the last
     * twenty seconds), else (every second) the nearest hostile the royals would fight.
     */
    /** Close-in guns against what flies: they look for it high up and take it before anything on the ground. */
    static final java.util.Set<String> ANTI_AIR = java.util.Set.of("hpj_11");

    private static LivingEntity target(Entity v, CompoundTag p) {
        long now = v.level().getGameTime();
        String engine = Sbw.engine(v);
        // (r67) a helicopter looks for its enemy as an aeroplane does: it looked 64 blocks round and 24 up as a tank, so
        // the capital's Mi-28 and AH-6, 350 blocks from the centre, sat crewed through every siege while the dragons
        // and the hippogryphs flew 40 to 60 up over the walls (SIEGE-RESULT helisFlew 0 in every run)
        boolean heli = "HELICOPTER".equals(engine);
        boolean air = "AIRCRAFT".equals(engine) || heli;
        boolean aa = ANTI_AIR.contains(Supply.kind(v));
        boolean still = engine.equals("FIXED") || engine.equals("EMPTY") || engine.isEmpty();
        // (r68) the crew's own enemy and the one kept are held only while within the gun's reach and inside the world: the
        // siege check's AH-6 followed its gunner's enemy, rising without end, from 82 to 1213 blocks up (SIEGE-HELI maxAlt
        // 988, the enemy at 3700 and 2500 blocks off when the siege ended)
        double hold = air ? 220 : aa ? 210 : 96;
        // (r114, dragons over a castle: "倒すのに時間がかかる") a close-in gun kept to the nearest though a tower or a hill hid it, while another flew in the open: once a second it asks whether it can hit what it has, and if not looks for one it can
        boolean hidden = false;
        for (Entity rider : v.getPassengers()) {
            if (rider instanceof Mob m && m.getTarget() != null && !inReach(v, m.getTarget(), hold)) {
                m.setTarget(null);
                continue;
            }
            // (r79, the r78 audit) the crew's enemy and the kept one are asked again whether they are still enemies: one who
            // made peace (a pact, an owner changed) or is one of the crew's own side is not fired on, nor followed
            if (rider instanceof Mob m && m.getTarget() != null && jp.oror.reborn.combat.Sides.friends(m, m.getTarget())) {
                m.setTarget(null);
                continue;
            }
            if (aa && v.tickCount % 20 == 7 && rider instanceof Mob m && m.getTarget() != null && !lineOfFire(v, m.getTarget())) {
                m.setTarget(null);
                hidden = true;
                continue;
            }
            if (rider instanceof Mob m && m.getTarget() != null && m.getTarget().isAlive() && !m.isAlliedTo(m.getTarget())) {
                p.putUUID("Target", m.getTarget().getUUID());
                p.putLong("TargetSeen", now);
                return m.getTarget();
            }
        }
        if (!hidden && p.hasUUID("Target") && v.level() instanceof ServerLevel level && now - p.getLong("TargetSeen") < 400
            && level.getEntity(p.getUUID("Target")) instanceof LivingEntity kept && kept.isAlive()
            && inReach(v, kept, hold) && FortArms.foe(p, kept)
            && v.getPassengers().stream().noneMatch(r -> r instanceof LivingEntity lr && jp.oror.reborn.combat.Sides.friends(lr, kept))) {
            if (v.tickCount % 20 == 7) {
                p.putLong("TargetSeen", now);
            }
            return kept;
        }
        p.remove("Target");
        if (v.tickCount % 20 != 7) {
            return null;
        }
        // (050) the guns on the walls looked only 24 blocks up and down, so nothing that flew was ever fired on: a
        // turret looks 64 up and down, a close-in gun 128 all round
        double reach = heli ? 200 : air ? 160 : aa ? 128 : still ? 96 : 64, high = heli ? 120 : air ? 96 : aa ? 192 : still ? 64 : 24;                       // (r114: dragons circled 178 over a castle, out of every gun's sight)
        if (p.getBoolean(FortArms.SIDE)) {
            // (r113) the illagers' fortress watches its own ground, not the next village
            reach = Math.min(reach, FortArms.REACH);
        }
        List<LivingEntity> near = v.level().getEntitiesOfClass(LivingEntity.class, v.getBoundingBox().inflate(reach, high, reach),
            l -> l.isAlive() && FortArms.foe(p, l) && !(l.getVehicle() != null && l.getVehicle() == v) && !buried(l));
        LivingEntity best = null;
        double bestD = Double.MAX_VALUE;
        for (LivingEntity l : near) {
            // (r114, in the logs: the capital's helicopters went up thirty blocks and settled again every thirteen seconds, all day) one the crew hold for a friend was taken for an enemy here, once a second, and dropped again the next tick
            if (v.getPassengers().stream().anyMatch(x -> x instanceof LivingEntity lr && jp.oror.reborn.combat.Sides.friends(lr, l))) {
                continue;
            }
            double d = l.distanceToSqr(v);
            if (aa && flying(v, l)) {
                d -= 1.0E7;                       // what flies first
                if (!lineOfFire(v, l)) {
                    d += 1.0E6;                   // and of that what can be hit
                }
            }
            if (d < bestD) {
                bestD = d;
                best = l;
            }
        }
        if (best != null) {
            p.putUUID("Target", best.getUUID());
            p.putLong("TargetSeen", now);
            if (v.getFirstPassenger() instanceof Mob m) {
                m.setTarget(best);
            }
        }
        return best;
    }

    /** In the air: off the ground and more than four blocks over it (or riding something that flies). */
    static boolean flying(Entity v, LivingEntity l) {
        Entity body = l.getRootVehicle();
        return !body.onGround() && body.getY() - groundAt(v, body.position()) > 4;
    }

    /** True if nothing solid is between the top of the vehicle and the target, nor within the last two blocks of it. */
    static boolean lineOfFire(Entity v, LivingEntity target) {
        Vec3 from = v.position().add(0, v.getBbHeight() * 0.85, 0);
        Vec3 to = target.getBoundingBox().getCenter();
        net.minecraft.world.phys.BlockHitResult hit = v.level().clip(new net.minecraft.world.level.ClipContext(from, to,
            net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, v));
        return hit.getType() == net.minecraft.world.phys.HitResult.Type.MISS || hit.getLocation().distanceTo(to) < 2.0;
    }

    // ------------------------------------------------------------------------------------------------ ground vehicles

    private static void drive(Entity v, CompoundTag p, LivingEntity target) {
        Vec3 pos = v.position();
        Vec3 home = Vec3.atBottomCenterOf(BlockPos.of(p.getLong("Home")));
        int unstick = p.getInt("Unstick");
        if (unstick > 0) {
            p.putInt("Unstick", unstick - 1);
            boolean right = p.getBoolean("UnstickRight"), ahead = p.getBoolean("UnstickForward");
            Sbw.keys(v, ahead, !ahead, !right, right, true, false);
            return;
        }
        Vec3 goal;
        double hold;
        boolean back = false;
        if (target != null) {
            Vec3 d = target.position().subtract(pos).multiply(1, 0, 1);
            double dist = d.length();
            if (dist < TOO_CLOSE) {
                back = true;
                goal = target.position();
                hold = 0;
            } else if (dist > STANDOFF + 8) {
                goal = target.position().subtract(d.normalize().scale(STANDOFF));
                hold = 3;
            } else {
                goal = target.position();
                hold = Double.MAX_VALUE;
            }
            p.putString("Mode", "attack");
        } else {
            goal = home;
            hold = 3;
            p.putString("Mode", pos.distanceToSqr(home) > 16 ? "return" : "post");
        }
        Vec3 d = goal.subtract(pos).multiply(1, 0, 1);
        double dist = d.length();
        // The heading is set here, a few degrees a tick, rather than by the turning keys: Superb Warfare's tracks keep
        // turning after a key is let go and the CI tank swung 80 to 120 degrees past every correction and drove off
        // its field. Its front may face against its yaw (NoseBack, learnt in learnFacing); the keys only drive it.
        float heading = v.getYRot() + (p.getBoolean("NoseBack") ? 180F : 0F);
        float err = Mth.wrapDegrees(yawTo(d) - heading);
        boolean arrived = hold != Double.MAX_VALUE && dist <= hold;
        boolean forward;
        if (back) {
            // too close: back off, the nose kept toward the enemy
            forward = false;
        } else if (arrived || hold == Double.MAX_VALUE) {
            // at the stand-off: face the enemy
            forward = false;
        } else {
            // toward the goal; turn on the spot first when it is well off the nose
            forward = Math.abs(err) < 50;
        }
        // never over an edge or into deep water: the CI tank went after a drowned in the sea beyond its field, climbed the
        // wall and sank 25 blocks; it now stops at the brink and fights from there
        Vec3 nose = Vec3.directionFromRotation(0, heading);
        if (forward && edge(v, nose)) {
            forward = false;
            p.putInt("EdgeStops", p.getInt("EdgeStops") + 1);
        }
        if (back && edge(v, nose.scale(-1))) {
            back = false;
            p.putInt("EdgeStops", p.getInt("EdgeStops") + 1);
        }
        float turn = Mth.clamp(err, -4F, 4F);
        if (Math.abs(err) > 1F) {
            v.setYRot(v.getYRot() + turn);
            v.setYBodyRot(v.getYRot());
        }
        boolean left = false, right = false;
        Sbw.keys(v, forward, back, false, false, forward && dist > 40 && Math.abs(err) < 20, false);
        learnFacing(v, p, forward && !back);
        // stuck: pressing to move without moving, or turning without the heading changing, for two seconds backs it off
        // (or pulls it forward) at an angle for a second and a half
        double speed = v.getDeltaMovement().horizontalDistance();
        float yawNow = v.getYRot();
        boolean trying = forward || back || left || right;
        boolean moving = speed > 0.02 || Math.abs(Mth.wrapDegrees(yawNow - p.getFloat("LastYaw"))) > 0.4F;
        p.putFloat("LastYaw", yawNow);
        int still = trying && !moving ? p.getInt("Still") + 1 : 0;
        p.putInt("Still", still);
        if (still > 40) {
            p.putInt("Still", 0);
            p.putInt("Unstick", 30);
            p.putBoolean("UnstickRight", v.getRandom().nextBoolean());
            p.putBoolean("UnstickForward", back || !forward && v.getRandom().nextBoolean());
            p.putInt("Unsticks", p.getInt("Unsticks") + 1);
        }
    }

    /** A drop of more than two and a half blocks, or water two deep, within six blocks along dir past the hull's edge. */
    private static boolean edge(Entity v, Vec3 dir) {
        double y = v.getY(), half = v.getBbWidth() / 2;
        for (double s : new double[]{1.5, 3.5, 6}) {
            Vec3 q = v.position().add(dir.scale(half + s));
            int g = groundAt(v, q);
            if (g < y - 2.5) {
                return true;
            }
            BlockPos top = BlockPos.containing(q.x, g - 1, q.z);
            if (!v.level().getFluidState(top).isEmpty() && !v.level().getFluidState(top.below()).isEmpty()) {
                return true;
            }
        }
        return false;
    }

    /**
     * Keeps NoseBack: while driven forward and moving, whether it moves along its yaw or against it; fifteen ticks
     * more against than along (net) and the front is taken to be the other way.
     */
    private static void learnFacing(Entity v, CompoundTag p, boolean forward) {
        Vec3 m = v.getDeltaMovement().multiply(1, 0, 1);
        if (!forward || m.length() < 0.05) {
            return;
        }
        double dot = m.normalize().dot(Vec3.directionFromRotation(0, v.getYRot()));
        int score = Mth.clamp(p.getInt("FacingScore") + (dot < -0.5 ? 1 : dot > 0.5 ? -1 : 0), -40, 40);
        p.putInt("FacingScore", score);
        boolean back = p.getBoolean("NoseBack");
        if (score >= 15 && !back || score <= -15 && back) {
            p.putBoolean("NoseBack", !back);
            p.putInt("FacingScore", 0);
            p.putInt("FacingFlips", p.getInt("FacingFlips") + 1);
        }
    }

    // ------------------------------------------------------------------------------------------------ aircraft

    private static void fly(Entity v, CompoundTag p, LivingEntity target) {
        String mode = p.getString("Mode");
        long now = v.level().getGameTime();
        float heading = p.getFloat("Heading");
        Vec3 home = Vec3.atBottomCenterOf(BlockPos.of(p.getLong("Home")));
        double runwayY = p.getDouble("RunwayY");
        Vec3 f = Vec3.directionFromRotation(0, heading);
        double speed = v.getDeltaMovement().length();
        if (target != null) {
            p.putLong("LastEnemy", now);
        }
        boolean quiet = now - p.getLong("LastEnemy") > 600;
        switch (mode) {
            case "parked" -> {
                Sbw.keys(v, false, false, false, false, false, true);
                Sbw.mouse(v, 0, 0);
                if (target != null) {
                    mode = "roll";
                    p.putLong("Since", now);
                }
            }
            case "launch" -> {
                // no runway: a catapult start, straight into the climb
                v.setPos(v.getX(), Math.max(v.getY() + 30, groundAt(v, v.position()) + 30), v.getZ());
                v.setDeltaMovement(f.scale(1.6));
                Sbw.call(v, "setPower", 1.5F);
                Sbw.call(v, "setEngineStart", true);
                Sbw.call(v, "setEngineStartOver", true);
                p.putBoolean("NoRunway", true);
                mode = "climb";
                p.putLong("Since", now);
            }
            case "roll" -> {
                // take-off run along the runway, full power, kept on its centre line
                Vec3 ahead = home.add(f.scale(200));
                float err = Mth.wrapDegrees(yawTo(ahead.subtract(v.position())) - v.getYRot());
                Sbw.keys(v, true, false, false, false, true, false);
                Sbw.mouse(v, Mth.clamp(err / 6.0, -1, 1), 0);
                if (!v.onGround() && v.getY() > runwayY + 2.5) {
                    mode = "climb";
                    p.putLong("Since", now);
                    p.putBoolean("TookOff", true);
                } else if (now - p.getLong("Since") > 500) {
                    mode = "rollout";
                    p.putInt("Aborts", p.getInt("Aborts") + 1);
                }
            }
            case "climb" -> {
                double cruise = cruise(v, home, target);
                steer(v, target != null ? target.position() : home.add(f.scale(120)), cruise, true, -18);
                if (v.getY() > cruise - 8 || now - p.getLong("Since") > 400) {
                    mode = "patrol";
                    p.putLong("Since", now);
                }
            }
            case "patrol" -> {
                double cruise = cruise(v, home, target);
                if (target != null) {
                    double h = target.position().subtract(v.position()).horizontalDistance();
                    float err = Mth.wrapDegrees(yawTo(target.position().subtract(v.position())) - v.getYRot());
                    // a run only from high enough to pull out of it
                    if (h < 160 && h > 70 && Math.abs(err) < 20 && v.getY() - target.getY() > 40 && pullOutRoom(v, target)) {
                        mode = "dive";
                        p.putLong("Since", now);
                    } else {
                        steer(v, target.position(), cruise, true, 0);
                    }
                } else if ((quiet || p.getBoolean("Resupply")) && !p.getBoolean("NoRunway")) {
                    mode = "return";
                    p.putLong("Since", now);
                } else {
                    // circle the post
                    Vec3 r = v.position().subtract(home).multiply(1, 0, 1);
                    Vec3 tangent = r.lengthSqr() < 1 ? f : new Vec3(-r.z, 0, r.x).normalize();
                    Vec3 aim = home.add(r.normalize().scale(90)).add(tangent.scale(60));
                    steer(v, aim, cruise, false, 0);
                }
            }
            case "dive" -> {
                if (target == null) {
                    mode = "patrol";
                    break;
                }
                Vec3 to = target.getBoundingBox().getCenter().subtract(v.position());
                double h = to.horizontalDistance();
                float wantPitch = (float) Mth.clamp(Math.toDegrees(Math.atan2(-to.y, h)), -10, 28);
                aimNose(v, yawTo(to), wantPitch, speed < 1.4);
                // pull out with room to spare: the faster it sinks, the higher it starts
                double sink = Math.max(0, -v.getDeltaMovement().y);
                double clearance = v.getY() - Math.max(groundAt(v, v.position()), target.getY());
                if (h < 35 || clearance < 24 + 16 * sink || now - p.getLong("Since") > 200) {
                    mode = "pullup";
                    p.putLong("Since", now);
                    p.putInt("Runs", p.getInt("Runs") + 1);
                }
            }
            case "pullup" -> {
                // nose up at full power until climbing again and clear of the ground, then back to the patrol; a slow
                // aircraft keeps its nose lower so as not to stall
                steer(v, v.position().add(Vec3.directionFromRotation(0, v.getYRot()).scale(100)), cruise(v, home, target), true,
                    speed < 1.0 ? -10 : -25);
                long t = now - p.getLong("Since");
                boolean clear = v.getDeltaMovement().y > 0 && v.getY() - groundAt(v, v.position()) > 30;
                if (t > 40 && clear || t > 160) {
                    mode = "patrol";
                }
            }
            case "return" -> {
                if (v.onGround() && speed < 0.3) {
                    // down in a field on the way home (a go-around too slow to climb): the ground crew tow it home
                    if (p.getLong("GroundedAt") == 0) {
                        p.putLong("GroundedAt", now);
                    } else if (now - p.getLong("GroundedAt") > 40) {
                        mode = "taxi";
                        p.putLong("Since", now);
                        p.remove("GroundedAt");
                        p.remove("FinalLeg");
                        p.putBoolean("Landed", true);
                    }
                } else {
                    p.remove("GroundedAt");
                }
                // home as aircraft come in to land: first to a point 400 blocks out on the runway's extended centre
                // line, then along the line to the gate 150 blocks before the threshold, so that it reaches the gate
                // lined up with the runway (flying straight at the gate it came in from wherever it was, never lined
                // up, and circled until it struck a hill: 049's CI)
                Vec3 gate = home.subtract(f.scale(GATE));
                Vec3 ip = home.subtract(f.scale(GATE + 350));
                Vec3 side = new Vec3(-f.z, 0, f.x);
                double offLine = Math.abs(v.position().subtract(home).dot(side));
                double alongPos = v.position().subtract(home).dot(f);
                float headingErr = Mth.wrapDegrees(v.getYRot() - heading);
                boolean leg = p.getBoolean("FinalLeg");
                // (051) the final leg begun as soon as it is out beyond the gate far enough to line up, not only at the
                // initial point itself
                if (!leg && (v.position().subtract(ip).horizontalDistance() < 70 || alongPos < -(GATE + 200) && offLine < 220)) {
                    p.putBoolean("FinalLeg", true);
                    leg = true;
                }
                // on the final leg it follows the extended centre line: it aims at the line 100 blocks ahead of where it is
                // along it, so it comes onto the line and along it from wherever its turn put it. (Aimed at the gate
                // itself, 051's CI aircraft, its turn at the initial point carried 146 blocks wide, came at the gate 40
                // degrees across the line, missed lining up and circled the gate low and slow until it struck a hill.)
                Vec3 to = leg ? home.add(f.scale(Math.min(alongPos + 100, 0))) : ip;
                Vec3 way = to.subtract(v.position()).multiply(1, 0, 1);
                way = way.lengthSqr() < 1 ? f : way.normalize();
                int high = groundAt(v, v.position());
                for (int d = 30; d <= 150; d += 30) {
                    if (v.position().add(way.scale(d)).subtract(gate).horizontalDistanceSqr() > 60 * 60) {
                        high = Math.max(high, groundAt(v, v.position().add(way.scale(d))));
                    }
                }
                boolean lined = offLine < 40 && Math.abs(headingErr) < 45;
                // on the final leg, lined up, the ground under the line counts; anywhere else on the way, and in the
                // turn at the initial point, the highest ground all round: the turn swings out wide of the straight
                // line to the gate (049's CI aircraft, banked round at the initial point, struck a hillside 18 blocks
                // higher than the line's ground). Slower than on patrol, so that the turn is tighter.
                // lined up it comes down toward 25 over the runway (the glide at the gate is 20 over it, a go-around at
                // more than 35 over it), never nearer than 10 to the ground within 24 blocks (049's CI aircraft, down on
                // the line's ground, put a wing into the hill beside it)
                // (051) lined up, the ground that counts is under the line itself (12 blocks to either side) and close
                // about the aircraft: the hills 40 blocks off the line held the CI aircraft 40 to 58 over the runway all
                // down its final leg, and it reached the gate too high to come down to the runway
                double alt = leg && lined ? Math.max(runwayY + 25, Math.max(lineHigh(v, home, f) + 18, closeHigh(v) + 10))
                    : Math.max(runwayY + 36, Math.max(high, areaHigh(v, p)) + 30);   // (059g) +36/+30, was +28/+25
                // (059g) no descent in a big turn: the CI aircraft, turning about at the initial point onto its final leg
                // (180 degrees, banked 50 to 60), was still let down toward the height of the way home, nose down six
                // degrees; it sank thirty blocks in the turn, slowed to 1.7, and flew into the hill beside the line in five
                // runs of the last ten. The height it has is kept until it faces within sixty degrees of where it goes.
                if (!(leg && lined) && Math.abs(Mth.wrapDegrees(yawTo(to.subtract(v.position())) - v.getYRot())) > 60) {
                    alt = Math.max(alt, v.getY() + 8);   // (059g, CI 43) a little climb asked: it still sank 30 in a 60-degree bank
                }
                // lined up, slowed toward the landing speed already; the turns judged by the real height above the ground
                // (they were told 99 and banked hard at nine blocks)
                // (lined up 1.5 to 2.0, as on the glide: at 1.15 the CI aircraft sank into the trees beside its line)
                // the power not let down below 0.3 there (0.7 elsewhere on the way home: at 0.7 it came down its final
                // leg at 2.6, a third over its speed, and on to the glide too fast to come down), and too fast it comes
                // down all the same (held level to slow first, 051's CI aircraft reached the gate 40 to 60 up); the gate
                // 200 out and the initial point 550, for a straight final leg long enough to come down and slow down
                steerSpeed(v, to, alt, speed < (leg && lined ? 1.5 : 1.6), speed > (leg && lined ? 2.0 : 2.2),
                    v.getY() - groundAt(v, v.position()), leg && lined ? 10F : 6F, !(leg && lined), leg && lined ? 0.3F : 0.7F);
                double pastGate = alongPos + GATE;
                if (target != null) {
                    mode = "patrol";
                    p.remove("FinalLeg");
                } else if (leg && offLine < 15 && Math.abs(headingErr) < 20 && pastGate > -80 && pastGate < 40) {
                    // the glide begun only well lined up: 37 blocks off the line, 051's CI aircraft came down across it
                    // over the trees beside the cleared ground and struck them
                    mode = "approach";
                    p.putLong("Since", now);
                    p.remove("FinalLeg");
                } else if (leg && pastGate > 60) {
                    // past the gate without lining up well enough: round to the initial point again
                    p.remove("FinalLeg");
                }
            }
            case "approach" -> {
                // the touch-down point 40 blocks into the runway (050's CI aircraft, aiming at 25, put down 33 short of its
                // start: on a capital's stands and fields), and the landing speed a little up (at 1.0 to 1.35 it sank)
                Vec3 touch = home.add(f.scale(40));
                Vec3 rel = touch.subtract(v.position());
                double along = rel.dot(f);
                double glide = runwayY + 1.5 + Math.max(0, along) * GLIDE;
                // aimed at the centre line 60 blocks ahead of where it is along it: off the line it turns back to it at once
                // (aimed at a point beyond the touch-down, 051's CI aircraft drifted 14 off and caught a wing in the trees)
                // (051) steered back to the line by how far off it is and how fast it slides off it, both: aimed at a point
                // on the line ahead, 051's CI aircraft overshot the line, slid 16 blocks off the other side and caught a
                // wing in the trees beside the approach, twice
                Vec3 sideA = new Vec3(-f.z, 0, f.x);
                double offA = v.position().subtract(home).dot(sideA);
                double slide = v.getDeltaMovement().dot(sideA);
                float want = heading - (float) Mth.clamp(offA * 1.5 + slide * 15.0, -15, 15);
                Vec3 aim = v.position().add(Vec3.directionFromRotation(0, want).scale(80));
                // below the glide it holds its speed and climbs back to it (at 1.0 to 1.8 it sank and 050's CI aircraft
                // put down 33, then 96 blocks short of its runway)
                boolean low = v.getY() < runwayY + 1.5 + Math.max(0, along) * GLIDE - 2;
                // (CI 62) the power back on from under 1.75 (was 1.5), off only over 2.0 (was 1.9): wings level now, the glide's
                // power came off at 2.0 and the CI aircraft, gliding on to 1.55 with the throttle a hundredth a tick from
                // answering, sank at half a block a tick and came down twice 35 blocks short of the runway
                // (CI 64) and up again, on from under 1.9 and off over 2.15: at the glide's end, 1.67 to 1.7, it sank at 0.42 a
                // tick with its nose up, the throttle coming back too slowly to hold it, and came down 6 and 24 blocks short
                boolean slow = speed > 2.15 && !low, fast = speed < 1.9 || low;
                if (v.getY() - groundAt(v, v.position()) < 6) {
                    // the flare: power off for the touch-down (at 2.15 it came down hard enough to lose a third of its health;
                    // holding 1.3 to 1.8 instead, it floated over the runway and went round), the nose held up by the pitch
                    // rule near the ground
                    fast = false;
                    slow = true;
                }
                // the ground under the glide path (the runway's extended centre line, from here to the touch-down point):
                // where it rises into the path, go round again. It was taken along the aircraft's heading while it was
                // still turning in, over the hills beside the line, and the approach was given up every tick.
                // groundAt is the first open block above the ground (the runway itself reads runwayY): the check took the
                // level fields just short of the threshold for an obstacle (65 over a line at 64.5) and every approach
                // was given up as soon as it began; anything up to two blocks over the runway's level is no obstacle
                boolean blocked = false;
                for (double d = 10; d < Math.min(along, 200); d += 10) {
                    blocked |= groundAt(v, touch.subtract(f.scale(d))) > Math.max(runwayY + 2, runwayY + 1.5 + d * GLIDE - 3);
                }
                // above the glide it may dive more steeply to it (at six degrees it reached the threshold still high)
                // (on the glide the dive is not held back for speed: so held, 050's second CI aircraft crossed its
                // touch-down point 15 blocks up and went round until its time ran out)
                // (CI 63) near the glide (or under it) it sinks as the glide does: faster than that, the nose is raised as for a
                // glide that much higher. Steered by its height alone, the CI aircraft met the glide 90 blocks out sinking at
                // 0.4 (0.17 is the glide's at its speed), went on through it and came down 11 and 26 blocks short
                double held = glide;
                if (v.getY() < glide + 4) {
                    double sinkErr = -speed * GLIDE - v.getDeltaMovement().y;   // over 0: sinking faster than the glide
                    held += Mth.clamp(sinkErr * 12.0, -2.0, 4.0);
                }
                steerSpeed(v, aim, held, fast, slow, v.getY() - groundAt(v, v.position()), v.getY() > glide + 6 ? 8F : 4F, false);
                if (v.onGround()) {
                    mode = "rollout";
                    p.putLong("Since", now);
                    p.putBoolean("Landed", true);
                } else if (blocked || along < -60 && v.getY() > runwayY + 9 || along < -110 && v.getY() > runwayY + 3 || along < -140
                    || v.getY() > glide + 35 || now - p.getLong("Since") > 900) {
                    // (CI 59) 7 up 100 blocks into the runway, sinking, it went round with 130 blocks of the runway left (a
                    // touch-down there and the 40-block roll-out end well short of its end): round only from 9 up there, or
                    // 3 up 150 into it
                    // past the touch-down point it goes round only if still well up 60 blocks on (100 into the runway), or
                    // 180 blocks into the runway: just over it, it lands long (050's fourth CI aircraft went round 1.4
                    // blocks over the runway)
                    mode = "goaround";
                    p.putLong("Since", now);
                    p.remove("FinalLeg");
                    p.putInt("GoArounds", p.getInt("GoArounds") + 1);
                    // (CI 59) the throttle forward at once: the glide's power (0.04) came back a hundredth a tick, and the CI
                    // aircraft sank onto the runway's far end going round, and on into the trees beyond it
                    if (Sbw.power(v) < 0.8F) {
                        Sbw.call(v, "setPower", 0.8F);
                    }
                }
            }
            case "goaround" -> {
                // (051) the go-around: straight on along the runway's line at full power, wings level, climbing as its
                // speed allows, to 40 over the runway before it turns for home again. The glide's power is all but off
                // and comes back slowly: turned at once, 20 blocks up, 051's CI aircraft lost its speed in the turn and
                // sank into the trees beside the runway
                double at = Math.max(v.position().subtract(home).dot(f), 0);
                Vec3 ahead = home.add(f.scale(at + 150));
                double alt = Math.max(runwayY + 45, groundAt(v, ahead) + 30);
                if (speed < 1.8 && v.getY() - groundAt(v, v.position()) < 12) {
                    // (CI 59) low and slow, nearly level first, to gather speed: nose up 18 degrees at 1.5 it sank on
                    alt = v.getY() + 4;
                }
                steerSpeed(v, ahead, alt, true, false, v.getY() - groundAt(v, v.position()), 6F, true, 1.5F);
                if (v.getY() > runwayY + 38 && speed > 1.8 || now - p.getLong("Since") > 400) {
                    mode = "return";
                    p.putLong("Since", now);
                }
            }
            case "rollout" -> {
                Sbw.keys(v, false, true, false, false, false, true);
                Sbw.mouse(v, 0, 0);
                if (v.onGround()) {
                    // down the runway: the heading eased back to the runway's and toward its centre line, the sideways
                    // slide taken out (050's CI aircraft rolled out 17 blocks off the line, off a runway 15 wide)
                    Vec3 side = new Vec3(-f.z, 0, f.x);
                    double off = v.position().subtract(home).dot(side);
                    float want = heading + (float) Mth.clamp(-off * 2, -10, 10);
                    v.setYRot(v.getYRot() + Mth.clamp(Mth.wrapDegrees(want - v.getYRot()), -3F, 3F));
                    Vec3 m = v.getDeltaMovement();
                    double fwd = m.x * f.x + m.z * f.z;
                    v.setDeltaMovement(f.x * fwd - side.x * off * 0.02, m.y, f.z * fwd - side.z * off * 0.02);
                    v.hasImpulse = true;
                }
                if (speed < 0.05 || now - p.getLong("Since") > 400) {
                    mode = p.getBoolean("NoRunway") ? "parked" : "taxi";
                    p.putLong("Since", now);
                    if (p.getBoolean("NoRunway")) {
                        p.putLong("Home", v.blockPosition().asLong());
                        p.putFloat("Heading", v.getYRot());
                        p.putDouble("RunwayY", v.getY());
                    }
                }
            }
            case "taxi" -> {
                // the ground crew tow it back to its stand (where the station and the depot are) at a walking pace,
                // nose round toward the way, and turn it down the runway again; what a minute of towing has not
                // covered they cover by hand
                Vec3 to = home.subtract(v.position()).multiply(1, 0, 1);
                double d = to.length();
                Sbw.keys(v, false, false, false, false, false, true);
                Sbw.mouse(v, 0, 0);
                if (d < 1.5 || now - p.getLong("Since") > 1200) {
                    if (d >= 1.5) {
                        v.setPos(home.x, Math.max(v.getY(), runwayY), home.z);
                    }
                    v.setYRot(heading);
                    v.setDeltaMovement(Vec3.ZERO);
                    mode = "parked";
                    p.putInt("Taxis", p.getInt("Taxis") + 1);
                } else {
                    float err = Mth.wrapDegrees(yawTo(to) - v.getYRot());
                    v.setYRot(v.getYRot() + Mth.clamp(err, -6F, 6F));
                    Vec3 step = Math.abs(err) < 30 ? to.scale(Math.min(0.3, d) / d) : Vec3.ZERO;
                    v.setDeltaMovement(step.x, v.getDeltaMovement().y, step.z);
                    v.hasImpulse = true;
                }
            }
            default -> mode = "parked";
        }
        // terrain ahead: whatever the mode, never fly into the ground. Where the aircraft will be in one to two seconds
        // on its present course (climb or sink included) must stay ten blocks above the ground there.
        if (!v.onGround() && !mode.equals("approach") && !mode.equals("rollout") && !mode.equals("parked") && (now % 2 == 0 || p.getBoolean("Danger"))) {
            Vec3 m = v.getDeltaMovement();
            boolean danger = false;
            // close by first (the CI aircraft flew into a hillside a few blocks ahead that the old 12-block-first probe
            // stepped over), then out to two and a half seconds; against a block already, it climbs at once
            danger = v.horizontalCollision;
            Vec3 flat = m.multiply(1, 0, 1);
            Vec3 wing = flat.lengthSqr() < 1.0E-4 ? null
                : new Vec3(-flat.z, 0, flat.x).normalize().scale(v.getBbWidth() / 2.0 + 1.5);
            for (float side : new float[]{0F, -25F, 25F}) {
                Vec3 course = side == 0F ? m : m.yRot(side * Mth.DEG_TO_RAD);
                for (int t : new int[]{2, 4, 7, 10, 14, 19, 25, 32, 40, 50}) {
                    if (danger) {
                        break;
                    }
                    Vec3 at = v.position().add(course.scale(t));
                    int under = groundAt(v, at);
                    if (side == 0F && wing != null) {
                        // (059g) under the wingtips too: the CI aircraft, its course clear, put a wing into a hilltop
                        // beside it (stopped dead at 90 over ground of 82 to 87)
                        under = Math.max(under, Math.max(groundAt(v, at.add(wing)), groundAt(v, at.subtract(wing))));
                    }
                    danger = at.y - under < (side == 0F ? 14 : 8);
                }
            }
            p.putBoolean("Danger", danger);
            if (danger) {
                // climb, and turn toward the lowest ground of the next 80 blocks: the citadel's A-10 pulled up from a run
                // straight into a mountainside 50 blocks higher than itself
                float away = escapeBearing(v);
                if (mode.equals("goaround")) {
                    away = Mth.clamp(away, -15F, 15F);   // climbing out low and slow: a wide turn would stall it
                }
                // the climb no steeper than the speed allows (pulled up at 27 degrees at 0.8, 050's CI aircraft stalled into
                // a hillside it was climbing away from)
                // (CI 59) going round low and slow over the runway (always "danger" there, 14 blocks asked), nearly level
                // until its speed comes: at 1.5 it was asked for 22 degrees, flew at 18 and sank onto the runway
                boolean slowRound = mode.equals("goaround") && speed < 1.8;
                steer(v, v.position().add(Vec3.directionFromRotation(0, v.getYRot() + away).scale(100)), v.getY() + (slowRound ? 6 : 40), true,
                    slowRound ? -4 : speed < 1.8 ? -10 : speed < 2.6 ? -18 : -30);
                if (mode.equals("dive") || mode.equals("patrol") || mode.equals("climb")) {
                    mode = "pullup";
                    p.putLong("Since", now);
                }
                p.putInt("TerrainSaves", p.getInt("TerrainSaves") + 1);
            }
        }
        p.putString("Mode", mode);
    }

    /**
     * Helicopters, flown with Superb Warfare's own controls: its collective is the forward key (power up) and the down key
     * (power down), with neither held the engine holds the climb or sink it has; the up key only toggles its hover mode
     * (046 to 048 held it every tick, so the mode flickered, the power never rose above nothing and the CI helicopters
     * never left their pads). The heading is turned here a few degrees a tick and the nose tilted to fly: dipped toward
     * the goal (more the further it is), level over it, raised to brake. It lifts off when an enemy comes, holds 22 blocks
     * over the ground (or the enemy), stands off 35 blocks from the enemy for its gunner, and with nothing to fight (or
     * when short of power or rockets) flies back over its pad and settles on it, where the pad's station charges it and
     * the crew load it from the depot. The first five seconds are a lift test, whose climb goes in the log.
     */
    private static void hover(Entity v, CompoundTag p, LivingEntity target) {
        long now = v.level().getGameTime();
        Vec3 pos = v.position();
        Vec3 home = Vec3.atBottomCenterOf(BlockPos.of(p.getLong("Home")));
        // (r113) down on its pad is down on its pad, whether or not it touches the ground this very tick: with its skids a tenth of a block up it was "not on it", and began its flight again, five seconds at full
        // collective; the capital's helicopters went up thirty blocks and settled, up and settled, all day with no enemy about
        boolean onPad = pos.subtract(home).horizontalDistance() < 4 && (v.onGround() || !p.contains("HeliStart") && target == null && Math.abs(pos.y - home.y) < 2.5
            || p.contains("HeliStart") && now - p.getLong("HeliStart") > 160 && Math.abs(pos.y - home.y) < 0.4);
        if (target == null && onPad && !p.contains("HeliStart")) {
            // parked on its pad with nothing to do: the collective held down until the engine stops (an idling rotor
            // drinks the battery), while the pad's station charges it
            Sbw.heliKeys(v, false, false, false, false, false, Sbw.power(v) > 0.0004F);
            Sbw.mouse(v, 0, 0);
            p.putString("Mode", "parked");
            p.remove("HeliFreed");
            return;
        }
        if (!p.contains("HeliStart")) {
            p.putLong("HeliStart", now);
            p.putDouble("HeliY0", pos.y);
        }
        if (Sbw.power(v) < 0.04F && now % 20 == 0) {
            Sbw.call(v, "setEngineStart", true);         // the starter: the engine spools up to idle by itself
        }
        long t = now - p.getLong("HeliStart");
        if (t < 100) {
            p.putString("Mode", "lift-test");
            Sbw.heliKeys(v, true, false, false, false, false, false);
            Sbw.mouse(v, 0, 0);
            v.setXRot(0F);
            return;
        }
        if (t == 100) {
            double climbed = pos.y - p.getDouble("HeliY0");
            LOG.info(String.format(java.util.Locale.ROOT, "HELI-LIFT {\"id\":\"%s\",\"climbed\":%.2f,\"power\":%.3f,\"vy\":%.2f}",
                BuiltInRegistries.ENTITY_TYPE.getKey(v.getType()).getPath(), climbed, Sbw.power(v), v.getDeltaMovement().y));
            p.putDouble("LiftClimbed", climbed);
        }
        double ground = groundAt(v, pos);
        if (pos.y - ground > 4) {
            p.putBoolean("TookOff", true);
        }
        if (now % 20 == 0) {
            // (r87) the rounds its crew fire (its hold's count going down; a reload only raises it), for the checks: the CI
            // logs showed where the helicopter flew but never whether it fought
            int have = Supply.rounds(v)[0];
            if (p.contains("RoundsLast") && have < p.getInt("RoundsLast")) {
                p.putInt("Spent", p.getInt("Spent") + p.getInt("RoundsLast") - have);
            }
            p.putInt("RoundsLast", have);
        }
        Vec3 goal;
        double altitude;
        Vec3 face;
        if (target != null) {
            Vec3 off = pos.subtract(target.position()).multiply(1, 0, 1);
            off = off.lengthSqr() < 1 ? Vec3.directionFromRotation(0, v.getYRot()).scale(-1) : off.normalize();
            // (r63) circling: the point it flies for runs 25 degrees ahead round the target (the way round set by the
            // helicopter's own id), so it strafes round the enemy with its nose on it instead of hanging still in the air
            double turn = Math.toRadians((v.getUUID().getLeastSignificantBits() & 1) == 0 ? 25 : -25);
            off = new Vec3(off.x * Math.cos(turn) - off.z * Math.sin(turn), 0, off.x * Math.sin(turn) + off.z * Math.cos(turn));
            goal = target.position().add(off.scale(35));
            // (r68) no higher than 96 over the ground, nor than the sky's top
            altitude = Math.min(Math.max(ground, target.getY()) + 22, Math.min(ground + 96, v.level().getMaxBuildHeight() - 8));
            face = target.position().subtract(pos);
            p.putString("Mode", "attack");
        } else {
            goal = home;
            boolean over = pos.subtract(home).horizontalDistance() < 3;
            altitude = over ? home.y : Math.max(ground, home.y) + 22;
            face = home.subtract(pos);
            p.putString("Mode", over ? "settle" : "return");
            if (onPad) {
                p.remove("HeliStart");          // down: the engine is shut off on the next tick
                if (p.getBoolean("TookOff")) {
                    // (r87) back on its pad after a flight: the check counts it as landed
                    p.putBoolean("Landed", true);
                    p.putInt("Landings", p.getInt("Landings") + 1);
                }
            }
        }
        // keep clear of the ground ahead too, except when settling onto the pad (the CI helicopter hovered twelve blocks
        // over its pad for two minutes, never landing)
        boolean settling = target == null && pos.subtract(home).horizontalDistance() < 3;
        if (!settling) {
            Vec3 ahead = pos.add(v.getDeltaMovement().multiply(20, 0, 20));
            altitude = Math.max(altitude, groundAt(v, ahead) + 12);
        }
        Vec3 flat = goal.subtract(pos).multiply(1, 0, 1);
        double dist = flat.length();
        // the collective: climb or sink at a rate set by the height still to go, gently in the last six blocks down
        double vy = v.getDeltaMovement().y;
        double wantVy = Mth.clamp((altitude - pos.y) * 0.06, pos.y - ground < 6 ? -0.1 : -0.25, 0.3);
        boolean up = vy < wantVy - 0.02, down = vy > wantVy + 0.04 && !v.onGround();
        // the heading, toward the enemy (or the pad), and the nose: dipped to fly toward the goal once high enough
        float err = Mth.wrapDegrees(yawTo(face.lengthSqr() < 1 ? flat : face) - v.getYRot());
        if (Math.abs(err) > 1F) {
            v.setYRot(v.getYRot() + Mth.clamp(err, -5F, 5F));
        }
        Vec3 heading = Vec3.directionFromRotation(0, v.getYRot());
        double along = v.getDeltaMovement().multiply(1, 0, 1).dot(heading);
        Vec3 toGoal = dist > 0.01 ? flat.scale(1 / dist) : heading;
        double wantSpeed = pos.y > ground + 6 && dist > 2 ? Math.min(0.9, dist * 0.04) * Math.max(0, toGoal.dot(heading)) : 0;
        // (r87) a tower or a hill in the way: it climbs over it first, never flying on into its side (the siege check's
        // AH-6 flew into the palace's towers and hung against them, at full collective, for two minutes)
        Vec3 hm = v.getDeltaMovement().multiply(1, 0, 1);
        Vec3 way = hm.lengthSqr() > 0.01 ? hm.normalize() : toGoal;
        int aheadTop = Math.max(groundAt(v, pos.add(way.scale(4))), Math.max(groundAt(v, pos.add(way.scale(8))), groundAt(v, pos.add(heading.scale(6)))));
        boolean walled = !settling && (v.horizontalCollision || pos.y < aheadTop + 2);
        if (walled) {
            altitude = Math.max(altitude, aheadTop + 6);
            wantVy = Mth.clamp((altitude - pos.y) * 0.06, -0.1, 0.3);
            up = vy < wantVy - 0.02;
            down = false;
            wantSpeed = v.horizontalCollision ? -0.15 : 0;
        }
        float pitch = (float) Mth.clamp((wantSpeed - along) * 30, -14, 16);
        // (r113) its guns and rockets look where its nose looks: flown level, twenty-two blocks over its enemy, every burst went over a god's head (the war of the seven: 0 of 100 from the air). Three seconds in
        // five, with a clear line, the nose is laid on him, and it hangs and slides on it instead of running at him
        boolean laid = false;
        if (target != null && !settling && !walled && pos.y > ground + 6 && Math.abs(err) < 25 && (now + (v.getId() & 63)) % 100 < 60) {
            Vec3 mark = target.getBoundingBox().getCenter().subtract(pos.add(0, v.getBbHeight() * 0.4, 0));
            double h = mark.horizontalDistance();
            if (h > 10 && h < 90 && (now % 5 != 0 && p.getBoolean("Laid") || lineOfFire(v, target))) {
                laid = true;
                pitch = (float) Mth.clamp(-Math.toDegrees(Math.atan2(mark.y, h)), -20, 50);
            }
        }
        p.putBoolean("Laid", laid);
        v.setXRot(pitch);
        Sbw.call(v, "setZRot", 0F);
        Sbw.heliKeys(v, up, false, false, false, false, down);
        Sbw.mouse(v, 0, 0);
        // (r67) held up at full collective and not rising at all (caught in a canopy or under a beam: the siege check's
        // AH-6 pressed up for five minutes at 0.8 over the ground): lifted clear. (r87) At any height, not only near the
        // ground: wanting to climb or to fly and going nowhere for two seconds (the siege check's AH-6 hung under the
        // palace's roofs and against its towers at 145 and 110 up for minutes), it is set in the nearest open air with the
        // sky over it, at most twenty times a flight
        boolean going = (up && vy < 0.05) || wantSpeed > 0.15;
        if (!settling && going && Math.abs(vy) < 0.02 && v.getDeltaMovement().horizontalDistance() < 0.1) {
            int stuck = p.getInt("HeliStuck") + 1;
            p.putInt("HeliStuck", stuck);
            p.putInt("StuckMax", Math.max(p.getInt("StuckMax"), stuck));
            if (stuck >= 40 && p.getInt("HeliFreed") < 20) {
                Vec3 open = openAir(v);
                if (open != null) {
                    v.setPos(open.x, open.y, open.z);
                    v.setDeltaMovement(Vec3.ZERO);
                }
                p.putInt("HeliFreed", p.getInt("HeliFreed") + 1);
                p.putInt("Freed", p.getInt("Freed") + 1);
                p.putInt("HeliStuck", 0);
                LOG.info("HELI-FREED {\"at\":\"{}\",\"to\":\"{}\",\"times\":{}}", BlockPos.containing(pos).toShortString(),
                    open == null ? "-" : BlockPos.containing(open).toShortString(), p.getInt("HeliFreed"));
            }
        } else {
            p.putInt("HeliStuck", 0);
        }
        // sideways drift (the goal off the nose while turning) is damped
        Vec3 m = v.getDeltaMovement();
        Vec3 side = new Vec3(-heading.z, 0, heading.x);
        double slip = m.dot(side);
        // (r63) sideways: damped, but when fighting the side speed is led toward the goal (the nose stays on the enemy, so
        // only a sideways run takes it round him); up to half a block a tick
        double wantSlip = target != null && pos.y > ground + 6 ? Mth.clamp(flat.dot(side) * 0.04, -0.5, 0.5) : 0;
        m = m.add(side.scale((wantSlip - slip) * 0.15));
        if (laid) {
            m = m.add(heading.scale((Mth.clamp(wantSpeed, -0.1, 0.3) - m.dot(heading)) * 0.35));
            GunLayer.strafe(v, p, target);
        }
        // (r63) the height held steady: the collective answers late, so the keys alone overshot and it bobbed three blocks up
        // and down every four seconds over its target (CI 190: 79.9 to 85.7 for a hold at 85); near the height wanted, the
        // climb or sink is eased a quarter of the way to the one wanted each tick, as a stability system would
        if (!settling && Math.abs(altitude - pos.y) < 6) {
            m = new Vec3(m.x, vy + (wantVy - vy) * 0.25, m.z);
        }
        v.setDeltaMovement(m);
        v.fallDistance = 0;
        if (now % 40 == 0) {
            LOG.info(String.format(java.util.Locale.ROOT, "HELI-TRACK {\"t\":%d,\"mode\":\"%s\",\"y\":%.1f,\"want\":%.1f,\"ground\":%.0f,\"dist\":%.1f,"
                    + "\"err\":%.0f,\"speed\":%.2f,\"vy\":%.2f,\"power\":%.3f,\"pitch\":%.0f,\"keys\":\"%s%s\",\"x\":%.1f,\"z\":%.1f,\"targetDist\":%.1f}",
                t, p.getString("Mode"), pos.y, altitude, ground, dist, err, v.getDeltaMovement().horizontalDistance(), v.getDeltaMovement().y,
                Sbw.power(v), pitch, up ? "U" : "", down ? "D" : "", pos.x, pos.z, target == null ? -1 : Math.sqrt(v.distanceToSqr(target))));
        }
    }

    private static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger("OROR Vehicles");

    /** The top of the ground at a column; a column of a chunk not loaded counts as the ground under the vehicle. */
    /** Within {@code reach} blocks of the vehicle and inside the world's height (an enemy over the sky is out of reach). */
    private static boolean inReach(Entity v, Entity t, double reach) {
        return t.level() == v.level() && t.distanceToSqr(v) < reach * reach
            && t.getY() > v.level().getMinBuildHeight() && t.getY() < v.level().getMaxBuildHeight() + 16 && !buried(t);
    }

    /**
     * (r68) More than twelve blocks under the ground over it (in a cave): no gun of a vehicle reaches it, and the siege
     * check's AH-6 hung over a zombie at -46, 130 blocks under it, at the siege's end. A building's roof is not that deep.
     */
    static boolean buried(Entity t) {
        if (!(t.level() instanceof ServerLevel sl)) {
            return false;
        }
        net.minecraft.world.level.chunk.LevelChunk c = sl.getChunkSource().getChunkNow(t.getBlockX() >> 4, t.getBlockZ() >> 4);
        return c != null && t.getY() < c.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, t.getBlockX() & 15, t.getBlockZ() & 15) - 12;
    }

    /**
     * (r87) The nearest place the vehicle fits with nothing over it: straight up first (a few blocks), then round it in
     * rings out to sixteen blocks, two blocks over the top of each column (and no lower than it is); null if none.
     */
    private static Vec3 openAir(Entity v) {
        Vec3 pos = v.position();
        net.minecraft.world.phys.AABB box = v.getBoundingBox();
        for (int r = 0; r <= 16; r += 4) {
            int steps = r == 0 ? 1 : 12;
            for (int i = 0; i < steps; i++) {
                double a = Math.PI * 2 * i / steps;
                Vec3 col = pos.add(Math.cos(a) * r, 0, Math.sin(a) * r);
                double y = Math.max(pos.y, groundAt(v, col) + 2);
                if (y > v.level().getMaxBuildHeight() - 6) {
                    continue;
                }
                Vec3 to = new Vec3(col.x, y, col.z);
                if (v.level().noCollision(v, box.move(to.subtract(pos)).inflate(0.5))) {
                    return to;
                }
            }
        }
        return null;
    }

    private static int groundAt(Entity v, Vec3 at) {
        int x = Mth.floor(at.x), z = Mth.floor(at.z);
        net.minecraft.world.level.chunk.LevelChunk chunk = v.level() instanceof ServerLevel sl ? sl.getChunkSource().getChunkNow(x >> 4, z >> 4) : null;
        if (chunk == null) {
            x = Mth.floor(v.getX());
            z = Mth.floor(v.getZ());
            chunk = v.level() instanceof ServerLevel sl ? sl.getChunkSource().getChunkNow(x >> 4, z >> 4) : null;
            if (chunk == null) {
                return v.level().getMinBuildHeight();
            }
        }
        return chunk.getHeight(Heightmap.Types.MOTION_BLOCKING, x & 15, z & 15) + 1;
    }

    /**
     * The turn (degrees off the present heading) toward the lowest ground over the next 80 blocks, of seven bearings out
     * to either side and behind; a straight course wins a tie.
     */
    private static float escapeBearing(Entity v) {
        float best = 0F;
        double bestScore = Double.MAX_VALUE;
        for (float off : new float[]{0F, -35F, 35F, -70F, 70F, -120F, 120F}) {
            Vec3 dir = Vec3.directionFromRotation(0, v.getYRot() + off);
            int high = Integer.MIN_VALUE;
            for (int d = 10; d <= 80; d += 10) {
                high = Math.max(high, groundAt(v, v.position().add(dir.scale(d))));
            }
            double score = high + Math.abs(off) * 0.08;
            if (score < bestScore) {
                bestScore = score;
                best = off;
            }
        }
        return best;
    }

    /**
     * The highest ground under the runway's extended centre line and 12 blocks to either side of it, from abreast of the
     * aircraft to 200 blocks on (short of the threshold): what a final leg flown along the line passes over.
     */
    private static int lineHigh(Entity v, Vec3 home, Vec3 f) {
        Vec3 side = new Vec3(-f.z, 0, f.x);
        double at = v.position().subtract(home).dot(f);
        int high = groundAt(v, v.position());
        for (double d = at; d <= Math.min(at + 200, -10); d += 20) {
            for (int s = -12; s <= 12; s += 12) {
                high = Math.max(high, groundAt(v, home.add(f.scale(d)).add(side.scale(s))));
            }
        }
        return high;
    }

    /** The highest ground within a wing's reach and a little more: eight bearings at 12 and 24 blocks. */
    private static int closeHigh(Entity v) {
        int high = groundAt(v, v.position());
        for (int b = 0; b < 8; b++) {
            Vec3 bearing = Vec3.directionFromRotation(0, b * 45F);
            high = Math.max(high, Math.max(groundAt(v, v.position().add(bearing.scale(12))), groundAt(v, v.position().add(bearing.scale(24)))));
        }
        return high;
    }

    /** The highest ground all round (thirty-two bearings out to 150 blocks), looked at once a second. */
    private static int areaHigh(Entity v, CompoundTag p) {
        long now = v.level().getGameTime();
        if (!p.contains("AreaHigh") || now - p.getLong("AreaAt") > 20) {
            int high = groundAt(v, v.position());
            // (059g) thirty-two bearings every fifteen blocks (sixteen every twenty-five missed the narrow hilltops the CI
            // aircraft struck on its way home: 39 to 59 blocks between two bearings 100 to 150 out)
            for (int b = 0; b < 32; b++) {
                Vec3 bearing = Vec3.directionFromRotation(0, b * 11.25F);
                for (int d = 15; d <= 150; d += 15) {
                    high = Math.max(high, groundAt(v, v.position().add(bearing.scale(d))));
                }
            }
            p.putInt("AreaHigh", high);
            p.putLong("AreaAt", now);
        }
        return p.getInt("AreaHigh");
    }

    /** Room to pull out of a run at the target: no ground beyond it (120 blocks on) higher than 25 above it. */
    private static boolean pullOutRoom(Entity v, LivingEntity target) {
        Vec3 dir = target.position().subtract(v.position()).multiply(1, 0, 1);
        if (dir.lengthSqr() < 1) {
            return true;
        }
        dir = dir.normalize();
        for (int d = 0; d <= 120; d += 15) {
            if (groundAt(v, target.position().add(dir.scale(d))) > target.getY() + 25) {
                return false;
            }
        }
        return true;
    }

    /** Cruising height: 45 above the post or the target, and 35 above the highest ground of the next 200 blocks ahead. */
    private static double cruise(Entity v, Vec3 home, LivingEntity target) {
        double base = Math.max(home.y, target == null ? home.y : target.getY());
        CompoundTag p = v.getPersistentData().getCompound(KEY);
        // the highest ground all round (eight bearings out to 160 blocks) and 200 blocks ahead, kept for two seconds:
        // a patrol circle or a turn at the enemy must not take it into a hillside
        long now = v.level().getGameTime();
        if (now - p.getLong("HighAt") > 40) {
            Vec3 dir = v.getDeltaMovement().multiply(1, 0, 1);
            dir = dir.lengthSqr() < 1.0E-4 ? Vec3.directionFromRotation(0, v.getYRot()) : dir.normalize();
            int high = groundAt(v, v.position());
            for (int d = 20; d <= 220; d += 20) {
                high = Math.max(high, groundAt(v, v.position().add(dir.scale(d))));
            }
            for (int b = 0; b < 16; b++) {
                Vec3 bearing = Vec3.directionFromRotation(0, b * 22.5F);
                for (int d = 25; d <= 175; d += 25) {
                    high = Math.max(high, groundAt(v, v.position().add(bearing.scale(d))));
                }
            }
            // the high ground is remembered for thirty seconds: a peak once seen keeps the patrol above it
            if (high >= p.getInt("High") || now - p.getLong("HighSince") > 600) {
                p.putInt("High", high);
                p.putLong("HighSince", now);
            }
            p.putLong("HighAt", now);
            v.getPersistentData().put(KEY, p);
        }
        return Math.max(base + CRUISE, p.getInt("High") + 50);
    }

    /** Toward a point at an altitude: yaw by the mouse's x, pitch from the altitude error by its y; minPitch < 0 forces a climb. */
    private static void steer(Entity v, Vec3 point, double altitude, boolean fullPower, float minPitch) {
        float wantPitch = (float) Mth.clamp(-(altitude - v.getY()) * 0.6, -22, 18);
        if (minPitch < 0) {
            wantPitch = Math.min(wantPitch, minPitch);
        }
        // a slow aircraft stalls: nose down to gather speed again (unless the ground is close below)
        double speed = v.getDeltaMovement().length();
        if (speed < 1.5 && !v.onGround() && v.getY() - groundAt(v, v.position()) > 20) {
            wantPitch = Math.max(wantPitch, speed < 0.8 ? 15 : 6);
        }
        aimNose(v, yawTo(point.subtract(v.position())), wantPitch, true);
    }

    /**
     * The landing glide: toward a point at a height, at most six degrees nose down (it dived at fourteen and flew into
     * the ground short of the runway), held level in the last eight blocks and flared nose up in the last three.
     */
    private static void steerSpeed(Entity v, Vec3 point, double altitude, boolean faster, boolean slower, double agl) {
        steerSpeed(v, point, altitude, faster, slower, agl, 6F);
    }

    private static void steerSpeed(Entity v, Vec3 point, double altitude, boolean faster, boolean slower, double agl, float dive) {
        steerSpeed(v, point, altitude, faster, slower, agl, dive, true);
    }

    private static void steerSpeed(Entity v, Vec3 point, double altitude, boolean faster, boolean slower, double agl, float dive, boolean bleed) {
        steerSpeed(v, point, altitude, faster, slower, agl, dive, bleed, bleed ? 0.7F : 0F);
    }

    /** bleed: too fast, hold the height (on the way home); on the glide the height comes first and only the power is cut. */
    private static void steerSpeed(Entity v, Vec3 point, double altitude, boolean faster, boolean slower, double agl, float dive, boolean bleed,
        float floor) {
        float wantPitch = (float) Mth.clamp(-(altitude - v.getY()) * 0.8, -12, dive);
        if (agl < 8) {
            wantPitch = Math.min(wantPitch, agl < 3 ? -4F : 1F);
        }
        // (051) the stall: on the way home and in to land the nose went up to 12 degrees whatever the speed, and at 0.5
        // to 1.2 blocks a tick the CI aircraft fell into hillsides four runs in five; slow, it climbs gently or not at all
        // and gathers speed nose down first (the flare near the ground aside)
        double sp = v.getDeltaMovement().length();
        if (!v.onGround() && agl > 8) {
            if (sp < 1.2) {
                wantPitch = Math.max(wantPitch, 3F);
            } else if (sp < 1.6) {
                wantPitch = Math.max(wantPitch, -3F);
            }
        }
        // (051) the power never let down below 0.7 on the way home (1.0 in a bank): the throttle answers slowly, and let
        // down to 0.37 in the descent onto the final leg it was still at 1.0 when 051's CI aircraft, slowed to 1.4 in
        // the next turn, sank into a hill. Not on the glide, where the power is the speed.
        if (floor > 0 && !v.onGround() && agl > 8) {
            float roll = Sbw.call(v, "getRoll") instanceof Number n ? Math.abs(n.floatValue()) : 0F;
            if (Sbw.power(v) < (roll > 20 ? Math.max(floor, 1.0F) : floor)) {
                faster = true;
                slower = false;
            }
        }
        if (slower && bleed) {
            // too fast: no dive (the descent home only gathered speed: 4 blocks a tick for 2.2 asked, and the CI aircraft
            // came over the runway 27 blocks up at three times its landing speed); the nose a little up to bleed it off
            wantPitch = Math.min(wantPitch, -1F);
        }
        float yawErr = Mth.wrapDegrees(yawTo(point.subtract(v.position())) - v.getYRot());
        // banked, Superb Warfare's aircraft turned well under a degree a tick at landing speeds (a circle 400 blocks
        // across: 049's CI aircraft flew round its initial point and never lined up with the runway); on the way home
        // and in to land, well clear of the ground (25 blocks), its heading is turned a degree and a half a tick more
        if (!v.onGround() && v.getY() - groundAt(v, v.position()) > 25) {
            v.setYRot(v.getYRot() + Mth.clamp(yawErr * 0.15F, -1.5F, 1.5F));
            yawErr = Mth.wrapDegrees(yawTo(point.subtract(v.position())) - v.getYRot());
        }
        float pitchErr = wantPitch - v.getXRot();
        Sbw.mouse(v, Mth.clamp(yawErr / 10.0, -2, 2), Mth.clamp(pitchErr / 3.0, -8, 8));
        boolean[] bank = bank(v, yawErr, agl);
        Sbw.keys(v, faster, slower, bank[0], bank[1], false, false);
    }

    /**
     * The roll keys for a turn: Superb Warfare's aircraft yaw at 0.3 degrees a tick with level wings and up to about
     * 2.5 banked, so with the heading more than twelve degrees off it banks (to 45 degrees at most; it rolls level
     * again by itself). Without it the CI aircraft circled its approach point 300 blocks out. Not near the ground.
     */
    private static boolean[] bank(Entity v, float yawErr, double agl) {
        float roll = Sbw.call(v, "getRoll") instanceof Number n ? n.floatValue() : 0F;
        // (050) the bank ran on past the key's release: 70 and 100 degrees over in a go-around nine blocks up, and the CI
        // aircraft fell out of the sky; past 50 degrees it is rolled back toward level, and low down it banks less
        // (059g, CI 43) rolled back past 42 (was 50) and banked to 35 at most (was 45): banked to 62 in its turn onto the
        // final leg, the CI aircraft sank thirty blocks and slowed to 1.7, and swung 120 blocks wide into the hills
        // (CI 44 to 58: held to 35 the landings took too long, one in five to three in five down in time; back to 45 and 50)
        // (CI 61) the roll rate, kept per tick (this is asked more than once a tick): the bank's own roll runs on past the key
        CompoundTag p = v.getPersistentData().getCompound(KEY);
        long now = v.level().getGameTime();
        if (p.getLong("RollAt") != now) {
            p.putFloat("RollRate", p.contains("LastRoll") ? roll - p.getFloat("LastRoll") : 0F);
            p.putFloat("LastRoll", roll);
            p.putLong("RollAt", now);
        }
        float ahead = roll + p.getFloat("RollRate") * 3F;
        // (CI 65) the limits judged by the roll three ticks on, not the roll now: the key let go at 45 (and back at 50), the
        // CI aircraft's bank ran on to 55 and 61 in a turn about after a go-around, it sank 18 blocks in the turn and
        // flew into a hillside
        if (!v.onGround() && (Math.abs(roll) > 50 || Math.abs(ahead) > 50 && Math.signum(ahead) == Math.signum(roll))) {
            return new boolean[]{roll > 0, roll < 0};
        }
        boolean turn = !v.onGround() && agl > 15 && Math.abs(yawErr) > 12 && Math.abs(ahead) < (agl > 40 ? 45 : 25);
        // (CI 61) the wings levelled when it has no turn to make (or is low): left alone, Superb Warfare's aircraft holds its
        // bank, and the CI aircraft flew its whole approach banked 13 to 30 degrees, slid 23 blocks off the runway's line
        // and flew into a hill beside the cleared ground. The key is let go as the roll three ticks on will be under 6
        if (!v.onGround() && !turn && Math.abs(roll) > 10 && (Math.abs(yawErr) <= 12 || agl <= 15)) {
            if (Math.signum(ahead) == Math.signum(roll) && Math.abs(ahead) > 6F) {
                return new boolean[]{roll > 0, roll < 0};
            }
        }
        return new boolean[]{turn && yawErr < 0, turn && yawErr > 0};
    }

    private static void aimNose(Entity v, float wantYaw, float wantPitch, boolean power) {
        float yawErr = Mth.wrapDegrees(wantYaw - v.getYRot());
        float pitchErr = wantPitch - v.getXRot();
        Sbw.mouse(v, Mth.clamp(yawErr / 10.0, -2, 2), Mth.clamp(pitchErr / 3.0, -8, 8));
        boolean[] bank = bank(v, yawErr, v.getY() - groundAt(v, v.position()));
        Sbw.keys(v, power, false, bank[0], bank[1], power, false);
    }

    private static float yawTo(Vec3 d) {
        return (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90F;
    }

    /** The flight and drive log: distance covered, time in the air, highest point above the runway. */
    private static void log(Entity v, CompoundTag p) {
        double moved = v.getDeltaMovement().horizontalDistance();
        if (moved > 0.01) {
            p.putDouble("Odometer", p.getDouble("Odometer") + moved);
        }
        if (!v.onGround()) {
            p.putInt("Airborne", p.getInt("Airborne") + 1);
            p.putDouble("MaxAlt", Math.max(p.getDouble("MaxAlt"), v.getY() - p.getDouble("RunwayY")));
        }
    }

    /** One line of JSON about a vehicle for the battle and flight reports. */
    public static String report(Entity v) {
        CompoundTag p = v.getPersistentData().getCompound(KEY);
        String id = BuiltInRegistries.ENTITY_TYPE.getKey(v.getType()).getPath();
        return String.format(java.util.Locale.ROOT,
            "{\"id\":\"%s\",\"engine\":\"%s\",\"alive\":%b,\"health\":%.2f,\"mode\":\"%s\",\"odometer\":%.1f,\"airborne\":%d,\"maxAlt\":%.1f,"
                + "\"tookOff\":%b,\"landed\":%b,\"runs\":%d,\"unsticks\":%d,\"goArounds\":%d,\"terrainSaves\":%d,\"crew\":%d,"
                + "\"power\":%.2f,\"energy\":%s,\"target\":%b,\"y\":%.1f,\"ground\":%d,\"vy\":%.2f,\"speed\":%.2f,\"pitch\":%.1f,"
                + "\"steerSign\":%d,\"steerFlips\":%d,\"noseBack\":%b,\"facingFlips\":%d,\"spent\":%d,\"stuckMax\":%d,\"freed\":%d,\"landings\":%d}",
            id, Sbw.engine(v), v.isAlive() && !Sbw.wreck(v), Sbw.health(v), p.getString("Mode"), p.getDouble("Odometer"), p.getInt("Airborne"),
            p.getDouble("MaxAlt"), p.getBoolean("TookOff"), p.getBoolean("Landed"), p.getInt("Runs"), p.getInt("Unsticks"), p.getInt("GoArounds"),
            p.getInt("TerrainSaves"), v.getPassengers().size(), Sbw.power(v), Sbw.call(v, "getEnergy"), p.hasUUID("Target"),
            v.getY(), groundAt(v, v.position()), v.getDeltaMovement().y, v.getDeltaMovement().length(), v.getXRot(),
            p.contains("SteerSign") ? p.getInt("SteerSign") : 1, p.getInt("SteerFlips"), p.getBoolean("NoseBack"), p.getInt("FacingFlips"),
            p.getInt("Spent"), p.getInt("StuckMax"), p.getInt("Freed"), p.getInt("Landings"));
    }

    /** Royal soldiers posted to a vehicle (OrorMotor in their data) bring it out and board it the first time they act. */
    public static void motorPool(EntityTickEvent.Post e) {
        if (e.getEntity() instanceof net.minecraft.world.entity.raid.Raider r && r.tickCount % 20 == 1 && r.level() instanceof ServerLevel sl) {
            // (r113) the illagers' fortress has its guns too
            FortArms.raider(r, sl);
            return;
        }
        if (!(e.getEntity() instanceof RoyalMob m) || m.level().isClientSide || m.tickCount % 20 != 1) {
            return;
        }
        CompoundTag d = m.getPersistentData();
        if (m.isNoAi() && !m.isPassenger() && m.getTags().contains(TurretCare.GUNNER)) {
            // (058) a gunner whose gun is gone has his own mind again
            m.setNoAi(false);
            m.removeTag(TurretCare.GUNNER);
        }
        if (!d.contains("OrorMotor") || m.isPassenger() || !(m.level() instanceof ServerLevel level)) {
            return;
        }
        String id = d.getString("OrorMotor");
        int seats = Math.max(1, d.getInt("OrorMotorSeats"));
        float yaw = d.contains("OrorMotorYaw") ? d.getFloat("OrorMotorYaw") : m.getYRot();
        boolean still = d.getBoolean("OrorMotorStill");
        // (058) at its post, not where the soldier stands by now: one who had stepped into his tower's ladder shaft
        // brought his turret out at the bottom of it (the user's "turrets fallen into tubes")
        Vec3 at = m.position();
        if (d.contains("OrorMotorAt")) {
            BlockPos post = BlockPos.of(d.getLong("OrorMotorAt"));
            if (level.isLoaded(post) && post.distSqr(m.blockPosition()) <= 48 * 48) {
                at = Vec3.atBottomCenterOf(post);
            }
        }
        if (still && !TurretCare.floor(level, BlockPos.containing(at))) {
            // nothing to stand it on yet (a hatch or a ladder under the post): he tries again
            return;
        }
        d.remove("OrorMotor");
        Entity v = deploy(level, at, yaw, id, seats - 1, null);
        if (v != null) {
            if (d.getBoolean(FortArms.DEPOT)) {
                d.remove(FortArms.DEPOT);
                FortArms.posted(level, m, v, id);
            }
            m.startRiding(v, true);
            if (still) {
                // a turret's gunner: the turret aims and fires at the target the crew is given; he needs no mind of his own
                for (Entity rider : v.getPassengers()) {
                    if (rider instanceof net.minecraft.world.entity.Mob gunner) {
                        gunner.setNoAi(true);
                        gunner.addTag(TurretCare.GUNNER);
                    }
                }
            }
            // the soldier who brought it drives; the others ride behind
            if (v.getPassengers().size() > 1 && v.getFirstPassenger() != m) {
                List<Entity> others = List.copyOf(v.getPassengers());
                for (Entity o : others) {
                    o.stopRiding();
                }
                m.startRiding(v, true);
                for (Entity o : others) {
                    if (o != m) {
                        o.startRiding(v, true);
                    }
                }
            }
        }
    }

    /** Crewed vehicles near a point, for reports. */
    public static List<Entity> near(ServerLevel level, Vec3 at, double r) {
        return level.getEntities((Entity) null, new AABB(at, at).inflate(r), x -> x.getTags().contains(CREWED));
    }

    static EntityType<?> type(String id) {
        return BuiltInRegistries.ENTITY_TYPE.get(Sbw.id(id));
    }
}
