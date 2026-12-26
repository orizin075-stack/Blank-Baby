package jp.oror.reborn.realm;

import java.util.List;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * (r114, the user: "もうちょい配置と種類考えようか お城はガッチガチに防御固めときたい") The mortars in a castle's courts: what stands behind a wall and throws over it. The great guns that stood there before had the wall before their barrels. The mortar is Superb
 * Warfare's own, and so is its shell; whither it is thrown is reckoned here, high over the roofs and down where the enemy will be when it comes. The shells break no blocks, and none is thrown where one of their own stands near, nor into the castle itself.
 */
final class Mortars {
    private static final String TAG = "oror_castle_mortar";
    private static final double FALL = 0.13;                            // (its shell's own weight: MortarShellEntity)
    private static final int NEAR = 24, FAR = 110, REST = 90;

    private Mortars() {
    }

    /** Set up where none stands. */
    static void bring(CastleWar.Castle c) {
        if (!Sbw.has("mortar")) {
            return;
        }
        EntityType<?> t = BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("superbwarfare", "mortar"));
        for (BlockPos p : c.mortars) {
            if (!c.l.isPositionEntityTicking(p) || !c.l.getEntitiesOfClass(Entity.class, new AABB(p).inflate(2), x -> x.getTags().contains(TAG)).isEmpty() || !jp.oror.reborn.vehicle.TurretCare.bears(c.l, p)) {
                continue;
            }
            Entity m = t.create(c.l);
            if (m != null) {
                m.moveTo(p.getX() + .5, p.getY(), p.getZ() + .5, c.out.toYRot(), 0);
                m.addTag(TAG);
                m.getPersistentData().putUUID(Realms.KEY, c.r.id);
                c.l.addFreshEntity(m);
            }
        }
    }

    static void tick(CastleWar.Castle c, long now) {
        // (r114, in the logs of the dragons: the last of four sat down behind a tower for two minutes at its full strength; the guns shoot at what they see, the mortars only in a siege) In peace too they throw at what is great and has settled
        if (now % (c.war ? 10 : 40) != 0 || c.mortars.length == 0) {
            return;
        }
        List<LivingEntity> foes = null;
        for (int i = 0; i < c.mortars.length; i++) {
            if (now < c.lobNext[i]) {
                continue;
            }
            c.lobNext[i] = now + 40;
            BlockPos p = c.mortars[i];
            Mob crew = c.men.stream().filter(m -> m.isAlive() && m.distanceToSqr(Vec3.atCenterOf(p)) < 12).findFirst().orElse(null);
            if (crew == null || c.l.getHeight(Heightmap.Types.MOTION_BLOCKING, p.getX(), p.getZ()) > p.getY() + 2) {
                continue;
            }
            Entity tube = c.l.getEntitiesOfClass(Entity.class, new AABB(p).inflate(2), x -> x.getTags().contains(TAG)).stream().findFirst().orElse(null);
            if (tube == null) {
                continue;
            }
            if (foes == null) {
                foes = c.l.getEntitiesOfClass(LivingEntity.class, c.all.inflate(NEAR + 56, 30, NEAR + 56), x -> (c.war || settled(x)) && CastleWar.foe(c, x) && grounded(c, x));
            }
            LivingEntity best = null;
            double most = 0;
            for (LivingEntity x : foes) {
                double d = Math.hypot(x.getX() - p.getX(), x.getZ() - p.getZ());
                if (d < NEAR || d > FAR || inside(c, x) && !settled(x) || friendly(c, x)) {
                    continue;
                }
                double worth = 1 + crowd(foes, x) - d * 0.01;               // (where they stand closest)
                if (worth > most) {
                    most = worth;
                    best = x;
                }
            }
            if (best != null && lob(c, crew, tube, p, best)) {
                c.lobNext[i] = now + REST + c.l.random.nextInt(40);
            }
        }
    }

    /** Something great that has come down and stays. */
    private static boolean settled(LivingEntity x) {
        return x.getMaxHealth() >= 150 && x.getBbWidth() > 1.5F && x.getDeltaMovement().horizontalDistanceSqr() < 0.02;
    }

    private static boolean grounded(CastleWar.Castle c, LivingEntity x) {
        int top = c.l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x.getBlockX(), x.getBlockZ());
        return Math.abs(x.getY() - top) < 4;                            // (not in the air, and with nothing over him)
    }

    private static boolean inside(CastleWar.Castle c, LivingEntity x) {
        return c.all.inflate(-6, 0, -6).contains(x.position());
    }

    private static boolean friendly(CastleWar.Castle c, LivingEntity x) {
        return !c.l.getEntitiesOfClass(LivingEntity.class, x.getBoundingBox().inflate(8, 6, 8), q -> q != x && q.isAlive() && !(q instanceof net.minecraft.world.entity.animal.Animal) && !CastleWar.foe(c, q) && !(q instanceof net.minecraft.world.entity.monster.Enemy)).isEmpty();
    }

    private static int crowd(List<LivingEntity> foes, LivingEntity x) {
        int n = 0;
        for (LivingEntity q : foes) {
            n += q.distanceToSqr(x) < 36 ? 1 : 0;
        }
        return n;
    }

    private static boolean lob(CastleWar.Castle c, Mob crew, Entity tube, BlockPos p, LivingEntity mark) {
        EntityType<?> t = BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.fromNamespaceAndPath("superbwarfare", "mortar_shell")).orElse(null);
        if (t == null || !(t.create(c.l) instanceof Projectile s)) {
            return false;
        }
        Vec3 from = Vec3.atBottomCenterOf(p).add(0, 1.8, 0);
        double high = Math.max(34, mark.getY() - from.y + 26), up = Math.sqrt(2 * FALL * high), dy = mark.getY() - from.y, time = (up + Math.sqrt(Math.max(0, up * up - 2 * FALL * dy))) / FALL;
        Vec3 run = mark.getDeltaMovement().multiply(1, 0, 1).scale(time);
        if (run.length() > 10) {
            run = run.normalize().scale(10);
        }
        Vec3 to = mark.position().add(run).add((c.l.random.nextDouble() - .5) * 3, 0, (c.l.random.nextDouble() - .5) * 3);
        s.setPos(from.x, from.y, from.z);
        s.setOwner(crew);
        Sbw.call(s, "setDamage", 30F);
        Sbw.call(s, "setExplosionDamage", 45F);
        Sbw.call(s, "setExplosionRadius", 5F);
        Sbw.call(s, "setExplosionDestroy", false);
        s.setDeltaMovement((to.x - from.x) / time, up, (to.z - from.z) / time);
        if (!c.l.addFreshEntity(s)) {
            return false;
        }
        Sbw.call(tube, "look", to);
        crew.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
        SoundEvent bang = BuiltInRegistries.SOUND_EVENT.getOptional(ResourceLocation.fromNamespaceAndPath("superbwarfare", "mortar_fire")).orElse(SoundEvents.GENERIC_EXPLODE.value());
        c.l.playSound(null, p, bang, c.r.dark ? SoundSource.HOSTILE : SoundSource.NEUTRAL, 3F, 1F);
        c.l.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, from.x, from.y, from.z, 6, .1, .2, .1, .02);
        c.lobbed++;
        return true;
    }
}
