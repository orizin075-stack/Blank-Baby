package jp.oror.reborn.realm;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.BaseTorchBlock;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.block.BellBlock;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.BasePressurePlateBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * (r113) A building the growing villages and camps put up, block by block (tools/mc/growthgen.py draws them): the layer 0
 * is its floor, in the place of the ground's top blocks; its door looks south. The blocks that lean on others (doors, beds,
 * torches, lanterns, crops) come last.
 */
final class Plan {
    record Part(int x, int y, int z, BlockState state, CompoundTag be) {
    }

    private static final Rotation[] TURNS = {Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180, Rotation.COUNTERCLOCKWISE_90};
    private static final Map<String, Plan> READ = new HashMap<>();
    final int w, h, d;
    final List<Part> parts;
    /** (r114) The column its way in is in, where the plan says so; -1: it does not (the older plans: Terrace.sill looks for the door). */
    int door = -1;

    private Plan(int w, int h, int d, List<Part> parts) {
        this.w = w;
        this.h = h;
        this.d = d;
        this.parts = parts;
    }

    static void forget() {
        Dyes.forget();
        Battery.forget();
        READ.clear();
    }

    /** null if there is no such plan. */
    /** As the realm's own country builds it; as the first of them did, if it has no way of its own for that. */
    static Plan of(ServerLevel level, Realm r, String name) {
        String own = Style.of(r).id();
        if (name.equals(SkyDock.SHIP)) {
            return ship(level, own);
        }
        if (r.grand && name.equals("keep")) {
            Plan g = of(level, own + "/castle", true);
            if (g != null) {
                return g;
            }
        }
        Plan p = own.equals("folk") || own.equals("dark") ? null : of(level, own + "/" + name, true);
        if (p == null && name.equals("corner")) {                       // the wall's corners are its watch towers, where the country has none of their own for that
            p = of(level, own + "/corner", true);
            return p != null ? p : of(level, r, "tower");
        }
        return p != null ? p : of(level, r.dark, name);
    }

    /** (r116) The country's sky battleship as something to be built: out of the same drawing as the ship herself (sky/ShipPlan). */
    private static Plan ship(ServerLevel level, String own) {
        String key = own + "/skyship*";
        if (!READ.containsKey(key)) {
            Plan p = null;
            jp.oror.reborn.sky.ShipPlan q = jp.oror.reborn.sky.ShipPlan.of(own);
            try {
                p = q == null ? null : read(level, q.drawn());
            } catch (java.io.IOException ex) {
                Realms.LOG.error("REALM ship of {}", own, ex);
            }
            READ.put(key, p);
        }
        return READ.get(key);
    }

    /** Whether the realm's country has a great castle of its own. */
    static boolean grand(ServerLevel level, Realm r) {
        return of(level, Style.of(r).id() + "/castle", true) != null;
    }

    static Plan of(ServerLevel level, boolean dark, String name) {
        return of(level, (dark ? "dark/" : "folk/") + name, false);
    }

