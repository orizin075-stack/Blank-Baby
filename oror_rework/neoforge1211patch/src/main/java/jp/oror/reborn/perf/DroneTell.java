package jp.oror.reborn.perf;

import it.unimi.dsi.fastutil.ints.Int2LongOpenHashMap;
import java.lang.reflect.Method;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BooleanSupplier;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;

/** (r120) Which kinds are drones, and which vehicle wore the net against them in this tick (DroneTellMixin). One each for the client's thread and the server's. */
public final class DroneTell {
    public static final Map<EntityType<?>, Boolean> KINDS = new ConcurrentHashMap<>();
    private static final DroneTell CLIENT = new DroneTell(), SERVER = new DroneTell();
    private final Int2LongOpenHashMap told = new Int2LongOpenHashMap();

    private DroneTell() {
        this.told.defaultReturnValue(Long.MIN_VALUE);
    }

    /** The two methods a vehicle is asked by, looked up once for its class and kept. */
    public static final ClassValue<Method[]> ITEM = by("getItem", int.class), SIZE = by("getContainerSize");

    private static ClassValue<Method[]> by(String name, Class<?>... of) {
        return new ClassValue<>() {
            @Override
            protected Method[] computeValue(Class<?> c) {
                try {
                    return new Method[] {c.getMethod(name, of)};
                } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
                    return new Method[1];
                }
            }
        };
    }

    /** What it answers; null if it has no such method, or it failed (the drone mod then asks in its own way). */
    public static Object ask(Entity e, ClassValue<Method[]> what, Object... with) {
        Method m = what.get(e.getClass())[0];
        try {
            return m == null ? null : m.invoke(e, with);
        } catch (ReflectiveOperationException | RuntimeException x) {
            return null;
        }
    }

    public static DroneTell of(Entity e) {
        return e.level().isClientSide ? CLIENT : SERVER;
    }

    public synchronized boolean net(Entity e, BooleanSupplier look) {
        long now = ((long) System.identityHashCode(e) << 32 | e.level().getGameTime() & 0x7FFFFFFFL) << 1, had = this.told.get(e.getId());
        if ((had & ~1L) == now) {
            return (had & 1) != 0;
        }
        if (this.told.size() > 4096) {
            this.told.clear();
        }
        boolean worn = look.getAsBoolean();
        this.told.put(e.getId(), now | (worn ? 1 : 0));
        return worn;
    }
}
