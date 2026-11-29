package jp.oror.reborn.combat;

import java.lang.reflect.Method;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;

/**
 * (r80, the r78 audit: "外部MODの行動状態を取得して武器交換を制御する": Superb Warfare's reload, a spell being cast, a guard
 * broken) Whether a mob is in the middle of something its weapon may not be changed under: a blow (its swing), what it
 * uses in its weapon hand, a down, a broken guard or a parry it is staggered by, a spell it is casting (Iron's casters and
 * any mob with an isCasting()), or a Superb Warfare gun in its hand that is reloading. Epic Fight's own state is not asked
 * (with it the CI's rifle check never fired: r79).
 */
public final class Busy {
    private static final Map<Class<?>, Method> CASTING = new ConcurrentHashMap<>();
    private static final Method NONE;
    private static volatile Method gunFrom, gunReloading;
    private static volatile boolean gunLooked;

    static {
        Method none = null;
        try {
            none = Busy.class.getDeclaredMethod("none");
        } catch (NoSuchMethodException ex) {
            // cannot be
        }
        NONE = none;
    }

    private Busy() {
    }

    private static void none() {
    }

    public static boolean busy(Mob m) {
        return m.swinging || m.isUsingItem() && m.getUsedItemHand() == InteractionHand.MAIN_HAND || MobDown.isDown(m) || MobGuard.staggered(m)
            || casting(m) || reloading(m.getMainHandItem());
    }

    /** A spell under way (an isCasting() on the mob's class, Iron's casters'), false where it has none. */
    public static boolean casting(Mob m) {
        Method k = CASTING.computeIfAbsent(m.getClass(), c -> {
            try {
                Method x = c.getMethod("isCasting");
                return x.getReturnType() == boolean.class ? x : NONE;
            } catch (NoSuchMethodException | RuntimeException | LinkageError ex) {
                return NONE;
            }
        });
        if (k == NONE || k == null) {
            return false;
        }
        try {
            return Boolean.TRUE.equals(k.invoke(m));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return false;
        }
    }

    /** A Superb Warfare gun in the middle of its reload (its GunData asked by name), false where it cannot tell. */
    public static boolean reloading(ItemStack s) {
        if (s.isEmpty() || !s.getItem().getClass().getName().startsWith("com.atsuishio.superbwarfare")) {
            return false;
        }
        try {
            if (!gunLooked) {
                gunLooked = true;
                Class<?> data = Class.forName("com.atsuishio.superbwarfare.data.gun.GunData");
                gunFrom = data.getMethod("from", ItemStack.class);
                for (Method x : data.getMethods()) {
                    String n = x.getName().toLowerCase(java.util.Locale.ROOT);
                    if (x.getParameterCount() == 0 && x.getReturnType() == boolean.class && (n.equals("reloading") || n.equals("isreloading"))) {
                        gunReloading = x;
                    }
                }
                System.out.println("[OROR] Superb Warfare reload state " + (gunReloading == null ? "not found (weapon swaps do not wait for it)" : "read by " + gunReloading.getName()));
            }
            if (gunFrom == null || gunReloading == null) {
                return false;
            }
            return Boolean.TRUE.equals(gunReloading.invoke(gunFrom.invoke(null, s)));
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
            return false;
        }
    }
}
