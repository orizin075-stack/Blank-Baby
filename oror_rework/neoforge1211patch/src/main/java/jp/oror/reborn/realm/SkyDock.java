package jp.oror.reborn.realm;

import java.util.List;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.sky.ShipPlan;
import jp.oror.reborn.sky.SkyFleet;
import jp.oror.reborn.sky.SkyShip;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * (r116, the user: "飛行戦艦とかも作って欲しいな", "どういうもの作って動かすかも調整お願い") A kingdom's sky battleship from its keel up. First they build a dock before the walls; in it they lay the ship down, block after block as they lay
 * their houses, with the plates and the alloy of their own workshop; when the last block is on her she is a ship, and rises. She keeps her watch by day and lies in the dock else (SkyShip). If she is lost they lay down
 * another, after a while.
 */
public final class SkyDock {
    static final String DOCK = "skydock", SHIP = "skyship";
    /** So long after one is lost (or a try at finding ground) they begin again. */
    private static final long AGAIN = 36000;

    private SkyDock() {
    }

    /** Whether a place of that size has one. */
    static boolean grown(Realm r) {
        return (r.stage() >= 5 || r.dark && r.stage() >= 4) && r.has("forge") && r.has("store") && Sbw.present() && ShipPlan.has(Style.of(r).id());
    }

    static boolean wantsDock(Realm r, long now) {
        return grown(r) && !Land.keepGround(r) && !r.has(DOCK) && now >= r.nextDock && r.dockTries < 10;      // (the castle first: till it stands the ground before the gates is kept for it)
    }

    /** The dock stands empty, and there is what a ship is made of. (The town's own works come first: a dark capital laid its ship down before them, and for the days that took it could not call itself a kingdom.) */
    static boolean wantsShip(Realm r, long now) {
        return grown(r) && r.next >= Realm.KINGDOM && r.has(DOCK) && !r.afloat && now >= r.nextShip && r.store >= (Realms.hurry ? 0 : 700);
    }

    static Lot place(ServerLevel l, Realm r, Plan p, int miss) {
        // (seen: a town of the ice between its castle, a river and crags had none within sixty-four blocks of the wall) from the fifth look on farther out
        return Land.find(l, r, DOCK, p, r.half + 14 + Math.min(p.w, p.d) / 2, r.half + 64 + 16 * Mth.clamp(miss - 3, 0, 4), 6 + 3 * Math.min(miss, 4));
    }

    static Lot dock(Realm r) {
        for (Lot o : r.lots) {
            if (o.done && o.plan.equals(DOCK)) {
                return o;
            }
        }
        return null;
    }

    /** Where she is laid down: on the trestles of the dock, turned as it is. */
    static Lot slip(ServerLevel l, Realm r) {
        Lot d = dock(r);
        Plan p = Plan.of(l, r, DOCK), s = Plan.of(l, r, SHIP);
        ShipPlan q = ShipPlan.of(Style.of(r).id());
        if (d == null || p == null || s == null || q == null || !Rampart.fits(p, d)) {
            return null;
        }
        BlockPos a = p.at(new Plan.Part(q.dock[0], q.dock[1], q.dock[2], null, null), d.turn, d.x, d.y, d.z);
        BlockPos b = p.at(new Plan.Part(q.dock[0] + s.w - 1, q.dock[1], q.dock[2] + s.d - 1, null, null), d.turn, d.x, d.y, d.z);
        Lot o = new Lot();
        o.plan = SHIP;
        o.turn = d.turn;
        o.w = s.width(d.turn);
        o.d = s.depth(d.turn);
        o.h = s.h;
        o.x = Math.min(a.getX(), b.getX());
        o.y = a.getY();
        o.z = Math.min(a.getZ(), b.getZ());
        o.dye = -1;
        return o;
    }

    /** What goes into her: from the workshop's chests what they have made, else more out of the store. */
    static void pay(ServerLevel l, Realm r) {
        boolean parts = !Realms.hurry && Workshop.parts(l, r, false) && Workshop.parts(l, r, true);
        r.store -= Realms.hurry ? 0 : parts ? 50 : 300;
        Realms.tell(l, r, parts ? "船渠で飛行戦艦の建造が始まりました（機械工房の鉄板と合金を使います）" : "船渠で飛行戦艦の建造が始まりました", false);
        Realms.LOG.info("REALM-SHIP-LAID {\"place\":\"{}\",\"style\":\"{}\",\"parts\":{},\"sky\":{},\"land\":{}}", Realms.name(l, r), Style.of(r).id(), parts, (int) r.sky, (int) r.ground);
    }

