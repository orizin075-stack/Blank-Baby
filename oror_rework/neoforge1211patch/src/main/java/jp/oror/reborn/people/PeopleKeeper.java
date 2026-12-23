package jp.oror.reborn.people;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.realm.Realm;
import jp.oror.reborn.realm.Realms;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113) Sets the people out at their places in the capital while a player is near, one of each; and two or three of them, others
 * each day, on a visit in the villages that have grown to towns (Realms). They are set out anew each time, never saved.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class PeopleKeeper {
    private static final Logger LOG = LoggerFactory.getLogger("OROR People");
    private static final Map<String, Long> AWAY = new HashMap<>();
    private static final String[] VISITORS = {"hanaen", "leohart", "chiho", "rurika", "noel", "togo", "homura", "sawarabi", "kuro", "mitsuba", "sakuma", "iroha", "byakuto", "lunaria"};
    public static int set;

    private PeopleKeeper() {
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        AWAY.clear();
    }

    static void away(String id, long until) {
        AWAY.put(id, until);
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (e.getServer().getTickCount() % 40 != 21) {
            return;
        }
        ServerLevel level = e.getServer().overworld();
        if (level == null || level.players().isEmpty()) {
            return;
        }
        look(level);
    }

    static void look(ServerLevel level) {
        CitadelSites.Site site = CitadelSites.capital();
        if (site != null) {
            for (Folk f : Folk.ALL.values()) {
                keep(level, f, site.toWorld(f.x(), f.y(), f.z()), 96);
            }
        }
        long day = level.getDayTime() / 24000;
        for (Realm r : Realms.get(level).all()) {
            if (r.dark() || r.stage() < 2 || !level.isLoaded(r.center)) {
                continue;
            }
            int n = r.stage() >= 4 ? 3 : 2;
            for (int i = 0; i < n; i++) {
                Folk f = Folk.ALL.get(VISITORS[Math.floorMod((int) (r.id().hashCode() + day * 5 + i * 3), VISITORS.length)]);
                keep(level, f, r.center.offset(new int[] {5, -5, 4}[i], 0, new int[] {4, 3, -6}[i]), 64);
            }
        }
    }

    private static void keep(ServerLevel level, Folk f, BlockPos home, int near) {
        if (!level.isLoaded(home) || !level.isPositionEntityTicking(home) || !level.hasNearbyAlivePlayer(home.getX(), home.getY(), home.getZ(), near)) {
            return;
        }
        Long until = AWAY.get(f.id());
        if (until != null && until > level.getGameTime() && until - level.getGameTime() < 48000) {
            return;
        }
        List<PersonEntity> here = level.getEntitiesOfClass(PersonEntity.class, new AABB(home).inflate(40, 24, 40), x -> x.isAlive() && x.folk == f);
        if (!here.isEmpty()) {
            for (int i = 1; i < here.size(); i++) {
                if (here.get(i).keeper) {
                    here.get(i).discard();
                }
            }
            return;
        }
        BlockPos at = stand(level, home);
        PersonEntity p = at == null ? null : PeopleRegistry.TYPES.get(f.id()).create(level);
        if (p == null) {
            return;
        }
        p.keeper = true;
        p.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, level.random.nextFloat() * 360, 0);
        p.settle(at);
        if (level.addFreshEntity(p)) {
            set++;
            LOG.info("PERSON {} at {}", f.id(), at.toShortString());
        }
    }

    /** The nearest place to stand on: a floor, two blocks of air over it. */
    public static BlockPos stand(ServerLevel level, BlockPos home) {
        // on the same floor first, however far; a roof or a cellar only if there is no other
        for (int k = 0; k < 30; k++) {
            int r = k % 10;
            for (int dy : k < 10 ? new int[] {0, 1, -1} : k < 20 ? new int[] {2, -2} : new int[] {3, 4, -3}) {
                List<BlockPos> ring = new ArrayList<>();
                for (int x = -r; x <= r; x++) {
                    for (int z = -r; z <= r; z++) {
                        if (Math.max(Math.abs(x), Math.abs(z)) == r) {
                            ring.add(home.offset(x, dy, z));
                        }
                    }
                }
                for (BlockPos q : ring) {
                    BlockState u = level.getBlockState(q.below());
                    if (u.isFaceSturdy(level, q.below(), net.minecraft.core.Direction.UP) && level.getBlockState(q).getCollisionShape(level, q).isEmpty() && level.getBlockState(q.above()).getCollisionShape(level, q.above()).isEmpty()
                        && level.getFluidState(q).isEmpty() && level.getFluidState(q.below()).isEmpty()) {
                        return q;
                    }
                }
            }
        }
        return null;
    }
}
