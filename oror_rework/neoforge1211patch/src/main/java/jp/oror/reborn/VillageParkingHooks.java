package jp.oror.reborn;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;

/** (r86) VillageParkingMixin's calls into VillageParking, whose village types only this package can see. */
public final class VillageParkingHooks {
    private VillageParkingHooks() {
    }

    public static void review(ServerLevel sl, Object s, Object r) {
        VillageParking.review(sl, (VillageWork.Survey) s, (VillageProgress.Record) r);
    }

    public static void leaving(ServerLevel sl, Object s, String kind) {
        VillageParking.leaving(sl, (VillageWork.Survey) s, kind);
    }

    public static BlockPos pool(ServerLevel sl, Object s) {
        return VillageParking.pool(sl, (VillageWork.Survey) s);
    }
}
