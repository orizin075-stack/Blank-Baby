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
                    if (p != null && (w.of().startsWith("@") || w.of().startsWith("~"))) {
                        l.setChunkForced(p.getX() >> 4, p.getZ() >> 4, true);
                    } else if (p != null) {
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
            MetroPlan city = ((MetroGenerator) j.getChunkSource().getGenerator()).plan();
            for (String k : HOUSES) {                                  // (r121: the new houses, whole)
                int[] m = city.mark(k);
                for (int x = -4; m != null && x <= 4; x++) {
                    for (int z = -4; z <= 4; z++) {
                        j.setChunkForced((m[1] >> 4) + x, (m[3] >> 4) + z, true);
                    }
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
                plays(j);
                shadow(j);
                lines(Metro.PURGATORY.level(server));
                lamps(Metro.TERMINUS.level(server));
                watch();
            } else if (since < 1000) {
                MetroRace.tick(j, Metro.JACKPOT);                       // (nobody is really there to make the city's own ticks)
                MetroTables.tick(j);
                MetroMachines.tick(j);
                MetroShadow.tick(j, ((MetroGenerator) j.getChunkSource().getGenerator()).plan());
                ServerLevel nether = Metro.PURGATORY.level(server);
                MetroLines.tick(nether, ((MetroGenerator) nether.getChunkSource().getGenerator()).plan());
                ServerLevel end = Metro.TERMINUS.level(server);
                MetroBeacons.tick(end, ((MetroGenerator) end.getChunkSource().getGenerator()).plan());
                if (since == 950) {
                    raided(j);
                    lined(nether);
                    lamped(end);
                }
                if (since == 700 && MetroTables.shown() != 0) {
                    FAILED.add("the table is not cleared: " + MetroTables.shown());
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
        if (MetroWorks.faults > 0) {
            FAILED.add(MetroWorks.faults + " faults in the city's business (METRO-FAULT)");
        }
        LOG.info(String.format(Locale.ROOT, "METRO-WORKS-RESULT {\"failed\":\"%s\",\"farthest\":%d,\"pass\":%b}", String.join("; ", FAILED), off, FAILED.isEmpty()));
        resultLogged = true;
    }

    private static final List<Entity> MEN = new ArrayList<>();
    private static final List<String> HOUSES = List.of("mire_desk", "screws_desk", "stones_desk", "watch_desk", "wells_desk", "leaps_desk", "ice_desk", "hut_desk", "green_desk");

    /** r121: every new thing of the city of play, each played through by its own check. */
    private static void plays(ServerLevel l) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        ServerPlayer p = FakePlayerFactory.get(l, new GameProfile(ID, "OrorTester"));
        p.getInventory().clearContent();
        MetroChips.add(l, ID, 20000);
        MetroLaw.of(l).pardon(ID);
        java.util.Map<String, java.util.function.Supplier<List<String>>> all = new java.util.LinkedHashMap<>();
        all.put("mire", () -> MetroMire.play(p, l, plan));
        all.put("toil", () -> MetroToil.play(p, l, plan));
        all.put("stones", () -> MetroStones.play(p, l, plan));
        all.put("dealer", () -> MetroDealer.play(p, l, plan));
        all.put("sport", () -> MetroSport.play(p, l, plan));
        all.put("well", () -> MetroWell.play(p, l, plan));
        all.put("suits", () -> MetroSuits.play(p, l));
        all.put("board", () -> MetroBoard.play(p, l));
        all.put("mart", () -> MetroMart.play(p, l));
        all.put("renew", () -> MetroRenew.play(p, l, Metro.PURGATORY.level(server)));
        all.put("guests", () -> MetroGuests.play(p, l, plan));
        all.put("guide", () -> MetroGuide.play(p, l, plan));
        all.forEach((k, v) -> {
            long t = System.nanoTime();
            List<String> bad;
            try {
                bad = v.get();
            } catch (RuntimeException ex) {
                LOG.error("METRO-PLAY " + k, ex);
                bad = List.of(k + ": " + ex.toString().replace('"', '\''));
            }
            LOG.info("METRO-PLAY {\"what\":\"{}\",\"bad\":{},\"ms\":{}}", k, bad.size(), (System.nanoTime() - t) / 1000000);
            FAILED.addAll(bad);
        });
        p.removeAllEffects();
    }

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
            if (m == Metro.JACKPOT) {
                MetroLaw.of(l).file(ID).putInt("Chips", 0);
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

    /** The street of shadows: its counters stand free, the word is asked for, notes are changed and staked, the maze is run; then the bells. */
    private static void shadow(ServerLevel l) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        ServerPlayer p = FakePlayerFactory.get(l, new GameProfile(ID, "OrorTester"));
        MetroShadow.tester = p;
        List<String> bad = new ArrayList<>();
        java.util.Set<BlockPos> all = new java.util.HashSet<>();
        for (int n = 0; n <= 24; n++) {
            int[] h = n == 24 ? plan.mark("mage") : MetroShadow.hall(plan, n < 8 ? n : (n - 8) / 2);
            BlockPos q = MetroShadow.place(l, plan, n);
            if (q.getX() == h[0] && q.getZ() == h[2] || q.getY() != h[1] && n < 24 || !all.add(q) || n < 24 && MetroShadow.floor(plan, q.getX() + .5, q.getY(), q.getZ() + .5) != (n < 8 ? n : (n - 8) / 2)) {
                bad.add("no place for " + n + ": " + q.toShortString());
            }
        }
        p.getInventory().clearContent();
        p.getInventory().setItem(0, new ItemStack(Items.GOLD_INGOT, 64));
        BlockPos q = MetroShadow.place(l, plan, 4);
        p.setPos(q.getX() + .5, q.getY(), q.getZ() + .5);
        MetroLaw.of(l).file(ID).remove("Shade");
        MetroLaw.of(l).file(ID).remove("ShadeDay");
        MetroMenu.last = List.of();
        MetroShadow.use(p, l, 4);
        if (!MetroMenu.last.isEmpty()) {
            bad.add("served without the word");
        }
        MetroShadow.use(p, l, 1);
        pick(p, 12);                                                    // thirty-two bars
        int notes = MetroShadow.notes(l, ID);
        MetroShadow.say(p, l, plan, MetroShadow.word(l) + 1);
        boolean out = MetroShadow.floor(plan, p.getX(), p.getY(), p.getZ()) < 0 && !MetroShadow.let(l, ID);
        int less = MetroShadow.notes(l, ID);
        MetroShadow.say(p, l, plan, MetroShadow.word(l));
        if (notes != 320 || less != 315 || !out || !MetroShadow.let(l, ID)) {
            bad.add("notes " + notes + "/" + less + ", put out " + out + ", let in " + MetroShadow.let(l, ID));
        }
        MetroShadow.use(p, l, 4);
        pick(p, 11);
        int after = MetroShadow.notes(l, ID);
        if (after != less - 10 && after != less + 10) {
            bad.add("six dice: " + less + " -> " + after);
        }
        MetroShadow.use(p, l, 5);
        pick(p, 11);
        int on = MetroShadow.wheelOf(ID), held = MetroShadow.notes(l, ID);
        if (held != after - 20 || on != 0 && on != 22) {
            bad.add("the wheel: " + after + " -> " + held + ", on it " + on);
        } else if (on > 0) {
            pick(p, 15);
            held += 22;
            if (MetroShadow.notes(l, ID) != held) {
                bad.add("the wheel left: " + MetroShadow.notes(l, ID) + " for " + held);
            }
        }
        q = MetroShadow.place(l, plan, 3);
        p.setPos(q.getX() + .5, q.getY(), q.getZ() + .5);
        MetroLaw.of(l).file(ID).remove("MazeDay");
        MetroShadow.use(p, l, 3);
        int apart = 0;
        for (int i = 0; i < 3 && MetroShadow.tallyAt(ID) != null; i++) {
            BlockPos at = MetroShadow.tallyAt(ID);
            apart += MetroShadow.floor(plan, at.getX() + .5, at.getY(), at.getZ() + .5) == 3 ? 1 : 0;
            MetroShadow.use(p, l, 25);
        }
        int keys = p.getInventory().countItem(Items.OMINOUS_TRIAL_KEY);
        if (apart != 3 || MetroShadow.notes(l, ID) != held + 70 || keys != 1) {
            bad.add("the maze: " + apart + " tallies, " + (MetroShadow.notes(l, ID) - held) + " notes, " + keys + " keys");
        }
        double[] worth = MetroShadow.worth(net.minecraft.util.RandomSource.create(119), 300000);
        LOG.info("METRO-SHADOW {\"word\":\"{}\",\"notes\":{},\"worth\":\"{}\"}", MetroShadow.WORD[MetroShadow.word(l)], MetroShadow.notes(l, ID), java.util.Arrays.toString(worth));
        for (double w : worth) {
            if (w < 88 || w > 98) {
                bad.add("worth " + w);
            }
        }
        int[] pit = plan.mark("pit");
        for (int x = -4; x <= 4; x++) {
            for (int z = -4; z <= 4; z++) {
                l.setChunkForced((pit[0] >> 4) + x, (pit[2] >> 4) + z, true);
            }
        }
        q = MetroShadow.place(l, plan, 1);                              // (in the street of pawnshops, where there is a straight way to him)
        p.setPos(q.getX() + 1.5, q.getY(), q.getZ() + 1.5);
        MetroLaw.of(l).file(ID).putInt("Shade", 400);
        MetroShadow.bells(l);
        FAILED.addAll(bad);
    }

    private static void pick(ServerPlayer p, int slot) {
        MetroMenu.last.stream().filter(c -> c.slot() == slot).findFirst().ifPresentOrElse(c -> c.does().accept(p), () -> FAILED.add("nothing at " + slot));
    }

    /** The watch has come down the pit, laid hands on him, and is gone again. */
    private static void raided(ServerLevel l) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        ServerPlayer p = MetroShadow.tester;
        int notes = MetroShadow.notes(l, ID);
        boolean up = MetroShadow.floor(plan, p.getX(), p.getY(), p.getZ()) < 0;
        LOG.info("METRO-RAID {\"notes\":{},\"up\":{},\"raid\":{},\"came\":{},\"where\":\"{}\"}", notes, up, MetroShadow.raid, MetroShadow.came, MetroShadow.where());
        if (notes != 200 || !up || MetroShadow.came < 1) {
            FAILED.add("the raid: " + notes + " notes, up " + up + ", came " + MetroShadow.came);
        }
        MetroShadow.tester = null;
    }

    private static MetroWorks.Work work(String name) {
        return MetroWorks.ALL.get(Metro.PURGATORY).stream().filter(w -> w.name().equals(name)).findFirst().orElseThrow();
    }

    /** The army's stores: what is given is there, what is taken is gone, a shut road brings nothing; the wounded are mended out of it; a banner falls at the fifth blow; the wind of heat. */
    private static void lines(ServerLevel l) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        ServerPlayer p = FakePlayerFactory.get(l, new GameProfile(ID, "OrorTester"));
        MetroLines.tester = p;
        List<String> bad = new ArrayList<>();
        BlockPos box = MetroWorks.at(plan, work("前哨補給箱・軍営"));
        for (int x = -4; x <= 4; x++) {
            for (int z = -4; z <= 4; z++) {
                l.setChunkForced((box.getX() >> 4) + x, (box.getZ() >> 4) + z, true);
            }
        }
        p.getInventory().clearContent();
        p.getInventory().setItem(0, new ItemStack(Items.IRON_INGOT, 8));
        for (int i = 0; i < 4; i++) {
            MetroLines.stock(l, i, -100);
            MetroLines.stock(l, i, 50);
        }
        MetroLines.open(p, l, work("軍需倉の在庫盤"));
        pick(p, 10);
        pick(p, 20);
        if (MetroLines.stock(l, 0) != 60 || p.getInventory().countItem(Items.IRON_INGOT) != 0 || !MetroLines.shut(l, 0) || MetroLines.shut(l, 1)) {
            bad.add("the board: arms " + MetroLines.stock(l, 0) + ", iron left " + p.getInventory().countItem(Items.IRON_INGOT) + ", shut " + MetroLines.shut(l, 0) + "/" + MetroLines.shut(l, 1));
        }
        MetroLines.open(p, l, work("前哨補給箱・軍営"));
        pick(p, 15);
        if (MetroLines.stock(l, 1) != 38 || p.getInventory().countItem(Items.SPLASH_POTION) != 3) {
            bad.add("the box: potions " + MetroLines.stock(l, 1) + ", taken " + p.getInventory().countItem(Items.SPLASH_POTION));
        }
        p.setPos(box.getX() + 2.5, box.getY(), box.getZ() + .5);
        net.minecraft.world.entity.Mob g = MetroLife.guard(l, Metro.PURGATORY, box.offset(2, 0, 2));
        g.setHealth(g.getMaxHealth() * .3F);
        MetroLines.mend(l);
        if (!g.hasEffect(net.minecraft.world.effect.MobEffects.REGENERATION) || MetroLines.stock(l, 1) != 37) {
            bad.add("the wounded: " + g.getActiveEffects() + ", potions " + MetroLines.stock(l, 1));
        }
        for (int i = 0; i < 5; i++) {
            MetroLines.strike(p, l, 0, g.position());
        }
        if (!g.hasEffect(net.minecraft.world.effect.MobEffects.WEAKNESS)) {
            bad.add("the banner fell and nobody minded");
        }
        MEN.add(g);
        net.minecraft.world.entity.Mob b = MetroLines.bearer(l, plan, box);
        for (int i = 0; i < 12 && b == null; i++) {                     // (where he comes from is drawn by lot, and the place may be taken)
            b = MetroLines.bearer(l, plan, box);
        }
        if (b == null || b.getPassengers().size() != 1) {
            bad.add("no bearer: " + b);
        } else {
            MEN.add(b);
        }
        BlockPos forge = MetroWorks.at(plan, new MetroWorks.Work(Metro.PURGATORY, MetroWorks.Kind.LINES, "forge", -450, 180, ""));
        for (int i = 0; i < 60 && !MetroLines.open(l, forge); i++) {    // (a street with nothing over it)
            forge = new BlockPos(-450 + i * 7 % 61 - 30, 0, 180 + i * 11 % 71 - 35);
            forge = forge.atY(plan.tile(forge.getX(), forge.getZ()).h()[plan.index(forge.getX(), forge.getZ())] + 1);
        }
        p.setPos(forge.getX() + .5, forge.getY(), forge.getZ() + .5);
        p.removeAllEffects();                                           // (he has been at the baths, which keep the heat off for eight minutes)
        MetroLines.heat(l, plan, List.of(p), 125);
        LOG.info("METRO-LINES {\"box\":\"{}\",\"forge\":\"{}\",\"burnt\":{}}", box.toShortString(), forge.toShortString(), MetroLines.burnt);
        if (MetroLines.burnt < 1) {
            bad.add("the wind of heat passed him by at " + forge.toShortString() + " " + plan.quarter(forge.getX(), forge.getZ()) + ", open " + MetroLines.open(l, forge) + ", health " + p.getHealth() + ", creative " + p.isCreative() + ", under " + p.getActiveEffects());
        }
        p.setPos(box.getX() + 2.5, box.getY(), box.getZ() + .5);
        MetroLaw.of(l).crime(l, Metro.PURGATORY, p, true);
        MetroLaw.of(l).raise(l, 3);
        FAILED.addAll(bad);
    }

    /** The citadel's lamps: lit by hand, gone by for a pearl, put out by five blows; the soldiers come along them; the lattice tears a pearl's leap until its pillars are down. */
    private static void lamps(ServerLevel l) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        ServerPlayer p = FakePlayerFactory.get(l, new GameProfile(ID, "OrorTester"));
        MetroBeacons.tester = p;
        List<String> bad = new ArrayList<>();
        for (int i = 0; i < MetroBeacons.NAME.length; i++) {
            BlockPos q = MetroBeacons.at(plan, i);
            if (q == null || Math.hypot(q.getX() - MetroBeacons.WHERE[i][0], q.getZ() - MetroBeacons.WHERE[i][1]) > 60) {
                bad.add("lamp " + i + " at " + q);
            }
        }
        BlockPos a = MetroBeacons.at(plan, 1);
        for (int x = -4; x <= 4; x++) {
            for (int z = -4; z <= 4; z++) {
                l.setChunkForced((a.getX() >> 4) + x, (a.getZ() >> 4) + z, true);
            }
        }
        p.getInventory().clearContent();
        p.getInventory().setItem(0, new ItemStack(Items.ENDER_PEARL, 4));
        MetroBeacons.open(p, l, 2);
        MetroBeacons.open(p, l, 1);
        pick(p, 4);                                                     // the third lamp
        if (!p.blockPosition().closerThan(MetroBeacons.at(plan, 2), 4) || MetroWorks.purse(p, Metro.TERMINUS) != 3) {
            bad.add("by the lamps he came to " + p.blockPosition().toShortString() + " with " + MetroWorks.purse(p, Metro.TERMINUS) + " pearls");
        }
        int[] k = plan.mark("king");
        boolean in = MetroBeacons.within(l, k[0], k[1], k[2]) && !MetroBeacons.within(l, a.getX(), a.getY(), a.getZ()), stands = MetroBeacons.lattice(l);
        for (int i = 7; i < 10; i++) {
            for (int n = 0; n < 5; n++) {
                MetroBeacons.strike(p, l, i);
            }
        }
        if (!in || !stands || MetroBeacons.lattice(l)) {
            bad.add("the lattice: within " + in + ", stood " + stands + ", stands " + MetroBeacons.lattice(l));
        }
        p.setPos(a.getX() + 6.5, a.getY(), a.getZ() + .5);
        net.minecraft.world.entity.Mob g = null;
        for (int d = 24; d < 60 && g == null; d += 4) {
            for (int s = 0; s < 8 && g == null; s++) {
                int x = a.getX() + (int) (Math.cos(s * .785) * d), z = a.getZ() + (int) (Math.sin(s * .785) * d);
                BlockPos q = new BlockPos(x, plan.tile(x, z).h()[plan.index(x, z)] + 1, z);
                g = q.getY() > 0 && l.getBlockState(q).isAir() && l.getBlockState(q.above()).isAir() && l.getBlockState(q.above(2)).isAir() ? MetroLife.guard(l, Metro.TERMINUS, q) : null;
            }
        }
        if (g != null) {
            MEN.add(g);
        }
        LOG.info("METRO-LAMPS {\"at\":\"{}\",\"guard\":\"{}\"}", a.toShortString(), g == null ? "" : g.blockPosition().toShortString());
        FAILED.addAll(bad);
    }

    private static void lamped(ServerLevel l) {
        LOG.info("METRO-LAMPED {\"leapt\":{},\"led\":{}}", MetroBeacons.leapt, MetroBeacons.led);
        if (MetroBeacons.leapt < 1) {
            FAILED.add("no soldier came by the lamps");
        }
        MetroLaw.of(l).pardon(ID);
        MetroBeacons.tester = null;
    }

    private static void lined(ServerLevel l) {
        LOG.info("METRO-LINED {\"brought\":{},\"mended\":{},\"thrown\":{},\"left\":{}}", MetroLines.brought, MetroLines.mended, MetroLines.thrown, MetroLines.out());
        if (MetroLines.brought < 1 || MetroLines.thrown < 1) {
            FAILED.add("the lines: brought " + MetroLines.brought + ", stones " + MetroLines.thrown);
        }
        MetroLaw.of(l).pardon(ID);
        MetroLines.tester = null;
    }

    /** One table of each kind, where the plan says there is one; the machines; the cashier; and what comes back of every field. */
    private static void table(ServerLevel l) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        java.util.Map<MetroTables.Kind, MetroTables.Table> some = MetroTables.samples(plan);
        int all = MetroTables.count(plan);
        ServerPlayer p = FakePlayerFactory.get(l, new GameProfile(ID, "OrorTester"));
        p.getInventory().clearContent();
        p.getInventory().selected = 0;
        p.getInventory().setItem(0, new ItemStack(Items.GOLD_INGOT, 64));
        MetroWorks.Work cage = new MetroWorks.Work(Metro.JACKPOT, MetroWorks.Kind.CAGE, "両替所", 0, 0, "");
        int had = MetroChips.has(l, ID);
        MetroChips.cage(p, l, cage);
        MetroMenu.last.stream().filter(c -> c.slot() == 12).findFirst().ifPresent(c -> c.does().accept(p));
        int chips = MetroChips.has(l, ID) - had, left = MetroChips.gold(p);
        StringBuilder told = new StringBuilder();
        if (all < 700 || some.size() != MetroTables.Kind.values().length || chips != 640 || left != 0) {
            FAILED.add("the tables: " + all + " of " + some.keySet() + ", " + chips + " chips for 64 bars, " + left + " bars left");
        }
        for (MetroTables.Table t : some.values()) {
            l.getChunk(t.at());
            net.minecraft.world.level.block.state.BlockState s = l.getBlockState(t.at());
            p.setPos(t.at().getX() + .5, t.at().getY() - 1, t.at().getZ() + 3.5);
            String bad = MetroTables.play(p, l, t);
            told.append(t.kind()).append(' ');
            if (bad != null || !s.is(net.minecraft.tags.BlockTags.WOOL_CARPETS) && !s.is(net.minecraft.world.level.block.Blocks.HEAVY_WEIGHTED_PRESSURE_PLATE)) {
                FAILED.add("the table " + bad + ", " + s + " at " + t.at());
            }
        }
        for (String bad : MetroMachines.play(p, l, new BlockPos(0, 100, 140))) {
            FAILED.add("the machines: " + bad);
        }
        p.setPos(.5, 100, 140.5);
        for (String bad : MetroTrade.trial(p, l)) {
            FAILED.add("the trade: " + bad);
        }
        if (MetroWorks.faces() != null) {
            FAILED.add(MetroWorks.faces());
        }
        for (MetroWorks.Work w : MetroWorks.ALL.get(Metro.JACKPOT)) {
            List<Entity> have = MetroWorks.stand(l, Metro.JACKPOT, w, p.blockPosition());
            if (have.size() != 5) {
                FAILED.add(w.name() + " has " + have.size() + " parts");
            }
            have.forEach(Entity::discard);
        }
        String cheat = MetroCheat.trial(p, l);
        if (cheat != null) {
            FAILED.add("the cheats: " + cheat);
        }
        for (String bad : MetroCard.trial(p, l)) {
            FAILED.add("the day's card: " + bad);
        }
        for (String bad : MetroDeeds.trial(p, l, new MetroWorks.Work(Metro.JACKPOT, MetroWorks.Kind.DEED, "店と建物の売買窓口", 0, 0, ""))) {
            FAILED.add("the deeds: " + bad);
        }
        for (String bad : MetroAuction.trial(p, l)) {
            FAILED.add("the sale: " + bad);
        }
        net.minecraft.util.RandomSource r = net.minecraft.util.RandomSource.create(119);
        int cup = MetroTourney.trial(r, 7000);
        LOG.info("METRO-CUP a plain player wins {} of a hundred duels", cup);
        if (cup < 40 || cup > 62) {
            FAILED.add("the cup: " + cup + " of a hundred duels");
        }
        double low = 200, high = 0;
        for (MetroOdds.Game g : MetroOdds.ALL) {
            for (int i = 0; i < g.spots.length; i++) {
                double w = MetroOdds.worth(g, i, r, 60000);
                low = Math.min(low, w);
                high = Math.max(high, w);
            }
        }
        LOG.info("METRO-TABLE {\"tables\":{},\"played\":\"{}\",\"low\":{},\"high\":{}}", all, told, low, high);
        if (low < 70 || high > 108) {                                   // (rare fields swing by some in a hundred at so few throws)
            FAILED.add("the odds: " + low + " to " + high);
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
