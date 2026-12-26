package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * (r114, in the tests five countries of eleven had the lesser castle: the great one was looked for straight before the four gates only, where a river ran, a hill rose or another's walls stood) Where
 * about a town its castle could stand, by the heights the land's own noise gives: no chunk has to be there for it. A few milliseconds of it at a time; then the best places, none beside another, and
 * those are looked at as they are (Realms.survey).
 */
final class Wards {
    /** Before the gate of that side, so far along it and so far out. */
    record Place(int side, int across, int out, double score) {
    }

    private static final int STEP = 20, OUT = 72, ACROSS = 90, MOST = 8;
    final Plan of;
    private final int x0, z0, n, sea;
    private final short[] h;
    private int i;
    /** The places, the best first; null while it is still being looked at. */
    List<Place> best;

    Wards(ServerLevel l, Realm r, Plan p) {
        this.of = p;
        int reach = Math.max(r.half + 9 + p.d + OUT + 20, ACROSS + 40 + p.w / 2 + 10);
        this.n = 2 * reach / STEP + 1;
        this.x0 = r.center.getX() - reach;
        this.z0 = r.center.getZ() - reach;
        this.sea = l.getSeaLevel();
        this.h = new short[this.n * this.n];
    }

    /** Some of it, for no longer than that. */
    void look(ServerLevel l, Realm r, long nanos) {
        var gen = l.getChunkSource().getGenerator();
        var rnd = l.getChunkSource().randomState();
        long t0 = System.nanoTime();
        while (i < h.length && System.nanoTime() - t0 < nanos) {
            h[i] = (short) gen.getBaseHeight(x0 + i % n * STEP, z0 + i / n * STEP, Heightmap.Types.OCEAN_FLOOR_WG, l, rnd);
            i++;
        }
        if (i == h.length) {
            rank(l, r);
        }
    }

    private void rank(ServerLevel l, Realm r) {
        List<Place> all = new ArrayList<>();
        for (int side = 0; side < 4; side++) {
            for (int out = 0; out <= OUT; out += 12) {
                for (int across = -ACROSS; across <= ACROSS; across += 15) {
                    double s = score(r, side, across, out);
                    if (s < 999) {
                        all.add(new Place(side, across, out, s));
                    }
                }
            }
        }
        all.sort(java.util.Comparator.comparingDouble(Place::score));
        List<Place> few = new ArrayList<>();
        for (Place p : all) {
            BlockPos m = Realms.ward(r, of, p.side, p.across, p.out);
            boolean turned = (p.side & 1) == 1;
            int w = (turned ? of.d : of.w) / 2 + 16, d = (turned ? of.w : of.d) / 2 + 16;
            if (few.size() < MOST && few.stream().noneMatch(q -> Realms.ward(r, of, p.side, p.across, p.out).distManhattan(Realms.ward(r, of, q.side, q.across, q.out)) < 56)
                && !jp.oror.reborn.worldgen.Apart.near(l, m.getX() - w, m.getZ() - d, m.getX() + w, m.getZ() + d)) {    // (where one of our own buildings stands or will is known from the seed)
                few.add(p);
            }
        }
        best = few;
        Realms.LOG.info("REALM-WARDS {\"place\":\"{}\",\"castle\":\"{}x{}\",\"looked\":{},\"fit\":{},\"best\":\"{}\"}", r.style, of.w, of.d, h.length, all.size(), few);
    }

    private double score(Realm r, int side, int across, int out) {
        BlockPos m = Realms.ward(r, of, side, across, out);
        boolean turned = (side & 1) == 1;
        int w = (turned ? of.d : of.w) / 2, d = (turned ? of.w : of.d) / 2, k = 0, wet = 0;
        short[] g = new short[h.length];
        for (int a = Math.max(0, (m.getX() - w - x0) / STEP); a < n && x0 + a * STEP <= m.getX() + w; a++) {
            for (int b = Math.max(0, (m.getZ() - d - z0) / STEP); b < n && z0 + b * STEP <= m.getZ() + d; b++) {
                int y = h[b * n + a];
                wet += y < sea ? 1 : 0;
                g[k++] = (short) Math.max(y, sea);
            }
        }
        if (k < 12 || wet * 3 > k && !Realms.seaside) {
            return 999;
        }
        Arrays.sort(g, 0, k);
        int lo = g[k / 20], hi = g[k - 1 - k / 20], y = g[k * 6 / 10] - 1, up = y - r.center.getY();
        if (hi - lo > 36 || up > 30 || up < -22 || out < Math.abs(up) - 2) {   // (r114, in the tests: a castle ten over the town, close before its gate: its foot stood in the gateway) room for the steps between them
            return 999;
        }
        return hi - lo + (Realms.seaside ? -300.0 : 60.0) * wet / k - 0.7 * Math.max(-6, Math.min(14, up)) + 2.0 * Math.max(0, -10 - up) + Math.abs(across) * 0.12 + out * 0.12;
    }
}
