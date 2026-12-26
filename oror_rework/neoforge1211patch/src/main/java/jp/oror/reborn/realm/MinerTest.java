package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import jp.oror.reborn.RealmBridge;
import jp.oror.reborn.VillagerIndustry;
import jp.oror.reborn.ci.WorldShot;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * CI check "miners" (/oror miners test, MINERS-RESULT), the user: "鉱夫っている？ きちんとした挙動してる？" On natural land a small town stands, its mine is dug, six villagers live there; two are set to the mine and three days go
 * by. How much ore comes up, what of it is smelted and in the chests, what they do all day, whether they sleep in their beds, whether one is ever stuck; and whether the grass, the houses and the stair are whole after it.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MinerTest {
    public static volatile boolean resultLogged;
    private static final int LONG = 41000;                  // (a check has forty-five thousand ticks)
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int stage, n, lands;
        long since, began;
        Realm realm;
        Works work;
        Lot lot;
        final List<ChunkPos> forced = new ArrayList<>();
        final List<Villager> people = new ArrayList<>();
        final Map<UUID, Map<String, Integer>> did = new HashMap<>();
        final Map<UUID, int[]> still = new HashMap<>();
        final Map<UUID, BlockPos> last = new HashMap<>();
        final Map<Long, Integer> grass = new HashMap<>();
        final Map<BlockPos, BlockState> houses = new HashMap<>();
        int asleep, stuck, deepest = 999, broke, homeless;
        final java.util.Set<BlockPos> known = new java.util.HashSet<>();
        final List<String> failed = new ArrayList<>();
    }

    private MinerTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("miners").then(Commands.literal("test").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            said = 0;
            run.level = c.getSource().getServer().overworld();
            resultLogged = false;
            return 1;
        }))));
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            Realms.LOG.error("MINERS", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        switch (r.stage) {
            case 0 -> {
                double least = Double.MAX_VALUE;
                BlockPos best = null;
                for (int x = -480; x <= 480; x += 96) {
                    for (int z = -480; z <= 480; z += 96) {
                        double w = Land.promise(l, 21000 + x, 9000 + z);
                        if (w >= 0 && w < least && !jp.oror.reborn.worldgen.Apart.near(l, 21000 + x, 9000 + z, 110)) {
                            least = w;
                            best = new BlockPos(21000 + x, 70, 9000 + z);
                        }
                    }
                }
                if (best == null) {
                    r.failed.add("no land");
                    end(r);
                    return;
                }
                r.realm = new Realm(UUID.randomUUID(), false, best);
                r.realm.style = "folk";
                r.realm.store = 1.0E9;
                r.realm.next = Realm.WORKS.size();
                for (int i = -6; i <= 6; i++) {
                    for (int j = -6; j <= 6; j++) {
                        ChunkPos p = new ChunkPos((best.getX() >> 4) + i, (best.getZ() >> 4) + j);
                        l.setChunkForced(p.x, p.z, true);
                        r.forced.add(p);
                    }
                }
                r.since = now;
                r.stage = 1;
            }
            case 1 -> {
                if (r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null) && now - r.since > 60) {
                    int g = Land.ground(l, r.realm.center.getX(), r.realm.center.getZ());
                    r.realm.center = r.realm.center.atY(g == Land.WET || g == Land.BUILT ? l.getSeaLevel() + 1 : g);
                    r.realm.settled = true;
                    r.realm.village = RealmBridge.register(l, r.realm.center);
                    r.realm.nextFound = r.realm.nextBirth = Long.MAX_VALUE;
                    Realms.get(l).all().add(r.realm);                   // one of the world's own, or the villages' book takes the place for another
                    r.stage = 2;
                } else if (now - r.since > 6000) {
                    r.failed.add("its land did not come");
                    end(r);
                }
            }
            case 2 -> {
                if (r.work != null) {
                    if (r.work.work(l, r.realm, 400, false)) {
                        r.lot.done = true;
                        r.realm.lots.add(r.lot);
                        r.work = null;
                    }
                    return;
                }
                String[] what = {"home_2", "home_3", "store", "mine", "home_1", "home_1"};
                if (r.n >= what.length) {
                    r.stage = 3;
                    r.since = now;
                    return;
                }
                String w = what[r.n++];
                Plan p = Plan.of(l, r.realm, w);
                Lot lot = null;
                for (int t = 0; t < 5 && lot == null; t++) {
                    lot = p == null ? null : Land.find(l, r.realm, w, p, 14, 62, 6 + 3 * t);
                }
                if (lot == null) {
                    r.failed.add("no ground for " + w);
                    end(r);
                    return;
                }
                lot.plan = w;
                r.lot = lot;
                r.work = new Works(l, r.realm, lot, p);
            }
            case 3 -> {
                // the people, by the houses; then a look at everything as it is
                if (r.people.isEmpty()) {
                    BlockPos at = Works.door(r.realm.lots.get(0));
                    List<BlockPos> room = new ArrayList<>();            // on the grass by the door, not on the lamp beside it
                    for (BlockPos q : BlockPos.betweenClosed(at.offset(-8, 0, -8), at.offset(8, 0, 8))) {
                        int g = Land.ground(l, q.getX(), q.getZ());
                        if (g != Land.WET && g != Land.BUILT && Math.abs(g - at.getY()) < 4 && l.getHeight(Heightmap.Types.MOTION_BLOCKING, q.getX(), q.getZ()) == g + 1) {
                            room.add(new BlockPos(q.getX(), g + 1, q.getZ()));
                        }
                    }
                    room.sort(java.util.Comparator.comparingDouble(q -> q.distSqr(at)));
                    for (int i = 0; i < 6; i++) {
                        Villager v = EntityType.VILLAGER.create(l);
                        BlockPos q = room.isEmpty() ? at.above() : room.get(i % room.size());
                        v.moveTo(q.getX() + .5, q.getY(), q.getZ() + .5, 0, 0);
                        v.setPersistenceRequired();
                        l.addFreshEntity(v);
                        r.people.add(v);
                    }
                    return;
                }
                if (now - r.since < 100) {
                    return;
                }
                BlockPos c = r.realm.center;
                for (int x = c.getX() - 64; x <= c.getX() + 64; x++) {
                    for (int z = c.getZ() - 64; z <= c.getZ() + 64; z++) {
                        int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                        if (Land.earth(l.getBlockState(new BlockPos(x, y - 1, z)))) {  // (a trunk that is felled is no hole in the ground)
                            r.grass.put(BlockPos.asLong(x, 0, z), y);
                        }
                    }
                }
                for (Lot o : r.realm.lots) {
                    Plan p = Plan.of(l, r.realm, o.plan);
                    for (Plan.Part q : p.parts) {
                        BlockPos b = p.at(q, o.turn, o.x, o.y, o.z);
                        if (!q.state().isAir() && !(q.state().getBlock() instanceof net.minecraft.world.level.block.BushBlock) && !(q.state().getBlock() instanceof net.minecraft.world.level.block.FarmBlock)) {
                            r.houses.put(b, l.getBlockState(b));
                        }
                    }
                }
                int n = Mine.staff(l, r.realm, r.people);
                Realms.LOG.info("MINERS-BEGIN {\"at\":\"{}\",\"mine\":\"{}\",\"hired\":{},\"furnaces\":\"{}\"}", c.toShortString(), r.realm.lots.get(3).middle().toShortString(), n, Mine.furnaces(l, r.realm));
                if (n < 1) {
                    r.failed.add("nobody was hired");
                }
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 500);
                l.getServer().tickRateManager().requestGameToSprint(LONG + 400);
                r.began = now;
                r.stage = 4;
            }
            case 4 -> {
                if (now % 20 == 0) {
                    watch(r, now);
                }
                if (now % 40 == 0 && r.broke < 6) {                     // the moment something of a house goes: what took it?
                    for (var h : r.houses.entrySet()) {
                        if (r.known.contains(h.getKey()) || l.getBlockState(h.getKey()).is(h.getValue().getBlock())) {
                            continue;
                        }
                        r.known.add(h.getKey());
                        r.broke++;
                        int fire = 0;
                        for (BlockPos q : BlockPos.betweenClosed(h.getKey().offset(-6, -4, -6), h.getKey().offset(6, 6, 6))) {
                            fire += l.getBlockState(q).getBlock() instanceof net.minecraft.world.level.block.BaseFireBlock ? 1 : 0;
                        }
                        Realms.LOG.info("MINER-HOUSE {\"t\":{},\"was\":\"{}\",\"is\":\"{}\",\"at\":\"{}\",\"fires\":{},\"storm\":{},\"near\":\"{}\"}", now - r.began, h.getValue().getBlock(), l.getBlockState(h.getKey()).getBlock(), h.getKey().toShortString(), fire, l.isThundering(),
                            l.getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, new net.minecraft.world.phys.AABB(h.getKey()).inflate(8)).stream().map(x -> EntityType.getKey(x.getType()).getPath() + "/" + (x instanceof Villager v ? v.getVillagerData().getProfession() + ":" + v.getMainHandItem() : "")).toList());
                        if (r.broke >= 6) {
                            break;
                        }
                    }
                }
                if (now % 400 == 0) {
                    Mine.fuel(l, r.realm);
                }
                if (l.getDayTime() % 24000 == 18000) {                  // midnight: who sleeps, and what keeps the others from it
                    for (Villager v : r.people) {
                        BlockPos h = v.getBrain().getMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.HOME).map(net.minecraft.core.GlobalPos::pos).orElse(null);
                        net.minecraft.world.level.pathfinder.Path w = h == null || !v.isAlive() || v.isSleeping() ? null : v.getNavigation().createPath(h, 1);
                        Realms.LOG.info("MINER-NIGHT {\"miner\":{},\"alive\":{},\"asleep\":{},\"at\":\"{}\",\"bed\":\"{}\",\"is\":\"{}\",\"far\":{},\"way\":\"{}\",\"doing\":\"{}\"}", v.isAlive() && VillagerIndustry.miner(v), v.isAlive(), v.isSleeping(), v.blockPosition().toShortString(),
                            h == null ? "-" : h.toShortString(), h == null ? "-" : l.getBlockState(h), h == null ? -1 : (int) Math.sqrt(h.distSqr(v.blockPosition())),
                            w == null ? "none" : w.getNodeCount() + (w.canReach() ? " there" : " not there, to " + (w.getEndNode() == null ? "-" : w.getEndNode().asBlockPos().toShortString())), v.getBrain().getActiveNonCoreActivity().map(Object::toString).orElse("-"));
                    }
                }
                if (now % 4000 == 0) {
                    Mine.staff(l, r.realm, r.people.stream().filter(Villager::isAlive).toList());
                    for (Villager v : r.people) {
                        if (v.isAlive() && VillagerIndustry.miner(v)) {
                            Realms.LOG.info("MINER-STEP {\"t\":{},\"at\":\"{}\",\"status\":\"{}\"}", now - r.began, v.blockPosition().subtract(r.realm.center).toShortString(), VillagerIndustry.status(v).replace('"', '\'').replace('\n', ' '));
                        }
                    }
                }
                if (now - r.began > LONG) {
                    judge(r);
                    end(r);
                }
            }
            default -> end(r);
        }
    }

    /** While the test runs: who of its people dies, and of what. */
    @SubscribeEvent
    public static void died(net.neoforged.neoforge.event.entity.living.LivingDeathEvent e) {
        if (run != null && e.getEntity() instanceof Villager v && run.people.contains(v)) {
            Realms.LOG.info("MINER-DIED {\"at\":\"{}\",\"of\":\"{}\",\"by\":\"{}\",\"miner\":{}}", v.blockPosition().toShortString(), e.getSource().getMsgId(), e.getSource().getEntity() == null ? "-" : EntityType.getKey(e.getSource().getEntity().getType()).getPath(), VillagerIndustry.miner(v));
        }
    }

    private static int said;

    /** While the test runs: what he could not dig, and why (the base's own questions, one by one). */
    static void why(ServerLevel l, Villager v, BlockPos p, net.minecraft.world.item.ItemStack tool) {
        if (run == null || said >= 60) {
            return;
        }
        said++;
        BlockState s = l.getBlockState(p);
        StringBuilder w = new StringBuilder();
        w.append(jp.oror.reborn.village.BuildingGuard.minerMay(l, p) ? "" : "guarded ");
        w.append(v.distanceToSqr(net.minecraft.world.phys.Vec3.atCenterOf(p)) > 12.25 ? "far " : "");
        w.append(l.getBlockEntity(p) != null ? "holds something " : "");
        w.append(!s.getFluidState().isEmpty() ? "is wet " : "");
        w.append(jp.oror.reborn.VillageReputation.villageOwned(l, p) ? "the village's " : "");
        w.append(tool.isCorrectToolForDrops(s) ? "" : "wrong tool " + tool + " ");
        for (net.minecraft.core.Direction d : net.minecraft.core.Direction.values()) {
            w.append(l.getFluidState(p.relative(d)).isEmpty() ? "" : "wet beside ");
        }
        net.minecraft.world.SimpleContainer c = VillagerIndustry.cargo(v);
        int full = 0;
        for (int i = 0; i < c.getContainerSize(); i++) {
            full += c.getItem(i).isEmpty() ? 0 : 1;
        }
        Realms.LOG.info("MINER-NO {\"at\":\"{}\",\"block\":\"{}\",\"why\":\"{}\",\"cargo\":\"{}/{}\",\"ore\":{}}", p.toShortString(), net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()), w.toString().trim(), full, c.getContainerSize(), VillagerIndustry.ore(s));
    }

    private static void watch(Run r, long now) {
        for (Villager v : r.people) {
            if (!v.isAlive() || !VillagerIndustry.miner(v)) {
                continue;
            }
            CompoundTag d = VillagerIndustry.data(v);
            String s = d.getString("State");
            r.did.computeIfAbsent(v.getUUID(), k -> new TreeMap<>()).merge(s.isEmpty() ? "-" : s, 1, Integer::sum);
            r.asleep += v.isSleeping() ? 1 : 0;
            r.homeless += v.getBrain().getMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.HOME).isEmpty() ? 1 : 0;
            r.deepest = Math.min(r.deepest, v.getBlockY());
            BlockPos b = v.blockPosition();
            int[] still = r.still.computeIfAbsent(v.getUUID(), k -> new int[1]);
            boolean means = s.contains("移動") || s.contains("戻って") || s.contains("運んで") || s.contains("掘削できない");
            if (means && b.equals(r.last.get(v.getUUID()))) {
                if (++still[0] == 60) {                                 // a minute on one spot, and he wants to go somewhere
                    r.stuck++;
                    Realms.LOG.info("MINER-STUCK {\"t\":{},\"at\":\"{}\",\"from\":\"{}\",\"target\":\"{}\",\"state\":\"{}\",\"in\":\"{}\",\"under\":\"{}\"}", now - r.began, b.toShortString(), VillagerIndustry.station(v),
                        d.contains("Target") ? BlockPos.of(d.getLong("Target")).toShortString() : "-", s, r.level.getBlockState(b).getBlock(), r.level.getBlockState(b.below()).getBlock());
                }
            } else {
                still[0] = 0;
            }
            r.last.put(v.getUUID(), b);
        }
    }

    private static void judge(Run r) {
        ServerLevel l = r.level;
        int ores = 0, blocks = 0, goods = 0, miners = 0, alive = 0;
        for (Villager v : r.people) {
            alive += v.isAlive() ? 1 : 0;
            CompoundTag d = VillagerIndustry.data(v);
            if (r.did.containsKey(v.getUUID())) {
                miners++;
                ores += d.getInt("OresMined");
                blocks += d.getInt("BlocksMined");
                goods += d.getInt("ProductsCollected");
                Realms.LOG.info("MINER {\"alive\":{},\"ores\":{},\"blocks\":{},\"products\":{},\"did\":\"{}\"}", v.isAlive(), d.getInt("OresMined"), d.getInt("BlocksMined"), d.getInt("ProductsCollected"), r.did.get(v.getUUID()));
            }
        }
        int sunk = 0, broken = 0;
        StringBuilder what = new StringBuilder();
        for (var g : r.grass.entrySet()) {
            int x = BlockPos.getX(g.getKey()), z = BlockPos.getZ(g.getKey());
            if (l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) < g.getValue() - 1) {
                sunk++;
                if (sunk <= 5) {
                    what.append(" sunk@").append(x).append(',').append(z);
                }
            }
        }
        for (var h : r.houses.entrySet()) {
            BlockState s = l.getBlockState(h.getKey());
            if (!s.is(h.getValue().getBlock())) {
                broken++;
                if (broken <= 6) {
                    what.append(' ').append(h.getValue().getBlock()).append('@').append(h.getKey().toShortString().replace(" ", ""));
                }
            }
        }
        Map<String, Integer> store = new TreeMap<>();
        for (BlockPos f : Mine.furnaces(l, r.realm)) {
            for (BlockPos p : BlockPos.betweenClosed(f.offset(-7, -2, -7), f.offset(7, 3, 7))) {
                if (l.getBlockEntity(p) instanceof Container c && !(l.getBlockEntity(p) instanceof net.minecraft.world.level.block.entity.FurnaceBlockEntity)) {
                    for (int i = 0; i < c.getContainerSize(); i++) {
                        if (!c.getItem(i).isEmpty()) {
                            store.put(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(c.getItem(i).getItem()).getPath(), store.getOrDefault(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(c.getItem(i).getItem()).getPath(), 0) + c.getItem(i).getCount());
                        }
                    }
                }
            }
            break;
        }
        if (ores < 10) {
            r.failed.add("only " + ores + " ores");
        }
        if (goods < 5) {
            r.failed.add("only " + goods + " products");
        }
        if (r.asleep < 60) {
            r.failed.add("they do not sleep");
        }
        if (r.stuck > 2) {
            r.failed.add("stuck " + r.stuck + " times");
        }
        if (sunk > 0) {
            r.failed.add("the ground fell in at " + sunk);
        }
        if (broken > 0) {
            r.failed.add("their houses are broken in " + broken + " places");
        }
        if (alive < r.people.size()) {
            // (r114: three "died" twice, and none of them of anything) one who has walked out of the ground the test holds loaded is not dead
            long gone = r.people.stream().filter(v -> !v.isAlive() && v.getRemovalReason() == net.minecraft.world.entity.Entity.RemovalReason.UNLOADED_TO_CHUNK).count();
            r.people.stream().filter(v -> !v.isAlive()).forEach(v -> Realms.LOG.info("MINER-GONE {\"at\":\"{}\",\"why\":\"{}\",\"health\":{}}", v.blockPosition().toShortString(), v.getRemovalReason(), v.getHealth()));
            if (r.people.size() - alive - gone > 0) {
                r.failed.add((r.people.size() - alive - gone) + " died");
            }
        }
        Realms.LOG.info("MINERS {\"miners\":{},\"alive\":{},\"ores\":{},\"blocks\":{},\"products\":{},\"asleepSeconds\":{},\"withoutBed\":{},\"stuck\":{},\"deepest\":{},\"sunk\":{},\"broken\":{},\"chests\":\"{}\",\"where\":\"{}\"}", miners, alive, ores, blocks, goods, r.asleep, r.homeless, r.stuck,
            r.deepest - r.realm.center.getY(), sunk, broken, store, what.toString().trim());
        Lot o = r.realm.lots.get(3);
        WorldShot.take(l, "site_mine", new BoundingBox(o.x - 34, o.y - 40, o.z - 34, o.x + 46, o.y + 22, o.z + 46), 2);
    }

    private static void end(Run r) {
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        r.people.forEach(net.minecraft.world.entity.Entity::discard);
        Realms.get(r.level).all().remove(r.realm);
        run = null;
        Realms.LOG.info("MINERS-RESULT {\"failed\":\"{}\",\"pass\":{}}", String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
