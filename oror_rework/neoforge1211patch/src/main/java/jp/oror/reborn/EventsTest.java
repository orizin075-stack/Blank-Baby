package jp.oror.reborn;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import jp.oror.reborn.ci.TestGround;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.horse.TraderLlama;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.VillagerProfession;
import net.minecraft.world.entity.npc.WanderingTrader;
import net.minecraft.world.entity.raid.Raid;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.storage.ServerLevelData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "イベントとかがきちんと起こるか") /oror events test: the events that need a player near, which no check had
 * set off before (they stand still in a world without one). A player who does nothing is put in the world beside a small
 * village, and one after another:
 * <ul>
 * <li>encounter: a wandering god comes near the player at the world's interval (three times, nine at the most);</li>
 * <li>pact: the merchant god comes to a player at death's door;</li>
 * <li>raid: a raid of the game's own on the village brings its messenger, who gets home and reports the village;</li>
 * <li>horde: the headquarters' army comes that night, marches on the village and, beaten to the last, makes the player its
 * hero;</li>
 * <li>warlord: the next army turns back when the headquarters' commander falls;</li>
 * <li>commander: the nearest headquarters the world has built has such a commander once a player walks in;</li>
 * <li>party, feud: a village's expedition comes by; two rival ones meet and fight;</li>
 * <li>caravan: a great caravan comes into view with its goods, and turns on whoever strikes it;</li>
 * <li>thief: a trader makes for the village's chest and helps itself.</li>
 * </ul>
 * An EVENT-STEP line each, then EVENTS-RESULT. The world's clock is put on to each event's own time; nothing else is changed.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class EventsTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Village");
    public static volatile boolean resultLogged;
    private static final String[] STEPS = {"settle", "encounter", "pact", "raid", "horde", "warlord", "commander", "party", "feud", "caravan", "thief"};
    private static Run run;

    private EventsTest() {
    }

    /** A player who stands there: in the world's list of players, so what looks for one finds it. */
    private static final class Onlooker extends FakePlayer {
        final List<String> heard = new ArrayList<>();

        Onlooker(ServerLevel level) {
            super(level, new GameProfile(UUID.nameUUIDFromBytes("oror-events-test".getBytes()), "[OROR Events]"));
        }

        @Override
        public void displayClientMessage(Component line, boolean bar) {
            hear(line);
        }

        @Override
        public void sendSystemMessage(Component line) {
            hear(line);
        }

        private void hear(Component line) {
            String s = line.getString();
            if (heard.isEmpty() || !heard.get(heard.size() - 1).equals(s)) {
                heard.add(s);
            }
        }
    }

    private static final class Run {
        ServerLevel level;
        Onlooker player;
        BlockPos village, wild;
        VillageLedger.Village home;
        VillageProgress.Record rec;
        long started, stepAt;
        int step, sub;
        final List<ChunkPos> forced = new ArrayList<>();
        final Map<String, Boolean> done = new LinkedHashMap<>();
        final Map<String, Object> note = new LinkedHashMap<>();
        Raid raid;
        int count, best, total, blows, tries;
        double near = 1e9;
        final Map<UUID, Vec3> from = new LinkedHashMap<>();
        BlockPos chest, hq;
        WanderingTrader trader;
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("events").then(Commands.literal("test")
            .requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource().getServer().overworld())))));
    }

    private static int start(ServerLevel level) {
        if (run != null) {
            return 0;
        }
        resultLogged = false;
        Run r = new Run();
        r.level = level;
        r.started = r.stepAt = level.getGameTime();
        r.village = TestGround.dry(level, 7000, -7000, 40, 64);
        r.wild = TestGround.dry(level, 7000, -5800, 40, 64);
        for (BlockPos c : new BlockPos[]{r.village, r.wild}) {
            for (int dx = -6; dx <= 6; dx++) {
                for (int dz = -6; dz <= 6; dz++) {
                    ChunkPos p = new ChunkPos((c.getX() >> 4) + dx, (c.getZ() >> 4) + dz);
                    if (level.setChunkForced(p.x, p.z, true)) {
                        r.forced.add(p);
                    }
                }
            }
        }
        TestGround.level(level, r.village, 40, 20);
        build(r);
        r.player = new Onlooker(level);
        r.player.moveTo(r.village.getX() + 8.5, r.village.getY(), r.village.getZ() + 8.5, 0F, 0F);
        wire(r.player, true);
        try {
            level.addNewPlayer(r.player);
        } catch (RuntimeException ex) {
            // a mod that wants more of a client than a stand-in has: he is put in the list of players all the same
            LOG.warn("EVENTS the onlooker's arrival was not taken well", ex);
            if (!level.players().contains(r.player)) {
                level.players().add(r.player);
            }
        }
        level.setDayTime(1000);
        LOG.info("EVENTS-START {\"village\":\"{}\",\"wild\":\"{}\",\"players\":{}}", r.village.toShortString(), r.wild.toShortString(), level.players().size());
        run = r;
        return 1;
    }

    /**
     * (CI run 51024146704) A stand-in's connection has no channel, and a mod that greets who joins (TenshiLib) asks it what
     * its client can hear: the whole test ended there. While the test runs it has one that leads nowhere.
     */
    public static void wire(ServerPlayer p, boolean on) {
        try {
            java.lang.reflect.Field f = net.minecraft.network.Connection.class.getDeclaredField("channel");
            f.setAccessible(true);
            f.set(p.connection.getConnection(), on ? new io.netty.channel.embedded.EmbeddedChannel() : null);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            LOG.warn("EVENTS no channel for the onlooker", ex);
        }
    }

    private static void build(Run r) {
        ServerLevel l = r.level;
        BlockPos a = r.village;
        l.setBlock(a, Blocks.BELL.defaultBlockState(), 3);
        Block[] works = {Blocks.COMPOSTER, Blocks.LECTERN, Blocks.SMITHING_TABLE, Blocks.BLAST_FURNACE, Blocks.STONECUTTER, Blocks.BARREL, Blocks.FLETCHING_TABLE};
        VillagerProfession[] jobs = {VillagerProfession.FARMER, VillagerProfession.LIBRARIAN, VillagerProfession.TOOLSMITH, VillagerProfession.ARMORER,
            VillagerProfession.MASON, VillagerProfession.FISHERMAN, VillagerProfession.FLETCHER};
        r.chest = a.offset(-6, 0, 6);
        l.setBlock(r.chest, Blocks.CHEST.defaultBlockState(), 3);
        if (l.getBlockEntity(r.chest) instanceof ChestBlockEntity c) {
            c.setItem(0, new ItemStack(Items.EMERALD, 40));
            c.setItem(1, new ItemStack(Items.DIAMOND, 12));
            c.setItem(2, new ItemStack(Items.BREAD, 64));
            c.setItem(3, new ItemStack(Items.IRON_INGOT, 30));
        }
        r.home = VillageLedger.get(l).register(a);
        r.home.communal.add(r.chest.asLong());
        VillageLedger.get(l).setDirty();
        r.rec = VillageProgress.get(l).of(r.home);
        r.rec.nextTrip = Long.MAX_VALUE;
        for (int i = 0; i < jobs.length; i++) {
            l.setBlock(a.offset((i - 3) * 3, 0, -6), works[i].defaultBlockState(), 3);
            Villager v = EntityType.VILLAGER.create(l);
            if (v == null) {
                continue;
            }
            v.setVillagerData(v.getVillagerData().setProfession(jobs[i]).setLevel(3));
            v.moveTo(a.getX() + 0.5 + (i - 3) * 3, a.getY(), a.getZ() - 3.5, 0F, 0F);
            v.setPersistenceRequired();
            v.getPersistentData().putUUID("OrorVillage", r.home.id);
            l.addFreshEntity(v);
        }
        EntityType<?> guard = BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.parse("guardvillagers:guard")).orElse(null);
        for (int i = 0; i < 3 && guard != null; i++) {
            if (guard.create(l) instanceof Mob g) {
                g.moveTo(a.getX() + 0.5 + i * 3 - 3, a.getY(), a.getZ() + 10.5, 0F, 0F);
                g.setPersistenceRequired();
                g.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_SWORD));
                l.addFreshEntity(g);
            }
        }
    }

    /** The world's clock put on so that the next tick's time leaves this remainder. */
    private static void clock(ServerLevel l, long every, long rest) {
        long now = l.getGameTime();
        long to = now + 1 + Math.floorMod(rest - now - 1, every);
        if (l.getLevelData() instanceof ServerLevelData d) {
            d.setGameTime(to - 1);
        }
    }

    private static void next(Run r, boolean ok) {
        String name = STEPS[r.step];
        if (r.step > 0) {
            r.done.put(name, ok);
        }
        StringBuilder b = new StringBuilder();
        r.note.forEach((k, v) -> b.append(",\"").append(k).append("\":").append(v instanceof Number || v instanceof Boolean ? v : "\"" + String.valueOf(v).replace('"', '\'') + "\""));
        List<String> heard = r.player.heard;
        LOG.info("EVENT-STEP {\"step\":\"{}\",\"ok\":{},\"ticks\":{}{},\"heard\":\"{}\"}", name, ok, r.level.getGameTime() - r.stepAt, b,
            String.join(" / ", heard.subList(0, Math.min(12, heard.size()))).replace('"', '\''));
        heard.clear();
        r.note.clear();
        r.from.clear();
        r.count = r.best = r.total = r.blows = r.tries = r.sub = 0;
        r.near = 1e9;
        r.step++;
        r.stepAt = r.level.getGameTime();
    }

    private static void move(Run r, BlockPos to) {
        r.player.moveTo(to.getX() + 0.5, r.level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, to.getX(), to.getZ()), to.getZ() + 0.5, 0F, 0F);
        r.level.getChunkSource().move(r.player);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        if (r.step >= STEPS.length) {
            finish(r);
            return;
        }
        String name = STEPS[r.step];
        try {
            long age = r.level.getGameTime() - r.stepAt;
            switch (name) {
                case "settle" -> {
                    if (age >= 200) {
                        r.note.put("inWorld", r.level.players().contains(r.player));
                        r.note.put("village", r.level.isVillage(r.village));
                        next(r, true);
                    }
                }
                case "encounter" -> encounter(r);
                case "pact" -> pact(r, age);
                case "raid" -> raid(r, age);
                case "horde" -> horde(r, age);
                case "warlord" -> warlord(r, age);
                case "commander" -> commander(r, age);
                case "party" -> party(r, age);
                case "feud" -> feud(r, age);
                case "caravan" -> caravan(r, age);
                default -> thief(r, age);
            }
        } catch (Throwable t) {
            LOG.error("EVENTS failed at {}", name, t);
            r.note.put("error", t);
            next(r, false);
        }
    }

    // ------------------------------------------------------------------------------------- the gods who come by
    private static List<SupremeEntity> gods(Run r) {
        return r.level.getEntitiesOfClass(SupremeEntity.class, r.player.getBoundingBox().inflate(64, 160, 64), Entity::isAlive);
    }

    private static void encounter(Run r) {
        ServerLevel l = r.level;
        if (r.sub++ == 0) {
            for (SupremeEntity g : gods(r)) {
                g.discard();
            }
            clock(l, (Integer) RebornConfig.ENCOUNTER_INTERVAL.get(), 0);
            // the ticks jumped are not this step's
            r.stepAt = l.getGameTime();
            return;
        }
        if (r.sub < 5) {
            return;
        }
        r.sub = 0;
        for (SupremeEntity g : gods(r)) {
            r.count++;
            r.note.merge("gods", g.spec.id + " (" + (int) g.distanceTo(r.player) + ")", (x, y) -> x + ", " + y);
            g.discard();
        }
        if (++r.tries >= 3 && r.count >= 2 || r.tries >= 9) {               // (r117: whether one comes is left to chance; three throws were too few to tell)
            r.note.put("tries", r.tries);
            r.note.put("came", r.count);
            next(r, r.count >= 2);
        }
    }

    private static void pact(Run r, long age) {
        if (r.sub++ == 0) {
            r.player.getPersistentData().remove("ororPactNextVisit");
            r.player.setHealth(r.player.getMaxHealth() * 0.3F);
            r.note.put("health", r.player.getHealth() + "/" + r.player.getMaxHealth());
            r.note.put("eligible", EncounterRules.pactEligible(r.player));
            return;
        }
        SupremeEntity m = gods(r).stream().filter(g -> g.spec.id.equals("sweet_pact")).findFirst().orElse(null);
        if (m == null && age < 260) {
            return;
        }
        r.note.put("distance", m == null ? -1 : (int) m.distanceTo(r.player));
        r.note.put("nextVisitSet", r.player.getPersistentData().contains("ororPactNextVisit"));
        for (SupremeEntity g : gods(r)) {
            g.discard();
        }
        r.player.setHealth(r.player.getMaxHealth());
        next(r, m != null);
    }

    // ------------------------------------------------------------------------------------- the messenger and the army
    private static List<Mob> marked(Run r, String key) {
        return r.level.getEntitiesOfClass(Mob.class, new AABB(r.village).inflate(192, 96, 192), m -> m.isAlive() && m.getPersistentData().contains(key));
    }

    private static int people(Run r) {
        return r.level.getEntitiesOfClass(Villager.class, new AABB(r.village).inflate(96), x -> x.isAlive() && !x.getPersistentData().getBoolean("OrorWanderer")).size();
    }

    private static void slay(Run r, Mob m) {
        m.invulnerableTime = 0;
        m.hurt(r.level.damageSources().playerAttack(r.player), 1.0E9F);
        if (m.isAlive()) {
            m.setHealth(0);
            m.die(r.level.damageSources().playerAttack(r.player));
        }
    }

    private static void raid(Run r, long age) {
        ServerLevel l = r.level;
        switch (r.sub) {
            case 0 -> {
                if (!l.isVillage(r.village) && age < 1200) {
                    return;
                }
                l.setDayTime(1000);
                r.rec.reports = 0;
                r.rec.hordeAt = 0;
                r.player.addEffect(new MobEffectInstance(MobEffects.RAID_OMEN, 600, 0));
                r.raid = l.getRaids().createOrExtendRaid(r.player, r.village);
                r.note.put("village", l.isVillage(r.village));
                r.note.put("raid", r.raid != null);
                if (r.raid == null) {
                    next(r, false);
                    return;
                }
                r.sub = 1;
                r.count = 0;
            }
            case 1 -> {
                r.best = Math.max(r.best, r.raid.getTotalRaidersAlive());
                if (!marked(r, "OrorMessenger").isEmpty()) {
                    // (r113) the village's guards killed him before he was home: here his way home is what is looked at
                    marked(r, "OrorMessenger").forEach(m -> m.setInvulnerable(true));
                    r.note.put("messengerAt", age);
                    r.sub = 2;
                } else if (r.raid.isOver() || r.raid.isStopped() || age > 3000) {
                    r.note.put("raiders", r.best);
                    r.note.put("messenger", false);
                    r.note.put("stopped", r.raid.isStopped());
                    next(r, false);
                }
            }
            case 2 -> {
                // the raid goes on for ten seconds, then is over: the messenger goes home
                if (++r.count == 200) {
                    r.raid.stop();
                }
                r.best = Math.max(r.best, r.raid.getTotalRaidersAlive());
                List<Mob> m = marked(r, "OrorMessenger");
                if (!m.isEmpty() && r.count < 1500) {
                    return;
                }
                r.note.put("raiders", r.best);
                r.note.put("reports", r.rec.reports);
                r.note.put("hordeIn", r.rec.hordeAt - l.getGameTime());
                r.note.put("messengerLeft", m.size());
                for (Mob x : l.getEntitiesOfClass(Mob.class, new AABB(r.village).inflate(128), y -> y instanceof net.minecraft.world.entity.raid.Raider)) {
                    x.discard();
                }
                // killed by the village's own guards is an ending of the event too, but not the one looked for here
                next(r, r.rec.reports == 1 && r.rec.hordeAt > l.getGameTime());
            }
            default -> next(r, false);
        }
    }

    private static void soldiers(Run r) {
        List<Mob> s = marked(r, "OrorHorde");
        r.best = Math.max(r.best, s.size());
        for (Mob m : s) {
            r.near = Math.min(r.near, Math.sqrt(m.blockPosition().distSqr(r.village)));
        }
    }

    private static void horde(Run r, long age) {
        ServerLevel l = r.level;
        if (r.sub == 0) {
            r.rec.reports = Math.max(1, r.rec.reports);
            r.rec.hordeAt = l.getGameTime();
            l.setDayTime(18000);
            r.note.put("peopleBefore", people(r));
            r.count = r.rec.hordesBeaten;
            r.sub = 1;
            return;
        }
        if (r.sub == 1) {
            if (r.rec.horde != null) {
                r.total = r.rec.horde.getInt("Total");
                r.note.put("startedAfter", age);
                r.note.put("total", r.total);
                r.sub = 2;
            } else if (age > 200) {
                r.note.put("startedAfter", -1);
                next(r, false);
            }
            return;
        }
        l.setDayTime(18000);
        soldiers(r);
        CompoundTag h = r.rec.horde;
        if (age == 1200 && h != null) {
            // a minute of the army against the village alone
            r.note.put("spawnedIn60s", h.getInt("Spawned"));
            r.note.put("killedByVillage", h.getInt("Killed"));
            r.note.put("closest", (int) r.near);
            r.note.put("mostAtOnce", r.best);
            r.note.put("peopleAfter60s", people(r));
        }
        if (age > 1200 && h != null && age % 10 == 0) {
            for (Mob m : marked(r, "OrorHorde")) {
                slay(r, m);
            }
            for (Mob m : marked(r, "OrorMessenger")) {
                r.note.put("itsMessenger", true);
                slay(r, m);
            }
        }
        if (h != null && age < 8000) {
            return;
        }
        r.note.put("beaten", r.rec.hordesBeaten - r.count);
        r.note.put("hero", r.player.hasEffect(MobEffects.HERO_OF_THE_VILLAGE));
        r.note.put("over", h == null);
        if (h != null) {
            r.note.put("spawned", h.getInt("Spawned"));
            r.note.put("killed", h.getInt("Killed"));
            r.rec.horde = null;
            for (Mob m : marked(r, "OrorHorde")) {
                m.discard();
            }
        }
        boolean near = r.near < 40;
        next(r, h == null && r.rec.hordesBeaten > r.count && near);
    }

    private static void warlord(Run r, long age) {
        ServerLevel l = r.level;
        l.setDayTime(18000);
        if (r.sub == 0) {
            r.rec.reports = 2;
            r.rec.hordeAt = l.getGameTime();
            r.sub = 1;
        } else if (r.sub == 1 && (r.rec.horde != null && r.rec.horde.getInt("Spawned") >= 24 || age > 600)) {
            r.note.put("soldiers", marked(r, "OrorHorde").size());
            r.note.put("total", r.rec.horde == null ? -1 : r.rec.horde.getInt("Total"));
            Mob w = EntityType.VINDICATOR.create(l);
            if (w == null || r.rec.horde == null) {
                next(r, false);
                return;
            }
            w.moveTo(r.village.getX() + 30.5, r.village.getY(), r.village.getZ() + 0.5, 0F, 0F);
            w.getPersistentData().putBoolean("OrorWarlord", true);
            l.addFreshEntity(w);
            slay(r, w);
            r.sub = 2;
            r.count = (int) age;
        } else if (r.sub == 2 && age > r.count + 60) {
            int left = marked(r, "OrorHorde").size();
            r.note.put("soldiersLeft", left);
            r.note.put("reports", r.rec.reports);
            r.note.put("called off", r.rec.horde == null);
            boolean ok = r.rec.horde == null && left == 0 && r.rec.reports == 0;
            for (Mob m : marked(r, "OrorMessenger")) {
                m.discard();
            }
            r.rec.horde = null;
            r.rec.hordeAt = 0;
            l.setDayTime(1000);
            next(r, ok);
        }
    }

    /** (r113) The great city or fortress nearest the test's village, as the army's own message points to it. */
    private static void commander(Run r, long age) {
        ServerLevel l = r.level;
        if (r.sub == 0) {
            BlockPos hq = l.findNearestMapStructure(net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.STRUCTURE,
                ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "illager_headquarters")), r.village, 64, false);
            r.note.put("hq", hq == null ? "none" : hq.toShortString());
            if (hq == null) {
                next(r, false);
                return;
            }
            r.hq = hq;
            r.sub = 1;
        } else if (r.sub == 1) {
            // six chunks a tick, out to seven round it
            for (int i = 0; i < 6 && r.count < 225; i++, r.count++) {
                ChunkPos p = new ChunkPos((r.hq.getX() >> 4) + r.count % 15 - 7, (r.hq.getZ() >> 4) + r.count / 15 - 7);
                if (l.setChunkForced(p.x, p.z, true)) {
                    r.forced.add(p);
                }
                l.getChunk(p.x, p.z);
            }
            if (r.count >= 225) {
                r.sub = 2;
                r.count = (int) age;
            }
        } else if (r.sub == 2 && age > r.count + 100) {
            // in the middle of the chunks that hold it
            BlockPos in = null;
            for (int dx = -96; dx <= 96 && in == null; dx += 16) {
                for (int dz = -96; dz <= 96 && in == null; dz += 16) {
                    BlockPos q = r.hq.offset(dx, 0, dz);
                    int y = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, q.getX(), q.getZ());
                    var st = l.structureManager().getStructureWithPieceAt(new BlockPos(q.getX(), y - 1, q.getZ()),
                        net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.STRUCTURE,
                            ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "illager_headquarters")));
                    if (st.isValid()) {
                        in = new BlockPos(q.getX(), y - 1, q.getZ());
                    }
                }
            }
            r.note.put("inside", in == null ? "no" : in.toShortString());
            if (in != null) {
                r.player.moveTo(in.getX() + 0.5, in.getY(), in.getZ() + 0.5, 0F, 0F);
                l.getChunkSource().move(r.player);
            }
            r.sub = 3;
            r.count = (int) age;
        } else if (r.sub == 3 && age > r.count + 220) {
            List<Mob> w = l.getEntitiesOfClass(Mob.class, r.player.getBoundingBox().inflate(256, 160, 256), m -> m.getPersistentData().getBoolean("OrorWarlord"));
            r.note.put("commanders", w.size());
            r.rec.reports = 3;
            if (!w.isEmpty()) {
                r.note.put("name", w.get(0).getName().getString());
                r.note.put("health", w.get(0).getMaxHealth());
                r.note.put("away", (int) Math.sqrt(w.get(0).blockPosition().distSqr(r.village)));
                slay(r, w.get(0));
            }
            r.note.put("reportsAfter", r.rec.reports);
            boolean ok = w.size() == 1 && (r.rec.reports == 0 || w.get(0).blockPosition().distSqr(r.village) > 2500.0 * 2500.0);
            l.setDayTime(1000);
            move(r, r.wild);
            next(r, ok);
        }
    }

    // ------------------------------------------------------------------------------------- those who pass by
    private static List<Villager> wanderers(Run r) {
        return r.level.getEntitiesOfClass(Villager.class, r.player.getBoundingBox().inflate(160), v -> v.isAlive() && v.getPersistentData().getBoolean("OrorWanderer"));
    }

    private static void party(Run r, long age) {
        ServerLevel l = r.level;
        l.setDayTime(3000);
        if (r.sub == 0) {
            clock(l, 2400L, 1200L);
            r.stepAt = l.getGameTime();
            r.sub = 1;
        } else if (r.sub == 1) {
            // the event's own tick: its chance (6 in 100) taken as often as needed
            while (wanderers(r).isEmpty() && r.tries < 800) {
                VillageExpeditions.wanderers(l);
                r.tries++;
            }
            for (Villager v : wanderers(r)) {
                r.from.put(v.getUUID(), v.position());
            }
            r.note.put("tries", r.tries);
            r.note.put("came", r.from.size());
            r.note.put("home", VillageLedger.get(l).nearest(r.player.blockPosition()) != null);
            r.sub = 2;
            if (r.from.isEmpty()) {
                next(r, false);
            }
        } else if (age > 400) {
            double most = 0;
            int alive = 0;
            for (Map.Entry<UUID, Vec3> f : r.from.entrySet()) {
                if (l.getEntity(f.getKey()) instanceof Villager v && v.isAlive()) {
                    alive++;
                    most = Math.max(most, v.position().distanceTo(f.getValue()));
                    r.note.putIfAbsent("name", v.getName().getString());
                }
            }
            r.note.put("alive", alive);
            r.note.put("walked", (int) most);
            for (Villager v : wanderers(r)) {
                v.discard();
            }
            next(r, most > 8);
        }
    }

    private static void feud(Run r, long age) {
        ServerLevel l = r.level;
        l.setDayTime(3000);
        if (r.sub == 0) {
            BlockPos a = VillageExpeditions.top(l, r.wild.offset(-14, 0, 10)), b = VillageExpeditions.top(l, r.wild.offset(14, 0, 10));
            List<Villager> one = a == null ? List.of() : VillageExpeditions.party(l, a, 0, null, "の遠征隊", 4, false);
            List<Villager> two = b == null || one.isEmpty() ? List.of()
                : VillageExpeditions.party(l, b, Math.PI, one.get(0).getPersistentData().getUUID("OrorVillage"), "の遠征隊", 4, false);
            if (one.isEmpty() || two.isEmpty()) {
                r.note.put("parties", one.size() + "/" + two.size());
                next(r, false);
                return;
            }
            UUID x = one.get(0).getPersistentData().getUUID("OrorParty"), y = two.get(0).getPersistentData().getUUID("OrorParty");
            one.forEach(v -> v.getPersistentData().putUUID("OrorRival", y));
            two.forEach(v -> v.getPersistentData().putUUID("OrorRival", x));
            r.total = one.size() + two.size();
            r.sub = 1;
            return;
        }
        int alive = wanderers(r).size();
        if (age % 100 == 50 && !wanderers(r).isEmpty()) {
            trace(r, "feud", age);
        }
        if (age < 1200 && alive > r.total / 2) {
            return;
        }
        r.note.put("fighters", r.total);
        r.note.put("alive", alive);
        r.note.put("blows", r.blows);
        for (Villager v : wanderers(r)) {
            v.discard();
        }
        next(r, r.blows > 0);
    }

    /** What keeps two at each other from blows: the nearest pair, seen as their own fighting AI sees them. */
    private static void trace(Run r, String what, long age) {
        Villager v = wanderers(r).get(0);
        net.minecraft.world.entity.LivingEntity t = v.getTarget();
        Villager foe = wanderers(r).stream().filter(x -> x.getPersistentData().hasUUID("OrorParty") && v.getPersistentData().hasUUID("OrorParty")
            && !x.getPersistentData().getUUID("OrorParty").equals(v.getPersistentData().getUUID("OrorParty"))).min(java.util.Comparator.comparingDouble(v::distanceToSqr)).orElse(null);
        LOG.info("EVENT-TRACE {} t={} at {} target {} foe {} away {} enemy {} side {} task {} hand {} moving {} noAi {} down {} asleep {}", what, age, v.blockPosition().toShortString(),
            t == null ? "-" : t.getId() + (foe != null && t.getId() == foe.getId() ? " (foe)" : ""), foe == null ? "-" : foe.getId(), foe == null ? -1 : (int) v.distanceTo(foe),
            foe != null && AdaptiveCombat.enemy(v, foe), foe == null ? "-" : jp.oror.reborn.combat.Sides.reason(v, foe), VillagerLife.data(v).getString("Task"), v.getMainHandItem(),
            v.getNavigation().isInProgress(), v.isNoAi(), jp.oror.reborn.combat.MobDown.isDown(v), v.isSleeping());
    }

    @SubscribeEvent
    public static void struck(LivingIncomingDamageEvent e) {
        Run r = run;
        if (r != null && e.getSource().getEntity() instanceof Villager by && by.getPersistentData().getBoolean("OrorWanderer")
            && e.getEntity().getPersistentData().getBoolean("OrorWanderer")) {
            r.blows++;
        }
    }

    private static List<WanderingTrader> traders(Run r) {
        return r.level.getEntitiesOfClass(WanderingTrader.class, r.player.getBoundingBox().inflate(256), t -> t.isAlive() && t.getPersistentData().hasUUID("OrorCaravan"));
    }

    private static void caravan(Run r, long age) {
        ServerLevel l = r.level;
        l.setDayTime(3000);
        if (r.sub == 0) {
            clock(l, 6000L, 3000L);
            r.stepAt = l.getGameTime();
            r.sub = 1;
        } else if (r.sub == 1) {
            while (traders(r).isEmpty() && r.tries < 1000) {
                WanderingTraders.levelTick(l);
                r.tries++;
            }
            r.note.put("tries", r.tries);
            r.note.put("traders", traders(r).size());
            r.note.put("llamas", l.getEntitiesOfClass(TraderLlama.class, r.player.getBoundingBox().inflate(256), x -> x.getPersistentData().hasUUID("OrorCaravan")).size());
            r.note.put("guards", wanderers(r).stream().filter(x -> x.getPersistentData().hasUUID("OrorCaravan")).count());
            r.sub = 2;
            if (traders(r).isEmpty()) {
                next(r, false);
                return;
            }
            for (WanderingTrader t : traders(r)) {
                r.from.put(t.getUUID(), t.position());
            }
        } else if (r.sub == 2 && age > 400) {
            List<WanderingTrader> t = traders(r);
            r.note.put("tradersAfter", t.size());
            r.note.put("offers", t.stream().mapToInt(x -> x.getOffers().size()).max().orElse(0));
            r.note.put("walked", (int) t.stream().mapToDouble(x -> x.position().distanceTo(r.from.getOrDefault(x.getUUID(), x.position()))).max().orElse(0));
            if (t.isEmpty()) {
                next(r, false);
                return;
            }
            // struck by the player: true colours, the whole caravan's
            // (r114: once the one who was struck warded it off, and nobody took it amiss: then the next)
            StringBuilder b = new StringBuilder();
            // (r114: once the merchant struck stood on a hill, and all six guards below it) the one with the most guards about him
            t = t.stream().sorted(java.util.Comparator.comparingLong((WanderingTrader v) -> -wanderers(r).stream().filter(g -> g.distanceToSqr(v) < 32 * 32 && Math.abs(g.getY() - v.getY()) < 6).count())).toList();
            for (WanderingTrader v : t) {
                r.player.moveTo(v.getX() + 4, v.getY(), v.getZ(), 0F, 0F);
                boolean hit = v.hurt(l.damageSources().playerAttack(r.player), 1F);
                b.append(hit).append(' ').append(v.getHealth()).append('/').append(v.getMaxHealth());
                if (hit) {
                    break;
                }
                b.append(" warded: blocking ").append(v.isBlocking()).append(", still ").append(v.invulnerableTime).append(", spared ").append(v.isInvulnerable()).append(", holds ").append(v.getMainHandItem().getItem())
                    .append(", under ").append(v.getActiveEffects().stream().map(x -> x.getEffect().getRegisteredName()).toList()).append("; ");
            }
            r.note.put("hurt", b.toString());
            r.sub = 3;
            r.count = (int) age;
        } else if (r.sub == 3 && age > r.count + 60) {
            List<WanderingTrader> t = traders(r);
            long shown = t.stream().filter(x -> x.getPersistentData().getBoolean("OrorRevealed")).count();
            long after = wanderers(r).stream().filter(x -> x.getTarget() == r.player).count();
            r.note.put("revealed", shown);
            r.note.put("guardsAfterMe", after);
            r.note.put("guardsAre", wanderers(r).stream().map(x -> String.format(java.util.Locale.ROOT, "%.0f away %+.0f up at %s", x.distanceTo(r.player), x.getY() - r.player.getY(),
                x.getTarget() == null ? "nobody" : x.getTarget() == r.player ? "him" : EntityType.getKey(x.getTarget().getType()).getPath())).toList());
            for (Mob m : l.getEntitiesOfClass(Mob.class, r.player.getBoundingBox().inflate(256), x -> x.getPersistentData().hasUUID("OrorCaravan"))) {
                m.discard();
            }
            move(r, r.village.offset(30, 0, 30));
            next(r, shown > 0 && after > 0);
        }
    }

    private static void thief(Run r, long age) {
        ServerLevel l = r.level;
        l.setDayTime(3000);
        if (r.sub == 0) {
            // (r113, two checks in a row: he came, opened the chest and went with nothing, for the village had spent what lay in it) something to take
            if (l.getBlockEntity(r.chest) instanceof ChestBlockEntity c) {
                int worth = 0;
                for (int i = 0; i < c.getContainerSize(); i++) {
                    worth += c.getItem(i).is(Items.EMERALD) || c.getItem(i).is(Items.DIAMOND) || c.getItem(i).is(Items.IRON_INGOT) ? c.getItem(i).getCount() : 0;
                }
                r.note.put("worthBefore", worth);
                c.setItem(0, new ItemStack(Items.EMERALD, 40));
                c.setItem(1, new ItemStack(Items.DIAMOND, 12));
            }
            r.home.communal.clear();
            r.home.communal.add(r.chest.asLong());
            r.trader = EntityType.WANDERING_TRADER.create(l);
            if (r.trader == null) {
                next(r, false);
                return;
            }
            r.trader.moveTo(r.chest.getX() - 9.5, r.chest.getY(), r.chest.getZ() + 9.5, 0F, 0F);
            r.trader.setDespawnDelay(24000);
            r.trader.setPersistenceRequired();
            l.addFreshEntity(r.trader);
            r.sub = 1;
            return;
        }
        CompoundTag t = r.trader.getPersistentData();
        String phase = t.getString("OrorThief");
        if ((phase.isEmpty() || phase.equals("sneak")) && l.getBlockEntity(r.chest) instanceof ChestBlockEntity c && c.countItem(Items.EMERALD) + c.countItem(Items.DIAMOND) < 10) {
            // (r114: once the villagers had taken it all to use before he got there, and he went with nothing)
            c.setItem(0, new ItemStack(Items.EMERALD, 40));
            r.note.merge("filledAgain", 1, (x, y) -> (Integer) x + 1);
        }
        if (phase.isEmpty() && r.home.communal.size() > 1) {
            r.home.communal.clear();                                    // (the villagers go on setting up chests meanwhile, and he takes any of them)
            r.home.communal.add(r.chest.asLong());
        }
        if (phase.isEmpty() && t.getBoolean("OrorThiefRolled")) {
            // three in ten do: another roll
            t.remove("OrorThiefRolled");
            r.tries++;
        }
        if (!phase.isEmpty()) {
            r.note.merge("phases", phase, (x, y) -> String.valueOf(x).endsWith(String.valueOf(y)) ? x : x + ">" + y);
        }
        int loot = t.getList("OrorLoot", 10).size();
        if (loot == 0 && phase.equals("done") && r.trader.isAlive() && age < 7200) {
            // (r113) seen on his way in, he ran with nothing in his bag, as he should: he tries again from the village's edge
            t.remove("OrorThief");
            t.remove("OrorThiefRolled");
            r.trader.getNavigation().stop();
            r.trader.moveTo(r.chest.getX() - 9.5, r.chest.getY(), r.chest.getZ() + 9.5, 0F, 0F);
            r.note.merge("seenOff", 1, (x, y) -> (Integer) x + 1);
            return;
        }
        if (loot == 0 && phase.equals("seen") && age < 7200 && (Integer) r.note.merge("emptyHanded", 1, (x, y) -> (Integer) x + 1) < 4) {
            r.trader.discard();                                         // (r120: he had opened another of the village's chests, one with nothing in it worth the risk: another comes)
            r.sub = 0;
            return;
        }
        if (loot == 0 && r.trader.isAlive() && age < 7200) {
            return;
        }
        if (loot == 0 && !r.trader.isAlive() && age < 7200 && (Integer) r.note.merge("caught", 1, (x, y) -> (Integer) x + 1) < 4) {
            r.sub = 0;                                                  // (r118: seen, chased and struck down by the guards before he had got to the chest, as he should be: another comes)
            return;
        }
        r.note.put("rolls", r.tries);
        r.note.put("loot", loot);
        r.note.put("revealed", t.getBoolean("OrorRevealed"));
        boolean free = r.trader.isAlive();
        r.note.put("alive", free);
        r.note.put("distance", (int) Math.sqrt(r.trader.blockPosition().distSqr(r.chest)));
        r.trader.discard();
        next(r, loot > 0);
    }

    private static void finish(Run r) {
        for (BlockPos c : new BlockPos[]{r.village, r.wild}) {
            for (Entity x : r.level.getEntitiesOfClass(Entity.class, new AABB(c).inflate(128), y -> !(y instanceof net.minecraft.world.entity.player.Player))) {
                x.discard();
            }
        }
        r.level.removePlayerImmediately(r.player, Entity.RemovalReason.DISCARDED);
        wire(r.player, false);
        VillageLedger.get(r.level).villages.remove(r.home.id);
        VillageProgress.get(r.level).villages.remove(r.home.id);
        for (ChunkPos p : r.forced) {
            r.level.setChunkForced(p.x, p.z, false);
        }
        r.level.setDayTime(1000);
        Map<String, Boolean> all = new TreeMap<>(r.done);
        List<String> failed = new ArrayList<>();
        StringBuilder b = new StringBuilder();
        all.forEach((k, v) -> {
            b.append('"').append(k).append("\":").append(v).append(',');
            if (!v) {
                failed.add(k);
            }
        });
        LOG.info(String.format(Locale.ROOT, "EVENTS-RESULT {%s\"failed\":\"%s\",\"ticks\":%d,\"pass\":%b}", b, String.join(" ", failed),
            r.level.getGameTime() - r.started, failed.isEmpty()));
        resultLogged = true;
        run = null;
    }
}
