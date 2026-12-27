package jp.oror.reborn.sky;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import jp.oror.reborn.mixin.ProjectileHitAccess;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/**
 * (r117, the user: "バリアも") What stands round a ship, or over a castle that is come against from the air, and takes the blows before the hull does. It is not seen while nothing touches it; where a shot meets it panes of
 * light spread and go out. What flies in from without bursts on it; what is fired within it, and whoever walks, passes. When it can bear no more it breaks like glass and is gone a while.
 * Its form is a box with round shoulders: |x/a|^4 + |y/b|^4 + |z/c|^4 = 1, in the measure of what it guards.
 */
public final class Ward {
    /** Whom it guards: how what is told from its middle lies in the world, and what every client is told of it. */
    public interface Bearer {
        Vec3 out(Vec3 on);

        Vec3 in(Vec3 at);

        /** How much of it is left, 0 to 1; where it was struck last, in its own measure. */
        void tellWard(float left);

        void tellStruck(Vector3f at);

        Entity self();

        Ward ward();

        /** What a shot that meets it strikes. */
        Entity skin(Vec3 at);
    }

    /** (client) One blow, or the breaking or the rising of it. */
    public record Blow(Vec3 at, long born, int kind, int seed) {
    }

    public static final int HIT = 0, BREAK = 1, RISE = 2;
    private final Bearer of;
    /** Its half axes and its middle, in the bearer's measure. */
    public double a = 10, b = 10, c = 10;
    public Vec3 mid = Vec3.ZERO;
    public int colour = 0x7FD0FF;
    private float most = 1, left;
    /** Ticks till it stands again; how long nothing has touched it; for how long it looks closely who shoots. */
    private int away, quiet = 1000, rest = 400;
    int watch;
    /** For the checks: blows it took, shots that burst on it, how often it broke. */
    public int took, burst, broke;
    public final List<Blow> blows = new ArrayList<>();
    private float seen = -1;

    Ward(Bearer of) {
        this.of = of;
    }

    void shape(double w, double h, double d, Vec3 mid, float most, int rest, int colour) {
        this.a = w;
        this.b = h;
        this.c = d;
        this.mid = mid;
        boolean fresh = this.most <= 1;
        this.most = most;
        this.rest = rest;
        this.colour = colour;
        if (fresh) {
            this.left = most;
        }
    }

    public boolean stands() {
        return this.left > 0;
    }

    public float part() {
        return this.left / this.most;
    }

    public float left() {
        return this.left;
    }

    // ------------------------------------------------------------------------------------- its form
    private static double four(double v) {
        return v * v * v * v;
    }

    private double how(Vec3 on) {
        return four((on.x - mid.x) / a) + four((on.y - mid.y) / b) + four((on.z - mid.z) / c);
    }

    boolean within(Vec3 on) {
        return how(on) <= 1;
    }

    /** Where a line from its middle toward there leaves it. */
    public Vec3 on(Vec3 toward) {
        Vec3 d = toward.subtract(mid);
        double k = how(toward);
        return k < 1.0E-9 ? mid.add(0, b, 0) : mid.add(d.scale(Math.pow(k, -0.25)));
    }

    /** Straight out from it there. */
    public Vec3 normal(Vec3 on) {
        double x = (on.x - mid.x) / a, y = (on.y - mid.y) / b, z = (on.z - mid.z) / c;
        return new Vec3(x * x * x / a, y * y * y / b, z * z * z / c).normalize();
    }

    // ------------------------------------------------------------------------------------- the server's
    /** Takes a blow; false: it is not there, and the hull has it. from: where it came from, in the bearer's measure (null: anywhere). */
    boolean takes(ServerLevel l, float n, Vec3 from) {
        if (this.left <= 0) {
            return false;
        }
        this.quiet = 0;
        this.watch = 200;
        this.took++;
        Vec3 at = on(from == null || how(from) < 1.0E-9 ? mid.add(l.random.nextGaussian(), .4, l.random.nextGaussian()) : from);
        this.left -= n;
        Entity e = of.self();
        Vec3 w = of.out(at);
        if (this.left <= 0) {
            this.left = 0;
            this.away = this.rest;
            this.broke++;
            l.playSound(null, w.x, w.y, w.z, SoundEvents.GLASS_BREAK, SoundSource.NEUTRAL, 9F, 0.5F);
            l.playSound(null, w.x, w.y, w.z, SoundEvents.BEACON_DEACTIVATE, SoundSource.NEUTRAL, 9F, 0.7F);
            ShipPlan.LOG.info("WARD-BROKEN {\"of\":\"{}\",\"at\":\"{}\",\"took\":{},\"burst\":{}}", e.getType().toShortString(), e.blockPosition().toShortString(), took, burst);
        } else if (l.getGameTime() % 2 == 0) {
            l.playSound(null, w.x, w.y, w.z, SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.NEUTRAL, 4F, 0.6F + l.random.nextFloat() * 0.3F);
        }
        of.tellWard(part());
        of.tellStruck(new Vector3f((float) at.x, (float) at.y, (float) at.z));
        return true;
    }