    private static Plan of(ServerLevel level, String key, boolean quiet) {
        if (READ.containsKey(key)) {
            return READ.get(key);
        }
        Plan p = null;
        ResourceLocation id = ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "structure/growth/" + key + ".nbt");
        try {
            var own = level.getServer().getResourceManager().getResource(id);  // (a data pack's own plan goes before the mod's)
            if (own.isPresent()) {
                try (InputStream in = own.get().open()) {
                    p = read(level, NbtIo.readCompressed(in, NbtAccounter.unlimitedHeap()));
                }
            } else {
                p = read(level, Towns.read(key));
            }
        } catch (Exception ex) {
            if (!quiet) {
                Realms.LOG.error("REALM plan {} cannot be read", id, ex);
            } else {
                Realms.LOG.info("REALM plan {}: the common one", id);
            }
        }
        READ.put(key, p);
        return p;
    }

    private static Plan read(ServerLevel level, CompoundTag t) {
        ListTag pal = t.getList("palette", Tag.TAG_COMPOUND);
        BlockState[] states = new BlockState[pal.size()];
        var blocks = level.holderLookup(Registries.BLOCK);
        for (int i = 0; i < states.length; i++) {
            states[i] = NbtUtils.readBlockState(blocks, pal.getCompound(i));
        }
        List<Part> parts = new ArrayList<>();
        for (Tag b : t.getList("blocks", Tag.TAG_COMPOUND)) {
            CompoundTag c = (CompoundTag) b;
            ListTag q = c.getList("pos", Tag.TAG_INT);
            parts.add(new Part(q.getInt(0), q.getInt(1), q.getInt(2), states[c.getInt("state")], c.contains("nbt") ? c.getCompound("nbt") : null));
        }
        ListTag s = t.getList("size", Tag.TAG_INT);
        if (t.contains("cells")) {                                      // (r114) the castles: runs along x, then z, then y (structgen.py, dense)
            java.util.Map<Integer, CompoundTag> held = new HashMap<>();
            int w = s.getInt(0), d = s.getInt(2), at = 0;
            for (Tag b : t.getList("be", Tag.TAG_COMPOUND)) {
                ListTag q = ((CompoundTag) b).getList("pos", Tag.TAG_INT);
                held.put((q.getInt(1) * d + q.getInt(2)) * w + q.getInt(0), ((CompoundTag) b).getCompound("nbt"));
            }
            for (int v : t.getIntArray("cells")) {
                int n = v >>> 12, k = v & 4095;
                for (int i = at; k > 0 && i < at + n; i++) {
                    parts.add(new Part(i % w, i / (w * d), i / w % d, states[k - 1], held.get(i)));
                }
                at += n;
            }
        }
        parts.sort(Comparator.comparingInt((Part p) -> leans(p.state) ? 1 : 0).thenComparingInt(Part::y));
        Plan p = new Plan(s.getInt(0), s.getInt(1), s.getInt(2), parts);
        p.door = t.getInt("door") - 1;
        return p;
    }

    private static boolean leans(BlockState s) {
        var b = s.getBlock();
        return b instanceof DoorBlock || b instanceof BedBlock || b instanceof BaseTorchBlock || b instanceof LanternBlock || b instanceof BushBlock
            || b instanceof LadderBlock || b instanceof CarpetBlock || b instanceof BellBlock || b instanceof BasePressurePlateBlock || b instanceof net.minecraft.world.level.block.VineBlock || b instanceof net.minecraft.world.level.block.SnowLayerBlock || b instanceof net.minecraft.world.level.block.AbstractCandleBlock
            || b instanceof TrapDoorBlock
            || net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(b).getPath().equals("hand_crank")
            || !s.getFluidState().isEmpty();
    }

    /** The same building in other colours (Dyes). */
    Plan dyed(java.util.function.UnaryOperator<BlockState> to) {
        Map<BlockState, BlockState> m = new java.util.IdentityHashMap<>();
        List<Part> out = new ArrayList<>(this.parts.size());
        for (Part p : this.parts) {
            BlockState s = m.computeIfAbsent(p.state, to);
            out.add(s == p.state ? p : new Part(p.x, p.y, p.z, s, p.be));
        }
        Plan p = new Plan(this.w, this.h, this.d, out);
        p.door = this.door;
        return p;
    }

    private int[] last;

    /** How far toward its front the building stands on the ground in that column of the plan; -1: not at all. */
    int last(int x) {
        if (this.last == null) {
            int[] n = new int[this.w];
            java.util.Arrays.fill(n, -1);
            for (Part p : this.parts) {
                if (p.y == 0 && !p.state.isAir()) {
                    n[p.x] = Math.max(n[p.x], p.z);
                }
            }
            this.last = n;
        }
        return x < 0 || x >= this.w ? -1 : this.last[x];
    }

    int width(int turn) {
        return (turn & 1) == 0 ? w : d;
    }

    int depth(int turn) {
        return (turn & 1) == 0 ? d : w;
    }

    /** Where a part comes when the building is turned (0: its door south, 1: west, 2: north, 3: east). */
    BlockPos at(Part p, int turn, int x0, int y0, int z0) {
        return switch (turn & 3) {
            case 1 -> new BlockPos(x0 + d - 1 - p.z, y0 + p.y, z0 + p.x);
            case 2 -> new BlockPos(x0 + w - 1 - p.x, y0 + p.y, z0 + d - 1 - p.z);
            case 3 -> new BlockPos(x0 + p.z, y0 + p.y, z0 + w - 1 - p.x);
            default -> new BlockPos(x0 + p.x, y0 + p.y, z0 + p.z);
        };
    }

    static BlockState turned(BlockState s, int turn) {
        return s.rotate(TURNS[turn & 3]);
    }
}
