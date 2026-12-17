package jp.oror.reborn.perf;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r104) TACZ runs, every tick, for every living entity on the server, its shooter tick: eight steps (reload, aim,
 * sprint, crawl, bolt, melee, speed, heat), then eight synced values written back. For a mob that holds no TACZ gun and
 * has never drawn one, every step finds nothing to do (TACZ 1.1.8's bytecode, read with javap): the reload has no
 * start time, aiming and sprinting come to nothing, crawling and bolting stay off, no melee is pending, the speed
 * modifiers are already gone and there is no gun to cool. The values it writes back are the same every tick.
 *
 * So, once the tick has run for such a mob with all of that at rest, the following ticks are passed over while it stays
 * so, with the one thing the tick would still have changed (the aiming clock, set to now) set here. The moment
 * anything moves (a gun in the main hand, a draw, aiming, a reload, a melee, crawling, bolting), the tick runs as
 * before, and after that it must run once more at rest before it is passed over again. Players always run it.
 * About a twenty-fifth of the server's tick in the CI's night stand with TACZ in.
 */
public final class TaczRest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Perf");
    private static long skipped;
    private static long ran;

    private TaczRest() {
    }

    /** Implemented on LivingEntity by TaczRestMixin: whether the last TACZ tick ran with everything at rest. */
    public interface Rested {
        boolean oror$taczRested();

        void oror$taczRested(boolean rested);
    }

    /** Called first in TACZ's tick handler: true returns from it at once. */
    public static boolean rest(Object o) {
        if (!(o instanceof LivingEntity e) || o instanceof Player || !(o instanceof Rested r) || e.level().isClientSide()) {
            return false;
        }
        boolean still;
        try {
            still = Handles.OK && Handles.atRest(e);
        } catch (Throwable t) {
            still = false;
        }
        if (!still) {
            r.oror$taczRested(false);
            count(false);
            return false;
        }
        if (!r.oror$taczRested()) {
            // the first tick at rest runs, so the synced values and the speed modifiers are what rest leaves them
            r.oror$taczRested(true);
            count(false);
            return false;
        }
        try {
            Handles.touchAimClock(e);
        } catch (Throwable t) {
            r.oror$taczRested(false);
            return false;
        }
        count(true);
        return true;
    }

    private static void count(boolean skip) {
        if (skip) {
            skipped++;
        } else {
            ran++;
        }
        if ((skipped + ran) % 400000 == 0) {
            LOG.info("TACZ-REST {} of {} TACZ shooter ticks passed over (mobs at rest with no TACZ gun)", skipped, skipped + ran);
        }
    }

    /** TACZ's classes, found from LivingEntity's own merged methods on first use. */
    private static final class Handles {
        static final boolean OK;
        static final MethodHandle DATA;
        static final MethodHandle GUN_ITEM;
        static final MethodHandle AIMING;
        static final MethodHandle BOLTING;
        static final MethodHandle CRAWLING;
        static final MethodHandle MELEE_PREP;
        static final MethodHandle RELOAD_TIME;
        static final MethodHandle RELOAD_TYPE;
        static final MethodHandle AIM_PROGRESS;
        static final MethodHandle SPRINT_TIME;
        static final MethodHandle SET_AIM_CLOCK;
        static final Object NOT_RELOADING;
        static final Class<?> GUN;

        static {
            boolean ok = false;
            MethodHandle data = null, gunItem = null, aiming = null, bolting = null, crawling = null, meleePrep = null,
                reloadTime = null, reloadType = null, aimProgress = null, sprintTime = null, setAimClock = null;
            Object notReloading = null;
            Class<?> gun = null;
            try {
                MethodHandles.Lookup lookup = MethodHandles.publicLookup();
                java.lang.reflect.Method get = LivingEntity.class.getMethod("getDataHolder");
                Class<?> holder = get.getReturnType();
                data = lookup.unreflect(get);
                gunItem = lookup.unreflectGetter(holder.getField("currentGunItem"));
                aiming = lookup.unreflectGetter(holder.getField("isAiming"));
                bolting = lookup.unreflectGetter(holder.getField("isBolting"));
                crawling = lookup.unreflectGetter(holder.getField("isCrawling"));
                meleePrep = lookup.unreflectGetter(holder.getField("meleePrepTickCount"));
                reloadTime = lookup.unreflectGetter(holder.getField("reloadTimestamp"));
                java.lang.reflect.Field type = holder.getField("reloadStateType");
                reloadType = lookup.unreflectGetter(type);
                aimProgress = lookup.unreflectGetter(holder.getField("aimingProgress"));
                sprintTime = lookup.unreflectGetter(holder.getField("sprintTimeS"));
                setAimClock = lookup.unreflectSetter(holder.getField("aimingTimestamp"));
                for (Object c : type.getType().getEnumConstants()) {
                    if (((Enum<?>) c).name().equals("NOT_RELOADING")) {
                        notReloading = c;
                    }
                }
                gun = Class.forName("com.tacz.guns.api.item.gun.AbstractGunItem", false, holder.getClassLoader());
                ok = notReloading != null;
                LOG.info("TACZ-REST TACZ's shooter tick is passed over for mobs at rest with no TACZ gun");
            } catch (Throwable t) {
                LOG.warn("TACZ-REST TACZ's shooter data not found ({}); its tick runs as it is", t.toString());
            }
            OK = ok;
            DATA = data;
            GUN_ITEM = gunItem;
            AIMING = aiming;
            BOLTING = bolting;
            CRAWLING = crawling;
            MELEE_PREP = meleePrep;
            RELOAD_TIME = reloadTime;
            RELOAD_TYPE = reloadType;
            AIM_PROGRESS = aimProgress;
            SPRINT_TIME = sprintTime;
            SET_AIM_CLOCK = setAimClock;
            NOT_RELOADING = notReloading;
            GUN = gun;
        }

        static boolean atRest(LivingEntity e) throws Throwable {
            if (GUN.isInstance(e.getMainHandItem().getItem())) {
                return false;
            }
            Object h = DATA.invoke(e);
            return h != null
                && GUN_ITEM.invoke(h) == null
                && !(boolean) AIMING.invoke(h)
                && !(boolean) BOLTING.invoke(h)
                && !(boolean) CRAWLING.invoke(h)
                && (int) MELEE_PREP.invoke(h) == -1
                && (long) RELOAD_TIME.invoke(h) == -1L
                && RELOAD_TYPE.invoke(h) == NOT_RELOADING
                && (float) AIM_PROGRESS.invoke(h) == 0F
                && (float) SPRINT_TIME.invoke(h) == 0F;
        }

        /** What TACZ's aim step does with no gun besides keeping the progress at nought: the aiming clock is now. */
        static void touchAimClock(LivingEntity e) throws Throwable {
            SET_AIM_CLOCK.invoke(DATA.invoke(e), System.currentTimeMillis());
        }
    }
}