    /** The last block is on her: what was blocks is a ship. */
    static void launch(ServerLevel l, Realm r, Lot lot, long now) {
        String style = Style.of(r).id();
        Plan p = Plan.of(l, r, SHIP);
        ShipPlan q = ShipPlan.of(style);
        r.nextShip = now + (Realms.hurry ? 200 : AGAIN);
        if (p == null || q == null) {
            return;
        }
        int gone = 0;
        for (int i = p.parts.size() - 1; i >= 0; i--) {
            Plan.Part a = p.parts.get(i);
            BlockPos at = p.at(a, lot.turn, lot.x, lot.y, lot.z);
            BlockState s = l.getBlockState(at);
            if (!s.isAir() && s.is(a.state().getBlock())) {
                l.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS);
                gone++;
            }
        }
        double mx = q.mid.x, mz = q.mid.z;
        Vec3 at = switch (lot.turn & 3) {
            case 1 -> new Vec3(lot.x + p.d - mz, lot.y + q.mid.y, lot.z + mx);
            case 2 -> new Vec3(lot.x + p.w - mx, lot.y + q.mid.y, lot.z + p.d - mz);
            case 3 -> new Vec3(lot.x + mz, lot.y + q.mid.y, lot.z + p.w - mx);
            default -> new Vec3(lot.x + mx, lot.y + q.mid.y, lot.z + mz);
        };
        SkyShip s = SkyFleet.launch(l, style, at, 90F * (lot.turn & 3), r.center, r.id);
        if (s == null) {
            return;
        }
        s.berth(at, 90F * (lot.turn & 3), r.half + 60);
        s.maiden();
        r.afloat = true;
        r.launched++;
        l.playSound(null, lot.middle(), SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 4F, 0.6F);
        l.sendParticles(ParticleTypes.CLOUD, at.x, lot.y + 2, at.z, 200, 8, 1.5, 8, 0.05);
        Realms.tell(l, r, "船渠で飛行戦艦が組み上がりました。まもなく綱を解いて浮上します", true);
        Realms.LOG.info("REALM-SHIP {\"place\":\"{}\",\"style\":\"{}\",\"at\":\"{}\",\"turn\":{},\"blocks\":{},\"of\":{},\"crew\":{},\"nth\":{}}", Realms.name(l, r), style, BlockPos.containing(at).toShortString(), lot.turn, gone, p.parts.size(), s.getPassengers().size(), r.launched);
    }

    /** (SkyShip) The ropes are cast off: for the first time she rises, and those who built her look on. */
    public static void rises(ServerLevel l, UUID realm, BlockPos at) {
        for (Realm r : Realms.get(l).all) {
            if (r.id.equals(realm)) {
                Realms.tell(l, r, "飛行戦艦が浮上します！", true);
                l.playSound(null, at, SoundEvents.BELL_RESONATE, SoundSource.BLOCKS, 6F, 0.8F);
                var whistle = net.minecraft.core.registries.BuiltInRegistries.SOUND_EVENT.getOptional(net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("create", "whistle_low"));
                l.playSound(null, at, whistle.orElse(SoundEvents.RAID_HORN.value()), SoundSource.BLOCKS, 5F, 0.8F);
                for (net.minecraft.world.entity.Mob m : Realms.get(l).people(l, r)) {
                    if (m.distanceToSqr(Vec3.atCenterOf(at)) < 70 * 70) {
                        l.sendParticles(r.dark ? ParticleTypes.CRIT : ParticleTypes.HAPPY_VILLAGER, m.getX(), m.getY(1.1), m.getZ(), 6, .4, .4, .4, 0);
                        m.getLookControl().setLookAt(Vec3.atCenterOf(at));
                    }
                }
                Realms.LOG.info("REALM-SHIP-RISES {\"place\":\"{}\",\"at\":\"{}\"}", Realms.name(l, r), at.toShortString());
            }
        }
    }

    /** (SkyFleet) She is lost. */
    public static void lost(ServerLevel l, UUID realm) {
        for (Realm r : Realms.get(l).all) {
            if (r.id.equals(realm)) {
                r.afloat = false;
                r.nextShip = l.getGameTime() + AGAIN;
                Realms.get(l).setDirty();
                Realms.tell(l, r, "飛行戦艦が落とされました。いずれ次の船を造りはじめます", false);
            }
        }
    }

    /** Now and then: is she still there? (removed by a command, fallen out of the world) */
    static void second(ServerLevel l, Realm r, long now) {
        if (!r.afloat || now % 200 >= 20) {
            return;
        }
        if (jp.oror.reborn.sky.SkyRaid.away(l, r.id)) {                   // (r117: out plundering)
            r.unseen = 0;
            return;
        }
        Lot d = dock(r);
        if (d == null || !l.isPositionEntityTicking(d.middle()) || !l.isPositionEntityTicking(r.center)) {
            return;
        }
        boolean there = !l.getEntitiesOfClass(SkyShip.class, new AABB(r.center).inflate(300, 300, 300), s -> r.id.equals(s.realm())).isEmpty();
        r.unseen = there ? 0 : r.unseen + 1;
        if (r.unseen > 40) {                                            // (seven minutes)
            r.unseen = 0;
            r.afloat = false;
            r.nextShip = now + AGAIN / 3;
            Realms.LOG.info("REALM-SHIP-MISSED {\"place\":\"{}\"}", Realms.name(l, r));
        }
    }

    static List<SkyShip> ships(ServerLevel l, Realm r) {
        return l.getEntitiesOfClass(SkyShip.class, new AABB(r.center).inflate(300, 300, 300), s -> r.id.equals(s.realm()));
    }
}
