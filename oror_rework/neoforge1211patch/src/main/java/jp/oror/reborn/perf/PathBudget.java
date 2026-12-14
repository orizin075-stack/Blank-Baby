package jp.oror.reborn.perf;

import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/**
 * The royals' path searches made smaller (049): a search may look at sixteen nodes for each block of the mob's follow
 * range, and the royals follow their enemies far; half that is enough for the stand-offs and charges of a battle, and
 * a search that would need more is given up sooner (the hundred-man battle spent an eighth of its tick on the royals'
 * paths, by the CI's profile).
 * (r100) Friends and Foes' glares likewise: a glare looks for a flying path to a dark spot or a stroll's end every few
 * ticks, and a flying search that cannot reach its end wanders through every node it may; ten glares in a dark forest
 * at night spent near a twentieth of the server's tick so.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class PathBudget {
    private PathBudget() {
    }

    private static final ResourceLocation GLARE = ResourceLocation.fromNamespaceAndPath("friendsandfoes", "glare");
    private static EntityType<?> glare;

    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (e.getLevel().isClientSide()) {
            return;
        }
        if (e.getEntity() instanceof RoyalMob m) {
            ((Mob) m).getNavigation().setMaxVisitedNodesMultiplier(0.5F);
        } else if (e.getEntity() instanceof Mob m && m.getType() == glare()) {
            m.getNavigation().setMaxVisitedNodesMultiplier(0.5F);
            if (!told) {
                told = true;
                org.slf4j.LoggerFactory.getLogger("OROR Perf").info("GLARE-PATHS a glare's path searches look at half the nodes");
            }
        }
    }

    private static boolean told;

    private static EntityType<?> glare() {
        if (glare == null) {
            glare = BuiltInRegistries.ENTITY_TYPE.getOptional(GLARE).orElse(EntityType.MARKER);
        }
        return glare;
    }
}
