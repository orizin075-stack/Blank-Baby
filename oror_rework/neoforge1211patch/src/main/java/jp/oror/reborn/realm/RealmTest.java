package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import jp.oror.reborn.ci.TestGround;
import jp.oror.reborn.ci.WorldShot;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113) CI check "realms" (/oror realms test, REALMS-RESULT), the user: "村人や邪悪な村人はきちんと銃を作ったり建物建築したり新しい
 * 村の場所を探したりして建築する？ 王国の発展まで行ける？ 検証して". Eight villagers, then eight illagers, come to a stretch of natural
 * land; their days run fast (Realms.hurry). Each must build its way up from a camp to a castle on that land, make guns, send
 * people out who found a second place that is built too, and proclaim its kingdom. Pictures of both are taken.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class RealmTest {
    private static final int LONGEST = 12000;
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int side = -1;
        long began;
        Realm realm, child;
        BlockPos about, hole;
        Mob pit;
        boolean freed;
        boolean sent;
        // the hands (first): the villagers', the illagers'
        int hands;
        boolean stuffed, tidy, wooded;
        final java.util.List<BlockPos> wood = new java.util.ArrayList<>();
        int chores, vanished, counted;
        Map<String, Integer> had;
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>(), steps = new ArrayList<>();
        int stage;
        // the town's defence (the villagers' only): do they draw the guns they made, and fire them?
        long defendAt;
        int withGuns, drawn, shotsBefore, shots, folk, met;
        final List<Mob> foes = new ArrayList<>();
    }

    private RealmTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("realms")
            .executes(c -> list(c.getSource()))
            .then(Commands.literal("test").requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource())))
            .then(Commands.literal("found").requires(s -> s.hasPermission(2))
                .then(Commands.literal("village").executes(c -> found(c.getSource(), false)))
                .then(Commands.literal("camp").executes(c -> found(c.getSource(), true))))));
    }

    /** /oror realms: the places that grow, and how far they have come. */
    private static int list(CommandSourceStack src) {
        ServerLevel level = src.getServer().overworld();
        BlockPos at = BlockPos.containing(src.getPosition());
        List<Realm> all = Realms.get(level).all();
        if (all.isEmpty()) {
            src.sendSuccess(() -> Component.literal("育っている村や拠点は、まだありません（村人4人以上の村に近づくと育ちはじめます）"), false);
            return 0;
        }
        for (Realm r : all) {
            src.sendSuccess(() -> Component.literal((r.dark ? "§8" : "§a") + Realms.name(level, r) + "§r　" + r.title() + "　住人" + r.head + "　建物" + r.lots.size() + "　銃" + Realms.get(level).guns(level, r)
                + "　" + Realms.way(at, r.center) + "へ" + (int) Math.sqrt(at.distSqr(r.center)) + "ブロック" + (r.work == null ? "" : "　建築中：" + r.work.plan)), false);
        }
        return all.size();
    }

    private static int found(CommandSourceStack src, boolean dark) {
        BlockPos at = BlockPos.containing(src.getPosition());
        Realms.plant(src.getServer().overworld(), dark, at, 6);
        src.sendSuccess(() -> Component.literal((dark ? "邪悪な村人" : "村人") + "6人がこの地に向かっています"), true);
        return 1;
    }

    private static int start(CommandSourceStack src) {
        if (run != null) {
            return 0;
        }
        run = new Run();
        run.level = src.getServer().overworld();
        resultLogged = false;
        return 1;
    }

    private static void force(Run r, BlockPos c, int chunks) {
        for (int x = -chunks; x <= chunks; x++) {
            for (int z = -chunks; z <= chunks; z++) {
                ChunkPos p = new ChunkPos((c.getX() >> 4) + x, (c.getZ() >> 4) + z);
                if (r.level.setChunkForced(p.x, p.z, true)) {
                    r.forced.add(p);
                }
            }
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r);
        } catch (RuntimeException ex) {
            Realms.LOG.error("REALMS test", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static void step(Run r) {
        ServerLevel level = r.level;
        long now = level.getGameTime();
        if (r.hands < 2) {
            hands(r, level, now);
            return;
        }
        if (r.realm == null) {
            r.side++;
            if (r.side > 1) {
                end(r);
                return;
            }
            BlockPos at = TestGround.dry(level, r.side == 0 ? -5200 : -5200, r.side == 0 ? 3400 : 6200, 56, 170);
            force(r, at, 6);
            Realms.hurry = true;
            Realms.seaside = r.side == 0;                              // the villagers' castle in the water, if there is some by them
            r.realm = Realms.plant(level, r.side == 1, at, 8);
            r.realm.style = r.side == 0 ? "folk_kara" : "dark_ash";          // (two of the newer countries)
            r.child = null;
            r.sent = false;
            r.began = now;
            r.stage = 0;
            Realms.LOG.info("REALMS-BEGIN {\"dark\":{},\"at\":\"{}\"}", r.side == 1, at.toShortString());
            return;
        }
        Realm m = r.realm;
        if (m.stage() != r.stage) {
            r.stage = m.stage();
            r.steps.add(m.title() + "@" + (now - r.began));
        }
        if (!r.sent && m.next >= Realm.STAGES[2] && m.head >= 6) {
            m.nextFound = now;
            r.sent = true;
        }
        if (r.sent && m.daughters == 0 && m.trek == null && m.nextFound > now + 1000 && !Realms.get(level).seeking()) {
            m.nextFound = now + 100;                                   // no ground found the first time: they look again
        }
        if (r.child == null) {
            for (Realm c : Realms.get(level).all()) {
                if (m.id.equals(c.parent)) {
                    r.child = c;
                    force(r, c.center, 6);
                    r.steps.add("founded@" + (now - r.began) + " " + (int) Math.sqrt(c.center.distSqr(m.center)) + " blocks away");
                }
            }
        }
        if (r.child != null && r.child.settled && !r.child.center.equals(r.about)) {
            r.about = r.child.center;                                  // they settle where the ground is good, sixty blocks from where they were sent: the land about it too
            force(r, r.about, 6);
        }
        boolean gone = !Realms.get(level).all().contains(m);
        boolean whole = m.kingdom && r.child != null && r.child.next >= Realm.STAGES[0] && Realms.get(level).guns(level, m) > 0 && m.next >= Realm.WORKS.size() && m.made > 0 && (!m.dark || m.bred > 0);
        if (whole || gone || now - r.began > LONGEST) {
            if (!m.dark && !gone && !defence(r, m, now)) {
                return;
            }
            report(r, m, now, gone);
        }
    }

    /** Who of them fell while it was looked at, and by whose hand. */
    @SubscribeEvent
    public static void fell(net.neoforged.neoforge.event.entity.living.LivingDeathEvent e) {
        if (run != null && e.getEntity() instanceof Mob m && !m.level().isClientSide && m.getPersistentData().hasUUID(Realms.KEY)) {
            Realms.LOG.info("REALM-DEATH {\"who\":\"{}\",\"at\":\"{}\",\"of\":\"{}\",\"by\":\"{}\"}", net.minecraft.world.entity.EntityType.getKey(m.getType()).getPath(), m.blockPosition().toShortString(), e.getSource().getMsgId(),
                e.getSource().getEntity() == null ? "-" : net.minecraft.world.entity.EntityType.getKey(e.getSource().getEntity().getType()).getPath());
        }
    }

    /** (r113, the user: "村人に銃持たせる処理とかどうなったん") The guns are made, and lie in the villagers' pockets in peace: six husks come upon the town. True when it is over. */
    private static boolean defence(Run r, Realm m, long now) {
        ServerLevel l = r.level;
        List<net.minecraft.world.entity.npc.Villager> folk = new ArrayList<>();
        for (Mob x : Realms.get(l).people(l, m)) {
            if (x instanceof net.minecraft.world.entity.npc.Villager v && !v.isBaby()) {
                folk.add(v);
            }
        }
        if (r.defendAt == 0) {
            if (folk.size() < 8 && now - r.began < LONGEST) {           // (r114: a town that was a kingdom before its first child was born had four people in it, three of them sixty blocks off) as many as such a town has
                return false;
            }
            r.defendAt = now;
            r.folk = folk.size();
            r.withGuns = (int) folk.stream().filter(jp.oror.reborn.RealmBridge::hasGun).count();
            r.shotsBefore = folk.stream().mapToInt(jp.oror.reborn.RealmBridge::shots).sum();
            l.setDayTime(l.getDayTime() / 24000 * 24000 + 3000);
            for (int i = 0; i < 6; i++) {
                double a = i * Math.PI / 3;
                int x = m.center.getX() + (int) (Math.cos(a) * 15), z = m.center.getZ() + (int) (Math.sin(a) * 15);
                Mob h = net.minecraft.world.entity.EntityType.HUSK.create(l);
                if (h != null) {
                    h.moveTo(x + .5, l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z + .5, 0, 0);
                    h.setPersistenceRequired();
                    // hard ones: the town's gunners had put down six common husks in three seconds, before a villager had his gun up
                    h.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(300);
                    h.setHealth(300);
                    l.addFreshEntity(h);
                    r.foes.add(h);
                }
            }
            return false;
        }
        r.drawn = Math.max(r.drawn, (int) folk.stream().filter(v -> net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(v.getMainHandItem().getItem()).getNamespace().equals("superbwarfare")).count());
        r.shots = Math.max(r.shots, folk.stream().mapToInt(jp.oror.reborn.RealmBridge::shots).sum() - r.shotsBefore);
        long left = r.foes.stream().filter(h -> h.isAlive() && !h.isRemoved()).count();
        if (now % 5 == 0 && r.met == 0) {
            r.met = (int) folk.stream().filter(v -> jp.oror.reborn.RealmBridge.hasGun(v) && !v.isSleeping() && r.foes.stream().anyMatch(h -> h.isAlive() && v.hasLineOfSight(h)
                && (h.distanceToSqr(v) < 25 || h.distanceToSqr(v) < 196 && h instanceof Mob e && e.getTarget() != null))).count();     // (as VillageAI.foe: one that hunts somebody within sixteen blocks, or any within six; a husk twenty blocks off, seen for a moment, is nobody's business)
        }
        if ((now - r.defendAt) % 80 == 40) {
            for (net.minecraft.world.entity.npc.Villager v : folk) {
                Mob near = r.foes.stream().filter(h -> h.isAlive() && !h.isRemoved()).min(java.util.Comparator.comparingDouble(v::distanceToSqr)).orElse(null);
                Realms.LOG.info("REALM-GUNNER {\"t\":{},\"who\":\"{}\"}", now - r.defendAt, jp.oror.reborn.RealmBridge.about(v, near));
            }
        }
        if (left > 0 && now - r.defendAt < 1200) {
            return false;
        }
        // (r114: of a town of three, all of them at home sixty blocks off, nobody saw a husk before the gunners had them) only who had one before him can have left his gun in his pocket
        boolean pass = r.withGuns == 0 || r.met == 0 || r.drawn > 0 && r.shots > 0;
        Realms.LOG.info("REALM-DEFENCE-MET {}", r.met);
        Realms.LOG.info("REALM-DEFENCE {\"place\":\"{}\",\"villagers\":{},\"withGuns\":{},\"drawn\":{},\"rounds\":{},\"husks\":{},\"left\":{},\"ticks\":{},\"pass\":{}}", Realms.name(l, m), r.folk, r.withGuns, r.drawn, r.shots, r.foes.size(), left, now - r.defendAt, pass);
        if (!pass) {
            r.failed.add("the guns stay in their pockets");
        }
        r.foes.forEach(Entity::discard);
        return true;
    }

    /**
     * (r113, the user: "木の伐採や地面の整地とかきちんと自分で行うように 建築やチェスト整理とかできてる？") At their own pace, with material enough: eight of them build a store,
     * cut the trees round their middle, carry the wood in, lay the path and put a jumble of things in the chests in order. How much of it was done by a hand that was there.
     */
    private static void hands(Run r, ServerLevel level, long now) {
        boolean dark = r.hands == 1;
        if (r.realm == null) {
            BlockPos at = level(level, -5200, dark ? 11400 : 8800);
            force(r, at, 6);
            Realms.hurry = false;
            level.setDayTime(level.getDayTime() / 24000 * 24000 + 1000);
            level.setWeatherParameters(24000, 0, false, false);
            r.realm = Realms.plant(level, dark, at, 8);
            r.realm.next = Realm.WORKS.indexOf("store") - 1;                       // the square is laid out first, whatever comes
            r.realm.store = 1500;
            r.realm.nextFound = now + 100000;
            r.realm.nextGarden = now + 100000;                                    // (r114) and nothing between the houses: it is the store that is wanted
            r.stuffed = r.tidy = r.wooded = false;
            r.wood.clear();
            r.chores = r.vanished = 0;
            r.began = now;
            Crew.laid = Crew.moved = Crew.felled = Crew.hauled = Crew.paved = Crew.gathered = Crew.afar = Crew.pulled = Keeper.carried = Keeper.rounds = 0;
            Realms.LOG.info("REALM-HANDS-BEGIN {\"dark\":{},\"at\":\"{}\"}", dark, at.toShortString());
            return;
        }
        Realm m = r.realm;
        long t = now - r.began;
        if (!r.wooded && m.settled) {
            r.wooded = true;
            int stood = 0;                                              // nine that stand there (on a river's bank seven of them had found no ground)
            for (int i = 0; i < 90 && stood < 9; i++) {
                double a = i * 0.7, d = 25 - i % 5 * 2;
                int x = m.center.getX() + (int) (Math.cos(a) * d), z = m.center.getZ() + (int) (Math.sin(a) * d);
                if (tree(level, x, z)) {
                    stood++;
                    r.wood.add(Works.trunk(level, x, z));
                }
            }
            Realms.LOG.info("REALM-WOOD {\"side\":\"{}\",\"planted\":{}}", dark ? "dark" : "folk", stood);
        }
        // what became of each of the nine: the crew's axe, a villager's own chore (he fells what stands within five blocks of him), or neither
        r.wood.removeIf(w -> {
            if (w != null && level.getBlockState(w).is(net.minecraft.tags.BlockTags.LOGS)) {
                return false;
            }
            if (w != null) {
                var by = level.getNearestEntity(net.minecraft.world.entity.npc.AbstractVillager.class, net.minecraft.world.entity.ai.targeting.TargetingConditions.forNonCombat().ignoreLineOfSight().ignoreInvisibilityTesting(), null, w.getX() + .5, w.getY(), w.getZ() + .5, new net.minecraft.world.phys.AABB(w).inflate(10));
                boolean crew = Crew.felled > r.counted, near = by != null && by.distanceToSqr(w.getX() + .5, w.getY(), w.getZ() + .5) < 64;
                if (!crew && near) {
                    r.chores++;
                } else if (!crew) {
                    r.vanished++;
                }
                Realms.LOG.info("REALM-TREE {\"side\":\"{}\",\"t\":{},\"at\":\"{}\",\"by\":\"{}\",\"villager\":{}}", dark ? "dark" : "folk", t, w.toShortString(), crew ? "crew" : near ? "chore" : "nobody",
                    by == null ? -1 : (int) by.distanceToSqr(w.getX() + .5, w.getY(), w.getZ() + .5));
            }
            return true;
        });
        r.counted = Crew.felled;
        if (!dark && r.pit == null && t > 700 && m.crew != null && !m.crew.hands.isEmpty()) {
            // one of them falls down a shaft that closes over him
            r.pit = m.crew.hands.get(0).mob;
            BlockPos c = m.center.offset(22, 0, 22);
            int g = Land.ground(level, c.getX(), c.getZ());
            r.hole = new BlockPos(c.getX(), (g == Land.WET || g == Land.BUILT ? m.center.getY() - 1 : g) - 7, c.getZ());
            for (BlockPos p : BlockPos.betweenClosed(r.hole.offset(-1, -1, -1), r.hole.offset(1, 2, 1))) {
                boolean in = p.getX() == r.hole.getX() && p.getZ() == r.hole.getZ() && p.getY() >= r.hole.getY() && p.getY() < r.hole.getY() + 2;
                level.setBlock(p, (in ? net.minecraft.world.level.block.Blocks.AIR : net.minecraft.world.level.block.Blocks.STONE).defaultBlockState(), 2);
            }
            r.pit.teleportTo(r.hole.getX() + .5, r.hole.getY(), r.hole.getZ() + .5);
        }
        if (r.pit != null && !r.freed && r.pit.isAlive() && r.pit.getY() > r.hole.getY() + 4) {
            r.freed = true;
            Realms.LOG.info("REALM-OUT-OF-THE-PIT {\"t\":{}}", t);
        }
        if (!r.stuffed && m.has("store")) {
            r.stuffed = true;
            var chests = Keeper.chests(level, m);
            String[] things = {"bread 5", "oak_log 10", "cobblestone 30", "iron_ingot 7", "bread 9", "stone 12", "iron_sword 1", "oak_planks 20", "iron_ingot 11", "wheat 8", "coal 6", "cobblestone 40", "arrow 16", "string 3", "iron_ingot 20", "arrow 9"};
            for (int i = 0; i < things.length && !chests.isEmpty(); i++) {
                String[] q = things[i].split(" ");
                chests.get(i % Math.min(4, chests.size())).setItem(3 + i % 23, new net.minecraft.world.item.ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.get(net.minecraft.resources.ResourceLocation.withDefaultNamespace(q[0])), Integer.parseInt(q[1])));
            }
            r.had = stock(level, m);
            if (m.crew != null) {
                m.crew.keeper.next = 0;
            }
        }
        if (dark && t % 20 == 0) {
            // (r113, a village's guards from over the hill put all eight of them down at their work, as guards should) what is measured here is their hands
            for (Mob g : level.getEntitiesOfClass(Mob.class, new AABB(m.center).inflate(128, 60, 128), x -> net.minecraft.world.entity.EntityType.getKey(x.getType()).toString().equals("guardvillagers:guard"))) {
                g.discard();
            }
        }
        if (t % 600 == 0) {
            StringBuilder who = new StringBuilder();
            if (m.crew != null) {
                for (Crew.Hand h : m.crew.hands) {
                    who.append(String.format(Locale.ROOT, "%s%s @%s %s", who.isEmpty() ? "" : "; ", net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(h.mob.getMainHandItem().getItem()).getPath(), h.mob.blockPosition().toShortString(), h.tree != null ? "tree" : !h.load.isEmpty() ? "load" : h.climb != null ? "climbs to " + h.climb.toShortString() : h.own != null && h.lost > 0 ? "to " + h.own.at().toShortString() + " lost " + h.lost + " tries " + h.tries : ""));
                }
            }
            Realms.LOG.info("REALM-HANDS-STEP {\"t\":{},\"work\":\"{} {}\",\"laid\":{},\"moved\":{},\"felled\":{},\"hauled\":{},\"paved\":{},\"gathered\":{},\"afar\":{},\"pulled\":{},\"rounds\":{},\"store\":{},\"head\":{},\"hands\":\"{}\"}", t,
                m.work == null ? "-" : m.work.plan, m.work == null ? 0 : m.work.step, Crew.laid, Crew.moved, Crew.felled, Crew.hauled, Crew.paved, Crew.gathered, Crew.afar, Crew.pulled, Keeper.rounds, (int) m.store, m.head, who);
        }
        boolean all = m.has("store") && m.next > Realm.WORKS.indexOf("clear:0") && Crew.felled + r.chores >= 3 && Crew.laid > 200 && (dark || Keeper.rounds > 0);
        if (!all && t < 24000) {
            if (level.getDayTime() % 24000 > 9000) {                    // (r114) the houses are four times as large and take longer: it is their hands that are measured, not their sleep
                level.setDayTime(level.getDayTime() / 24000 * 24000 + 3000);
            }
            return;
        }
        boolean tidy = dark || m.crew != null && Keeper.rounds > 0;
        Map<String, Integer> is = stock(level, m);
        boolean kept = r.had != null && java.util.stream.Stream.of("iron_ingot", "iron_sword", "arrow", "string").allMatch(k -> r.had.getOrDefault(k, 0).equals(is.getOrDefault(k, 0)));
        int kinds = 0;
        for (var c : Keeper.chests(level, m)) {
            java.util.Set<Keeper.Sort> in = new java.util.HashSet<>();
            for (int i = 0; i < c.getContainerSize(); i++) {
                if (!c.getItem(i).isEmpty()) {
                    in.add(Keeper.sort(c.getItem(i)));
                }
            }
            kinds = Math.max(kinds, in.size());
        }
        boolean pass = (r.pit == null || r.freed) && Crew.laid > 200 && Crew.moved > 0 && Crew.felled + r.chores >= 3 && Crew.paved > 0 && tidy && kept && Crew.afar * 10 < Crew.laid + Crew.moved && m.has("store");
        Realms.LOG.info("REALM-HANDS {\"side\":\"{}\",\"ticks\":{},\"laid\":{},\"earthMoved\":{},\"treesCut\":{},\"asChores\":{},\"treesByNobody\":{},\"logsCarried\":{},\"path\":{},\"treesBeyond\":{},\"withoutHands\":{},\"pulledOut\":{},\"outOfThePit\":{},\"tidyRounds\":{},\"stacksSorted\":{},\"mostKindsInAChest\":{},\"nothingLost\":{},\"built\":{},\"pass\":{}}",
            dark ? "dark" : "folk", t, Crew.laid, Crew.moved, Crew.felled, r.chores, r.vanished, Crew.hauled, Crew.paved, Crew.gathered, Crew.afar, Crew.pulled, r.pit == null ? "-" : r.freed, Keeper.rounds, Keeper.carried, kinds, kept, m.lots.size(), pass);
        if (!pass) {
            r.failed.add("hands " + (dark ? "dark" : "folk"));
        }
        Realms.get(level).people(level, m).forEach(Entity::discard);
        Realms.get(level).remove(m);
        release(r);
        r.realm = null;
        r.hands++;
    }

    private static Map<String, Integer> stock(ServerLevel level, Realm m) {
        Map<String, Integer> o = new TreeMap<>();
        for (var c : Keeper.chests(level, m)) {
            for (int i = 0; i < c.getContainerSize(); i++) {
                if (!c.getItem(i).isEmpty()) {
                    o.merge(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(c.getItem(i).getItem()).getPath(), c.getItem(i).getCount(), Integer::sum);
                }
            }
        }
        return o;
    }

    /** The levelest land thereabouts, as a party of theirs would choose it (Land.promise). A mountain's flank had been taken for it, and half the crew sat in a gorge. */
    private static BlockPos level(ServerLevel l, int x, int z) {
        double least = Double.MAX_VALUE;
        BlockPos best = null;
        for (int dx = -480; dx <= 480; dx += 80) {
            for (int dz = -480; dz <= 480; dz += 80) {
                double w = Land.promise(l, x + dx, z + dz);
                if (w >= 0 && w < least && !jp.oror.reborn.worldgen.Apart.near(l, x + dx, z + dz, 110)) {
                    least = w;
                    best = new BlockPos(x + dx, l.getSeaLevel() + 1, z + dz);
                }
            }
        }
        return best != null ? best : TestGround.dry(l, x, z, 56, 170);
    }

    /** An oak, so that there is one to cut. */
    private static boolean tree(ServerLevel l, int x, int z) {
        int g = Land.ground(l, x, z);
        if (g == Land.WET || g == Land.BUILT || Works.trunk(l, x, z) != null || !l.getBlockState(new BlockPos(x + 1, g + 1, z)).getFluidState().isEmpty()) {
            return false;
        }
        var leaf = net.minecraft.world.level.block.Blocks.OAK_LEAVES.defaultBlockState().setValue(net.minecraft.world.level.block.LeavesBlock.DISTANCE, 1);
        for (BlockPos p : BlockPos.betweenClosed(x - 2, g + 4, z - 2, x + 2, g + 6, z + 2)) {
            if (l.getBlockState(p).isAir()) {
                l.setBlock(p, leaf, 2);
            }
        }
        for (int y = 1; y <= 5; y++) {
            l.setBlock(new BlockPos(x, g + y, z), net.minecraft.world.level.block.Blocks.OAK_LOG.defaultBlockState(), 2);
        }
        return true;
    }

    private static void report(Run r, Realm m, long now, boolean gone) {
        ServerLevel level = r.level;
        Map<String, Integer> built = new TreeMap<>();
        for (Realm.Lot l : m.lots) {
            built.merge(l.plan.replaceAll(":.*", ""), 1, Integer::sum);
        }
        int armed = 0, manned = 0;
        AABB in = new AABB(m.center).inflate(m.half + 16, 60, m.half + 16);
        for (Mob x : Realms.get(level).people(level, m)) {
            String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(x.getMainHandItem().getItem()).toString();
            armed += id.startsWith("superbwarfare:") ? 1 : 0;
        }
        for (Entity v : level.getEntitiesOfClass(Entity.class, in, x -> !(x instanceof LivingEntity) && !x.getPassengers().isEmpty())) {
            manned++;
        }
        int guns = Realms.get(level).guns(level, m);
        // the castle: does it stand on its quay, and is it dry within?
        int flooded = 0, hollow = 0, sea = 0;
        for (Realm.Lot l : m.lots) {
            if (l.plan.equals("keep")) {
                java.util.Set<BlockPos> floor = new java.util.HashSet<>();
                java.util.Set<BlockPos> own = new java.util.HashSet<>();     // the pool, the well, the runnels of fire its builders have put there
                Plan plan = Plan.of(level, m, "keep");
                for (Plan.Part q : plan == null ? List.<Plan.Part>of() : plan.parts) {
                    if (!q.state().getFluidState().isEmpty()) {
                        own.add(plan.at(q, l.turn, l.x, l.y, l.z));
                    }
                    if (q.y() == 0 && !q.state().isAir()) {              // (r114, a castle of eight sides: a pond beyond its wall, in the corner of its square, was "water inside")
                        BlockPos b = plan.at(q, l.turn, l.x, l.y, l.z);
                        floor.add(new BlockPos(b.getX(), 0, b.getZ()));
                    }
                }
                for (int x = l.x; x < l.x + l.w; x++) {
                    for (int z = l.z; z < l.z + l.d; z++) {
                        if (!floor.contains(new BlockPos(x, 0, z))) {
                            continue;
                        }
                        for (int y = l.y + 1; y <= l.y + 4; y++) {
                            flooded += level.getFluidState(new BlockPos(x, y, z)).isEmpty() || own.contains(new BlockPos(x, y, z)) ? 0 : 1;
                        }
                        if (level.getBlockState(new BlockPos(x, l.y, z)).getBlock() instanceof net.minecraft.world.level.block.LiquidBlock && !own.contains(new BlockPos(x, l.y, z))) {
                            hollow++;
                            BlockPos b = new BlockPos(x, l.y, z);
                            Realms.LOG.info("REALM-KEEP-HOLE {\"at\":\"{}\",\"from\":\"{}, {}, {}\",\"turn\":{},\"is\":\"{}\",\"over\":\"{}\",\"under\":\"{}\",\"planned\":\"{}\"}", b.toShortString(), l.x, l.y, l.z, l.turn, level.getBlockState(b),
                                level.getBlockState(b.above()), level.getBlockState(b.below()), plan == null ? "" : plan.parts.stream().filter(q -> q.y() == 0 && plan.at(q, l.turn, l.x, l.y, l.z).equals(b)).map(q -> q.state().toString()).findFirst().orElse("-"));
                        }
                        boolean under = false;
                        for (int y = l.y - 1; y > l.y - 14 && !under; y--) {
                            under = !level.getFluidState(new BlockPos(x, y, z)).isEmpty();
                        }
                        sea += under ? 1 : 0;
                    }
                }
                Realms.LOG.info("REALM-KEEP {\"side\":\"{}\",\"at\":\"{}\",\"columns\":{},\"overWater\":{},\"waterInside\":{},\"holesInFloor\":{}}", m.dark ? "dark" : "folk", l.middle().toShortString(), l.w * l.d, sea, flooded, hollow);
            }
        }
        Realms.seaside = false;
        List<Entity> machines = gone ? List.of() : Arsenal.machines(level, m);
        java.util.List<String> cannons = new ArrayList<>();
        // (the bastions stand where the ground lets them, round a castle on the water up to a hundred and fifty blocks out)
        for (Entity v : level.getEntitiesOfClass(Entity.class, in.inflate(130, 40, 130), x -> x.getTags().contains(jp.oror.reborn.vehicle.RoyalPilots.CREWED) && !x.getTags().contains(Arsenal.MACHINE))) {
            cannons.add(net.minecraft.world.entity.EntityType.getKey(v.getType()).getPath() + (v.getPassengers().isEmpty() ? "(empty)" : ""));
        }
        Realms.LOG.info("REALM-ARSENAL {\"side\":\"{}\",\"style\":\"{}\",\"made\":{},\"machines\":\"{}\",\"bred\":{},\"beasts\":{},\"cannons\":\"{}\"}", m.dark ? "dark" : "folk", m.style, m.made,
            machines.stream().map(v -> net.minecraft.world.entity.EntityType.getKey(v.getType()).getPath() + (v.getPassengers().isEmpty() ? "(empty)" : "")).toList(), m.bred, gone ? 0 : Arsenal.beasts(level, m).size(), cannons);
        boolean pass = !gone && m.made > 0 && (!m.dark || m.bred > 0) && flooded == 0 && hollow == 0 && m.kingdom && m.has("keep") && r.child != null && r.child.settled && r.child.lots.size() >= 2 && guns + armed > 0;       // (r119: every gun of forty-nine handed out, and none left in the store, was no fault)
        String side = m.dark ? "dark" : "folk";
        Realms.LOG.info(String.format(Locale.ROOT, "REALMS {\"side\":\"%s\",\"name\":\"%s\",\"title\":\"%s\",\"ticks\":%d,\"steps\":\"%s\",\"built\":\"%s\",\"next\":%d,\"work\":\"%s\",\"people\":%d,\"guns\":%d,\"armed\":%d,\"manned\":%d,"
            + "\"daughters\":%d,\"child\":\"%s\",\"childBuilt\":%d,\"childPeople\":%d,\"gone\":%s,\"pass\":%s}", side, Realms.name(level, m), m.title(), now - r.began, String.join(", ", r.steps), built, m.next,
            m.work == null ? "" : m.work.plan + " " + m.work.step, m.head, guns, armed, manned, m.daughters, r.child == null ? "none" : r.child.center.toShortString() + (r.child.settled ? "" : " not settled"),
            r.child == null ? 0 : r.child.lots.size(), r.child == null ? 0 : r.child.head, gone, pass));
        if (!pass) {
            r.failed.add(side);
        }
        shot(level, m, "realm_" + side);
        if (r.child != null && r.child.settled) {
            shot(level, r.child, "realm_" + side + "_daughter");
        }
        for (Realm x : new ArrayList<>(Realms.get(level).all())) {
            if (x == m || x == r.child) {
                Realms.get(level).people(level, x).forEach(Entity::discard);
                Realms.get(level).remove(x);
            }
        }
        release(r);
        r.realm = null;
        r.steps.clear();
    }

    private static void shot(ServerLevel level, Realm m, String name) {
        int h = Math.max(24, m.lots.stream().mapToInt(l -> Math.max(Math.abs(l.x - m.center.getX()), Math.abs(l.z - m.center.getZ())) + 16).max().orElse(24));
        h = Math.min(h, 88);
        WorldShot.take(level, name, new BoundingBox(m.center.getX() - h, m.center.getY() - 4, m.center.getZ() - h, m.center.getX() + h, m.center.getY() + 44, m.center.getZ() + h), 4);
    }

    private static void release(Run r) {
        for (ChunkPos p : r.forced) {
            r.level.setChunkForced(p.x, p.z, false);
        }
        r.forced.clear();
        Realms.hurry = false;
    }

    private static void end(Run r) {
        release(r);
        run = null;
        Realms.LOG.info("REALMS-RESULT {\"failed\":\"{}\",\"pass\":{}}", String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