    /** Once a tick. */
    void tick(ServerLevel l, Predicate<Projectile> foreign) {
        if (this.away > 0) {
            if (--this.away == 0) {
                this.left = this.most * .3F;
                this.quiet = 60;
                of.tellWard(part());
                Vec3 w = of.self().position();
                l.playSound(null, w.x, w.y, w.z, SoundEvents.BEACON_ACTIVATE, SoundSource.NEUTRAL, 6F, 1.2F);
            }
            return;
        }
        if (++this.quiet > 100 && this.left < this.most) {
            this.left = Math.min(this.most, this.left + this.most / 700F);
            if (l.getGameTime() % 10 == 0 || this.left >= this.most) {
                of.tellWard(part());
            }
        }
        if (this.left <= 0 || --this.watch < 0 && l.getGameTime() % 8 != 0) {
            return;
        }
        Entity e = of.self();
        double r = Math.sqrt(a * a + c * c);
        Vec3 m = of.out(mid);
        for (Projectile q : l.getEntitiesOfClass(Projectile.class, new AABB(m, m).inflate(r + 6, b + 6, r + 6), foreign)) {
            Vec3 p0 = new Vec3(q.xo, q.yo, q.zo), p1 = q.position().add(q.getDeltaMovement());
            Vec3 i0 = of.in(p0), i1 = of.in(p1);
            if (within(i0)) {                                            // (fired within it)
                continue;
            }
            this.watch = Math.max(this.watch, 60);
            double t = -1;
            int parts = Mth.clamp((int) (p0.distanceTo(p1) / 2) + 1, 1, 12);
            for (int k = 1; k <= parts && t < 0; k++) {
                t = within(i0.lerp(i1, k / (double) parts)) ? (k - .5) / parts : -1;
            }
            if (t < 0) {
                continue;
            }
            Vec3 at = p0.lerp(p1, t);
            Entity skin = of.skin(at);
            if (skin == null) {
                continue;
            }
            this.burst++;
            Vec3 way = q.getDeltaMovement();
            q.setPos(at.x, at.y, at.z);
            float had = this.left;
            ((ProjectileHitAccess) q).oror$meets(new EntityHitResult(skin, at));
            l.sendParticles(ParticleTypes.END_ROD, at.x, at.y, at.z, 5, .4, .4, .4, .06);
            if (this.left == had && this.left > 0 && !q.isRemoved()) {   // (one that does its own hitting and took no note: it is stopped here for what a shot of its size is worth)
                takes(l, (float) Mth.clamp(way.length() * 3, 3, 24), of.in(at));
            }
            if (!q.isRemoved()) {
                q.discard();
            }
            if (this.left <= 0) {
                return;
            }
        }
    }

    void save(CompoundTag t) {
        t.putFloat("Ward", this.left);
        t.putInt("WardAway", this.away);
    }

    void load(CompoundTag t) {
        if (t.contains("Ward")) {
            this.left = Math.min(this.most, t.getFloat("Ward"));
            this.away = t.getInt("WardAway");
            of.tellWard(part());
        }
    }

    // ------------------------------------------------------------------------------------- the client's
    /** (client) How much is left of it, as the server says. */
    void hear(float now, long time) {
        if (this.seen >= 0 && now <= 0 && this.seen > 0) {
            this.blows.add(new Blow(this.mid, time, BREAK, (int) time));
        } else if (this.seen == 0 && now > 0) {
            this.blows.add(new Blow(this.mid, time, RISE, (int) time));
        }
        this.seen = now;
        this.left = now * this.most;
    }

    void struck(Vector3f at, long time) {
        if (this.blows.size() < 24) {
            this.blows.add(new Blow(new Vec3(at), time, HIT, Float.floatToIntBits(at.x) ^ Float.floatToIntBits(at.z)));
        }
    }

    static int lasts(int kind) {
        return kind == HIT ? 16 : kind == BREAK ? 34 : 30;
    }

    /** (client) Whether there is anything of it to be drawn. */
    public boolean lit(long now) {
        this.blows.removeIf(x -> now - x.born() > lasts(x.kind()));
        return !this.blows.isEmpty();
    }
}
