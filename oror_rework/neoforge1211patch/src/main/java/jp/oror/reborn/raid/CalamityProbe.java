package jp.oror.reborn.raid;

import java.util.List;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRole;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;

/** (r113) The calamity as its check sees it (ci.CalamityTest). */
public final class CalamityProbe {
    private CalamityProbe() {
    }

    /** How many live there, and how many kings; null if no kingdom is there. */
    public static int[] people(ServerLevel l, BlockPos p) {
        Calamity.Place at = Calamity.place(l, p);
        if (at == null) {
            return null;
        }
        List<LivingEntity> all = GodInvasion.residents(l, at.middle(), at.reach() + 60);
        return new int[] {all.size(), (int) all.stream().filter(x -> x instanceof RoyalMob m && m.role() == RoyalRole.KING).count()};
    }

    public static boolean begin(ServerLevel l, BlockPos p) {
        Calamity.hurry = true;
        Calamity.Place at = Calamity.place(l, p);
        return at != null && Calamity.begin(l, at, 40) != null;
    }

    public static boolean on() {
        return Calamity.now != null;
    }

    public static int came() {
        return Calamity.now == null ? Calamity.last.contains("\"came\":7") ? 7 : 0 : Calamity.now.come;
    }

    public static String gods() {
        StringBuilder b = new StringBuilder();
        if (Calamity.now != null) {
            Calamity.now.gods.forEach(g -> b.append(b.isEmpty() ? "" : " ").append(g.spec.id).append('=').append(Calamity.now.kills.getOrDefault(g.spec.id, 0)));
        }
        return b.toString();
    }

    public static void stop() {
        if (Calamity.now != null) {
            Calamity.end(Calamity.now, "stopped");
        }
    }

    public static int owed(ServerLevel l) {
        return Calamity.Memory.of(l).dead.size();
    }

    public static String last() {
        return Calamity.last.isEmpty() ? "{}" : Calamity.last;
    }

    /** How the king did, and how many of them came to be in earnest. */
    public static String king() {
        return KingStand.last.isEmpty() ? "{}" : KingStand.last;
    }

    /** The lives the kings there have spent (none, once it is over and made good). */
    public static int spent(ServerLevel l, BlockPos p) {
        Calamity.Place at = Calamity.place(l, p);
        return at == null ? -1 : GodInvasion.residents(l, at.middle(), at.reach() + 60).stream().filter(x -> x instanceof RoyalMob m && m.role() == RoyalRole.KING).mapToInt(x -> ((RoyalMob) x).lifePhase()).sum();
    }

    /** The army's part in it; and whether the king's or the army's day is still being closed. */
    public static String army() {
        return AllOut.last.isEmpty() ? "{}" : AllOut.last;
    }

    /** Its own tanks and helicopters still to be stood up again. */
    public static int machines(ServerLevel l) {
        return Calamity.Memory.of(l).machines.size();
    }

    public static boolean closing() {
        return KingStand.now != null || AllOut.now != null;
    }

    public static int strayShells() {
        return jp.oror.reborn.vehicle.StrayShells.ended;
    }

    public static int earnest() {
        return Whim.earnest;
    }

    /** How many of the seven had blood on their hands in the last one. */
    public static int killers() {
        int n = 0;
        for (String[] s : Calamity.SEVEN) {
            n += Calamity.last.contains(s[0] + "=") ? 1 : 0;
        }
        return n;
    }

    public static void done() {
        Calamity.hurry = false;
    }
}
