package jp.oror.reborn.vehicle;

import java.util.List;
import jp.oror.reborn.king.RebelPact;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalSovereign;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "きちんと銃や砲台なんかも設置してね") The guns of the two forts. A soldier the template posts to a gun
 * (OrorMotor in his data, as the capital's garrison) brings it out where he stands, facing as he faces, and mans it: the
 * villagers' fort by the kingdom's guards (RoyalPilots.motorPool), the illagers' fortress by its pillagers, who fire on the
 * kingdom's people and on players (not on the rebels' friends) within {@value #REACH} blocks. A depot of the gun's rounds
 * is set beside it. An illager with OrorFortArm in his data gets a machine gun, a launcher or a rifle to keep.
 */
public final class FortArms {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Vehicles");
    static final String SIDE = "Illagers", ARM = "OrorFortArm", DEPOT = "OrorFortDepot";
    static final double REACH = 72;
    private static final List<String> MACHINE = List.of("superbwarfare:m_60", "superbwarfare:rpk", "superbwarfare:ak_47");
    private static final List<String> ROCKET = List.of("superbwarfare:rpg", "superbwarfare:m_79", "superbwarfare:m_60");
    private static final List<String> RIFLE = List.of("superbwarfare:sks", "superbwarfare:m_4", "superbwarfare:ak_47");
    public static int guns, arms;

    private FortArms() {
    }

    /** Whom a gun's crew takes for its enemy. */
    static boolean foe(CompoundTag p, LivingEntity l) {
        if (!p.getBoolean(SIDE)) {
            return RoyalSovereign.hostile(l);
        }
        if (l instanceof Player q) {
            return !q.isCreative() && !q.isSpectator() && !RebelPact.friend(q);
        }
        return RoyalMob.civilian(l);
    }

    /** RoyalPilots.motorPool: a raider's first act at his post in the fortress. */
    static void raider(Raider m, ServerLevel level) {
        CompoundTag d = m.getPersistentData();
        if (m.isNoAi() && !m.isPassenger() && m.getTags().contains(TurretCare.GUNNER)) {
            m.setNoAi(false);
            m.removeTag(TurretCare.GUNNER);
        }
        if (d.contains(ARM)) {
            String kind = d.getString(ARM);
            d.remove(ARM);
            Item gun = Sbw.present() ? SiegeGunners.first(kind.equals("rocket") ? ROCKET : kind.equals("rifle") ? RIFLE : MACHINE) : null;
            if (gun != null) {
                m.addTag("OrorHostileGun");
                m.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(gun));
                m.setDropChance(EquipmentSlot.MAINHAND, 0.05F);
                arms++;
            }
        }
        if (!d.contains("OrorMotor") || m.isPassenger()) {
            return;
        }
        BlockPos at = m.blockPosition();
        if (!TurretCare.floor(level, at)) {
            return;
        }
        String id = d.getString("OrorMotor");
        float yaw = d.contains("OrorMotorYaw") ? d.getFloat("OrorMotorYaw") : m.getYRot();
        d.remove("OrorMotor");
        Entity v = RoyalPilots.deploy(level, Vec3.atBottomCenterOf(at), yaw, id, 0, null);
        if (v == null) {
            return;
        }
        CompoundTag p = v.getPersistentData().getCompound(RoyalPilots.KEY);
        p.putBoolean(SIDE, true);
        v.getPersistentData().put(RoyalPilots.KEY, p);
        man(m, v);
        posted(level, m, v, id);
    }

    /** At the gun: he sits there with no mind of his own, the gun turns and fires for him. */
    static void man(Raider m, Entity v) {
        if (m.startRiding(v, true)) {
            m.setNoAi(true);
            m.addTag(TurretCare.GUNNER);
        }
    }

    /** A fort's gun brought out: never taken for a leftover of an old capital, and its rounds beside it. */
    static void posted(ServerLevel level, LivingEntity m, Entity v, String id) {
        CompoundTag p = v.getPersistentData().getCompound(RoyalPilots.KEY);
        p.putInt("Rev", 1_000_000);
        v.getPersistentData().put(RoyalPilots.KEY, p);
        guns++;
        BlockPos c = v.blockPosition();
        String where = "none";
        search:
        for (int r = 2; r <= 5; r++) {
            for (BlockPos q : BlockPos.betweenClosed(c.offset(-r, -1, -r), c.offset(r, 0, r))) {
                if (Math.max(Math.abs(q.getX() - c.getX()), Math.abs(q.getZ() - c.getZ())) == r && level.getBlockState(q).isAir() && level.getBlockState(q.above()).isAir()
                    && level.getBlockState(q.below()).isCollisionShapeFullBlock(level, q.below())
                    && !v.getBoundingBox().inflate(0.3).intersects(new net.minecraft.world.phys.AABB(q))) {
                    where = q.toShortString();
                    Supply.placeDepot(level, q.immutable(), id);
                    break search;
                }
            }
        }
        if (RoyalPilots.ANTI_AIR.contains(id) && !Supply.charger(level, v)) {
            // (r114) the close-in gun turns and loads by power: its plant beside it (a station, a hopper, a chest of coal), else it stands still when its battery is empty
            plant:
            for (int r = 2; r <= 6; r++) {
                for (BlockPos q : BlockPos.betweenClosed(c.offset(-r, -1, -r), c.offset(r, 0, r))) {
                    if (Math.max(Math.abs(q.getX() - c.getX()), Math.abs(q.getZ() - c.getZ())) == r && level.getBlockState(q).isAir() && level.getBlockState(q.above()).isAir() && level.getBlockState(q.above(2)).isAir()
                        && level.getBlockState(q.above(3)).isAir() && level.getBlockState(q.below()).isCollisionShapeFullBlock(level, q.below())
                        && !v.getBoundingBox().inflate(0.6).intersects(new net.minecraft.world.phys.AABB(q).expandTowards(0, 2, 0))) {
                        Supply.placeStation(level, q.immutable(), 2_000_000, 64);
                        break plant;
                    }
                }
            }
        }
        LOG.info("FORT-GUN {\"gun\":\"{}\",\"at\":\"{}\",\"crew\":\"{}\",\"depot\":\"{}\"}", id, c.toShortString(), BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).getPath(), where);
    }

    /** TurretCare: an empty gun of the fortress takes the nearest pillager about; none is sent for. */
    static void recrew(ServerLevel level, Entity v, CompoundTag p) {
        if (!v.getPassengers().isEmpty()) {
            p.remove("Unmanned");
            return;
        }
        Raider pick = null;
        double best = 24 * 24;
        for (net.minecraft.world.entity.monster.Pillager m : level.getEntitiesOfClass(net.minecraft.world.entity.monster.Pillager.class, v.getBoundingBox().inflate(24, 8, 24),
            x -> x.isAlive() && !x.isPassenger() && !x.isNoAi() && !x.getPersistentData().contains("OrorMotor"))) {
            double d = m.distanceToSqr(v);
            if (d < best) {
                best = d;
                pick = m;
            }
        }
        if (pick != null) {
            man(pick, v);
        }
    }
}
