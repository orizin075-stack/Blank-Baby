package jp.oror.look;

import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.TreeMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ") What the game costs, place by place: every frame's and every server tick's length over a window (mean, the slow twentieth, the worst), what the two threads threw away, the collector's
 * pauses, what stood there; and the window's own hours, so that the flight recording's samples can be told apart (tools/jfr_scenes.py). One scene a run: heavy-world, -capital, -town, -jackpot, -hell, -end, -fight.
 */
final class Perf {
    private static final List<Long> FRAMES = new ArrayList<>(), TICKS = new ArrayList<>();
    /** The ticks that stood still, by the clock: the recording is read for each of them. */
    private static final List<String> STALLS = new ArrayList<>();
    private static long lastFrame, tickStart, serverThread, renderThread, allocR, allocS, gcMs, gcN;
    private static String name;
    private static LocalTime from;
    private static boolean listening;

    private Perf() {
    }

    private static com.sun.management.ThreadMXBean threads() {
        return (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
    }

    private static void listen() {
        if (listening) {
            return;
        }
        listening = true;
        renderThread = Thread.currentThread().threadId();
        NeoForge.EVENT_BUS.addListener((RenderFrameEvent.Pre e) -> {
            long now = System.nanoTime();
            if (name != null && lastFrame != 0) {
                FRAMES.add(now - lastFrame);
            }
            lastFrame = now;
        });
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.HIGHEST, (ServerTickEvent.Pre e) -> {
            tickStart = System.nanoTime();
            serverThread = Thread.currentThread().threadId();
            if (watched != Thread.currentThread()) {
                watched = Thread.currentThread();
                watch();
            }
        });
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST, (ServerTickEvent.Post e) -> {
            if (name != null && tickStart != 0) {
                long took = System.nanoTime() - tickStart;
                synchronized (TICKS) {
                    TICKS.add(took);
                    if (took > 250_000_000L && STALLS.size() < 12) {
                        LocalTime now = LocalTime.now();
                        STALLS.add("PERF-STALL " + name + " " + now.minusNanos(took) + " " + now + " " + took / 1_000_000);
                    }
                }
            }
        });
    }

    /** The server's thread, and whether a tick of it is under way. */
    private static volatile Thread watched;
    private static volatile long watchStart;

    /** Where a tick that lasts longer than a third of a second stands, every third of a second: the recording does not see one who waits. */
    private static void watch() {
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.HIGHEST, (ServerTickEvent.Pre e) -> watchStart = System.nanoTime());
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST, (ServerTickEvent.Post e) -> watchStart = 0);
        Thread t = new Thread(() -> {
            long said = 0;
            int left = 160;
            while (left > 0) {
                try {
                    Thread.sleep(40);
                } catch (InterruptedException ex) {
                    return;
                }
                long s = watchStart, now = System.nanoTime();
                if (s == 0 || name == null || now - s < 300_000_000L || now - said < 300_000_000L) {
                    continue;
                }
                said = now;
                left--;
                StringBuilder b = new StringBuilder();
                int n = 0;
                for (StackTraceElement x : watched.getStackTrace()) {
                    if (n++ < 46) {
                        b.append(' ').append(x.getClassName().replaceAll(".*[.]", "")).append('.').append(x.getMethodName()).append(':').append(x.getLineNumber());
                    }
                }
                Look.note("PERF-STUCK " + name + " " + LocalTime.now() + " for " + (now - s) / 1_000_000 + " ms " + watched.getState() + b);
            }
        }, "oror-look-watch");
        t.setDaemon(true);
        t.start();
    }

    private static void begin(String what) {
        listen();
        FRAMES.clear();
        synchronized (TICKS) {
            TICKS.clear();
            STALLS.clear();
        }
        lastFrame = 0;
        allocR = threads().getThreadAllocatedBytes(renderThread);
        allocS = serverThread == 0 ? 0 : threads().getThreadAllocatedBytes(serverThread);
        gcMs = gcN = 0;
        for (GarbageCollectorMXBean g : ManagementFactory.getGarbageCollectorMXBeans()) {
            gcMs -= g.getCollectionTime();
            gcN -= g.getCollectionCount();
        }
        from = LocalTime.now();
        name = what;
        DrawCount.begin();
    }

    private static String told(List<Long> of) {
        if (of.isEmpty()) {
            return "none";
        }
        long[] a = of.stream().mapToLong(Long::longValue).sorted().toArray();
        double sum = Arrays.stream(a).sum() / 1e6;
        return String.format(Locale.ROOT, "n %d mean %.1f p50 %.1f p95 %.1f p99 %.1f worst %.0f", a.length, sum / a.length, a[a.length / 2] / 1e6, a[(int) (a.length * .95)] / 1e6, a[(int) (a.length * .99)] / 1e6, a[a.length - 1] / 1e6);
    }

    private static void end(Minecraft mc) {
        String what = name;
        name = null;
        LocalTime to = LocalTime.now();
        DrawCount.end(what, FRAMES.size());
        for (GarbageCollectorMXBean g : ManagementFactory.getGarbageCollectorMXBeans()) {
            gcMs += g.getCollectionTime();
            gcN += g.getCollectionCount();
        }
        double s = java.time.Duration.between(from, to).toMillis() / 1000.0;
        Runtime r = Runtime.getRuntime();
        Look.note("PERF-WINDOW " + what + " " + from + " " + to);
        Look.note("PERF " + what + " frame " + told(FRAMES));
        try {
            Class<?> sky = Class.forName("jp.oror.reborn.metro.client.SkySeen");
            java.lang.reflect.Field left = sky.getDeclaredField("left"), points = sky.getDeclaredField("points");
            left.setAccessible(true);
            points.setAccessible(true);
            Look.note("PERF " + what + " sky points " + points.get(null) + ", city left out so far " + left.get(null));
        } catch (ReflectiveOperationException | LinkageError x) {
            Look.note("PERF " + what + " sky " + x);
        }
        synchronized (TICKS) {
            Look.note("PERF " + what + " tick " + told(TICKS));
            STALLS.forEach(Look::note);
        }
        Look.note(String.format(Locale.ROOT, "PERF %s garbage render %.0f MB/s server %.0f MB/s, collections %d in %d ms of %.0f s, heap %d of %d MB", what, (threads().getThreadAllocatedBytes(renderThread) - allocR) / 1e6 / s,
            serverThread == 0 ? 0 : (threads().getThreadAllocatedBytes(serverThread) - allocS) / 1e6 / s, gcN, gcMs, s, (r.totalMemory() - r.freeMemory()) >> 20, r.maxMemory() >> 20));
        for (String q : new String[] {"LandReady.notYet", "StartsReady.spared", "StartsReady.orders", "StartsReady.waited", "BlockSearch.looked", "BlockSearch.nothing", "BlockSearch.notYet", "TemplateRest.told"}) {
            try {
                java.lang.reflect.Field f = Class.forName("jp.oror.reborn.perf." + q.substring(0, q.indexOf('.'))).getDeclaredField(q.substring(q.indexOf('.') + 1));
                f.setAccessible(true);
                Look.note("PERF " + what + " " + q + " " + f.get(null));
            } catch (ReflectiveOperationException | LinkageError ex) {
                // (the pack before it has none of it)
            }
        }
        TreeMap<String, Integer> kinds = new TreeMap<>();
        for (Entity e : mc.level.entitiesForRendering()) {
            kinds.merge(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath(), 1, Integer::sum);
        }
        Look.note("PERF " + what + " entities " + kinds.values().stream().mapToInt(Integer::intValue).sum() + " " + kinds.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(14).toList() + "; drawn "
            + mc.levelRenderer.getEntityStatistics() + "; particles " + mc.particleEngine.countParticles() + "; " + mc.levelRenderer.getSectionStatistics());
        try {
            TreeMap<String, Integer> puffs = new TreeMap<>();
            for (java.lang.reflect.Field f : net.minecraft.client.particle.ParticleEngine.class.getDeclaredFields()) {
                f.setAccessible(true);
                if (f.get(mc.particleEngine) instanceof java.util.Map<?, ?> m) {
                    m.values().forEach(v -> {
                        if (v instanceof java.util.Queue<?> q) {
                            q.forEach(o -> {
                                if (o instanceof net.minecraft.client.particle.Particle) {
                                    puffs.merge(o.getClass().getSimpleName(), 1, Integer::sum);
                                }
                            });
                        }
                    });
                }
            }
            Look.note("PERF " + what + " puffs " + puffs.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(12).toList());
        } catch (ReflectiveOperationException | RuntimeException ex) {
            Look.note("no puffs: " + ex);
        }
        try {
            Class<?> c = Class.forName("net.caffeinemc.mods.sodium.client.render.SodiumWorldRenderer");
            Object o = c.getMethod("instance").invoke(null);
            Look.note("PERF " + what + " sodium " + c.getMethod("getDebugStrings").invoke(o));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            Look.note("no sodium: " + ex);
        }
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            for (ServerLevel l : server.getAllLevels()) {
                int n = 0;
                TreeMap<String, Integer> k = new TreeMap<>();
                for (Entity e : l.getAllEntities()) {
                    n++;
                    k.merge(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath(), 1, Integer::sum);
                }
                if (n > 0 || l.getChunkSource().getLoadedChunksCount() > 0) {
                    Look.note("PERF " + what + " world " + l.dimension().location().getPath() + " chunks " + l.getChunkSource().getLoadedChunksCount() + " entities " + n + " " + k.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(10).toList());
                }
            }
        });
    }

    /** From that tick on, for so long, under that name; the tick after it. */
    private static int window(Minecraft mc, int at, int ticks, String what) {
        Look.PLAN.put(at, () -> begin(what));
        Look.PLAN.put(at + ticks, () -> end(mc));
        return at + ticks + 5;
    }

    private static void run(Minecraft mc, String... commands) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            for (String c : commands) {
                Look.command(server, c);
            }
        });
    }

    private static int toggled(Minecraft mc, int at, String what) {
        at = window(mc, at, 400, what);
        Look.PLAN.put(at, () -> Look.farCity(false));
        at = window(mc, at + 20, 300, what + "-nofar");
        Look.PLAN.put(at, () -> Look.farCity(true));
        return at + 10;
    }

    private static int city(Minecraft mc, int at, String city, Object[][] places) {
        for (Object[] v : places) {
            Look.PLAN.put(at, () -> Look.inCity(mc, city, (Integer) v[1], (Integer) v[2], (Integer) v[3], (Float) v[4], (Float) v[5]));
            at = toggled(mc, at + 900, city + "-" + v[0]);
        }
        return at;
    }

    static void plan(Minecraft mc, String scene) {
        listen();
        String me = mc.player.getGameProfile().getName();
        mc.options.hideGui = false;
        run(mc, "difficulty normal", "effect give " + me + " minecraft:resistance infinite 4 true", "effect give " + me + " minecraft:saturation infinite 0 true", "effect give " + me + " minecraft:regeneration infinite 4 true",
            "gamerule doDaylightCycle false", "time set 3000", "weather clear 100000");
        int at = 60;
        switch (scene) {
            case "world" -> {
                Look.PLAN.put(at, () -> surface(mc));
                at = window(mc, at + 1700, 600, "spawn-day");            // (the land about the first place shall be made before the count begins)
                Look.PLAN.put(at, () -> run(mc, "time set 14000", "gamemode survival " + me));
                at = window(mc, at + 700, 700, "spawn-night");
                Look.PLAN.put(at, () -> {
                    run(mc, "time set 3000", "gamemode creative " + me);
                });
                Look.PLAN.put(at + 40, () -> {
                    run(mc, String.format(Locale.ROOT, "execute as %s at @s run tp @s ~ ~40 ~ -90 12", me));
                    mc.player.getAbilities().flying = true;
                    mc.player.onUpdateAbilities();
                });
                int go = at + 80;
                for (int t = go; t < go + 1000; t++) {                  // (ten blocks a second over land nobody has seen)
                    Look.PLAN.merge(t, () -> mc.player.setDeltaMovement(new Vec3(.5, 0, 0)), (a, b) -> () -> {
                        a.run();
                        b.run();
                    });
                }
                Look.PLAN.merge(go + 200, () -> begin("flight"), (a, b) -> () -> {
                    a.run();
                    b.run();
                });
                Look.PLAN.put(go + 1000, () -> end(mc));
                at = go + 1010;
            }
            case "land" -> {                                              // (r120) how long it takes until the land about a place nobody has seen stands before the player's eyes, six times
                at += 1700;
                for (int i = 0; i < 6; i++) {
                    int k = i, x = (i % 2 == 0 ? 1 : -1) * (3000 + i * 1500), z = (i % 3 - 1) * 4000;
                    long[] t = new long[2];
                    Look.PLAN.put(at, () -> {
                        run(mc, "gamemode spectator " + me, "tp " + me + " " + x + " 140 " + z);
                        t[0] = System.nanoTime();
                        begin("land-" + k);
                    });
                    for (int q = 12; q < 1200; q++) {
                        int w = q;
                        Look.PLAN.put(at + q, () -> {
                            if (t[1] == 0 && Math.abs(mc.player.getX() - x) < 64) {
                                int r = mc.options.getEffectiveRenderDistance(), here = 0, all = (2 * r + 1) * (2 * r + 1);
                                net.minecraft.world.level.ChunkPos c = mc.player.chunkPosition();
                                for (int a = -r; a <= r; a++) {
                                    for (int b = -r; b <= r; b++) {
                                        here += mc.level.getChunkSource().hasChunk(c.x + a, c.z + b) ? 1 : 0;
                                    }
                                }
                                if (here >= all * 95 / 100 || w == 1199) {
                                    t[1] = System.nanoTime();
                                    Look.note("LAND " + k + " " + here + " of " + all + " pieces in " + (t[1] - t[0]) / 1000000 + " ms");
                                    end(mc);
                                }
                            }
                        });
                    }
                    at += 1230;
                }
            }
            case "capital" -> {
                Object[][] v = {{"road", 0, 7, -204, 180F, 10F}, {"court", 0, 23, 94, 180F, -2F}, {"above", 60, 90, 235, 160F, 22F}};
                for (Object[] p : v) {
                    Look.PLAN.put(at, () -> Look.atCapital(mc, (Integer) p[1], (Integer) p[2], (Integer) p[3], (Float) p[4], (Float) p[5]));
                    at = window(mc, at + 1100, 500, "capital-" + p[0]);
                }
            }
            case "town" -> {
                Look.PLAN.put(at, () -> surface(mc));
                Look.PLAN.put(at + 100, () -> run(mc, "execute as " + me + " at @s run oror town kara"));
                for (int i = 0; i < 30; i++) {
                    int k = i;
                    Look.PLAN.put(at + 600 + i, () -> run(mc, String.format(Locale.ROOT, "execute as %s at @s run summon minecraft:villager ~%d ~1 ~%d", me, k % 6 * 3 - 8, k / 6 * 3 - 6)));
                }
                at = window(mc, at + 1500, 500, "town");
            }
            case "jackpot" -> at = city(mc, at, "jackpot", new Object[][] {{"strip", 4, 99, 720, 180F, -6F}, {"casino", 118, 99, 660, 250F, 0F}, {"lake", -24, 112, 556, 145F, -8F}});
            case "sky" -> {                                              // (r120) a room without a window, in the gambling city: there the far city is left out, and it is back as soon as a wall is gone
                Look.PLAN.put(at, () -> Look.inCity(mc, "jackpot", 4, 99, 720, 180F, -6F));
                at += 900;
                Look.PLAN.put(at, () -> Look.shot(mc, "sky_before"));
                at = window(mc, at + 20, 200, "sky-open");
                Look.PLAN.put(at, () -> run(mc, "execute as " + me + " at @s run fill ~-4 ~-1 ~-5 ~4 ~5 ~4 minecraft:smooth_stone hollow", "execute as " + me + " at @s run setblock ~3 ~ ~-3 minecraft:glowstone"));
                Look.PLAN.put(at + 60, () -> Look.shot(mc, "sky_room"));
                at = window(mc, at + 80, 300, "sky-room");
                Look.PLAN.put(at, () -> run(mc, "execute as " + me + " at @s run fill ~-4 ~-1 ~-5 ~4 ~5 ~4 minecraft:air", "execute as " + me + " at @s run setblock ~ ~-1 ~ minecraft:smooth_stone"));
                Look.PLAN.put(at + 30, () -> Look.shot(mc, "sky_after"));
                at = window(mc, at + 50, 200, "sky-again");
            }
            case "hell" -> at = city(mc, at, "purgatory", new Object[][] {{"gate", 0, 178, 940, 180F, -4F}, {"market", -100, 190, 520, 180F, 4F}});
            case "end" -> at = city(mc, at, "terminus", new Object[][] {{"gate", 0, 99, 900, 180F, -8F}, {"pearls", -400, 104, 175, 90F, 4F}});
            case "fight" -> {
                Look.PLAN.put(at, () -> surface(mc));
                String[] who = {"oror_supreme_bosses:kingdom_guard", "minecraft:pillager", "minecraft:zombie", "minecraft:vindicator", "minecraft:iron_golem", "minecraft:skeleton"};
                for (int i = 0; i < 42; i++) {
                    int k = i;
                    Look.PLAN.put(at + 700 + i, () -> run(mc, String.format(Locale.ROOT, "execute as %s at @s run summon %s ~%d ~1 ~%d {PersistenceRequired:1b}", me, who[k % 6], k % 7 * 3 - 9, 6 + k / 7 * 3)));
                }
                at = window(mc, at + 800, 600, "fight-42");
                Look.PLAN.put(at, () -> run(mc, "kill @e[type=!minecraft:player,distance=0..]", "execute as " + me + " at @s run summon oror_supreme_bosses:azazel ~ ~1 ~14"));
                at = window(mc, at + 260, 500, "fight-god");
            }
            case "gpu" -> {                                             // (what of a picture costs what: one part after another left out)
                Look.PLAN.put(at, () -> surface(mc));
                at = window(mc, at + 1000, 240, "all") + 20;
                Look.PLAN.put(at, () -> mc.options.hideGui = true);
                at = window(mc, at + 20, 240, "no-hud") + 20;
                Look.PLAN.put(at, () -> mc.options.cloudStatus().set(net.minecraft.client.CloudStatus.OFF));
                at = window(mc, at + 20, 240, "no-hud-clouds") + 20;
                Look.PLAN.put(at, () -> mc.player.setXRot(-90F));
                at = window(mc, at + 20, 240, "sky-only") + 20;
                Look.PLAN.put(at, () -> mc.player.setXRot(8F));
                Look.PLAN.put(at + 1, () -> run(mc, "kill @e[type=!minecraft:player,distance=0..]"));
                at = window(mc, at + 20, 240, "no-hud-clouds-mobs") + 20;
                Look.PLAN.put(at, () -> {
                    mc.options.hideGui = false;
                    mc.options.cloudStatus().set(net.minecraft.client.CloudStatus.FANCY);
                    mc.options.renderDistance().set(4);
                });
                at = window(mc, at + 200, 240, "distance-4");
            }
            default -> Look.note("no such scene " + scene);
        }
        Look.PLAN.put(at + 10, () -> {                                    // (r120) the player's own look at his computer, as he would ask for it
            if (mc.player != null) {
                mc.player.connection.sendCommand("omosa");
            }
        });
        Look.PLAN.put(at + 440, () -> {
            try {
                for (String line : java.nio.file.Files.readAllLines(mc.gameDirectory.toPath().resolve("omosa.txt"))) {
                    Look.note("OMOSA " + line);
                }
            } catch (java.io.IOException e) {
                Look.note("OMOSA nothing: " + e);
            }
            Look.shot(mc, "omosa_" + scene);
            trials(mc);
        });
        if (scene.equals("sky")) {
            String[] asked = {"omosa karuku", "omosa modosu"};
            for (int i = 0; i < 2; i++) {
                int k = i;
                Look.PLAN.put(at + 620 + i * 80, () -> mc.player.connection.sendUnsignedCommand(asked[k]));
            }
            for (int i = 0; i < 3; i++) {
                int k = i;
                Look.PLAN.put(at + 610 + i * 80, () -> {
                    var o = mc.options;
                    Look.note("LIGHTER " + new String[] {"before", "asked", "back"}[k] + ": distance " + o.renderDistance().get() + " clouds " + o.cloudStatus().get() + " graphics " + o.graphicsMode().get() + " shadows " + o.entityShadows().get() + " puffs " + o.particles().get()
                        + " blend " + o.biomeBlendRadius().get() + " creatures " + o.entityDistanceScaling().get() + " mipmaps " + o.mipmapLevels().get());
                    Look.shot(mc, "lighter_" + k);
                });
            }
        }
        at += 440;
        Look.PLAN.put(at + 20, () -> Look.note("heavy: done"));             // (now the robot looks what lies in the memory)
        int end = at + 520;
        Look.PLAN.put(end, () -> Look.finish(mc, "complete (heavy " + scene + ")"));
        Look.note("heavy " + scene + ": planned to tick " + end);
    }

    /** What only the whole pack can show: the short way to the kind of land finds what Biolith's own does (FlatClimate), and how much of the vehicles' talk was spared. */
    private static void trials(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        server.execute(() -> {
            try {
                Class<?> flat = Class.forName("jp.oror.reborn.worldgen.FlatClimate"), list = Class.forName("jp.oror.reborn.mixin.BiomeListAccess");
                for (net.minecraft.server.level.ServerLevel l : server.getAllLevels()) {
                    Object from = l.getChunkSource().getGenerator().getBiomeSource();
                    if (list.isInstance(from) && (l.dimension() == net.minecraft.world.level.Level.OVERWORLD || l.dimension() == net.minecraft.world.level.Level.NETHER)) {
                        long[] r = (long[]) flat.getMethod("audit", net.minecraft.world.level.biome.Climate.ParameterList.class, int.class).invoke(null, list.getMethod("oror$parameters").invoke(from), 20000);
                        Look.note("BIOME-FLAT " + l.dimension().location() + (r == null ? " nothing" : " boxes " + r[6] + " not as near " + r[0] + " another kind as near " + r[1] + " before " + r[2] + " ns now " + r[3] + " ns, asked the short way " + r[7] + (r[4] != 0 ? " OFF" : "")));
                    }
                }
                for (net.minecraft.server.level.ServerLevel l : server.getAllLevels()) {
                    java.util.Map<String, Integer> n = new java.util.HashMap<>();
                    java.util.Map<String, String> at = new java.util.HashMap<>();
                    for (net.minecraft.world.entity.Entity e : l.getAllEntities()) {
                        if (e instanceof net.minecraft.world.entity.item.ItemEntity i) {
                            String k = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(i.getItem().getItem()).toString();
                            n.merge(k, 1, Integer::sum);
                            at.merge(k, i.blockPosition().toShortString().replace(" ", "") + "/" + i.getAge(), (x, y) -> x.length() < 90 ? x + " " + y : x);
                        }
                    }
                    if (!n.isEmpty()) {
                        Look.note("ITEMS " + l.dimension().location() + " " + n.values().stream().mapToInt(Integer::intValue).sum());
                        n.entrySet().stream().sorted((x, y) -> y.getValue() - x.getValue()).limit(14).forEach(e -> Look.note("ITEMS  " + e.getKey() + " " + e.getValue() + " at " + at.get(e.getKey())));
                    }
                }
                StringBuilder b = new StringBuilder("FAR-SYNC");
                Class<?> far = Class.forName("jp.oror.reborn.perf.FarSync");
                for (String f : new String[] {"spared", "held", "sent", "guns"}) {
                    b.append(' ').append(f).append(' ').append(far.getField(f).get(null));
                }
                Look.note(b.toString());
                Class<?> near = Class.forName("jp.oror.reborn.worldgen.NearCaves");
                Look.note("NEAR-CAVES asked " + near.getField("asked").get(null) + " none by the columns " + near.getField("none").get(null) + " points asked " + near.getField("points").get(null));
                java.lang.reflect.Field sky = Class.forName("jp.oror.reborn.metro.client.SkySeen").getDeclaredField("left");
                sky.setAccessible(true);
                Look.note("SKY-SEEN the far city left out of " + sky.get(null) + " pictures");
            } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
                Look.note("trials: " + e);
            }
        });
    }

    /** To the top of the land where he is. */
    private static void surface(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            ServerPlayer p = server.getPlayerList().getPlayers().get(0);
            ServerLevel l = server.overworld();
            var s = l.getSharedSpawnPos();
            int x = s.getX() + 24, z = s.getZ() + 24, y = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            Look.command(server, "gamemode creative " + p.getGameProfile().getName());
            Look.command(server, String.format(Locale.ROOT, "tp %s %d %d %d 0 8", p.getGameProfile().getName(), x, y, z));
            Look.note("on the land at " + x + " " + y + " " + z + " " + l.getBiome(new net.minecraft.core.BlockPos(x, y, z)).unwrapKey().map(k -> k.location().toString()).orElse("?"));
        });
    }
}
