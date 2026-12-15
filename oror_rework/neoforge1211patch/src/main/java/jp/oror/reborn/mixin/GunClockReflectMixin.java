package jp.oror.reborn.mixin;

import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.List;
import java.util.concurrent.ConcurrentHashMap;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * (r102) Each tick of every mob holding a Superb Warfare gun, MobEquipmentUse.clock looked the gun's data class up by
 * its name and both its methods up by theirs before calling them (four tenths of a hundredth of the server's tick with
 * the larger night crowd). The class and the methods are looked up once and kept; the same methods are called with the
 * same arguments, and a lookup that fails fails as before (nothing failed is kept).
 */
@Mixin(targets = "jp.oror.reborn.MobEquipmentUse", remap = false)
public abstract class GunClockReflectMixin {
    @Unique
    private static final ConcurrentHashMap<String, Class<?>> OROR$CLASSES = new ConcurrentHashMap<>();
    @Unique
    private static final ConcurrentHashMap<List<Object>, Method> OROR$METHODS = new ConcurrentHashMap<>();
    @Unique
    private static boolean oror$told;

    @Redirect(method = "clock", at = @At(value = "INVOKE", target = "Ljava/lang/Class;forName(Ljava/lang/String;)Ljava/lang/Class;"),
        remap = false, require = 0)
    private static Class<?> oror$forName(String name) throws ClassNotFoundException {
        Class<?> c = OROR$CLASSES.get(name);
        if (c == null) {
            c = Class.forName(name);
            OROR$CLASSES.put(name, c);
            if (!oror$told) {
                oror$told = true;
                LoggerFactory.getLogger("OROR Perf").info("GUN-CLOCK a held gun's data class and methods are looked up once and kept");
            }
        }
        return c;
    }

    @Redirect(method = "clock", at = @At(value = "INVOKE", target = "Ljava/lang/Class;getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;"),
        remap = false, require = 0)
    private static Method oror$getMethod(Class<?> owner, String name, Class<?>[] params) throws NoSuchMethodException {
        List<Object> key = List.of(owner, name, Arrays.asList(params));
        Method m = OROR$METHODS.get(key);
        if (m == null) {
            m = owner.getMethod(name, params);
            OROR$METHODS.put(key, m);
        }
        return m;
    }
}
