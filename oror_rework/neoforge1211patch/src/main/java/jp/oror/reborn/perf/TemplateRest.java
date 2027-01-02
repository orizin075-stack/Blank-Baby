package jp.oror.reborn.perf;

import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ") The plans of buildings, once read, were kept for as long as the world was open: three million blocks of houses, castles and dungeons of every mod, two hundred megabytes of a memory that is
 * never roomy. A plan nobody has asked for in five minutes is laid back; who asks for it again has it read again. What is built is the same.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class TemplateRest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Perf");
    private static final long IDLE = 300_000_000_000L;
    private static final Map<ResourceLocation, Long> ASKED = new ConcurrentHashMap<>();
    private static int told;

    /** The manager's own shelf. */
    public interface Shelf {
        Map<ResourceLocation, Optional<StructureTemplate>> oror$shelf();
    }

    private TemplateRest() {
    }

    public static void asked(ResourceLocation id) {
        ASKED.put(id, System.nanoTime());
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (e.getServer().getTickCount() % 1200 == 611) {
            rest(e.getServer(), IDLE);
        }
    }

    /** How many were laid back. */
    public static int rest(MinecraftServer s, long idle) {
        if (!(s.getStructureManager() instanceof Shelf m)) {
            return 0;
        }
        long now = System.nanoTime();
        int n = 0, all = m.oror$shelf().size();
        for (Map.Entry<ResourceLocation, Optional<StructureTemplate>> q : m.oror$shelf().entrySet()) {
            Long t = ASKED.get(q.getKey());
            if (t == null) {
                ASKED.put(q.getKey(), now);                             // (came by another way: its time begins now)
            } else if (now - t > idle && m.oror$shelf().remove(q.getKey(), q.getValue())) {
                ASKED.remove(q.getKey());
                n++;
            }
        }
        if (n > 0 && told++ < 20) {
            LOG.info("TEMPLATE-REST {} of {} plans of buildings laid back (nobody asked for them in five minutes)", n, all);
        }
        return n;
    }

    @SubscribeEvent
    public static void over(ServerStoppedEvent e) {
        ASKED.clear();
    }
}
