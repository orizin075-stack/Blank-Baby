package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * (r114, "地形に合わせて生成されるようにして") The way from a door to the middle of the town as a path is trodden: round a hill rather than over a cliff, along what is paved already, through the gates of the wall and not
 * through the wall. It went as the crow flies before, a block down for a block on: off a cliff it built itself a wall of stone fifteen high, and ended in the air.
 */
final class Route {
    private static final int NO = Integer.MIN_VALUE, MOST = 24000;

    private record Cell(int x, int z, int y, boolean built, boolean wet, boolean paved) {
    }

    private record Node(Cell c, double cost, double full, Node from, int dir) {
    }

    private Route() {
    }

    /** Cell after cell, from a place to within six of the middle; null if there is no way or none was found in time. */
    static List<int[]> find(ServerLevel l, Realm r, BlockPos from) {
        return find(l, r, from, r.center, 6);
    }

    /** The same to another place, to within so many of it. */
    static List<int[]> find(ServerLevel l, Realm r, BlockPos from, BlockPos goal, int within) {
        List<int[]> way = find(l, r, from, goal, within, 0.55, MOST);
        // (r114) from a castle two hundred blocks off, round the wall to a gate: the best way of all is not found in time, a good one is
        return way != null ? way : find(l, r, from, goal, within, 1.6, 4 * MOST);
    }

    private static List<int[]> find(ServerLevel l, Realm r, BlockPos from, BlockPos goal, int within, double pull, int most) {
        int cx = goal.getX(), cz = goal.getZ(), reach = Math.max(Math.abs(from.getX() - cx), Math.abs(from.getZ() - cz)) + 30, gone = 0;
        Map<Long, List<Lot>> by = new HashMap<>();                      // (a town has two hundred plots now: those of each chunk)
        for (Lot o : r.lots) {
            if (!o.bare()) {
                for (int i = o.x - 1 >> 4; i <= o.x + o.w >> 4; i++) {
                    for (int j = o.z - 1 >> 4; j <= o.z + o.d >> 4; j++) {
                        by.computeIfAbsent(key(i, j), k -> new ArrayList<>()).add(o);
                    }
                }
            }
        }
        Map<Long, Cell> seen = new HashMap<>();
        Map<Long, Double> best = new HashMap<>();
        PriorityQueue<Node> open = new PriorityQueue<>(java.util.Comparator.comparingDouble(Node::full));
        Cell a = cell(l, r, by, from.getX(), from.getZ());
        if (a == null) {
            a = new Cell(from.getX(), from.getZ(), from.getY(), true, false, false);
        }
        open.add(new Node(a, 0, 0, null, -1));
        best.put(key(a.x, a.z), 0.0);
        int[][] ways = {{0, 1}, {-1, 0}, {0, -1}, {1, 0}};                 // south, west, north, east, as Direction counts them
        while (!open.isEmpty() && gone++ < most) {
            Node n = open.poll();
            Cell c = n.c;
            if (n.cost > best.getOrDefault(key(c.x, c.z), 0.0) + 1.0E-6) {
                continue;
            }
            if (Math.max(Math.abs(c.x - cx), Math.abs(c.z - cz)) <= within) {
                List<int[]> out = new ArrayList<>();
                for (Node q = n; q != null; q = q.from) {
                    out.add(0, new int[] {q.c.x, q.c.z});
                }
                return out;
            }
            for (int d = 0; d < 4; d++) {
                int x = c.x + ways[d][0], z = c.z + ways[d][1];
                if (Math.max(Math.abs(x - cx), Math.abs(z - cz)) > reach) {
                    continue;
                }
                long k = key(x, z);
                Cell to = seen.containsKey(k) ? seen.get(k) : cell(l, r, by, x, z);
                seen.put(k, to);
                if (to == null) {
                    continue;
                }
                int rise = Math.abs(to.y - c.y);
                if ((to.built || c.built && n.from != null) && rise > 1) {
                    continue;                                           // a lamp post, the wall, a house's side
                }
                double cost = n.cost + (to.paved ? 0.55 : r.street(x - r.center.getX(), z - r.center.getZ()) > 0 ? 0.6 : Math.max(Math.abs(x - r.center.getX()), Math.abs(z - r.center.getZ())) < r.half ? 2.4 : 1) + (rise == 0 ? 0 : rise == 1 ? 0.7 : rise == 2 ? 7 : 9 * rise) + (to.wet ? 3.5 : 0) + (n.dir >= 0 && n.dir != d ? 0.45 : 0);
                if (cost + 1.0E-9 < best.getOrDefault(k, Double.MAX_VALUE)) {
                    best.put(k, cost);
                    open.add(new Node(to, cost, cost + (Math.abs(x - cx) + Math.abs(z - cz)) * pull, n, d));
                }
            }
        }
        return null;
    }

    private static long key(int x, int z) {
        return BlockPos.asLong(x, 0, z);
    }

    private static Cell cell(ServerLevel l, Realm r, Map<Long, List<Lot>> by, int x, int z) {
        if (!l.hasChunk(x >> 4, z >> 4)) {
            return null;
        }
        for (Lot o : by.getOrDefault(key(x >> 4, z >> 4), List.of())) {
            if (x >= o.x - 1 && x <= o.x + o.w && z >= o.z - 1 && z <= o.z + o.d && !o.plan.equals("square")) {
                boolean in = x >= o.x && x < o.x + o.w && z >= o.z && z < o.z + o.d;
                if (o.plan.startsWith("gate")) {
                    int off = (o.turn & 1) == 0 ? x - (o.x + o.w / 2) : z - (o.z + o.d / 2);
                    if (in) {
                        return off == 0 || off == -1 ? new Cell(x, z, o.y, true, false, true) : null;
                    }
                } else if (in) {
                    return null;
                }
            }
        }
        int g = Land.ground(l, x, z);
        if (g == Land.WET) {
            int[] w = Land.water(l, x, z);
            return w == null ? null : new Cell(x, z, w[0] + 1, false, true, false);
        }
        if (g != Land.BUILT) {
            return new Cell(x, z, g, false, false, false);
        }
        // something built: a path, or eaves with the ground under them; or it is in the way
        int top = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1, air = 0;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int y = top; y > top - 30; y--) {
            BlockState s = l.getBlockState(m.set(x, y, z));
            if (s.getCollisionShape(l, m).isEmpty()) {
                air++;
                continue;
            }
            boolean path = s.is(Blocks.DIRT_PATH) || Infill.alley(l, r, m) || s.is(Terrace.pave(r)[0]) || s.is(Terrace.pave(r)[1]);
            if (y == top && path || air >= 3 && (path || Land.earth(s))) {
                return new Cell(x, z, y, true, false, path);
            }
            air = 0;
        }
        return new Cell(x, z, top, true, false, false);
    }
}
