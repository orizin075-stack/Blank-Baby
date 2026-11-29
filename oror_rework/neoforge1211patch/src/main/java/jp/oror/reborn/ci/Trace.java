package jp.oror.reborn.ci;

import java.lang.reflect.Field;
import java.util.Map;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * (r80) Traces for the CI's three unsteady checks, to the log ([OROR_TRACE]), a few lines each: who takes a gun out of a
 * villager's hand (the JEG rifle check: the villager ended with a sword), what a villager's blows on a player come to (the
 * master villager check: not dead in five blows), and which listeners stand at each priority of the incoming-damage event
 * (the rebels' lord's blow on the king turned away at NORMAL).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Trace {
    private static int gunLost, blows, dumped;
    /** Only on the CI's server (its checks named by -Doror.ci): a player's game prints none of it. */
    private static final boolean ON = !System.getProperty("oror.ci", "").isBlank();

    private Trace() {
    }

    /** From MobSetItemTraceMixin: a villager's main hand about to change. */
    public static void slot(Mob m, EquipmentSlot slot, ItemStack to) {
        if (!ON || gunLost >= 30 || slot != EquipmentSlot.MAINHAND || !(m instanceof AbstractVillager) || m.level().isClientSide) {
            return;
        }
        ItemStack from = m.getMainHandItem();
        if (from.isEmpty() || !"gun".equals(jp.oror.reborn.MobEquipmentUse.kind(from)) || !to.isEmpty() && "gun".equals(jp.oror.reborn.MobEquipmentUse.kind(to))) {
            return;
        }
        gunLost++;
        StringBuilder sb = new StringBuilder("[OROR_TRACE] gun-lost id=" + m.getId() + " t=" + m.level().getGameTime() + " " + from.getItem() + " -> " + to.getItem()
            + " target=" + (m.getTarget() == null ? "-" : m.getTarget().getType().toShortString() + "@" + String.format(java.util.Locale.ROOT, "%.1f", m.distanceTo(m.getTarget())))
            + " at:");
        int n = 0;
        for (StackTraceElement f : Thread.currentThread().getStackTrace()) {
            String c = f.getClassName();
            if (c.startsWith("java.") || c.contains("Trace") || c.startsWith("jdk.")) {
                continue;
            }
            sb.append(' ').append(c.substring(c.lastIndexOf('.') + 1)).append('.').append(f.getMethodName()).append(':').append(f.getLineNumber());
            if (++n >= 12) {
                break;
            }
        }
        System.out.println(sb);
    }

    /** The mobs whose target, let go, is told with who let it go (the master villager's duel). */
    private static final java.util.Map<Mob, Boolean> WATCH = new java.util.WeakHashMap<>();
    private static int dropped;

    public static void watchTarget(Mob m) {
        if (ON) {
            WATCH.put(m, Boolean.TRUE);
        }
    }

    /** From MobSetTargetTraceMixin: a watched mob's target about to be let go. */
    public static void target(Mob m, net.minecraft.world.entity.LivingEntity to) {
        if (!ON || to != null || dropped >= 8 || m.getTarget() == null || !WATCH.containsKey(m)) {
            return;
        }
        dropped++;
        net.minecraft.world.entity.LivingEntity t = m.getTarget();
        StringBuilder sb = new StringBuilder("[OROR_TRACE] target-dropped id=" + m.getId() + " t=" + m.level().getGameTime() + " was=" + t.getType().toShortString()
            + " alliedTo=" + m.isAlliedTo(t) + "/" + t.isAlliedTo(m) + " teams=" + (m.getTeam() == null ? "-" : m.getTeam().getName()) + "/" + (t.getTeam() == null ? "-" : t.getTeam().getName())
            + " sides=" + jp.oror.reborn.combat.Sides.reason(m, t) + " alive=" + t.isAlive() + " spectator=" + t.isSpectator()
            + " creative=" + (t instanceof net.minecraft.world.entity.player.Player p && p.isCreative()) + " sameLevel=" + (t.level() == m.level())
            + " relicOwner=" + m.getPersistentData().hasUUID("ororRelicOwner") + "/" + t.getPersistentData().hasUUID("ororRelicOwner") + " at:");
        int n = 0;
        for (StackTraceElement f : Thread.currentThread().getStackTrace()) {
            String c = f.getClassName();
            if (c.startsWith("java.") || c.contains("Trace") || c.startsWith("jdk.")) {
                continue;
            }
            sb.append(' ').append(c.substring(c.lastIndexOf('.') + 1)).append('.').append(f.getMethodName()).append(':').append(f.getLineNumber());
            if (++n >= 12) {
                break;
            }
        }
        System.out.println(sb);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    public static void blowSeen(LivingIncomingDamageEvent e) {
        if (!ON || blows >= 120 || !(e.getEntity() instanceof Player p) || !(e.getSource().getEntity() instanceof AbstractVillager v) || p.level().isClientSide) {
            return;
        }
        blows++;
        net.minecraft.nbt.CompoundTag d = jp.oror.reborn.MobMind.data(v);
        System.out.println("[OROR_TRACE] villager-blow incoming id=" + v.getId() + " amount=" + e.getAmount() + " canceled=" + e.isCanceled() + " strikes=" + d.getInt("Strikes")
            + " ok=" + d.getInt("SuccessfulStrikes") + " held=" + v.getMainHandItem().getItem() + " winded=" + jp.oror.reborn.combat.Exhaustion.exhausted(v)
            + " hp=" + p.getHealth() + " blocking=" + p.isBlocking() + " msg=" + e.getSource().getMsgId());
        dump();
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void blowDealt(LivingDamageEvent.Post e) {
        if (!ON || blows >= 120 || !(e.getEntity() instanceof Player p) || !(e.getSource().getEntity() instanceof AbstractVillager v) || p.level().isClientSide) {
            return;
        }
        blows++;
        System.out.println("[OROR_TRACE] villager-blow dealt id=" + v.getId() + " original=" + e.getOriginalDamage() + " new=" + e.getNewDamage() + " hpAfter=" + p.getHealth());
    }

    /** The incoming-damage listeners, priority by priority (once). */
    public static void dump() {
        if (dumped++ > 0) {
            return;
        }
        try {
            Object bus = NeoForge.EVENT_BUS;
            for (Class<?> k = bus.getClass(); k != null; k = k.getSuperclass()) {
                for (Field f : k.getDeclaredFields()) {
                    f.setAccessible(true);
                    Object v = f.get(bus);
                    if (v instanceof Map<?, ?> map && map.containsKey(LivingIncomingDamageEvent.class)) {
                        Object list = map.get(LivingIncomingDamageEvent.class);
                        System.out.println("[OROR_TRACE] listeners " + list.getClass().getName());
                        describe(list, 0);
                    }
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            System.out.println("[OROR_TRACE] listeners not read: " + ex);
        }
    }

    private static void describe(Object o, int depth) throws ReflectiveOperationException {
        if (o == null || depth > 3) {
            return;
        }
        for (Class<?> k = o.getClass(); k != null && k != Object.class; k = k.getSuperclass()) {
            for (Field f : k.getDeclaredFields()) {
                if (java.lang.reflect.Modifier.isStatic(f.getModifiers())) {
                    continue;
                }
                f.setAccessible(true);
                Object v = f.get(o);
                if (v instanceof Object[] arr) {
                    System.out.println("[OROR_TRACE]  " + f.getName() + " [" + arr.length + "]");
                    for (Object x : arr) {
                        System.out.println("[OROR_TRACE]   " + (x == null ? "null" : x.toString()));
                    }
                } else if (v instanceof java.util.Collection<?> c) {
                    System.out.println("[OROR_TRACE]  " + f.getName() + " (" + c.size() + ")");
                    int i = 0;
                    for (Object x : c) {
                        if (x instanceof java.util.Collection<?> || x instanceof Object[]) {
                            describe(x, depth + 1);
                        } else {
                            System.out.println("[OROR_TRACE]   " + i + ": " + x);
                        }
                        i++;
                    }
                } else if (v != null && v.getClass().getName().startsWith("net.neoforged.bus") && depth < 3) {
                    describe(v, depth + 1);
                }
            }
        }
    }

    
}
