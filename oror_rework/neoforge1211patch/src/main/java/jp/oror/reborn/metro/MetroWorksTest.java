package jp.oror.reborn.metro;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** CI check "metroworks" (/oror metroworkstest, METRO-WORKS-RESULT): each counter of the three cities stands on open paving, and does what its sign says to one who comes with money; the races are run to their end on their courses. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroWorksTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Metro");
    public static volatile boolean resultLogged;
    private static final List<String> FAILED = new ArrayList<>();
    private static int since = -1, off;
    private static MinecraftServer server;

    private MetroWorksTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("metroworkstest").requires(s -> s.hasPermission(2)).executes(c -> {
            server = c.getSource().getServer();
            FAILED.clear();
            since = off = 0;
            resultLogged = false;
            MetroTaboo.trial = true;
            for (Metro m : Metro.values()) {
                ServerLevel l = m.level(server);
                MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
                for (MetroWorks.Work w : MetroWorks.ALL.get(m)) {
                    BlockPos p = MetroWorks.at(plan, w);
                    if (p != null) {
                        l.setChunkForced(p.getX() >> 4, p.getZ() >> 4, true);
                        off = Math.max(off, (int) Math.hypot(p.getX() - w.x(), p.getZ() - w.z()));
                        if (Math.hypot(p.getX() - w.x(), p.getZ() - w.z()) > 60) {
                            FAILED.add(w.name() + " stands " + (int) Math.hypot(p.getX() - w.x(), p.getZ() - w.z()) + " away");
                        }
                    } else if (w.kind() != MetroWorks.Kind.MATCH) {
                        FAILED.add(w.name() + " has nowhere to stand");
                    }
                }
            }
            ServerLevel j = Metro.JACKPOT.level(server);
            for (String of : List.of("boats", "horses")) {
                for (int i = 0; i < 96; i++) {
                    var q = MetroRace.on(of, i / 96.0, 2);
                    j.setChunkForced((int) Math.floor(q.x) >> 4, (int) Math.floor(q.z) >> 4, true);
                }
            }
            return 1;
        })));
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (since < 0 || ++since < 200) {
            return;
        }
        ServerLevel j = Metro.JACKPOT.level(server);
        try {
            if (since == 200) {
                for (Metro m : Metro.values()) {
                    counters(m);
                }
                courses(j);
                table(j);
                watch();
            } else if (since < 1000) {
                MetroRace.tick(j, Metro.JACKPOT);                       // (nobody is really there to make the city's own ticks)
                MetroTable.tick(j);
                if (since == 700 && MetroTable.shown() != 0) {
                    FAILED.add("the table is not cleared: " + MetroTable.shown());
                }
                if (since == 600) {
                    int n = j.getEntitiesOfClass(Entity.class, new AABB(600, 80, -460, 1200, 120, -100), q -> q.getTags().contains(MetroTaboo.SHOWN) && q instanceof net.minecraft.world.entity.vehicle.Boat).size(), h = j.getEntitiesOfClass(Entity.class, new AABB(-1100, 80, -400, -600, 120, 0), q -> q instanceof net.minecraft.world.entity.animal.horse.Horse).size();
                    LOG.info("METRO-RACE {\"boats\":{},\"horses\":{}}", n, h);
                    if (n != 5 || h != 5) {
                        FAILED.add("on the courses " + n + " boats, " + h + " horses");
                    }
                }
                return;
            }
        } catch (RuntimeException ex) {
            LOG.error("METRO-WORKS", ex);
            FAILED.add(ex.toString().replace('"', '\''));
        }
        if (since < 1000) {
            return;
        }
        int left = j.getEntitiesOfClass(Entity.class, new AABB(-1100, 80, -460, 1200, 120, 0), q -> q instanceof net.minecraft.world.entity.animal.horse.Horse || q instanceof net.minecraft.world.entity.vehicle.Boat).size();
        LOG.info("METRO-WATCH {\"leaps\":{},\"shots\":{},\"hits\":{},\"relieved\":{}}", MetroWatch.leaps, MetroWatch.shots, MetroWatch.hits, MetroWatch.relieved);
        if (MetroWatch.leaps < 4 || MetroWatch.hits < 4 || MetroWatch.relieved < 1) {
            FAILED.add("the watch: leaps " + MetroWatch.leaps + ", hits " + MetroWatch.hits + ", relieved " + MetroWatch.relieved);
        }
        MEN.forEach(Entity::discard);
        int staked = MetroLaw.of(j).file(ID).getInt("Staked");
        if (left > 0 || staked < 8) {
            FAILED.add("after the races " + left + " are left, staked " + staked);
        }
        since = -1;
        MetroTaboo.trial = false;
        for (Metro m : Metro.values()) {
            ServerLevel l = m.level(server);
            new ArrayList<>(l.getForcedChunks()).forEach(c -> l.setChunkForced(net.minecraft.world.level.ChunkPos.getX(c), net.minecraft.world.level.ChunkPos.getZ(c), false));
        }
        LOG.info(String.format(Locale.ROOT, "METRO-WORKS-RESULT {\"failed\":\"%s\",\"farthest\":%d,\"pass\":%b}", String.join("; ", FAILED), off, FAILED.isEmpty()));
        resultLogged = true;
    }

    private static final List<Entity> MEN = new ArrayList<>();

    private static void watch() {
        MetroWatch.leaps = MetroWatch.shots = MetroWatch.hits = MetroWatch.relieved = 0;
        for (Metro m : List.of(Metro.TERMINUS, Metro.PURGATORY)) {
            ServerLevel l = m.level(server);
            BlockPos at = MetroWorks.at(((MetroGenerator) l.getChunkSource().getGenerator()).plan(), MetroWorks.ALL.get(m).get(0));
            for (int x = -2; x <= 2; x++) {
                for (int z = -2; z <= 2; z++) {
                    l.setChunkForced((at.getX() >> 4) + x, (at.getZ() >> 4) + z, true);
                }
            }
            net.minecraft.world.entity.Mob t = net.minecraft.world.entity.EntityType.IRON_GOLEM.create(l);
            t.moveTo(at.getX() + .5, at.getY(), at.getZ() + 3.5);
            t.setNoAi(true);
            t.setPersistenceRequired();
            t.addTag("oror_metro_foe");
            t.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH).setBaseValue(100000);
            t.setHealth(100000);
            l.addFreshEntity(t);
            MEN.add(t);
            for (int i = 0; i < 4; i++) {
                net.minecraft.world.entity.Mob g = MetroLife.guard(l, m, at.offset(i * 2 - 3, 0, 8));
                if (g != null) {
                    g.addTag(MetroLife.HELPER);
                    g.setTarget(t);
                    if (i == 0 && m == Metro.PURGATORY) {
                        g.setHealth(g.getMaxHealth() * .2F);
                    }
                    MEN.add(g);
                }
            }
        }
    }

    private static final UUID ID = new UUID(118L, 7L);

    private static void counters(Metro m) {
        ServerLevel l = m.level(server);
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        int done = 0;
        for (MetroWorks.Work w : MetroWorks.ALL.get(m)) {
            BlockPos at = MetroWorks.at(plan, w);
            if (at == null && w.kind() != MetroWorks.Kind.MATCH) {
                continue;
            }
            if (at != null) {
                for (BlockPos q : BlockPos.betweenClosed(at.offset(-1, 0, -1), at.offset(1, 2, 1))) {
                    if (!l.getBlockState(q).getCollisionShape(l, q).isEmpty()) {
                        FAILED.add(w.name() + " is in the way of " + l.getBlockState(q).getBlock().getName().getString() + " at " + q.toShortString());
                        break;
                    }
                }
                if (!l.getBlockState(at.below()).isFaceSturdy(l, at.below(), Direction.UP)) {
                    FAILED.add(w.name() + " stands on " + l.getBlockState(at.below()).getBlock().getName().getString());
                }
            }
            ServerPlayer p = FakePlayerFactory.get(l, new GameProfile(ID, "OrorTester"));
            p.getInventory().clearContent();
            if (at != null) {
                p.setPos(at.getX() + 1.5, at.getY(), at.getZ() + .5);
            }
            MetroWorks.give(p, new ItemStack(MetroWorks.money(m), m == Metro.TERMINUS ? 320 : 1200));
            MetroMenu.last = List.of();
            int purse = MetroWorks.purse(p, m), credit = MetroWorks.credit(l, ID);
            String bad = null;
            switch (w.kind()) {
                case RIDE -> {
                    MetroWorks.use(p, l, w);
                    bad = MetroMenu.last.size() < 9 ? "offers " + MetroMenu.last.size() + " ways" : null;
                }
                case SHOP -> {
                    MetroWorks.use(p, l, w);
                    int n = MetroMenu.last.size() - 1;
                    for (int i = 0; i < n; i++) {
                        int was = MetroWorks.purse(p, m);
                        MetroMenu.last.get(i).does().accept(p);
                        if (MetroWorks.purse(p, m) >= was && was > 200) {
                            bad = "gives " + MetroMenu.last.get(i).icon().getHoverName().getString() + " for nothing";
                        }
                    }
                    bad = n < 6 ? "has only " + n + " goods" : bad;
                }
                case GIFT -> {
                    MetroWorks.use(p, l, w);
                    MetroMenu.last.get(1).does().accept(p);
                    bad = MetroWorks.credit(l, ID) != credit + 4 || MetroWorks.purse(p, m) != purse - 32 ? "credit " + credit + " to " + MetroWorks.credit(l, ID) : null;
                }
                case MEND -> {
                    ItemStack s = new ItemStack(Items.DIAMOND_SWORD);
                    s.setDamageValue(900);
                    p.getInventory().selected = 8;
                    p.getInventory().setItem(8, s);
                    MetroWorks.use(p, l, w);
                    bad = s.isDamaged() ? "does not mend" : null;
                }
                case REST -> {
                    if (w.of().equals("poor")) {
                        p.getInventory().clearContent();
                        MetroWorks.use(p, l, w);
                        bad = MetroWorks.purse(p, m) != 16 ? "gave " + MetroWorks.purse(p, m) : null;
                    } else {
                        p.setHealth(5);
                        MetroWorks.use(p, l, w);
                        bad = p.getHealth() < p.getMaxHealth() ? "heals to " + p.getHealth() : null;
                    }
                }
                case BOARD -> {
                    MetroWorks.use(p, l, w);
                    ItemStack s = MetroMenu.last.get(0).icon();
                    p.getInventory().clearContent();
                    MetroWorks.give(p, new ItemStack(s.getItem(), s.getCount()));
                    MetroMenu.last.get(0).does().accept(p);
                    bad = MetroWorks.purse(p, m) < 1 || p.getInventory().countItem(s.getItem()) > 0 ? "does not pay for " + s.getItem() : null;
                }
                case NEWS -> {
                    MetroWorks.use(p, l, w);
                    bad = MetroMenu.last.size() < 9 ? "tells " + MetroMenu.last.size() + " things" : null;
                }
                case BOUT -> {
                    MetroWorks.use(p, l, w);
                    List<Entity> men = l.getEntitiesOfClass(Entity.class, new AABB(at).inflate(12), q -> q.getTags().contains(MetroWorks.SPAR));
                    bad = men.size() != 1 ? men.size() + " came to the bout" : null;
                    men.forEach(Entity::discard);
                    MetroWorks.BOUTS.clear();
                }
                case BANK -> {
                    p.getInventory().clearContent();
                    MetroWorks.give(p, new ItemStack(Items.DIAMOND, 4));
                    MetroWorks.use(p, l, w);
                    MetroMenu.last.get(0).does().accept(p);
                    bad = MetroWorks.purse(p, m) != 8 || p.getInventory().countItem(Items.DIAMOND) != 3 ? "changed to " + MetroWorks.purse(p, m) : null;
                }
                case RACE -> {
                    MetroWorks.use(p, l, w);
                    MetroMenu.last.get(0).does().accept(p);
                    bad = MetroWorks.purse(p, m) >= purse ? "takes no stake" : null;
                }
                case DRAW -> {
                    MetroWorks.use(p, l, w);
                    MetroMenu.last.get(3).does().accept(p);
                    MetroMenu.last.get(1).does().accept(p);             // (an eleventh is not sold)
                    int back = 0;
                    for (int i = 0; i < 1000; i++) {
                        back += MetroDraw.pays(i, 370);
                    }
                    bad = MetroWorks.purse(p, m) != purse - 20 ? "ten tickets for " + (purse - MetroWorks.purse(p, m)) : back != 1880 ? "gives back " + back + " of 2000" : null;
                }
                case CROWN -> {
                    for (int i = 0; i < 60; i++) {
                        MetroRace.crown(p, l, 0, 0);
                        MetroMenu.last.get(0).does().accept(p);
                        for (int k = 0; k < 3 && MetroMenu.last.size() == 3 && MetroMenu.last.get(0).icon().is(Items.CHEST); k++) {
                            var now = MetroMenu.last;
                            now.get(k == 2 ? 0 : 2).does().accept(p);
                            if (MetroMenu.last == now) {
                                break;
                            }
                        }
                        MetroMenu.last = List.of();
                    }
                    double back = MetroRace.worth(4) * .6 * .5 * .45 * .4;
                    bad = Math.abs(back - .97) > .001 ? "gives back " + back : null;
                }
                case MATCH -> {
                    int n = 0;
                    MetroWorks.use(p, l, w);
                    while (MetroRace.MATCHES.containsKey(ID) && ++n < 80) {
                        var now = MetroMenu.last;
                        now.get(1 + p.getRandom().nextInt(now.size() - 1)).does().accept(p);
                    }
                    bad = MetroRace.MATCHES.containsKey(ID) ? "never ends" : null;
                }
                default -> MetroWorks.use(p, l, w);
            }
            if (bad != null) {
                FAILED.add(w.name() + " " + bad);
            }
            done++;
        }
        LOG.info("METRO-WORKS {\"city\":\"{}\",\"counters\":{},\"credit\":{}}", m.id, done, MetroWorks.credit(l, ID));
    }

    /** Twenty-one at a table set up for it: the cards, the dealer, the chips, what is paid; and what comes back of a hundred. */
    private static void table(ServerLevel l) {
        BlockPos o = MetroWorks.at(((MetroGenerator) l.getChunkSource().getGenerator()).plan(), MetroWorks.ALL.get(Metro.JACKPOT).get(1)).above(40);
        for (BlockPos q : BlockPos.betweenClosed(o.offset(-5, 0, -5), o.offset(5, 0, 5))) {
            l.setBlock(q, net.minecraft.world.level.block.Blocks.SMOOTH_QUARTZ.defaultBlockState(), 2);
        }
        for (BlockPos q : BlockPos.betweenClosed(o.offset(-2, 1, -1), o.offset(2, 1, 1))) {
            l.setBlock(q, net.minecraft.world.level.block.Blocks.DARK_OAK_PLANKS.defaultBlockState(), 2);
            l.setBlock(q.above(), net.minecraft.world.level.block.Blocks.GREEN_CARPET.defaultBlockState(), 2);
        }
        ServerPlayer p = FakePlayerFactory.get(l, new GameProfile(ID, "OrorTester"));
        p.getInventory().clearContent();
        p.setPos(o.getX() + .5, o.getY() + 1, o.getZ() + 3.5);
        p.getInventory().selected = 0;
        p.getInventory().setItem(0, new ItemStack(Items.GOLD_INGOT, 64));
        MetroTable.click(p, l, o.offset(2, 2, 1));
        int laid = MetroWorks.purse(p, Metro.JACKPOT), shown = MetroTable.shown();
        MetroTable.enough(p);
        int back = MetroWorks.purse(p, Metro.JACKPOT) - 48;
        double worth = MetroTable.worth(net.minecraft.util.RandomSource.create(118), 200000);
        LOG.info("METRO-TABLE {\"laid\":{},\"shown\":{},\"back\":{},\"worth\":{}}", laid, shown, back, worth);
        if (laid != 48 && laid != 88 || shown < 107 || back != 0 && back != 16 && back != 32 && back != 40 || worth < 93 || worth > 96) {
            FAILED.add("the table: " + laid + " left, " + shown + " shown, " + back + " back, worth " + worth);
        }
    }

    /** The courses lie on water and on the track all the way round, with nothing over them. */
    private static void courses(ServerLevel l) {
        for (String of : List.of("boats", "horses")) {
            int off = 0, shut = 0;
            for (int i = 0; i < 480; i++) {
                for (int lane = 0; lane < 5; lane++) {
                    var q = MetroRace.on(of, i / 480.0, lane);
                    BlockPos p = BlockPos.containing(q);
                    boolean wet = l.getBlockState(p.below()).is(Blocks.WATER), firm = l.getBlockState(p.below()).isFaceSturdy(l, p.below(), Direction.UP);
                    off += of.equals("boats") ? wet ? 0 : 1 : firm ? 0 : 1;
                    shut += l.getBlockState(p).getCollisionShape(l, p).isEmpty() ? 0 : 1;
                }
            }
            LOG.info("METRO-COURSE {\"of\":\"{}\",\"off\":{},\"shut\":{}}", of, off, shut);
            if (off + shut > 24) {
                FAILED.add("the course of the " + of + " is off its ground at " + off + " and shut at " + shut + " of 2400");
            }
        }
    }
}
