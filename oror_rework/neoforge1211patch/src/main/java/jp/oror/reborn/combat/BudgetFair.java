package jp.oror.reborn.combat;

import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;

/**
 * (r80, the r78 audit: "戦闘していない生存モブもグループ分けに影響", "家畜が増えても戦闘判断が遅延し得る", "処理順序によって判断
 * 機会が偏る", "公平な待ち行列がない") OROR's fighting AI's budget per tick (COMBAT_BUDGET decisions a tick): the mobs are
 * split into turns by those that are fighting (a target set, a mob of a kind that fights), not by every living mob (a
 * herd of cows put every fighter's turn further off); and a mob refused for the tick's budget being spent goes first in
 * the next tick (its turn is not lost to the order mobs tick in).
 */
public final class BudgetFair {
    private BudgetFair() {
    }

    private static final class Frame {
        long time = -1, counted = -100;
        int used, groups = 1;
        final java.util.Set<Integer> waiting = new java.util.HashSet<>(), next = new java.util.HashSet<>();
    }

    private static final Map<ServerLevel, Frame> FAIR = new WeakHashMap<>();

    /** Whether this mob may decide this tick (CombatBudgetFairMixin, in place of CombatBudget.take). */
    public static boolean take(Mob m, ServerLevel level) {
        if (m instanceof jp.oror.reborn.SupremeEntity) {
            return true;
        }
        int budget = Math.max(1, jp.oror.reborn.RebornConfig.COMBAT_BUDGET.get());
        Frame f = FAIR.computeIfAbsent(level, k -> new Frame());
        long now = level.getGameTime();
        if (f.time != now) {
            f.time = now;
            f.used = 0;
            f.waiting.clear();
            f.waiting.addAll(f.next);
            f.next.clear();
        }
        if (now - f.counted >= 20) {
            int fighting = 0;
            for (Entity e : level.getAllEntities()) {
                if (e instanceof Mob x && x.isAlive() && x.getTarget() != null) {
                    fighting++;
                }
            }
            f.groups = Math.max(1, (fighting + budget - 1) / budget);
            f.counted = now;
        }
        // (r81) one refused for the tick's budget being spent decides first thing in the next tick, outside that tick's
        // budget (those kept are never more than one budget): r80 debug's places kept for them out of the next tick's
        // budget starved the mobs late in the tick's order (a villager never got to heal in the GameTests, tick after tick)
        if (f.waiting.remove(m.getId())) {
            return true;
        }
        if (Math.floorMod(m.getId(), f.groups) != Math.floorMod(now / 4, f.groups)) {
            return false;
        }
        if (f.used >= budget) {
            // its turn is kept for it: first in the next tick
            if (f.next.size() < budget) {
                f.next.add(m.getId());
            }
            return false;
        }
        f.used++;
        return true;
    }
}
