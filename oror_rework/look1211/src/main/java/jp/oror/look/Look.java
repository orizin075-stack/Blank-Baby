package jp.oror.look;

import com.mojang.logging.LogUtils;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.GenericMessageScreen;
import net.minecraft.client.gui.screens.LevelLoadingScreen;
import net.minecraft.client.gui.screens.ProgressScreen;
import net.minecraft.client.gui.screens.ReceivingLevelScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.worldselection.CreateWorldScreen;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.common.NeoForge;
import org.slf4j.Logger;

/**
 * CI only, never shipped: in a fresh world, a stage in the sky with the eight royals in a row and armed villagers and a
 * wandering trader in another, photographed standing and mid-swing, close up and from behind; then the throne room of
 * the capital with the Villager King on his throne. Screenshots go to screenshots/, notes to look/result.txt.
 */
@Mod(value = "oror_look", dist = Dist.CLIENT)
public final class Look {
    private static final Logger LOG = LogUtils.getLogger();
    private static final Set<String> PROCEED = Set.of("gui.proceed", "gui.continue", "gui.done", "gui.ok", "gui.yes", "gui.acknowledge",
        "selectWorld.backupJoinSkipButton");
    private static final String[] ROYALS = {"villager_king", "villager_general", "imperial_guard", "royal_bodyguard", "kingdom_guard",
        "royal_mage", "royal_archmage", "royal_sage"};
    private static final int LIMIT = 48000;

    private enum Phase { TITLE, CREATE, LOADING, PLAY, DONE }

    private static Phase phase = Phase.TITLE;
    private static Screen seen;
    /** (r119) One who works every window that opens, not only the first. */
    private static boolean driverStays;
    private static int onScreen, total, play;
    private static double sx, sy, sz;
    private static final List<String> log = Collections.synchronizedList(new ArrayList<>());

    public Look() {
        // (r71) what the game said to the player (chat and the line above the hotbar), in the notes beside the frames
        NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.HIGHEST, true,
            (net.neoforged.neoforge.client.event.ClientChatReceivedEvent.System event) -> note((event.isOverlay() ? "bar: " : "chat: ")
                + (event.getMessage() == null ? "" : event.getMessage().getString())));
        NeoForge.EVENT_BUS.addListener((ClientTickEvent.Post event) -> {
            try {
                tick(Minecraft.getInstance());
            } catch (Throwable error) {
                note("tick failed: " + error);
                LOG.error("[look] tick failed", error);
            }
        });
    }

    private static void tick(Minecraft mc) {
        if (phase == Phase.DONE) {
            return;
        }
        if (++total == LIMIT) {
            shot(mc, "99_timeout_" + phase);
            finish(mc, "timeout in " + phase);
            return;
        }
        if (mc.getOverlay() != null) {
            return;
        }
        Screen screen = mc.screen;
        if (screen != seen) {
            seen = screen;
            onScreen = 0;
            note("screen " + (screen == null ? "none" : screen.getClass().getName()) + " in " + phase + ", " + java.lang.management.ManagementFactory.getRuntimeMXBean().getUptime() / 1000 + " s after the start");
        } else {
            onScreen++;
        }
        switch (phase) {
            case TITLE -> {
                if (screen instanceof TitleScreen && onScreen == 100) {
                    phase = Phase.CREATE;
                    CreateWorldScreen.openFresh(mc, screen);
                } else if (screen != null && !(screen instanceof TitleScreen)) {
                    popup(mc, screen);
                }
            }
            case CREATE -> {
                if (screen instanceof CreateWorldScreen create) {
                    if (onScreen == 30 && ("stand".equals(ONLY) || ONLY.startsWith("heavy-"))) {
                        // (r99) the stand on one fixed world, so that two runs stand in the same place and compare
                        try {
                            create.getUiState().setSeed(STAND_SEED);
                            note("stand seed " + STAND_SEED);
                        } catch (RuntimeException | LinkageError ex) {
                            note("stand seed not set: " + ex);
                        }
                    }
                    if (onScreen == 60 && !press(screen, Set.of("selectWorld.create"))) {
                        note("no create button");
                    }
                } else if (loading(screen)) {
                    phase = Phase.LOADING;
                } else if (screen == null && mc.level != null) {
                    phase = Phase.PLAY;
                } else if (screen != null) {
                    popup(mc, screen);
                }
            }
            case LOADING -> {
                if (mc.level != null && mc.player != null && screen == null) {
                    phase = Phase.PLAY;
                } else if (screen != null && !loading(screen)) {
                    popup(mc, screen);
                }
            }
            case PLAY -> {
                if (screen != null && screenDriver != null) {
                    // (r71) a scene that works the open screen itself (the ritual menu)
                    driverSaw = true;
                    screenDriver.accept(onScreen);
                    return;
                }
                if (screen != null) {
                    popup(mc, screen);
                    return;
                }
                if (driverSaw && !driverStays) {
                    screenDriver = null;
                    driverSaw = false;
                }
                if (mc.player != null && mc.level != null) {
                    play(mc, ++play);
                }
            }
            default -> {
            }
        }
    }

    /** The duels (052): who fights, from tick 1240, two hundred ticks apart. */
    private static final String[] DUELISTS = {"valeria", "kokuhaku", "elseria", "kingdom_guard"};

    /** (055) What is to be done at a tick of the play (the King's moves' scenes, planned when they begin). */
    static final java.util.TreeMap<Integer, Runnable> PLAN = new java.util.TreeMap<>();

    /** (058) One part only, from the workflow's input: "relics" goes from the stage straight to the relics' scenes. */
    private static final String ONLY = String.valueOf(System.getenv("OROR_LOOK_ONLY")).trim();
    private static final String STAND_SEED = "villagercraft-stand";
    private static int standKindsN;

    /** (059f) A frame waited for: taken as soon as the chunks about the camera have come and been drawn, or at its deadline. */
    private static String pendingShot;
    private static int pendingFrom, pendingDeadline;

    private static void shotWhenDrawn(String name, int from, int deadline) {
        pendingShot = name;
        pendingFrom = from;
        pendingDeadline = deadline;
    }

    /** The chunks within eight of the camera are on this client and the renderer has nothing left to build. */
    private static boolean drawn(Minecraft mc) {
        if (mc.level == null || mc.player == null) {
            return false;
        }
        int cx = mc.player.chunkPosition().x, cz = mc.player.chunkPosition().z;
        int r = Math.min(8, mc.options.renderDistance().get());
        for (int dx = -r; dx <= r; dx += 2) {
            for (int dz = -r; dz <= r; dz += 2) {
                if (!mc.level.getChunkSource().hasChunk(cx + dx, cz + dz)) {
                    return false;
                }
            }
        }
        try {
            Method all = mc.levelRenderer.getClass().getMethod("hasRenderedAllSections");
            return Boolean.TRUE.equals(all.invoke(mc.levelRenderer));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return true;
        }
    }

    private static void play(Minecraft mc, int t) {
        Runnable planned = PLAN.remove(t);
        if (planned != null) {
            planned.run();
        }
        if (pendingShot != null && t >= pendingFrom && (t >= pendingDeadline || t - pendingFrom >= 20 && drawn(mc))) {
            note("frame " + pendingShot + " after " + (t - pendingFrom + 40) + " ticks" + (t >= pendingDeadline ? " (not all drawn)" : ""));
            shot(mc, pendingShot);
            pendingShot = null;
        }
        if (ONLY.startsWith("heavy-") && t >= 3) {
            if (t == 3) {
                Perf.plan(mc, ONLY.substring(6));
            }
            return;
        }
        if (ONLY.equals("stand") && t >= 3) {
            // (r97, the user: "大体のモブが重いし反応しないことがある", "動かない・攻撃してこない", "ガクガク・回転・滑る", "まだかなり
            // 重い") the player as the user plays: on the ground at the spawn at night for six minutes; what each mob about does
            // (comes, strikes, stands, spins), the server's tick time and the vanilla profiler's sections over that window
            standScene(mc, t);
            return;
        }
        if (ONLY.equals("tour") && t >= 3) {
            // (r84, the user: "全体的に動作が変なのと重いのと建物の作りが変なのと旧建物の残骸が道にある") no stage: the world as a
            // player meets it - the summoning chamber, the villages about, the capital - its tick time, entities and frames
            tourScene(mc, t);
            return;
        }
        if (ONLY.equals("metrogames") && t >= 240) {
            // (r119) the games and the trade of the city of play: each table in the middle of a round and its plan, each new counter's window
            if (t == 240) {
                IntegratedServer sv = mc.getSingleplayerServer();
                command(sv, "effect clear @a");
                command(sv, "gamemode creative @a");
                PLAN.put(260, () -> inCity(mc, "jackpot", 4, 99, 720, 180F, 0F));
                String[] window = {"first"};
                driverStays = true;
                screenDriver = n -> {                                   // (a counter's window stands a moment, is looked at and closed)
                    if (n == 14) {
                        shot(mc, "games_window_" + window[0]);
                    } else if (n == 22 && mc.player != null) {
                        mc.player.closeContainer();
                    }
                };
                int at = 900;
                for (String g : new String[] {"roulette", "wheel", "twentyone", "baccarat", "holdem", "sicbo", "craps"}) {
                    PLAN.put(at, () -> sv.execute(() -> command(sv, "execute as @a at @s run oror metro table " + g)));
                    PLAN.put(at + 260, () -> {
                        window[0] = g;
                        sv.execute(() -> command(sv, "execute as @a at @s run oror metro table"));
                    });
                    PLAN.put(at + 320, () -> sv.execute(() -> command(sv, "execute as @a at @s run oror metro table play")));
                    int k = at + 320 + (g.equals("holdem") ? 30 : g.equals("craps") ? 40 : 70);
                    PLAN.put(k, () -> shotWhenDrawn("games_" + g, 0, 0));
                    PLAN.put(k + 10, () -> window[0] = g + "_after");
                    at += 520;
                }
                for (String g : new String[] {"trade", "shares", "pawn", "stall", "prize", "auction", "cup", "keno", "cage", "audit", "card", "suite", "deed"}) {
                    PLAN.put(at, () -> sv.execute(() -> command(sv, "give @a minecraft:diamond_sword")));
                    PLAN.put(at + 5, () -> {
                        window[0] = g + "_first";
                        sv.execute(() -> command(sv, "execute as @a at @s run oror metro counter " + g));
                    });
                    PLAN.put(at + 120, () -> {
                        window[0] = g;
                        sv.execute(() -> command(sv, "execute as @a at @s run oror metro counter " + g));
                    });
                    at += 200;
                }
                PLAN.put(at, () -> finish(mc, "complete (metrogames only)"));
            }
            return;
        }
        if (ONLY.startsWith("metroplay") && t >= 240) {
            // (r121) the new houses of the city of play from within, its counters' windows, and the things in motion: the great machine, the boats, the wells, the bench, a cell, the folk at their places
            if (t == 240) {
                IntegratedServer sv = mc.getSingleplayerServer();
                command(sv, "effect clear @a");
                command(sv, "gamemode creative @a");
                String[] window = {"first"};
                driverStays = true;
                screenDriver = n -> {
                    if (n == 14) {
                        shot(mc, "play_window_" + window[0]);
                    } else if (n == 22 && mc.player != null) {
                        mc.player.closeContainer();
                    }
                };
                int at = 260;
                Object[][] tour = {{"hall_east", 118, 99, 660, 250F, 2F, ""}, {"mart_out", -20, 104, 190, 290F, -12F, ""}, {"mart_in", 46, 99, 226, 270F, -2F, ""}, {"mart_well", 67, 134, 209, 316F, 24F, ""}, {"mire_out", -18, 104, -226, 270F, -16F, ""},
                    {"mire", 50, 111, -211, 246F, 9F, "mire"}, {"screws", -324, 99, 261, 128F, 2F, ""}, {"ice", -60, 108, -180, 129F, 8F, ""}, {"leaps", 43, 100, -288, 270F, -4F, ""}, {"wells", 141, 100, 215, 233F, 10F, ""}, {"terminal", 715, 99, 880, 180F, 0F, ""}, {"watch", -75, 99, 204, 300F, 2F, ""}};
                boolean a = ONLY.endsWith("a") || ONLY.endsWith("play"), b = ONLY.endsWith("b") || ONLY.endsWith("play"), c = ONLY.endsWith("c") || ONLY.endsWith("play");    // (in parts, side by side)
                if (!a) {
                    PLAN.put(at, () -> inCity(mc, "jackpot", 4, 99, 720, 180F, 0F));
                    at += 400;
                }
                for (Object[] v : a ? tour : new Object[0][]) {
                    PLAN.put(at, () -> inCity(mc, "jackpot", (Integer) v[1], (Integer) v[2], (Integer) v[3], (Float) v[4], (Float) v[5]));
                    int from = at + 300;
                    if (v[6].equals("mire")) {
                        PLAN.put(at + 20, () -> sv.execute(() -> command(sv, "execute as @a at @s run oror metro demo mire")));
                    }
                    PLAN.put(from, () -> shotWhenDrawn("play_" + v[0], from, from + 300));
                    PLAN.put(from + 310, () -> note("play_" + v[0] + " fps " + mc.getFps()));
                    at += 640;
                }
                for (String g : b ? new String[] {"roulette", "twentyone", "sicbo"} : new String[0]) {                       // (the folk at the tables, left to themselves)
                    PLAN.put(at, () -> sv.execute(() -> command(sv, "execute as @a at @s run oror metro table " + g)));
                    for (int k = 0; k < 2; k++) {
                        int from = at + 380 + k * 130, n = k;
                        PLAN.put(from, () -> shotWhenDrawn("play_folk_" + g + n, 0, 0));
                    }
                    at += 700;
                }
                for (String g : b ? new String[] {"machine", "coins", "toil", "ice", "well", "jail"} : new String[0]) {
                    PLAN.put(at, () -> sv.execute(() -> command(sv, "execute as @a at @s run oror metro demo " + g)));
                    if (g.equals("machine")) {
                        PLAN.put(at + 130, () -> sv.execute(() -> command(sv, "execute as @a at @s run oror metro demo spin")));
                    }
                    int[] when = g.equals("ice") ? new int[] {120, 300, 700} : g.equals("well") ? new int[] {140, 330} : g.equals("machine") ? new int[] {150, 158, 180} : new int[] {120, 133};
                    for (int k = 0; k < when.length; k++) {
                        int n = k;
                        PLAN.put(at + when[k], () -> shotWhenDrawn("play_do_" + g + n, 0, 0));
                    }
                    at += g.equals("ice") ? 2000 : 500;
                }
                for (String g : !c ? new String[0] : new String[] {"cage", "mart", "mire", "toil", "stone", "dealer", "kettle", "green", "watch", "ice", "leap", "well", "suits", "rich", "lounge", "race", "draw", "prize"}) {
                    PLAN.put(at, () -> sv.execute(() -> command(sv, "execute as @a at @s run oror metro counter " + g)));
                    PLAN.put(at + 100, () -> {
                        window[0] = g;
                        sv.execute(() -> command(sv, "execute as @a at @s run oror metro counter " + g));
                    });
                    at += 160;
                }
                for (String g : c ? new String[] {"martfloor", "martpage", "stone2", "suits2"} : new String[0]) {
                    PLAN.put(at, () -> {
                        window[0] = g;
                        sv.execute(() -> command(sv, "execute as @a at @s run oror metro demo " + g));
                    });
                    at += 120;
                }
                PLAN.put(at, () -> finish(mc, "complete (metroplay only)"));
            }
            return;
        }
        if (ONLY.equals("metrofps") && t >= 240) {
            // (r118) what the far city costs in frames: at four places, with it and without it, twice
            if (t == 240) {
                command(mc.getSingleplayerServer(), "effect clear @a");
                int at = 260;
                at = frames(mc, at, 4);
                PLAN.put(at, () -> finish(mc, "complete (metrofps only)"));
            }
            return;
        }
        if ((ONLY.equals("metro") || ONLY.equals("metrofar") || ONLY.equals("metronew")) && t >= 240) {
            // (r118) the three great cities as a player meets them, and the eight who rule them
            if (t == 240) {
                command(mc.getSingleplayerServer(), "effect clear @a");
                int at = 260;
                Object[][] tour = {
                    {"purgatory", "a_arrival", 9, 164, 1100, 176F, -10F},
                    {"purgatory", "b_gold_square", 168, 214, 668, 142F, 14F},
                    {"purgatory", "c_street", -240, 186, 640, 60F, 4F},
                    {"purgatory", "d_palace", 60, 262, 420, 168F, 2F},
                    {"purgatory", "e_court", 30, 220, 70, 160F, -6F},
                    {"purgatory", "f_crucibles", 396, 190, -285, 180F, -8F},
                    {"terminus", "a_arrival", 10, 99, 1052, 176F, -8F},
                    {"terminus", "b_avenue", -6, 103, 690, 178F, -6F},
                    {"terminus", "c_canal", 70, 128, 800, 140F, 16F},
                    {"terminus", "d_lily", 90, 150, 330, 166F, -22F},
                    {"terminus", "e_kings_floor", 0, 426, 96, 180F, -8F},
                    {"terminus", "f_academy", -250, 106, -492, 180F, -12F},
                    {"jackpot", "a_welcome", 6, 124, 1128, 176F, -6F},
                    {"jackpot", "b_strip", 22, 102, 760, 166F, -4F},
                    {"jackpot", "c_lake", -22, 112, 505, 140F, 2F},
                    {"jackpot", "d_storey", 30, 184, 36, 140F, 6F},
                    {"jackpot", "e_old_street", 4, 99, -890, 180F, -8F},
                    {"jackpot", "f_tower", 40, 99, 220, 170F, -34F},
                    {"jackpot", "g_wheel", 120, 130, 150, 215F, -14F},
                    {"jackpot", "h_casino", 118, 99, 660, 250F, 0F},
                    {"jackpot", "i_homes", -840, 140, 560, 235F, 16F},
                    {"jackpot", "j_above", -60, 260, 560, 190F, 28F},
                    {"jackpot", "k_wheel_below", -100, -46, 196, 150F, -4F},
                    {"jackpot", "l_crown", 44, 734, 44, 136F, 4F},
                    {"jackpot", "m_draw", 4, 106, 192, 176F, -22F},
                    {"jackpot", "n_garden", -280, 100, 449, 178F, -6F},
                    {"jackpot", "o_canal", 126, 101, -470, 249F, -4F}};
                if (ONLY.equals("metronew")) {                          // (what was made last)
                    tour = new Object[][] {
                        {"jackpot", "table", 113, 98, 713, 180F, 24F},
                        {"jackpot", "u4_maze", 34, 3, 32, 300F, 6F},
                        {"jackpot", "u8_halt", 30, 7, -33, 260F, 2F}};
                    int[] pit = pit();                                  // (the floors below: given from the pit's middle, by the floor)
                    for (Object[] v : tour) {
                        if (((String) v[1]).matches("u[1-8]_.*") && pit != null) {
                            v[3] = pit[1] - 11 - 10 * (Integer) v[3];
                            v[2] = pit[0] + (Integer) v[2];
                            v[4] = pit[2] + (Integer) v[4];
                        }
                    }
                }
                if (ONLY.equals("metrofar")) {                          // (the skylines, and what they cost)
                    tour = new Object[][] {
                        {"jackpot", "far_a_south", 0, 190, 1290, 180F, 4F},
                        {"jackpot", "far_b_strip", 4, 102, 720, 180F, -10F},
                        {"jackpot", "far_c_air", -520, 430, 930, 208F, 14F},
                        {"jackpot", "far_d_lake", -24, 112, 556, 145F, -8F},
                        {"jackpot", "far_e_homes", -780, 128, 300, 250F, -6F},
                        {"jackpot", "far_f_tower_top", 60, 700, 60, 320F, 34F},
                        {"jackpot", "table", 113, 98, 713, 180F, 24F},
                        {"jackpot", "train", 330, 112, 470, 290F, -2F},
                        {"purgatory", "far_a_gate", 0, 230, 1130, 180F, 0F},
                        {"purgatory", "far_b_air", 520, 480, 860, 148F, 16F},
                        {"terminus", "far_a_south", 130, 260, 1290, 174F, 0F},
                        {"terminus", "far_b_street", 0, 110, 900, 180F, -10F}};
                }
                for (Object[] v : tour) {
                    String name = "metro_" + v[0] + "_" + v[1];
                    if (v[1].equals("table")) {                         // (a hand of twenty-one laid out before the picture is taken)
                        PLAN.put(at + 396, () -> mc.getSingleplayerServer().execute(() -> command(mc.getSingleplayerServer(), "give @a minecraft:gold_ingot 16")));
                        PLAN.put(at + 404, () -> mc.getSingleplayerServer().execute(() -> command(mc.getSingleplayerServer(), "execute as @a at @s run oror metro table")));
                    }
                    PLAN.put(at, () -> inCity(mc, (String) v[0], (Integer) v[2], (Integer) v[3], (Integer) v[4], (Float) v[5], (Float) v[6]));
                    int from = at + (v[1].equals("table") ? 430 : 70), deadline = at + 700;
                    PLAN.put(from, () -> shotWhenDrawn(name, from, deadline));
                    PLAN.put(at + 715, () -> note(name + " fps " + mc.getFps()));
                    at += 720;
                }
                Object[][] eight = !ONLY.equals("metro") ? new Object[0][] : new Object[][] {
                    {"terminus", "end_mage", -250, 97, -540},
                    {"terminus", "end_general", 562, 97, -90},
                    {"terminus", "end_king", 0, 421, 40},
                    {"purgatory", "hell_mage", 396, 0, -290},
                    {"purgatory", "hell_general", -470, 0, -280},
                    {"purgatory", "hell_king", 0, 211, 30},
                    {"jackpot", "luck_king", 0, 727, 30},
                    {"jackpot", "luck_mad", -132, -61, 190}};
                for (Object[] v : eight) {
                    int x = (Integer) v[2], z = (Integer) v[4], y0 = (Integer) v[3];
                    int y = y0 != 0 ? y0 : 185;
                    PLAN.put(at, () -> inCity(mc, (String) v[0], x, y + 2, z + 6, 180F, 4F));
                    PLAN.put(at + 60, () -> command(mc.getSingleplayerServer(), "execute in oror_supreme_bosses:" + v[0] + " run summon oror_supreme_bosses:" + v[1] + " " + x + " " + y + " " + z + " {NoAI:1b,Rotation:[0f,0f]}"));
                    int from = at + 110, deadline = at + 420;
                    PLAN.put(from, () -> shotWhenDrawn("metro_who_" + v[1], from, deadline));
                    PLAN.put(at + 520, () -> command(mc.getSingleplayerServer(), "kill @e[type=oror_supreme_bosses:" + v[1] + "]"));
                    at += 530;
                }
                int end = at + 20;
                PLAN.put(end, () -> finish(mc, "complete (metro only)"));
                note("metro only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("royal") && t >= 240) {
            // (r114) the capital as rebuilt: the palace over its new wall, its gate, its court, the cathedral, the streets, the hall of the throne
            if (t == 240) {
                int at = 260;
                Object[][] tour = {
                    {"r01_capital_south", 60, 125, 235, 160F, 22F}, {"r02_capital_gate_s", 6, 72, 158, 178F, -6F}, {"r03_capital_gate_low", -13, 72, 160, -165F, -12F},
                    {"r04_capital_ward", -60, 78, 102, 90F, 14F}, {"r05_capital_court", 0, 88, 94, 180F, -2F}, {"r06_capital_garden", 78, 92, 70, 160F, 24F},
                    {"r07_capital_north", -70, 130, -190, -20F, 24F}, {"r08_capital_wall_walk", 60, 85, 123, 90F, 12F}, {"r09_capital_casemate", 30, 68, 108, 0F, 4F},
                    {"r10_capital_throne", 0, 81, -15, 180F, 8F}, {"r11_capital_hall", 0, 80, 38, 180F, 6F}, {"r12_capital_cathedral", -150, 80, -8, 23F, -8F},
                    {"r13_capital_street_s", 14, 70, 215, 175F, -4F}, {"r14_capital_street_e", 190, 70, 12, 92F, -4F}, {"r15_capital_roofs_w", -230, 115, 120, -120F, 22F}, {"r16_capital_top", 0, 260, 60, 180F, 70F},
                    {"r17_capital_camp_w", -290, 76, -200, 180F, 12F}, {"r18_capital_camp_n", 150, 84, -292, 90F, 18F}, {"r19_capital_avenue_w", -270, 72, 0, -90F, 2F}, {"r20_capital_camp_s", 240, 92, 290, 90F, 18F}};
                for (Object[] v : tour) {
                    int dx = (Integer) v[1], y = (Integer) v[2], dz = (Integer) v[3];
                    float yaw = (Float) v[4], pitch = (Float) v[5];
                    String name = (String) v[0];
                    PLAN.put(at, () -> atCapital(mc, dx, y - 65, dz, yaw, pitch));
                    int from = at + 80, deadline = at + 560;
                    PLAN.put(from, () -> shotWhenDrawn(name, from, deadline));
                    at += 580;
                }
                int end = at + 20;
                PLAN.put(end, () -> finish(mc, "complete (royal only)"));
                note("royal only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("palace") && t >= 240) {
            // (059) the rebuilt palace: its stairs from the town, the audience hall and the throne with the court, the
            // rooms and floors over it (template coordinates less the ground: the capital's centre is at y 65)
            if (t == 240) {
                PLAN.put(250, () -> throne(mc));
                int at = 2050;
                // (059c) the user: "the palace and the walls are missing in places", "a wall stops partway", "the turrets
                // outside the wall are odd", "the roads are odd", "very heavy": the walls' gates and corners, a few turrets of
                // each kind and the roads from above, each spot checked against the template (and for chunks the capital
                // was never built in), the server's tick time and the entities about it
                Object[][] audit = {
                    {"c01_capital_outer_wall_gate_n", 0, 105, -510, 180.0F, 31.4F}, {"c02_capital_outer_wall_gate_e", 510, 105, 0, -90.0F, 31.4F},
                    {"c03_capital_outer_wall_gate_s", 0, 105, 510, 0.0F, 31.4F}, {"c04_capital_outer_wall_gate_w", -510, 105, 0, 90.0F, 31.4F},
                    // (059f) the corners looked away from the capital (their frames bare sky): now back at the wall's corner
                    {"c05_capital_outer_wall_corner_ne", 510, 111, -510, 45.0F, 26.7F},
                    {"c06_capital_outer_wall_corner_sw", -510, 111, 510, -135.0F, 26.7F},
                    {"c07_capital_third_wall_gate_n", 0, 99, -412, 180.0F, 27.0F}, {"c08_capital_third_wall_gate_e", 412, 99, 0, -90.0F, 27.0F},
                    {"c09_capital_third_wall_gate_s", 0, 99, 412, 0.0F, 27.0F}, {"c10_capital_third_wall_gate_w", -412, 99, 0, 90.0F, 27.0F},
                    {"c11_capital_third_wall_corner_ne", 412, 105, -412, -135.0F, 23.3F},
                    {"c12_capital_third_wall_corner_sw", -412, 105, 412, 45.0F, 23.3F},
                    {"c13_capital_second_wall_gate_n", 0, 95, -242, 180.0F, 23.9F}, {"c14_capital_second_wall_gate_s", 0, 95, 242, 0.0F, 23.9F},
                    {"c15_capital_inner_wall_gate_n", 0, 91, -54, 180.0F, 20.6F}, {"c16_capital_inner_wall_gate_s", 0, 91, 54, 0.0F, 20.6F},
                    // (059d) the wall batteries on the outer wall's walk, the redoubts' guns on their decks, a
                    // redoubt's way in and its room's stair
                    // (059e) the batteries at the walk's edge behind their embrasures; a casemate's gun at its port; the
                    // ground a battery's gun sees over the wall
                    {"c17_capital_turret_battery_w", -465, 109, -38, 90.0F, 25.0F}, {"c18_capital_turret_battery_n", 323, 109, -465, 180.0F, 25.0F},
                    {"c19_capital_turret_battery_s", 305, 109, 465, 0.0F, 25.0F}, {"c33_capital_battery_gun_view_w", -478, 104, -38, 90.0F, 30.0F}, {"c20_capital_turret_redoubt_w", -513, 85, -100, 90.0F, 37.0F},
                    {"c21_capital_turret_redoubt_e", 513, 85, 100, -90.0F, 37.0F},
                    {"c31_capital_redoubt_door_w", -506, 68, -100, 90.0F, 4.0F}, {"c32_capital_redoubt_room_w", -525, 66, -101, 90.0F, 12.0F}, {"c22_capital_turret_aa_w", -405, 77, -42, 95.7F, 32.1F},
                    {"c23_capital_turret_aa_ne", 373, 77, -185, -116.6F, 32.1F}, {"c24_capital_turret_crossfire_w", -601, 78, -23, 92.9F, 32.2F},
                    {"c25_capital_turret_crossfire_e", 601, 78, 23, -87.1F, 32.2F}, {"c26_capital_turret_casemate_w", -112, 70, -28, 90.0F, 8.0F},
                    {"c27_capital_roads_nw", -200, 175, -200, 180.0F, 80.0F}, {"c28_capital_roads_e", 380, 175, 0, 180.0F, 80.0F},
                    {"c29_capital_roads_s", 0, 175, 380, 180.0F, 80.0F}, {"c30_capital_roads_ne", 300, 175, -300, 180.0F, 80.0F},
                    // (059f) the outer gate's casemate gun taken up onto the walk (its port at the gate tower closed), an
                    // anti-aircraft gun's stone pad in what was a carrot field, a battery's opened parapet from outside
                    {"c34_capital_gate_battery_n", -29, 109, -463, 180.0F, 25.0F}, {"c35_capital_gate_outside_n", -29, 80, -520, 0.0F, 12.0F},
                    {"c36_capital_aa_pad_field", -166, 82, -333, 180.0F, 48.0F}, {"c37_capital_battery_outside_w", -505, 108, -38, -90.0F, 8.0F},
                    // (r88) roofs that showed the sky in stripes (rows of blocks touching only at an edge), closed: the
                    // north-west corner fortress's and a hall's by the east third wall, from above and from under the eaves
                    {"c38_capital_fortress_roof_nw", -405, 150, -405, 135.0F, 32.0F}, {"c39_capital_hall_roof_e", 398, 122, -336, -135.0F, 28.0F},
                    {"c40_capital_hall_eaves_e", 404, 92, -350, -135.0F, -20.0F},
                    // (r89) the gable ends walled up: the east hall's end from outside, a double-roofed house's front, an
                    // outer gate's hall from its end (its eaves slit closed)
                    {"c41_capital_hall_gable_e", 416, 84, -334, 180.0F, -12.0F}, {"c42_capital_house_gables_w", -412, 82, -160, 0.0F, -8.0F},
                    {"c43_capital_outer_hall_n", 32, 84, -570, 90.0F, -6.0F},
                    {"c44_capital_camp_tents_e", 574, 75, 233, 90.0F, 18.0F}, {"c45_capital_camp_tents_top", 568, 84, 218, 35.0F, 38.0F},
                    {"c46_capital_moat_awning", 65, 70, -118, 180.0F, 4.0F}, {"c47_capital_wall_battery_e", 470, 112, 290, -90.0F, 25.0F}};
                for (Object[] v : audit) {
                    int dx = (Integer) v[1], y = (Integer) v[2], dz = (Integer) v[3];
                    float yaw = (Float) v[4], pitch = (Float) v[5];
                    String name = (String) v[0];
                    PLAN.put(at, () -> atCapital(mc, dx, y - 65, dz, yaw, pitch));
                    // (059f) the frame once the spot is drawn (up to 24 seconds): after jumps of 500 blocks most of the
                    // walls' frames of 059e were bare sky, taken eight seconds after the jump with nothing drawn yet
                    int from = at + 40, deadline = at + 480;
                    PLAN.put(from, () -> shotWhenDrawn(name, from, deadline));
                    PLAN.put(at + 485, () -> audit(mc, name));
                    at += 500;
                }
                Object[][] tour = {
                    {"80_palace_hall", 0, 80, 38, 180F, 6F}, {"81_palace_throne", 0, 81, -15, 180F, 8F},
                    {"82_palace_throne_close", 0, 80, -21, 180F, 4F}, {"83_palace_south_stair", 0, 70, 114, 180F, -4F},
                    {"84_palace_front", 0, 78, 70, 180F, -2F}, {"85_palace_corner_stair", -32, 75, 32, 0F, -14F},
                    {"86_palace_library", -24, 77, -12, 135F, 10F}, {"87_palace_war_room", 24, 77, -12, 225F, 10F},
                    {"88_palace_treasury", -2, 77, -33, 120F, 12F}, {"89_palace_chapel", 0, 102, -18, 180F, 6F},
                    {"90_palace_bedchamber", 0, 112, -20, 180F, 10F}, {"91_palace_ballroom", 0, 124, 34, 180F, 8F},
                    // (059c) the north stair from the gate's mouth, from its side and from above; the guard hall's
                    // new door; the south stair from the terrace down through its gate
                    {"92_palace_north_stair", 0, 70, -106, 0F, -8F}, {"70_palace_north_stair_side", -24, 73, -96, -88F, 10F},
                    {"71_palace_north_stair_above", 0, 84, -106, 0F, 38F}, {"72_palace_guard_hall_door", -20, 66, -82, -90F, -4F},
                    {"73_palace_south_stair_down", 0, 78, 72, 0F, 28F},
                    // (059b) the gallery with its stair's balustrade, the top floor under its new roof, the corner
                    // towers' way in and their stair turrets, the roof from outside, the east hall's stair
                    {"93_palace_gallery", 19, 77, 16, 180F, 8F}, {"94_palace_ballroom_west", -26, 121, 0, 90F, -25F},
                    {"95_palace_tower_passage", -40, 85, -40, 90F, 5F}, {"96_palace_tower_stair", -47, 88, -47, 180F, -32F},
                    {"97_palace_tower_top", -42, 141, -50, 90F, 25F}, {"98_palace_roof_west", -95, 178, 6, -90F, 22F}};
                for (Object[] v : tour) {
                    int dx = (Integer) v[1], y = (Integer) v[2], dz = (Integer) v[3];
                    float yaw = (Float) v[4], pitch = (Float) v[5];
                    String name = (String) v[0];
                    PLAN.put(at, () -> atCapital(mc, dx, y - 65, dz, yaw, pitch));
                    // (059c) eight seconds for the chunks about a new spot to come and be drawn: three seconds after a
                    // jump of 150 blocks the north stair's chunks were not drawn yet and the spectator saw through them
                    // (shot 92 of 059b looked as if the stair stood over a hollow); (059f) as long as they take, up to 16
                    int from = at + 60, deadline = at + 320;
                    PLAN.put(from, () -> shotWhenDrawn(name, from, deadline));
                    at += 330;
                }
                // (059) the king's AT field struck (on this client only: nobody is hurt), the white cell, then the ring
                PLAN.put(at, () -> atCapital(mc, 0, 80 - 65, -21, 180F, 4F));
                PLAN.put(at + 150, () -> fieldHit(mc));
                PLAN.put(at + 152, () -> shot(mc, "99_palace_at_field_struck"));
                PLAN.put(at + 160, () -> shot(mc, "79_palace_at_field_ring"));
                at += 170;
                PLAN.put(at, () -> king(mc));
                PLAN.put(at + 5, () -> audit(mc, "throne"));
                at += 20;
                // (059c) "the mobs crash the game": every kind of OROR mob, seven at a time on the stage, set on armed
                // vindicators and zombies with their AI on, the camera on them; what errs or crashes is in the log
                List<String> kinds = mobKinds();
                note("mob sweep: " + kinds.size() + " kinds " + kinds);
                for (int b = 0; b * 7 < kinds.size(); b++) {
                    List<String> batch = kinds.subList(b * 7, Math.min(kinds.size(), b * 7 + 7));
                    int nb = b + 1;
                    PLAN.put(at, () -> mobBatch(mc, batch));
                    PLAN.put(at + 4, () -> view(mc, 0, 5, -6, 0F, 24F));
                    for (int k = 20; k <= 300; k += 20) {
                        PLAN.put(at + k, () -> setOn(mc));
                    }
                    PLAN.put(at + 150, () -> shot(mc, String.format(java.util.Locale.ROOT, "m%02d_mobs_a", nb)));
                    PLAN.put(at + 290, () -> shot(mc, String.format(java.util.Locale.ROOT, "m%02d_mobs_b", nb)));
                    PLAN.put(at + 300, () -> audit(mc, "mobs " + nb));
                    at += 320;
                }
                PLAN.put(at, () -> clearMobs(mc));
                PLAN.put(at + 10, () -> finish(mc, "complete (palace only)"));
                note("palace only: planned to tick " + (at + 10));
            }
            return;
        }
        if (ONLY.equals("duel") && t >= 240) {
            // (059e) the user's Duel Dominion: its items in the hotbar, the grimoire opened as a book (its cover swinging
            // open, a page turned, an entry chosen) and the reader's pose seen from the front
            duelScene(mc, t);
            return;
        }
        if (ONLY.equals("motion") && t >= 240) {
            // (r65, the user: "現物と見比べると若干の違和感が多いし見比べて") Epic Fight's own animation on its own body beside
            // the same animation on OROR's block models (EfMotion), started on the same tick, seen front and side
            motionScene(mc, t);
            return;
        }
        if (ONLY.equals("guard") && t >= 240) {
            // (059e) the user: "すべてのモブがパリイを使えるように きちんとモーションを": ten kinds of mob in two rows of five,
            // each of a guard's moments (raised, parry, block, broken, parried) shown on all of them at once
            guardScene(mc, t);
            return;
        }
        if (ONLY.equals("r113") && t >= 240) {
            // (r113) the court in relief, the people of the realm and a talk with them, films, every domain from within
            if (t == 240) {
                int end = r113Scenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (r113 only)"));
                note("r113 only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("cues") && t >= 240) {
            // (r113) the great techniques as the player sees them: the glint, the name and its bar, the opening; then the people
            // at their places in the capital
            if (t == 240) {
                int end = cueScenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (cues only)"));
                note("cues only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("purge") && t >= 240) {
            // (r113) the villagers' raid: a camp of raiders and the kingdom's army come down on it
            if (t == 240) {
                int end = purgeScenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (purge only)"));
                note("purge only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("castles") && t >= 240) {
            // (r113) the castle of each country with some of its houses before it, and the king's own guards with their guns
            if (t == 240) {
                int end = castleScenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (castles only)"));
                note("castles only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("rooms") && t >= 240) {
            // (r114) inside the houses and castles: rooms.txt says which building, and where one stands in it and looks
            if (t == 240) {
                int end = roomScenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (rooms only)"));
                note("rooms only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("portraits") && t >= 240) {
            // (r94, the user: "デザイン少し変じゃない" - the gods' bodies, faces and weapons) every god alone and still, from the
            // front, its right front and behind, to set beside its design sheet
            if (t == 240) {
                int end = portraitScenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (portraits only)"));
                note("portraits only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.startsWith("god_") && t >= 240) {
            // (r94, the user: "刀持ってきちんと動く？") one god: still from the front and side, then its techniques, each
            // readied, at its blow and after, with what it holds
            if (t == 240) {
                String key = ONLY.substring(4);
                int end = portraitOne(mc, 260, key);
                end = wazaScenes(mc, end, wazaOf(key), "w");
                int fin = end;
                PLAN.put(fin, () -> finish(mc, "complete (" + ONLY + ")"));
                note(ONLY + ": planned to tick " + fin);
            }
            return;
        }
        if (ONLY.equals("mobs2") && t >= 240) {
            // (r94) the creatures chosen from the catalog as references for the gods, close up: front, side and back
            if (t == 240) {
                int end = mobCloseups(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (mobs2 only)"));
                note("mobs2 only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("mobs") && t >= 240) {
            // (r94, the user: "装備以外もモブのデザインや作りこみも参考に") every modded creature in the pack, alone, from the
            // front-left and from behind
            if (t == 240) {
                int end = mobCatalog(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (mobs only)"));
                note("mobs only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("outfits") && t >= 240) {
            // (r94, the user: "装備とか残ったやつがナイトフォールクラフトにいっぱいあるんだから そういうの参考に", "凝ってるから")
            // every modded armour set in the pack, worn by armour stands five at a time, from the front and behind
            if (t == 240) {
                int end = outfitScenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (outfits only)"));
                note("outfits only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("gods") && t >= 240) {
            // (r93) every god's strongest technique, caught readied, at its blow and later
            if (t == 240) {
                int end = wazaScenes(mc, 260, godsWaza(), "g");
                PLAN.put(end, () -> finish(mc, "complete (gods only)"));
                note("gods only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("motions") && t >= 240) {
            if (t == 240) {
                int end = motionScenes(mc, 260);
                PLAN.put(end, () -> finish(mc, "complete (motions only)"));
                note("motions only: planned to tick " + end);
            }
            return;
        }
        if (ONLY.equals("relics") && t >= 240) {
            // the stage stands and the player has joined (ticks 2 to 200): the capital's tour and the rest are left out
            if (t == 240) {
                int end = relicScenes(mc, ultScenes(mc, 260));
                PLAN.put(end, () -> finish(mc, "complete (relics only)"));
                note("relics only: planned to tick " + end);
            }
            return;
        }
        // (052) each duel: the character and an armed vindicator set on each other (and healed) every half second, the
        // camera five blocks off, twenty-four frames six ticks apart from the fortieth tick
        for (int d = 0; d < DUELISTS.length; d++) {
            int k = t - (1240 + d * 200);
            if (k == 0) {
                duel(mc, DUELISTS[d]);
            } else if (k == 2) {
                view(mc, 0, 1.4, 1.2, 0F, 14F);
            }
            if (k >= 6 && k <= 190 && k % 10 == 6) {
                engage(mc);
            }
            if (k >= 40 && (k - 40) % 6 == 0 && (k - 40) / 6 < 24) {
                shot(mc, String.format(java.util.Locale.ROOT, "19c_%s_%02d", DUELISTS[d], (k - 40) / 6));
            }
        }
        switch (t) {
            case 2 -> {
                IntegratedServer server = mc.getSingleplayerServer();
                String name = mc.player.getGameProfile().getName();
                if (server != null) {
                    server.execute(() -> {
                        command(server, "gamemode creative " + name);
                        command(server, "effect give " + name + " minecraft:resistance infinite 4 true");
                    });
                }
            }
            case 30 -> {
                // (051) the starter kit given on first joining: what the player holds and wears
                StringBuilder inv = new StringBuilder();
                for (int i = 0; i < mc.player.getInventory().getContainerSize(); i++) {
                    net.minecraft.world.item.ItemStack st = mc.player.getInventory().getItem(i);
                    if (!st.isEmpty()) {
                        inv.append(' ').append(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(st.getItem())).append('x').append(st.getCount());
                    }
                }
                note("inventory after joining:" + inv);
            }
            case 40 -> stage(mc);
            case 200 -> {
                mc.options.hideGui = true;
                renderers(mc);
                view(mc, 0, 0, 0, 0F, 8F);
            }
            case 260 -> shot(mc, "10_royals");
            case 270 -> swing(mc, 0);
            case 273 -> shot(mc, "11_royals_swing");
            // (r65) Epic Fight's combo on OROR's own models: the same swing further on, then the combo's second blow
            case 278 -> shot(mc, "11b_royals_swing_mid");
            case 284 -> shot(mc, "11c_royals_swing_late");
            case 288 -> swing(mc, 0);
            case 294 -> shot(mc, "11d_royals_combo2");
            case 300 -> view(mc, 0, 0, 10, 0F, 8F);
            case 360 -> shot(mc, "12_villagers");
            case 370 -> swing(mc, 10);
            case 373 -> shot(mc, "13_villagers_swing");
            case 380 -> swing(mc, 10);
            case 382 -> shot(mc, "13b_villagers_swing_early");
            case 388 -> shot(mc, "13c_villagers_combo2_mid");
            case 400 -> view(mc, -7, 0, 3, 0F, 4F);
            case 460 -> shot(mc, "14_king_close");
            case 470 -> view(mc, -5, 0, 3, 0F, 4F);
            case 530 -> shot(mc, "15_general_close");
            case 540 -> view(mc, -3, 0, 3, 0F, 4F);
            case 600 -> shot(mc, "16_imperial_close");
            case 610 -> view(mc, -5, 0, 10, 180F, 4F);
            case 670 -> shot(mc, "17_royals_back");
            case 680 -> view(mc, 3, 0, 13, 0F, 4F);
            case 740 -> shot(mc, "18_trader_close");
            case 742 -> arms(mc);
            case 744 -> view(mc, 0, 0, 0, 0F, 8F);
            case 860 -> shot(mc, "19_arms");
            case 862 -> creatures(mc);
            case 864 -> view(mc, 0, 0, -3, 0F, 4F);
            case 980 -> shot(mc, "19b_creatures");
            // (052) the redrawn gear: in a row, worn and held by an armour stand, then at work and recharging
            case 990 -> gear(mc);
            case 992 -> view(mc, 0, 1.6, -1.5, 0F, 2F);
            case 1100 -> shot(mc, "32_gear");
            case 1102 -> view(mc, 3.6, 0.9, 0.6, 0F, 6F);
            case 1140 -> shot(mc, "33_gear_worn");
            case 1142 -> gearAtWork(mc);
            case 1144 -> view(mc, 0, 1.6, -1.5, 0F, 2F);
            case 1152 -> shot(mc, "34_gear_at_work");
            case 1202 -> shot(mc, "35_gear_recharging");
            // (052) the gear worn (Curios): from in front and behind (third person), and the talon on the bare hand;
            // between the gear's row and the duels (from 1240), the camera back in first person before they start
            case 1204 -> wornGear(mc, true);
            case 1206 -> {
                view(mc, 0, 0, 2, 180F, 6F);
                mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
            }
            case 1216 -> shot(mc, "36_gear_worn_front");
            case 1218 -> mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            case 1226 -> shot(mc, "37_gear_worn_back");
            case 1228 -> {
                // the hand is drawn in first person only with the GUI shown (F1 hides it too)
                mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
                mc.options.hideGui = false;
                view(mc, 0, 0, 2, 180F, 20F);
            }
            case 1234 -> shot(mc, "38_gear_worn_hand");
            case 1236 -> {
                wornGear(mc, false);
                mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
                mc.options.hideGui = true;
            }
            case 2050 -> throne(mc);
            case 3850 -> shot(mc, "20_throne_room");
            case 3890 -> king(mc);
            case 5690 -> shot(mc, "21_throne_room_later");
            case 5710 -> {
                king(mc);
                overCapital(mc, 0, 0, 150);
            }
            case 7490 -> shot(mc, "22_capital_aerial");
            case 7500 -> overCapital(mc, -265, -239, 40);
            case 9090 -> shot(mc, "23_helipad");
            case 9100 -> overCapital(mc, -250, -377, 45);
            case 10690 -> shot(mc, "24_airbase");
            // 048: the posts' supply, a helipad's power plant and depot, and a hangar's bays with theirs
            case 10700 -> atCapital(mc, -265, 10, -250, 0F, 48F);
            case 12290 -> shot(mc, "25_helipad_supply");
            // 049: the west road's hangar, from the road in front of its apron
            case 12300 -> atCapital(mc, -405, 5, -4, 180F, 14F);
            case 13890 -> shot(mc, "26_hangar_supply");
            // the palace's roofs from the south-east, high up (the two light wells roofed over in 048)
            case 13900 -> atCapital(mc, 70, 115, 110, 150F, 32F);
            case 15490 -> shot(mc, "27_palace_roofs");
            // 049: the second runway along the east band of the farm belt, from above
            case 15500 -> overCapital(mc, 361, -278, 70);
            case 17090 -> shot(mc, "28_airbase_east");
            // a high road's fountain with its new rim (its water ran out over the street), looking north from the road
            case 17100 -> atCapital(mc, 0, 7, -204, 180F, 28F);
            case 18690 -> shot(mc, "29_road_fountain");
            // the sheep ranch's barn (its gables were open) and the east fortress's hall (its roof hung over its walls)
            case 18700 -> atCapital(mc, 383, 22, -213, -135F, 30F);
            case 20290 -> shot(mc, "30_ranch_barn");
            case 20300 -> atCapital(mc, 505, 40, 55, -135F, 30F);
            case 21890 -> shot(mc, "31_fortress_east");
            // (054) the villager king's four forms on the stage: the regal king, the hero, the broken one near death
            // (every stage of his ruin), Baal Zebul with his divine clubs and with the fly lord's scythe; close up, and
            // the god from behind; then his three returns from death as films, with the screen's part shown
            case 21900 -> view(mc, 0, 3, -12, 0F, 8F);
            case 21960 -> kingForms(mc);
            case 22060 -> shot(mc, "40_king_forms");
            case 22070 -> view(mc, -15, 1.2, 3.5, 0F, 4F);
            case 22110 -> shot(mc, "41_king_regal");
            case 22120 -> view(mc, -9, 1.8, 2.5, 0F, 6F);
            case 22160 -> shot(mc, "42_king_hero");
            case 22170 -> view(mc, -3, 2.0, 2.0, 0F, 6F);
            case 22210 -> shot(mc, "43_king_broken_55");
            case 22215 -> view(mc, 3, 2.0, 2.0, 0F, 6F);
            case 22240 -> shot(mc, "43b_king_broken_15");
            case 22245 -> view(mc, 9, 3.0, 0.5, 0F, 8F);
            case 22275 -> shot(mc, "44_king_divine_spear");
            case 22280 -> view(mc, 15, 3.0, 0.5, 0F, 8F);
            case 22310 -> shot(mc, "45_king_divine_bow");
            case 22320 -> view(mc, 9, 3.0, 19.5, 180F, 8F);
            case 22360 -> shot(mc, "46_king_divine_back");
            case 22370 -> kingFilm(mc, 1);
            case 22400 -> shot(mc, "47_film_hero_kneel");
            case 22420 -> shot(mc, "48_film_hero_pillar");
            case 22457 -> shot(mc, "49_film_hero_flash");
            case 22480 -> kingFilm(mc, 2);
            case 22510 -> shot(mc, "50_film_glitch_a");
            case 22550 -> shot(mc, "51_film_glitch_b");
            case 22610 -> kingFilm(mc, 3);
            case 22650 -> shot(mc, "52_film_divine_peel");
            case 22690 -> shot(mc, "53_film_divine_rise");
            case 22725 -> shot(mc, "54_film_divine_name");
            case 22745 -> shot(mc, "55_film_divine_climax");
            // (055) close up, how he holds each arm; then each of his seventy moves caught at its windup and at its
            // blow, one form and stance at a time; then the veil of flies over the field
            case 22800 -> kingMoves(mc, 22810);
            default -> {
            }
        }
    }

    /** (054) Five villager kings in a row on the stage, z + 10, each set to a form through OROR's own code. */
    private static void kingForms(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        mc.options.hideGui = true;
        server.execute(() -> {
            command(server, "kill @e[tag=oror_look]");
            // the throne king, the hero, the broken one at 55% and at 15% of his life (falling apart), Baal Zebul with
            // the spear and with the bow (the holding poses)
            double[] xs = {-15, -9, -3, 3, 9, 15};
            for (int i = 0; i < xs.length; i++) {
                command(server, String.format(java.util.Locale.ROOT,
                    "summon oror_supreme_bosses:villager_king %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\",\"oror_king_%d\"]}",
                    sx + xs[i], (int) sy, sz + 10, i));
            }
            ServerLevel level = server.overworld();
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 20, sy - 3, sz, sx + 20, sy + 12, sz + 20),
                x -> x.getTags().stream().anyMatch(t -> t.startsWith("oror_king_")))) {
                int i = e.getTags().stream().filter(t -> t.startsWith("oror_king_")).mapToInt(t -> Integer.parseInt(t.substring(10))).findFirst().orElse(0);
                int[] phase = {0, 1, 2, 2, 3, 3}, stance = {0, 0, 0, 0, 4, 5};
                float[] life = {1F, 1F, 0.55F, 0.15F, 1F, 1F};
                setForm(level, e, phase[Math.min(5, i)], stance[Math.min(5, i)], life[Math.min(5, i)], false);
            }
        });
    }

    /**
     * (055) The King's moves, form by form: the hero's sword, the broken one's, then Baal Zebul's five arms. For each,
     * one king alone on the stage (z + 10, facing the camera's side), close up from his right front and from his side
     * as he holds it, then every move of that arm sent to him as the server sends it (TechniqueShow "move:king_<id>")
     * and caught twice: in its windup and as its blow lands. Last the veil of flies, from above and from the ground.
     */
    private static void kingMoves(Minecraft mc, int from) {
        List<Object> moves;
        try {
            moves = new ArrayList<>((List<?>) Class.forName("jp.oror.reborn.king.KingArsenal").getField("MOVES").get(null));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("king moves: " + ex);
            PLAN.put(from + 10, () -> finish(mc, "complete"));
            return;
        }
        String[] names = {"sword", "broken", "clubs", "scythe", "twin", "spear", "bow"};
        int at = from;
        for (int w = 0; w < names.length; w++) {
            final int weapon = w;
            final String nm = names[w];
            int phase = w == 0 ? 1 : w == 1 ? 2 : 3;
            int stance = w >= 2 ? w - 1 : 0;
            float life = w == 1 ? 0.6F : 1F;
            double k = w == 0 ? 0.75 : w == 1 ? 0.9 : 1.1;
            double dy = w == 0 ? 2.0 : w == 1 ? 2.4 : 3.0;
            PLAN.put(at, () -> soloKing(mc, phase, stance, life));
            PLAN.put(at + 40, () -> view(mc, 3.5 * k, dy, 10 - 6 * k, 30.3F, 6F));
            PLAN.put(at + 50, () -> shot(mc, String.format(java.util.Locale.ROOT, "56_%d_%s_hold", weapon, nm)));
            PLAN.put(at + 52, () -> view(mc, 8 * k, dy, 10, 90F, 4F));
            PLAN.put(at + 62, () -> shot(mc, String.format(java.util.Locale.ROOT, "56_%d_%s_hold_side", weapon, nm)));
            PLAN.put(at + 64, () -> view(mc, 4.6 * k, dy, 10 - 7 * k, 33.3F, 6F));
            int j = 0;
            for (Object m : moves) {
                try {
                    if (((Number) m.getClass().getMethod("weapon").invoke(m)).intValue() != w) {
                        continue;
                    }
                    String id = (String) m.getClass().getMethod("id").invoke(m);
                    int windup = ((Number) m.getClass().getMethod("windup").invoke(m)).intValue();
                    int length = ((Number) m.getClass().getMethod("length").invoke(m)).intValue();
                    int t0 = at + 80 + j * 32;
                    int jj = j;
                    PLAN.put(t0, () -> kingMove(mc, id, windup, length));
                    PLAN.put(t0 + Math.max(1, windup - 2), () -> shot(mc, String.format(java.util.Locale.ROOT, "57_%d_%02d_%s_w", weapon, jj, id)));
                    PLAN.put(t0 + windup + 2, () -> shot(mc, String.format(java.util.Locale.ROOT, "57_%d_%02d_%s_s", weapon, jj, id)));
                    j++;
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("king move: " + ex);
                }
            }
            at += 80 + j * 32 + 20;
        }
        PLAN.put(at, () -> soloKing(mc, 3, 3, 1F));
        PLAN.put(at + 30, () -> kingVeil(mc));
        PLAN.put(at + 32, () -> view(mc, 0, 14, -10, 0F, 38F));
        PLAN.put(at + 90, () -> shot(mc, "58_veil_above"));
        PLAN.put(at + 92, () -> view(mc, 7, 1.2, 4, 20F, -4F));
        PLAN.put(at + 140, () -> shot(mc, "58_veil_ground"));
        // (056) Azazel remade: alone on the stage, close up, then each of his ten arts at its windup and its blow
        int az = at + 160;
        PLAN.put(az, () -> soloAzazel(mc));
        PLAN.put(az + 40, () -> view(mc, 2.6, 2.4, 10 - 5.2, 26.6F, 4F));
        PLAN.put(az + 46, () -> azazelSeen(mc));
        PLAN.put(az + 50, () -> shot(mc, "59_azazel_front"));
        PLAN.put(az + 52, () -> view(mc, 6.5, 2.4, 10, 90F, 4F));
        PLAN.put(az + 62, () -> shot(mc, "59_azazel_side"));
        PLAN.put(az + 64, () -> view(mc, 0, 2.6, 16, 180F, 4F));
        PLAN.put(az + 74, () -> shot(mc, "59_azazel_back"));
        PLAN.put(az + 76, () -> view(mc, 4.0, 2.4, 10 - 6.0, 33.7F, 6F));
        int k = 0;
        try {
            for (Object a : (List<?>) Class.forName("jp.oror.reborn.king.AzazelArts").getField("ARTS").get(null)) {
                String id = (String) a.getClass().getMethod("id").invoke(a);
                int windup = ((Number) a.getClass().getMethod("windup").invoke(a)).intValue();
                int length = ((Number) a.getClass().getMethod("length").invoke(a)).intValue();
                int t0 = az + 90 + k * 34;
                int kk = k;
                PLAN.put(t0, () -> azazelArt(mc, id, windup, length));
                PLAN.put(t0 + Math.max(1, windup - 2), () -> shot(mc, String.format(java.util.Locale.ROOT, "60_%02d_azazel_%s_w", kk, id)));
                PLAN.put(t0 + windup + 2, () -> shot(mc, String.format(java.util.Locale.ROOT, "60_%02d_azazel_%s_s", kk, id)));
                k++;
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("azazel arts: " + ex);
        }
        int end = relicScenes(mc, wazaScenes(mc, az + 90 + k * 34 + 30));
        PLAN.put(end, () -> finish(mc, "complete"));
        note("king moves planned to tick " + end);
    }

    /**
     * (057) Of the 984 techniques, one of each of the seventeen behaviours (each on another character) and seven
     * finishing ones of the great creatures: the character alone on the stage with a dummy before it, the technique
     * started as the server starts it (WazaEngine.start), and caught at the end of its windup, at its first blow (or
     * its release), and late in its active window.
     */
    private static final String[] WAZA = {"kokuhaku_01", "riha_01", "tenki_19", "nortia_02", "berit_05", "elseria_12", "huang_linghua_17",
        "valeria_10", "ferdinand_01", "savior_01", "lucifara_13", "taika_23", "mary_sue_03", "gokuka_01", "merlinus_12", "cursed_love_12",
        "elseria_11", "kurma_24", "teia_24", "bahamut_24", "demiurgos_24", "yggdrasil_24", "mels_24", "chaos_24"};

    private static int wazaScenes(Minecraft mc, int from) {
        return wazaScenes(mc, from, WAZA, "62");
    }

    /**
     * (r93, the user: "神関係のデバッグとエフェクトチェックもお願い") Every god's (character's) strongest technique: its highest
     * tier, the latest of those; one each, in the order of their names.
     */
    private static String[] godsWaza() {
        java.util.TreeMap<String, Object[]> best = new java.util.TreeMap<>();
        try {
            java.util.Map<?, ?> book = (java.util.Map<?, ?>) Class.forName("jp.oror.reborn.waza.Waza").getField("BY_ID").get(null);
            java.util.Map<?, ?> types = null;
            try {
                types = (java.util.Map<?, ?>) Class.forName("jp.oror.reborn.OrorReborn").getField("TYPES").get(null);
            } catch (ReflectiveOperationException ex) {
                // every character then
            }
            for (java.util.Map.Entry<?, ?> e : book.entrySet()) {
                Object w = e.getValue();
                String id = String.valueOf(e.getKey());
                String character = (String) w.getClass().getMethod("character").invoke(w);
                int tier = 0;
                try {
                    tier = ((Number) w.getClass().getMethod("tier").invoke(w)).intValue();
                } catch (ReflectiveOperationException ex) {
                    // no tier: by its number
                }
                if (types != null && !types.containsKey(character)) {
                    continue;   // (r93) Azazel's phases and the like: no body of their own to stage
                }
                Object[] cur = best.get(character);
                if (cur == null || tier > (int) cur[1] || tier == (int) cur[1] && id.compareTo((String) cur[0]) > 0) {
                    best.put(character, new Object[]{id, tier});
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("gods waza: " + ex);
        }
        String[] out = new String[best.size()];
        int i = 0;
        for (Object[] v : best.values()) {
            out[i++] = (String) v[0];
        }
        note("gods waza: " + best.size() + " " + java.util.Arrays.toString(out));
        return out;
    }

    /** (r94) Every modded creature type in the pack (not OROR's, not vanilla, not projectiles or other misc things). */
    private static List<String> catalogMobs() {
        List<String> out = new ArrayList<>();
        for (net.minecraft.world.entity.EntityType<?> type : net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE) {
            net.minecraft.resources.ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(type);
            String ns = id.getNamespace();
            if (ns.equals("minecraft") || ns.startsWith("oror") || type.getCategory() == net.minecraft.world.entity.MobCategory.MISC
                || !type.canSummon()) {
                continue;
            }
            out.add(id.toString());
        }
        Collections.sort(out);
        note("mob catalog: " + out.size() + " " + out);
        return out;
    }

    private static final double[] MOB_FRAME = {4.0, 0.0};

    /** (r94) The catalog's creatures chosen as the gods' references. */
    private static final String[] CLOSEUPS = {"cataclysm:ignis", "cataclysm:maledictus", "cataclysm:the_harbinger", "cataclysm:netherite_monstrosity", "cataclysm:ender_guardian", "cataclysm:ancient_remnant", "cataclysm:aptrgangr", "cataclysm:scylla", "cataclysm:wadjet", "cataclysm:cindaria", "cataclysm:deepling_priest", "cataclysm:deepling_warlock", "cataclysm:ignited_revenant", "cataclysm:royal_draugr", "cataclysm:kobolediator", "cataclysm:coralssus", "cataclysm:the_leviathan", "cataclysm:the_prowler", "cataclysm:ender_golem", "legendary_monsters:annihilation_pursuer", "legendary_monsters:posessed_paladin", "legendary_monsters:resurrected_knight", "legendary_monsters:the_obliterator", "legendary_monsters:frostbitten_golem", "legendary_monsters:overgrown_colossus", "legendary_monsters:cloud_golem", "legendary_monsters:warped_fungussus", "legendary_monsters:withered_abomination", "legendary_monsters:dune_sentinel", "legendary_monsters:endersent", "legendary_monsters:flameborn_warrior", "legendary_monsters:fractured_apostle", "legendary_monsters:ancient_guardian", "legendary_monsters:knights_armor", "irons_spellbooks:dead_king", "irons_spellbooks:fire_boss", "irons_spellbooks:archevoker", "irons_spellbooks:cryomancer", "irons_spellbooks:priest", "irons_spellbooks:necromancer", "irons_spellbooks:ice_spider", "irons_spellbooks:citadel_keeper", "irons_spellbooks:cultist", "irons_spellbooks:apothecarist", "iceandfire:fire_dragon", "iceandfire:ice_dragon", "iceandfire:lightning_dragon", "iceandfire:sea_serpent", "iceandfire:hydra", "iceandfire:gorgon", "iceandfire:siren", "iceandfire:amphithere", "iceandfire:dread_lich", "iceandfire:dread_knight", "mowziesmobs:frostmaw", "mowziesmobs:ferrous_wroughtnaut", "mowziesmobs:umvuthana_raptor", "mowziesmobs:umvuthi", "mowziesmobs:naga", "alexscaves:forsaken", "alexscaves:luxtructosaurus", "alexscaves:tremorzilla", "alexscaves:hullbreaker", "alexscaves:atlatitan", "alexscaves:underzealot", "alexscaves:licowitch", "macabre:baal", "macabre:dead_god", "macabre:the_hollow_man", "macabre:gomoria", "macabre:marrow", "aether:valkyrie_queen", "aether:sun_spirit", "aether:valkyrie", "bosses_of_mass_destruction:lich", "bosses_of_mass_destruction:void_blossom", "bosses_of_mass_destruction:obsidilith", "awakened:arbiter", "awakened:archevoker", "awakened:varkos", "awakened:sentinel", "efn:guardian", "wom:saulomonk", "wom:lupus_rex", "combat_evolution:shelmarow"};

    /** (r94) Each chosen creature close up: its camera set back by its size, level with its middle; front, right side, back. */
    private static int mobCloseups(Minecraft mc, int from) {
        int at = from;
        int k = 0;
        for (String id : CLOSEUPS) {
            int kk = k++;
            int t0 = at;
            String safe = id.replace(':', '_');
            PLAN.put(t0, () -> {
                IntegratedServer server = mc.getSingleplayerServer();
                mc.options.hideGui = true;
                server.execute(() -> {
                    command(server, "time set noon");
                    command(server, "weather clear 1000000");
                    clearStageNow(server.overworld());
                    command(server, String.format(java.util.Locale.ROOT, "summon %s %.1f %d %.1f {NoAI:1b,Silent:1b,Invulnerable:1b,NoGravity:1b,"
                        + "PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\",\"oror_look_mob\"]}", id, sx, (int) sy, sz + 10));
                });
            });
            PLAN.put(t0 + 10, () -> {
                IntegratedServer server = mc.getSingleplayerServer();
                server.execute(() -> {
                    double h = 2.0, w = 1.0;
                    for (Entity e : server.overworld().getEntities((Entity) null, new AABB(sx - 20, sy - 4, sz - 10, sx + 20, sy + 30, sz + 30),
                        x -> x.getTags().contains("oror_look_mob"))) {
                        h = e.getBbHeight();
                        w = e.getBbWidth();
                        e.setPos(sx, sy, sz + 10);
                        e.setYRot(180F);
                        e.setYHeadRot(180F);
                        if (e instanceof LivingEntity le) {
                            le.setYBodyRot(180F);
                        }
                    }
                    double size = Math.max(h, w * 1.1);
                    MOB_FRAME[0] = 0.9 + size * 1.05;
                    MOB_FRAME[1] = h * 0.5 - 1.62;
                    note(String.format(java.util.Locale.ROOT, "mob closeup %03d %s h %.1f w %.1f", kk, id, h, w));
                });
            });
            PLAN.put(t0 + 14, () -> view(mc, 0, MOB_FRAME[1], 10 - MOB_FRAME[0], 0F, 0F));
            PLAN.put(t0 + 30, () -> shot(mc, String.format(java.util.Locale.ROOT, "c_%03d_%s_front", kk, safe)));
            PLAN.put(t0 + 33, () -> view(mc, MOB_FRAME[0], MOB_FRAME[1], 10, 90F, 0F));
            PLAN.put(t0 + 48, () -> shot(mc, String.format(java.util.Locale.ROOT, "c_%03d_%s_side", kk, safe)));
            PLAN.put(t0 + 51, () -> view(mc, 0, MOB_FRAME[1], 10 + MOB_FRAME[0], 180F, 0F));
            PLAN.put(t0 + 66, () -> shot(mc, String.format(java.util.Locale.ROOT, "c_%03d_%s_back", kk, safe)));
            at = t0 + 72;
        }
        note("mob closeups planned to tick " + at);
        return at + 10;
    }

    /** (r94) Each creature alone on the stage, still, its camera set back by its size, front-left then behind. */
    private static int mobCatalog(Minecraft mc, int from) {
        int at = from;
        int k = 0;
        for (String id : catalogMobs()) {
            int kk = k++;
            int t0 = at;
            String safe = id.replace(':', '_');
            PLAN.put(t0, () -> {
                IntegratedServer server = mc.getSingleplayerServer();
                mc.options.hideGui = true;
                server.execute(() -> {
                    command(server, "time set noon");
                    command(server, "weather clear 1000000");
                    clearStageNow(server.overworld());
                    try {
                        command(server, String.format(java.util.Locale.ROOT, "summon %s %.1f %d %.1f {NoAI:1b,Silent:1b,Invulnerable:1b,"
                            + "PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\",\"oror_look_mob\"]}", id, sx, (int) sy + 1, sz + 10));
                    } catch (RuntimeException ex) {
                        note("mob catalog: " + id + " failed " + ex);
                    }
                });
            });
            PLAN.put(t0 + 12, () -> {
                IntegratedServer server = mc.getSingleplayerServer();
                server.execute(() -> {
                    double size = 2.0;
                    for (Entity e : server.overworld().getEntities((Entity) null, new AABB(sx - 20, sy - 4, sz - 10, sx + 20, sy + 30, sz + 30),
                        x -> x.getTags().contains("oror_look_mob"))) {
                        size = Math.max(e.getBbHeight(), e.getBbWidth() * 1.2);
                        e.setYRot(180F);
                        e.setYHeadRot(180F);
                        if (e instanceof LivingEntity le) {
                            le.setYBodyRot(180F);
                        }
                    }
                    MOB_FRAME[0] = 1.6 + size * 1.25;
                    MOB_FRAME[1] = Math.max(-0.6, size * 0.45 - 1.2);
                    note(String.format(java.util.Locale.ROOT, "mob catalog %03d %s size %.1f", kk, id, size));
                });
            });
            PLAN.put(t0 + 16, () -> view(mc, -MOB_FRAME[0] * 0.45, MOB_FRAME[1], 10 - MOB_FRAME[0] * 0.9, -25F, 8F));
            PLAN.put(t0 + 40, () -> view(mc, 0, MOB_FRAME[1], 10 + MOB_FRAME[0], 180F, 8F));
            PLAN.put(t0 + 32, () -> shot(mc, String.format(java.util.Locale.ROOT, "m_%03d_%s_a", kk, safe)));
            PLAN.put(t0 + 55, () -> shot(mc, String.format(java.util.Locale.ROOT, "m_%03d_%s_b", kk, safe)));
            at = t0 + 62;
        }
        note("mob catalog planned to tick " + at);
        return at + 10;
    }

    /** (r94) The pack's modded armour, grouped into sets: per set, its pieces by slot (head, chest, legs, feet). */
    private static List<String[]> outfitSets() {
        java.util.Map<String, String[]> sets = new java.util.TreeMap<>();
        java.util.Map<String, Integer> extra = new java.util.HashMap<>();
        for (net.minecraft.world.item.Item item : net.minecraft.core.registries.BuiltInRegistries.ITEM) {
            if (!(item instanceof net.minecraft.world.item.ArmorItem armor)) {
                continue;
            }
            net.minecraft.resources.ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(item);
            String ns = id.getNamespace();
            if (ns.equals("minecraft") || ns.startsWith("oror")) {
                continue;
            }
            int slot = switch (armor.getEquipmentSlot()) {
                case HEAD -> 0;
                case CHEST -> 1;
                case LEGS -> 2;
                case FEET -> 3;
                default -> -1;
            };
            if (slot < 0) {
                continue;
            }
            String mat = armor.getMaterial().unwrapKey().map(k -> k.location().getPath()).orElse(id.getPath());
            String key = ns + ":" + mat;
            // a material with several pieces for one slot (Epic Knights' many helmets) makes more stands
            int n = 0;
            while (sets.containsKey(key + "#" + n) && sets.get(key + "#" + n)[slot] != null) {
                n++;
            }
            sets.computeIfAbsent(key + "#" + n, k -> new String[5])[slot] = id.toString();
            sets.get(key + "#" + n)[4] = key + (n > 0 ? "#" + n : "");
        }
        List<String[]> out = new ArrayList<>(sets.values());
        note("outfits: " + out.size() + " sets");
        return out;
    }

    /** (r94) The armour sets on stands five at a time, each batch from the front and from behind. */
    private static int outfitScenes(Minecraft mc, int from) {
        List<String[]> sets = outfitSets();
        int at = from;
        int per = 5;
        for (int b = 0; b * per < sets.size(); b++) {
            List<String[]> batch = sets.subList(b * per, Math.min(sets.size(), (b + 1) * per));
            int bb = b;
            int t0 = at;
            PLAN.put(t0, () -> {
                IntegratedServer server = mc.getSingleplayerServer();
                mc.options.hideGui = true;
                server.execute(() -> {
                    command(server, "time set noon");
                    command(server, "weather clear 1000000");
                    clearStageNow(server.overworld());
                    StringBuilder names = new StringBuilder("outfits batch " + bb + ":");
                    for (int i = 0; i < batch.size(); i++) {
                        String[] set = batch.get(i);
                        StringBuilder items = new StringBuilder();
                        for (int slot : new int[]{3, 2, 1, 0}) {
                            if (items.length() > 0) {
                                items.append(",");
                            }
                            items.append(set[slot] == null ? "{}" : "{id:\"" + set[slot] + "\",count:1}");
                        }
                        double x = sx + (i - (batch.size() - 1) / 2.0) * 1.5;
                        command(server, String.format(java.util.Locale.ROOT, "summon armor_stand %.2f %d %.1f {ShowArms:1b,NoBasePlate:1b,NoGravity:1b,"
                            + "Invulnerable:1b,Rotation:[180f,0f],ArmorItems:[%s],Tags:[\"oror_look\"]}", x, (int) sy, sz + 8, items));
                        names.append(" ").append(i + 1).append("=").append(set[4]).append(java.util.Arrays.toString(java.util.Arrays.copyOf(set, 4)));
                    }
                    note(names.toString());
                });
            });
            PLAN.put(t0 + 30, () -> view(mc, 0, -0.45, 4.2, 0F, 4F));
            PLAN.put(t0 + 45, () -> shot(mc, String.format(java.util.Locale.ROOT, "o_%02d_front", bb)));
            PLAN.put(t0 + 50, () -> view(mc, 0, -0.45, 11.8, 180F, 4F));
            PLAN.put(t0 + 65, () -> shot(mc, String.format(java.util.Locale.ROOT, "o_%02d_back", bb)));
            at = t0 + 75;
        }
        note("outfits planned to tick " + at);
        return at + 10;
    }

    /** (r94) The techniques of one character, up to eight, the strongest last. */
    private static String[] wazaOf(String key) {
        List<String> out = new ArrayList<>();
        try {
            java.util.Map<?, ?> book = (java.util.Map<?, ?>) Class.forName("jp.oror.reborn.waza.Waza").getField("BY_ID").get(null);
            for (java.util.Map.Entry<?, ?> e : book.entrySet()) {
                Object w = e.getValue();
                if (key.equals(w.getClass().getMethod("character").invoke(w))) {
                    out.add(String.valueOf(e.getKey()));
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("wazaOf: " + ex);
        }
        Collections.sort(out);
        if (out.size() > 8) {
            out = new ArrayList<>(out.subList(out.size() - 8, out.size()));
        }
        note("wazaOf " + key + ": " + out);
        return out.toArray(new String[0]);
    }

    /** (r94) One god still: front, right front, behind, face; then left to walk a little toward the camera. */
    private static int portraitOne(Minecraft mc, int from, String character) {
        int t0 = from;
        PLAN.put(t0, () -> {
            wazaStage(mc, character);
            IntegratedServer server = mc.getSingleplayerServer();
            server.execute(() -> {
                if (wazaDummy != null) {
                    wazaDummy.discard();
                }
                if (wazaCaster != null) {
                    wazaCaster.setNoAi(true);
                    wazaCaster.setYRot(180F);
                    wazaCaster.setYHeadRot(180F);
                    wazaCaster.setYBodyRot(180F);
                }
            });
        });
        // (r94) each still's camera set again just before it, and the god turned back to face front: in the god_ run the
        // camera stayed where the stage left it for all four stills
        String[] names = {"front", "side", "back", "face"};
        for (int v = 0; v < 4; v++) {
            int vv = v;
            for (int dt : new int[]{30, 37, 42}) {
                PLAN.merge(t0 + dt + v * 20, () -> {
                    portraitView(mc, vv);
                    IntegratedServer server = mc.getSingleplayerServer();
                    server.execute(() -> {
                        if (wazaCaster != null) {
                            wazaCaster.setYRot(180F);
                            wazaCaster.setYHeadRot(180F);
                            wazaCaster.setYBodyRot(180F);
                        }
                    });
                }, (a, b) -> () -> { a.run(); b.run(); });
            }
            PLAN.merge(t0 + 47 + v * 20, () -> shot(mc, "p_" + character + "_" + names[vv]), (a, b) -> () -> { a.run(); b.run(); });
        }
        // walking: set going across the stage, seen from the side
        PLAN.put(t0 + 110, () -> {
            IntegratedServer server = mc.getSingleplayerServer();
            server.execute(() -> {
                if (wazaCaster != null) {
                    wazaCaster.setNoAi(false);
                    wazaCaster.setPos(sx - 6, wazaCaster.getY(), sz + 10);
                    wazaCaster.getNavigation().moveTo(sx + 8, wazaCaster.getY(), sz + 10, 0.7);
                }
            });
            view(mc, 0, 0.3, 10 - 7, 0F, 4F);
        });
        for (int k = 0; k < 6; k++) {
            int kk = k;
            PLAN.put(t0 + 124 + k * 5, () -> shot(mc, String.format(java.util.Locale.ROOT, "p_%s_walk_%d", character, kk)));
        }
        PLAN.put(t0 + 156, () -> {
            IntegratedServer server = mc.getSingleplayerServer();
            server.execute(() -> {
                if (wazaCaster != null) {
                    wazaCaster.getNavigation().stop();
                    wazaCaster.setNoAi(true);
                    wazaCaster.setPos(sx, wazaCaster.getY(), sz + 10);
                }
            });
        });
        return t0 + 165;
    }

    private static final String[] PEOPLE = {"hanaen", "shirin", "qualia", "byakuto", "rurika", "grete", "juno", "leohart", "chiho", "lyselia", "fioretta", "shiori", "sephilia", "sakuma", "serephia", "orvio",
        "phronophoros", "axiom", "mangan", "verinoea", "metsuen", "mirei", "gozo", "noel", "togo", "tomari", "kinsei", "lunaria", "iroha", "homura", "genzo", "mitsuba", "sawarabi", "clemens", "kuro"};

    private static void plan(int t, Runnable r) {
        PLAN.merge(t, r, (a, b) -> () -> {
            a.run();
            b.run();
        });
    }

    /** What the purge has on the field: "machines", "army", or the general ("generals"); null before it begins. */
    private static Entity purgeUnit(String what, java.util.function.Predicate<Entity> which) {
        try {
            java.lang.reflect.Field f = Class.forName("jp.oror.reborn.purge.Purge").getDeclaredField("now");
            f.setAccessible(true);
            Object op = f.get(null);
            if (op == null) {
                return null;
            }
            java.lang.reflect.Field g = op.getClass().getDeclaredField(what);
            g.setAccessible(true);
            for (Object o : new ArrayList<>((List<?>) g.get(op))) {
                Object x = o;
                if (what.equals("generals")) {
                    java.lang.reflect.Field m = o.getClass().getDeclaredField("mob");
                    m.setAccessible(true);
                    x = m.get(o);
                }
                if (x instanceof Entity e && e.isAlive() && which.test(e)) {
                    return e;
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("purge: " + ex);
        }
        return null;
    }

    /** The camera beside it, looking at it and past it to the camp. */
    private static void beside(Minecraft mc, Entity e, double back, double up) {
        if (e == null) {
            view(mc, -26, 16, -30, -40F, 24F);
            return;
        }
        double dx = e.getX() - sx, dz = e.getZ() - sz, d = Math.max(1, Math.hypot(dx, dz)), ux = dx / d, uz = dz / d;
        double cx = dx + ux * back - uz * back * 0.7, cz = dz + uz * back + ux * back * 0.7, cy = e.getY() - sy + up;
        double lx = dx - cx, lz = dz - cz, ly = e.getY() + e.getBbHeight() * 0.5 - sy - cy - 1.6;
        view(mc, cx, cy, cz, (float) Math.toDegrees(Math.atan2(-lx, lz)), (float) -Math.toDegrees(Math.atan2(ly, Math.hypot(lx, lz))));
    }

    /** (r113) 村人襲撃 ― 殲滅作戦, as one sees it. */
    private static final String[][] COUNTRIES = {{"folk_kara", "grass_block"}, {"folk_wa", "grass_block"}, {"folk_heian", "grass_block"}, {"folk", "grass_block"}, {"folk_sand", "sand"}, {"folk_terra", "red_sand"},
        {"folk_snow", "snow_block"}, {"folk_jungle", "grass_block"}, {"dark", "podzol"}, {"dark_ash", "basalt"}, {"dark_ice", "packed_ice"}};

    private static int roomScenes(Minecraft mc, int from) {
        IntegratedServer server = mc.getSingleplayerServer();
        int[] at = {from + 700};                                        // (the first five photographs were of the row of people still standing there)
        plan(from, () -> mc.options.cloudStatus().set(net.minecraft.client.CloudStatus.OFF));      // (the clouds drift at just this height, right through the rooms)
        plan(from, () -> server.execute(() -> {
            sy = 186;
            for (String c : new String[] {"gamerule commandModificationBlockLimit 4000000", "time set 2500", "weather clear 1000000"}) {
                command(server, c);
            }
            int x = (int) Math.floor(sx), z = (int) Math.floor(sz);
            command(server, String.format("forceload add %d %d %d %d", x - 16, z - 16, x + 239, z + 239));
        }));
        try (java.io.BufferedReader in = new java.io.BufferedReader(new java.io.InputStreamReader(Look.class.getResourceAsStream("/rooms.txt"), java.nio.charset.StandardCharsets.UTF_8))) {
            for (String line : in.lines().toList()) {
                String[] w = line.trim().split(" ");
                if (w[0].equals("B")) {                                     // B <country> <plan> <w> <h> <d>
                    int bw = Integer.parseInt(w[3]), bh = Integer.parseInt(w[4]), bd = Integer.parseInt(w[5]), k = at[0];
                    plan(k, () -> server.execute(() -> {
                        int x = (int) Math.floor(sx), z = (int) Math.floor(sz);
                        command(server, "kill @e[type=!minecraft:player]");
                        for (int y = 185; y < Math.min(319, 186 + bh + 60); y += 16) {
                            command(server, String.format("fill %d %d %d %d %d %d minecraft:air", x - 4, y, z - 4, x + Math.max(60, bw + 4), Math.min(319, y + 15), z + Math.max(60, bd + 4)));
                        }
                        command(server, String.format("fill %d 185 %d %d 185 %d minecraft:grass_block", x - 4, z - 4, x + Math.max(60, bw + 4), z + Math.max(60, bd + 4)));
                        if (w[2].equals("workshop")) {              // (r116) with its people, at work
                            command(server, "time set 2500");
                            command(server, String.format("execute positioned %d 185 %d run oror workshop show %s", x, z, w[1]));
                            return;
                        }
                        command(server, String.format("execute positioned %d 185 %d run oror plan %s %s", x, z, w[1], w[2]));
                        command(server, "kill @e[type=!minecraft:player]");
                    }));
                    at[0] += w[2].equals("workshop") ? 640 : bw > 80 ? 420 : 120;
                } else if (w[0].equals("S")) {                              // (r116) S <country> <x> <y> <z>: its sky battleship, lying still there
                    plan(at[0], () -> server.execute(() -> {
                        command(server, "kill @e[type=!minecraft:player]");
                        command(server, String.format(java.util.Locale.ROOT, "execute positioned %.2f %.2f %.2f run oror ship show %s", Math.floor(sx) + Double.parseDouble(w[2]), 185 + Double.parseDouble(w[3]), Math.floor(sz) + Double.parseDouble(w[4]), w[1]));
                    }));
                    at[0] += 40;
                } else if (w[0].equals("C")) {                              // (r117) C <ticks> <command>: said from the stage's corner, then so long a wait
                    String c = String.join(" ", java.util.Arrays.copyOfRange(w, 2, w.length));
                    plan(at[0], () -> server.execute(() -> command(server, String.format("execute positioned %d 185 %d run %s", (int) Math.floor(sx), (int) Math.floor(sz), c))));
                    at[0] += Integer.parseInt(w[1]);
                } else if (w[0].equals("M")) {                              // (r117) M <name> <x> <y> <z> <yaw> <pitch> <t,t,t> <command>: a film: said once by him who watches, and a picture at each of those ticks after it, with its words
                    String c = String.join(" ", java.util.Arrays.copyOfRange(w, 8, w.length)), me = mc.player.getGameProfile().getName();
                    double vx = Double.parseDouble(w[2]), vy = Double.parseDouble(w[3]), vz = Double.parseDouble(w[4]);
                    plan(at[0], () -> server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f %s %s", me, Math.floor(sx) + vx, 185 + vy, Math.floor(sz) + vz, w[5], w[6]))));
                    int go = at[0] + 40, last = 0;
                    plan(go, () -> server.execute(() -> command(server, "execute as " + me + " at @s run " + c)));
                    for (String q : w[7].split(",")) {
                        int k = Integer.parseInt(q);
                        plan(go + k, () -> shot(mc, "m_" + w[1] + "_" + q));
                        last = Math.max(last, k);
                    }
                    plan(go + last + 2, () -> note("film " + w[1] + " fps " + mc.getFps()));
                    at[0] = go + last + 30;
                } else if (w[0].equals("V") || w[0].equals("W")) {          // V <name> <x> <y> <z> <yaw> <pitch>; W the same, then <ticks before the picture> <command>
                    if (w[0].equals("W")) {
                        String c = String.join(" ", java.util.Arrays.copyOfRange(w, 8, w.length));
                        plan(at[0] + 64 - Integer.parseInt(w[7]), () -> server.execute(() -> command(server, String.format("execute positioned %d 185 %d run %s", (int) Math.floor(sx), (int) Math.floor(sz), c))));
                    }
                    double vx = Double.parseDouble(w[2]), vy = Double.parseDouble(w[3]), vz = Double.parseDouble(w[4]);
                    float yaw = Float.parseFloat(w[5]), pitch = Float.parseFloat(w[6]);
                    plan(at[0], () -> server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f %.1f %.1f", mc.player.getGameProfile().getName(), Math.floor(sx) + vx, 185 + vy, Math.floor(sz) + vz, yaw, pitch))));
                    for (int k = 1; k < 64; k += 3) {                        // (r116: he who stood beyond the stage's edge to see a ship whole fell for three seconds, and the picture showed her stage from below)
                        plan(at[0] + k, () -> {
                            mc.player.getAbilities().mayfly = true;
                            mc.player.getAbilities().flying = true;
                            mc.player.setNoGravity(true);
                            mc.player.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
                        });
                    }
                    plan(at[0] + 64, () -> shot(mc, "r_" + w[1]));
                    if (w[1].contains("_sky_")) {
                        plan(at[0] + 66, () -> note("fps " + mc.getFps() + " at " + w[1]));
                    }
                    at[0] += 68;
                }
            }
        } catch (Exception ex) {
            note("rooms: " + ex);
        }
        return at[0] + 20;
    }

    private static int castleScenes(Minecraft mc, int from) {
        IntegratedServer server = mc.getSingleplayerServer();
        int at = from;
        // all on one stage over the clouds where the player already is, one after the other: carried off two thousand blocks for each, the client had nothing but sky to show
        plan(at, () -> server.execute(() -> {
            sy = 230;
            for (String c : new String[] {"gamerule commandModificationBlockLimit 2000000", "time set 2500", "weather clear 1000000"}) {
                command(server, c);
            }
            int x = (int) Math.floor(sx), z = (int) Math.floor(sz);
            command(server, String.format("fill %d 229 %d %d 229 %d minecraft:grass_block", x - 52, z - 52, x + 52, z + 52));
            command(server, String.format(java.util.Locale.ROOT, "tp %s %.1f %.1f %.1f 0 24", mc.player.getGameProfile().getName(), sx, sy + 20, sz));
        }));
        at += 300;
        // (r114) the castles' men in their countries' clothes, near by and from where they are drawn as boxes
        plan(at, () -> server.execute(() -> {
            String[] who = {"", "folk_wa", "folk_heian", "folk_kara", "folk_sand", "folk_terra", "folk_snow", "folk_jungle"};
            for (int i = 0; i < who.length; i++) {
                command(server, String.format(java.util.Locale.ROOT, "summon oror_supreme_bosses:kingdom_guard %.1f 230 %.1f {NoAI:1b,PersistenceRequired:1b,Tags:[\"livery\"],Rotation:[0f,0f]%s}", sx + (i - 3) * 1.7, sz,
                    who[i].isEmpty() ? "" : ",ArmorItems:[{id:\"minecraft:paper\",count:1,components:{\"minecraft:custom_data\":{OrorCountry:\"" + who[i] + "\"}}},{},{},{}]"));
            }
        }));
        plan(at + 20, () -> view(mc, 0, 1.6, 6.5, 180F, 4F));
        plan(at + 100, () -> shot(mc, "g_guards_1"));
        plan(at + 105, () -> view(mc, 0, 1.6, -6.5, 0F, 4F));
        plan(at + 170, () -> shot(mc, "g_guards_2"));
        plan(at + 175, () -> server.execute(() -> command(server, "kill @e[tag=livery]")));
        at += 200;
        // (r114) a town of each country, a hundred and seventy blocks wide, laid out by the mod's own command
        for (int i = 0; i < COUNTRIES.length; i++) {
            String style = COUNTRIES[i][0], ground = COUNTRIES[i][1].equals("basalt") ? "tuff" : COUNTRIES[i][1];
            plan(at, () -> server.execute(() -> {
                int x = (int) Math.floor(sx), y = 229, z = (int) Math.floor(sz);
                sy = 230;
                command(server, "kill @e[type=!minecraft:player]");
                for (int q = 0; q < 4; q++) {
                    command(server, String.format("fill %d %d %d %d %d %d minecraft:air", x - 100, y - 5 + q * 22, z - 100, x + 100, Math.min(319, y + 16 + q * 22), z + 100));
                }
                command(server, String.format("fill %d %d %d %d %d %d minecraft:stone", x - 98, y - 2, z - 98, x + 98, y - 1, z + 98));      // (sand and red sand fell through the clouds)
                command(server, String.format("fill %d %d %d %d %d %d minecraft:%s", x - 98, y, z - 98, x + 98, y, z + 98, ground));
                command(server, String.format(java.util.Locale.ROOT, "execute positioned %.1f 230 %.1f run oror town %s", sx, sz, style));
            }));
            plan(at + 25, () -> server.execute(() -> command(server, "kill @e[type=minecraft:item]")));       // (what hung on the last town, dropped as its field was cleared)
            plan(at + 40, () -> view(mc, 88, 60, 104, 142F, 24F));
            plan(at + 1300, () -> shot(mc, "t_" + style + "_1"));
            plan(at + 1305, () -> view(mc, 0, 3, 54, 180F, -3F));
            plan(at + 1370, () -> shot(mc, "t_" + style + "_2"));
            plan(at + 1375, () -> view(mc, 40, 30, 44, 138F, 22F));
            plan(at + 1440, () -> shot(mc, "t_" + style + "_3"));
            plan(at + 1445, () -> view(mc, 0, 3, -44, 0F, -3F));
            plan(at + 1510, () -> shot(mc, "t_" + style + "_4"));
            at += 1520;
        }
        // (r114) the castles, a hundred and fifty blocks wide and two hundred deep: each by itself on a field of its own, put up by the mod's own command
        for (int i = 0; i < COUNTRIES.length; i++) {
            String style = COUNTRIES[i][0], ground = COUNTRIES[i][1];
            plan(at, () -> server.execute(() -> {
                int x = (int) Math.floor(sx), y = 185, z = (int) Math.floor(sz);   // (they are a hundred and thirty high, and the sky ends at 320)
                sy = 186;
                command(server, String.format("forceload add %d %d %d %d", x - 126, z - 112, x + 126, z + 124));
                for (int q = 0; q < 7; q++) {
                    command(server, String.format("fill %d %d %d %d %d %d minecraft:air", x - 122, y + 1 + q * 20, z - 108, x + 122, Math.min(319, y + 20 + q * 20), z + 116));
                }
                command(server, String.format("fill %d %d %d %d %d %d minecraft:stone", x - 122, y - 1, z - 108, x + 122, y - 1, z + 116));
                command(server, String.format("fill %d %d %d %d %d %d minecraft:%s", x - 122, y, z - 108, x + 122, y, z + 116, ground));
                command(server, "kill @e[type=!minecraft:player]");
                command(server, String.format(java.util.Locale.ROOT, "execute positioned %.1f 186 %.1f rotated 180 0 run oror castle %s", sx, sz + 114, style));
            }));
            plan(at + 60, () -> view(mc, 100, 84, 124, 142F, 26F));
            plan(at + 700, () -> shot(mc, "k_" + style + "_1"));
            plan(at + 705, () -> view(mc, -84, 44, 112, -144F, 10F));
            plan(at + 800, () -> shot(mc, "k_" + style + "_2"));
            plan(at + 805, () -> view(mc, 0, 5, 112, 180F, -12F));
            plan(at + 880, () -> shot(mc, "k_" + style + "_3"));
            plan(at + 885, () -> view(mc, 70, 92, -112, 32F, 30F));
            plan(at + 980, () -> shot(mc, "k_" + style + "_4"));
            at += 990;
        }
        plan(at, () -> server.execute(() -> {
            sy = 230;
            int x = (int) Math.floor(sx), z = (int) Math.floor(sz);
            command(server, String.format("fill %d 230 %d %d 281 %d minecraft:air", x - 52, z - 52, x + 52, z + 52));
            command(server, String.format("fill %d 229 %d %d 229 %d minecraft:grass_block", x - 52, z - 52, x + 52, z + 52));
            command(server, String.format("fill %d 230 %d %d 231 %d minecraft:glass", x - 24, z - 24, x + 24, z + 24));
            command(server, String.format("fill %d 230 %d %d 231 %d minecraft:air", x - 23, z - 23, x + 23, z + 23));
            String[] who = {"kingdom_guard", "imperial_guard", "royal_bodyguard"};
            for (int i = 0; i < 3; i++) {
                command(server, String.format(java.util.Locale.ROOT, "summon oror_supreme_bosses:%s %.1f 230 %.1f {PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\"]}", who[i], sx - 2.5 + i * 2.5, sz + 6));
            }
        }));
        plan(at + 10, () -> view(mc, 0, 1.2, 1.2, 0F, 6F));
        plan(at + 90, () -> shot(mc, "g_guards_rest"));
        plan(at + 95, () -> view(mc, -7, 3, 6, -50F, 14F));
        plan(at + 105, () -> server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "summon minecraft:husk %.1f 230 %.1f {PersistenceRequired:1b,Tags:[\"oror_look\"]}", sx, sz + 16))));
        for (int k = 0; k < 4; k++) {
            int kk = k;
            plan(at + 120 + k * 8, () -> shot(mc, "g_common_foe_" + kk));
        }
        plan(at + 200, () -> server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "summon minecraft:ravager %.1f 230 %.1f {PersistenceRequired:1b,Tags:[\"oror_look\"],attributes:[{id:\"minecraft:generic.max_health\",base:1000d}],Health:1000f}", sx + 6, sz + 20))));
        plan(at + 202, () -> view(mc, -7, 3, 4, -45F, 12F));
        for (int k = 0; k < 5; k++) {
            int kk = k;
            plan(at + 225 + k * 12, () -> shot(mc, "g_strong_foe_" + kk));
        }
        return at + 300;
    }

    private static int purgeScenes(Minecraft mc, int from) {
        IntegratedServer server = mc.getSingleplayerServer();
        int at = from;
        plan(at, () -> server.execute(() -> {
            ServerLevel l = server.overworld();
            BlockPos p = null;
            try {
                p = (BlockPos) Class.forName("jp.oror.reborn.ci.TestGround").getMethod("dry", ServerLevel.class, int.class, int.class, int.class, int.class).invoke(null, l, (int) sx + 900, (int) sz + 900, 56, 170);
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("no ground: " + ex);
                return;
            }
            l.getChunk(p.getX() >> 4, p.getZ() >> 4);
            sx = p.getX() + 0.5;
            sz = p.getZ() + 0.5;
            sy = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getX(), p.getZ());
            command(server, String.format(java.util.Locale.ROOT, "tp %s %.1f %.1f %.1f -40 24", mc.player.getGameProfile().getName(), sx - 26, sy + 16, sz - 30));
            command(server, "time set 1000");
            command(server, "weather clear 1000000");
            note("purge at " + p.toShortString());
        }));
        // a camp: four tents of black and red about a fire
        plan(at + 500, () -> server.execute(() -> {
            ServerLevel l = server.overworld();
            for (int[] t : new int[][] {{-9, -7}, {8, -8}, {-8, 8}, {9, 7}, {0, 0}}) {
                int x = (int) Math.floor(sx) + t[0], z = (int) Math.floor(sz) + t[1], y = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                if (t[0] == 0) {
                    command(server, "setblock " + x + " " + y + " " + z + " minecraft:campfire");
                    continue;
                }
                for (int k = 0; k < 4; k++) {
                    String wool = k % 2 == 0 ? "black_wool" : "red_wool";
                    command(server, String.format("fill %d %d %d %d %d %d minecraft:%s", x - 3 + k, y + k, z - 3, x - 3 + k, y + k, z + 3, wool));
                    command(server, String.format("fill %d %d %d %d %d %d minecraft:%s", x + 3 - k, y + k, z - 3, x + 3 - k, y + k, z + 3, wool));
                }
            }
            for (int i = 0; i < 14; i++) {
                String who = i % 4 == 3 ? "vindicator" : i % 7 == 5 ? "witch" : "pillager";
                double a = i * 0.9, r = 4 + i % 4 * 2;
                command(server, String.format(java.util.Locale.ROOT, "execute positioned %.1f %.1f %.1f positioned over motion_blocking_no_leaves run summon minecraft:%s ~ ~ ~ {PersistenceRequired:1b}", sx + Math.cos(a) * r, sy, sz + Math.sin(a) * r, who));
            }
        }));
        plan(at + 560, () -> {
            mc.options.hideGui = false;
            server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "execute positioned %.1f %.1f %.1f run oror purge start", sx, sy, sz)));
        });
        plan(at + 640, () -> shot(mc, "q0_warning"));
        // from now on the waves are not waited for
        for (int k = 0; k < 40; k++) {
            plan(at + 1000 + k * 40, () -> server.execute(() -> {
                try {
                    java.lang.reflect.Field f = Class.forName("jp.oror.reborn.purge.Purge").getDeclaredField("now");
                    f.setAccessible(true);
                    Object op = f.get(null);
                    if (op != null) {
                        java.lang.reflect.Field h = op.getClass().getDeclaredField("hell");
                        h.setAccessible(true);
                        h.setBoolean(op, true);
                    }
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("purge: " + ex);
                }
            }));
        }
        plan(at + 785, () -> shot(mc, "q1_first_wave"));
        plan(at + 860, () -> beside(mc, purgeUnit("army", e -> true), 9, 4));
        plan(at + 880, () -> shot(mc, "q2_soldiers"));
        java.util.function.Predicate<Entity> flies = e -> net.minecraft.world.entity.EntityType.getKey(e.getType()).getPath().matches("mi_28|ah_6");
        for (int k = 0; k < 18; k++) {
            int kk = k, t = at + 1000 + k * 170;
            plan(t, () -> {
                Entity g = purgeUnit("generals", e -> true), h = purgeUnit("machines", flies), v = purgeUnit("machines", flies.negate());
                Entity e = kk % 3 == 0 && g != null ? g : kk % 3 == 1 && h != null ? h : v != null ? v : g;
                beside(mc, e, e == g ? 6 : 11, e == g ? 2.5 : 4);
                note("purge view " + kk + ": " + (e == null ? "the camp" : net.minecraft.world.entity.EntityType.getKey(e.getType()).getPath()));
            });
            plan(t + 14, () -> shot(mc, String.format("q3_battle_%02d", kk)));
            if (k % 3 == 2) {
                plan(t + 80, () -> view(mc, -30, 20, -34, -41F, 26F));
                plan(t + 100, () -> shot(mc, String.format("q4_wide_%02d", kk)));
            }
        }
        return at + 1000 + 18 * 170 + 60;
    }

    private static int r113Scenes(Minecraft mc, int from) {
        int at = from;
        IntegratedServer server = mc.getSingleplayerServer();
        // the court
        plan(at, () -> {
            mc.options.hideGui = true;
            view(mc, -3.5, -0.2, 1.2, 0F, 6F);
        });
        plan(at + 40, () -> shot(mc, "r1_court_a"));
        plan(at + 42, () -> view(mc, 4, -0.2, 1.2, 0F, 6F));
        plan(at + 70, () -> shot(mc, "r1_court_b"));
        plan(at + 72, () -> view(mc, 0, 0, 11, 180F, 4F));
        plan(at + 100, () -> shot(mc, "r1_court_back"));
        plan(at + 102, () -> {
            view(mc, 0, 0, 0, 0F, 8F);
            swing(mc, 0);
        });
        plan(at + 106, () -> shot(mc, "r1_court_swing_1"));
        plan(at + 111, () -> shot(mc, "r1_court_swing_2"));
        plan(at + 114, () -> view(mc, -20, 0, -20, -40F, 4F));
        plan(at + 140, () -> shot(mc, "r1_court_far"));
        at += 150;
        // the people, seven at a time
        for (int k = 0; k < PEOPLE.length; k += 7) {
            int k0 = k;
            plan(at, () -> server.execute(() -> {
                command(server, "kill @e[tag=oror_look]");
                for (int i = 0; i < 7 && k0 + i < PEOPLE.length; i++) {
                    command(server, String.format(java.util.Locale.ROOT, "summon oror_supreme_bosses:%s %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\"]}",
                        PEOPLE[k0 + i], sx - 6 + i * 2, (int) sy, sz + 6));
                }
            }));
            plan(at + 1, () -> view(mc, 0, 0, 0, 0F, 5F));
            plan(at + 45, () -> shot(mc, "r2_people_" + k0 / 7));
            if (k0 == 21) {
                // a talk with the guild's desk, with the arena's master, with the inn
                for (int i = 0; i < 3; i++) {
                    int n = i;
                    plan(at + 50 + i * 90, () -> {
                        mc.options.hideGui = false;
                        view(mc, -6 + n * 2, 0, 4, 0F, 5F);
                    });
                    plan(at + 70 + i * 90, () -> {
                        Entity e = mc.level.getEntities(mc.player, mc.player.getBoundingBox().inflate(5)).stream().filter(x -> x instanceof LivingEntity).min(java.util.Comparator.comparingDouble(x -> x.distanceToSqr(mc.player))).orElse(null);
                        note("talk with " + e);
                        if (e != null) {
                            screenDriver = q -> {
                                if (q == 45) {
                                    shot(mc, "r3_talk_" + n);
                                } else if (q == 55 && mc.screen != null) {
                                    mc.screen.onClose();
                                }
                            };
                            mc.gameMode.interact(mc.player, e, InteractionHand.MAIN_HAND);
                        }
                    });
                }
                at += 280;
            }
            at += 55;
        }
        // films, then every domain
        String[] gods = java.util.Arrays.stream(godsWaza()).map(x -> x.substring(0, x.lastIndexOf('_'))).distinct().toArray(String[]::new);
        for (int k = 0; k < gods.length; k++) {
            String g = gods[k];
            int t0 = at;
            boolean film = k % 4 == 0;
            plan(t0, () -> wazaStage(mc, g));
            plan(t0 + 6, () -> {
                mc.options.hideGui = false;
                view(mc, 0, 0.2, 0, 0F, 0F);
                server.execute(() -> {
                    if (wazaDummy != null) {
                        wazaDummy.discard();
                    }
                    if (wazaCaster != null) {
                        wazaCaster.setNoAi(true);
                    }
                });
            });
            int q = t0 + 24;
            if (film) {
                plan(q, () -> server.execute(() -> look(server, mc, "oror domain film intro")));
                for (int i = 0; i < 5; i++) {
                    int n = i;
                    plan(q + 14 + i * 28, () -> shot(mc, "r4_film_" + g + "_" + n));
                }
                q += 172;
            }
            int q0 = q;
            plan(q0, () -> server.execute(() -> look(server, mc, "oror domain open")));
            plan(q0 + 26, () -> shot(mc, "r5_domain_" + g + "_a"));
            plan(q0 + 56, () -> shot(mc, "r5_domain_" + g + "_b"));
            plan(q0 + 82, () -> view(mc, 3, 0.6, -2, 8F, -4F));
            plan(q0 + 108, () -> shot(mc, "r5_domain_" + g + "_c"));
            plan(q0 + 112, () -> server.execute(() -> {
                if (wazaCaster != null) {
                    wazaCaster.discard();
                }
            }));
            at = q0 + 128;
        }
        return at + 10;
    }

    private static int cueScenes(Minecraft mc, int from) {
        int at = from;
        java.util.Map<?, ?> book;
        try {
            book = (java.util.Map<?, ?>) Class.forName("jp.oror.reborn.waza.Waza").getField("BY_ID").get(null);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("cues: " + ex);
            return at;
        }
        String[] ids = godsWaza();
        for (int k = 0; k < ids.length; k += 5) {
            String id = ids[k], character = id.substring(0, id.lastIndexOf('_'));
            int wu, al, len;
            try {
                Object w = book.get(id);
                wu = ((Number) w.getClass().getMethod("windup").invoke(w)).intValue();
                al = ((Number) w.getClass().getMethod("activeLength").invoke(w)).intValue();
                len = ((Number) w.getClass().getMethod("length").invoke(w)).intValue();
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("cue " + id + ": " + ex);
                continue;
            }
            int t0 = at;
            plan(t0, () -> wazaStage(mc, character));
            plan(t0 + 30, () -> {
                mc.options.hideGui = false;
                view(mc, 3.5, 0.3, 0, 14F, 2F);
            });
            plan(t0 + 45, () -> wazaStart(mc, id));
            int[] when = {Math.max(2, wu / 2), wu - 5, wu + 3, wu + al + 6};
            for (int i = 0; i < 4; i++) {
                int n = i;
                plan(t0 + 45 + when[i] - 2, () -> view(mc, 3.5, 0.3, 0, 14F, 2F));
                plan(t0 + 45 + when[i] + 1, () -> shot(mc, "r6_cue_" + character + "_" + n));
            }
            at = t0 + 45 + len + 25;
        }
        // the capital: where the people live and work
        String[][] who = {{"mirei", "178", "65", "-66"}, {"gozo", "64", "65", "-147"}, {"hanaen", "172", "65", "48"}, {"clemens", "-178", "67", "58"}, {"mangan", "-180", "65", "236"}, {"noel", "14", "65", "178"},
            {"shirin", "206", "65", "-214"}, {"sephilia", "-240", "65", "170"}};
        IntegratedServer server = mc.getSingleplayerServer();
        for (int k = 0; k < who.length; k++) {
            String[] w = who[k];
            int t0 = at, n = k;
            plan(t0, () -> server.execute(() -> {
                try {
                    Object site = Class.forName("jp.oror.reborn.citadel.CitadelSites").getMethod("capital").invoke(null);
                    if (site == null) {
                        note("no capital yet");
                        return;
                    }
                    BlockPos p = (BlockPos) site.getClass().getMethod("toWorld", int.class, int.class, int.class).invoke(site, Integer.parseInt(w[1]), Integer.parseInt(w[2]), Integer.parseInt(w[3]));
                    String name = mc.player.getGameProfile().getName();
                    command(server, String.format(java.util.Locale.ROOT, "tp %s %.1f %.1f %.1f facing %.1f %.1f %.1f", name, p.getX() + 0.5, p.getY() + 1.5, p.getZ() + 6.5, p.getX() + 0.5, p.getY() + 1.0, p.getZ() + 0.5));
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("capital: " + ex);
                }
            }));
            int wait = k == 0 ? 900 : 420;
            // looked at where they are now
            plan(t0 + wait - 30, () -> server.execute(() -> {
                ServerPlayer p = server.getPlayerList().getPlayer(mc.player.getUUID());
                Entity e = p.level().getEntities(p, p.getBoundingBox().inflate(40), x -> net.minecraft.world.entity.EntityType.getKey(x.getType()).getPath().equals(w[0])).stream().findFirst().orElse(null);
                note(w[0] + " " + (e == null ? "is not there" : "at " + e.blockPosition().toShortString()));
                if (e != null) {
                    net.minecraft.world.phys.Vec3 f = e.getLookAngle();
                    command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f facing %.2f %.2f %.2f", mc.player.getGameProfile().getName(), e.getX() + f.x * 3.2, e.getY() + 0.3, e.getZ() + f.z * 3.2, e.getX(), e.getY() + 1.1, e.getZ()));
                }
            }));
            plan(t0 + wait, () -> {
                mc.options.hideGui = false;
                shot(mc, "r7_capital_" + n + "_" + w[0]);
            });
            at = t0 + wait + 10;
        }
        return at + 10;
    }

    /** A command as from where the player stands. */
    private static void look(IntegratedServer server, Minecraft mc, String c) {
        ServerPlayer p = server.getPlayerList().getPlayer(mc.player.getUUID());
        if (p != null) {
            server.getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(4), c);
        }
    }

    /** (r94) Every god still on the stage, seen from the front, the right front and behind. */
    private static int portraitScenes(Minecraft mc, int from) {
        int at = from;
        int k = 0;
        java.util.List<String> all = new java.util.ArrayList<>();
        for (String id : godsWaza()) {
            all.add(id.substring(0, id.lastIndexOf('_')));
        }
        // (r113) and the people of the realm and the king's court, redrawn as the gods were
        all.addAll(java.util.List.of(("hanaen shirin qualia byakuto rurika grete juno leohart chiho lyselia fioretta shiori sephilia sakuma serephia orvio phronophoros "
            + "axiom mangan verinoea metsuen mirei gozo noel togo tomari kinsei lunaria iroha homura genzo mitsuba sawarabi clemens kuro kingdom_guard imperial_guard "
            + "royal_bodyguard royal_mage royal_archmage royal_sage villager_general villager_king").split(" ")));
        for (String character : all) {
            int kk = k++;
            int t0 = at;
            PLAN.put(t0, () -> {
                wazaStage(mc, character);
                IntegratedServer server = mc.getSingleplayerServer();
                server.execute(() -> {
                    if (wazaDummy != null) {
                        wazaDummy.discard();
                    }
                    if (wazaCaster != null) {
                        wazaCaster.setNoAi(true);
                        wazaCaster.setYRot(180F);
                        wazaCaster.setYHeadRot(180F);
                        wazaCaster.setYBodyRot(180F);
                    }
                });
            });
            PLAN.put(t0 + 30, () -> portraitView(mc, 0));
            PLAN.put(t0 + 45, () -> shot(mc, String.format(java.util.Locale.ROOT, "p_%02d_%s_front", kk, character)));
            PLAN.put(t0 + 50, () -> portraitView(mc, 1));
            PLAN.put(t0 + 65, () -> shot(mc, String.format(java.util.Locale.ROOT, "p_%02d_%s_side", kk, character)));
            PLAN.put(t0 + 70, () -> portraitView(mc, 2));
            PLAN.put(t0 + 85, () -> shot(mc, String.format(java.util.Locale.ROOT, "p_%02d_%s_back", kk, character)));
            PLAN.put(t0 + 90, () -> portraitView(mc, 3));
            PLAN.put(t0 + 105, () -> shot(mc, String.format(java.util.Locale.ROOT, "p_%02d_%s_face", kk, character)));
            at = t0 + 115;
        }
        note("portraits planned to tick " + at);
        return at + 10;
    }

    /** (r94) The camera for a portrait: 0 front, 1 right front, 2 behind, 3 the face close. */
    private static void portraitView(Minecraft mc, int which) {
        float big = 1F;
        try {
            if (wazaCaster != null) {
                big = (Float) Class.forName("jp.oror.reborn.client.GodScale").getMethod("of", String.class)
                    .invoke(null, net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(wazaCaster.getType()).getPath());
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            big = 1F;
        }
        // (r94) the great beasts drawn many times their hitbox (GodScale): the camera stands back for the size drawn
        float h = (wazaCaster == null ? 2F : wazaCaster.getBbHeight()) * big;
        float w = (wazaCaster == null ? 0.6F : wazaCaster.getBbWidth()) * big;
        double back = 0.8 + Math.max(h * 0.9, w * 1.0);        // the pack's wide field of view: close in so the figure fills the frame
        // (r113) the long bodies reach far before their middle: the camera stood in Enkou's mouth
        if (wazaCaster != null && java.util.Set.of("enkou", "bahamut", "kurma", "eomaia", "demiurgos", "teia", "hephaistos", "chaos")
            .contains(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(wazaCaster.getType()).getPath())) {
            back = 1.5 + Math.max(h, w) * 1.9;
        }
        double eye = wazaCaster == null ? 1.6 : wazaCaster.getEyeHeight();
        // (r94) never below the ground (Mels, half a block high, had the camera in the floor): looking down at the small
        double dy = Math.max(0.0, h * 0.5 - 1.6 + 0.2);
        float pitch = h < 1.2F ? 35F : 0F;
        if (h < 1.2F) {
            back = 2.2;
        }
        switch (which) {
            case 0 -> view(mc, 0, dy, 10 - back, 0F, pitch);
            case 1 -> view(mc, back * 0.62, dy, 10 - back * 0.78, 38F, pitch);
            case 2 -> view(mc, 0, dy, 10 + back, 180F, pitch);
            default -> view(mc, 0, eye - 1.6, 10 - Math.max(1.4, w * 0.9 + 0.9), 0F, 0F);
        }
    }

    private static int wazaScenes(Minecraft mc, int from, String[] list, String prefix) {
        int at = from;
        java.util.Map<?, ?> book;
        try {
            book = (java.util.Map<?, ?>) Class.forName("jp.oror.reborn.waza.Waza").getField("BY_ID").get(null);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("waza: " + ex);
            return at;
        }
        int k = 0;
        for (String id : list) {
            Object w = book.get(id);
            if (w == null) {
                note("waza: no " + id);
                continue;
            }
            int windup, active, first;
            String character;
            try {
                windup = ((Number) w.getClass().getMethod("windup").invoke(w)).intValue();
                active = ((Number) w.getClass().getMethod("activeLength").invoke(w)).intValue();
                int[] hits = (int[]) w.getClass().getMethod("hits").invoke(w);
                first = hits.length > 0 ? hits[0] : Math.max(1, Math.round(active * 0.3F));
                character = (String) w.getClass().getMethod("character").invoke(w);
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("waza " + id + ": " + ex);
                continue;
            }
            int kk = k++;
            int t0 = at;
            PLAN.put(t0, () -> wazaStage(mc, character));
            PLAN.put(t0 + 30, () -> wazaView(mc));
            PLAN.put(t0 + 40, () -> wazaStart(mc, id));
            int tw = t0 + 40 + Math.max(1, windup - 1), ts = t0 + 40 + windup + first + 1, ta = t0 + 40 + windup + Math.max(first + 3, active - 2);
            // (r94) the camera back in its place before each still: a song or a blast had thrown the watching player off the
            // stage (Bahamut's song, a forest)
            for (int st : new int[]{tw, ts, ta}) {
                if (st - 2 > t0 + 40) {
                    PLAN.putIfAbsent(st - 2, () -> wazaView(mc));
                }
            }
            PLAN.put(tw, () -> shot(mc, String.format(java.util.Locale.ROOT, "%s_%02d_%s_w", prefix, kk, id)));
            PLAN.put(ts, () -> shot(mc, String.format(java.util.Locale.ROOT, "%s_%02d_%s_s", prefix, kk, id)));
            PLAN.put(ta, () -> shot(mc, String.format(java.util.Locale.ROOT, "%s_%02d_%s_a", prefix, kk, id)));
            at = t0 + 40 + windup + active + 30;
        }
        note("waza scenes planned to tick " + at);
        return at + 10;
    }

    private static net.minecraft.world.entity.Mob wazaCaster, wazaDummy;

    /**
     * (058) Of the 123 relic techniques, sixteen of many kinds (blade lines and waves, beams, words, thunder, the colour
     * tag, wings and domes, spikes, rains of arrows, rings and clocks, trees, fists, units), each used by the player
     * itself with the weapon in hand (seen from behind it), caught while readied (the warning and the gathering light),
     * at its release, and later; then two tooltips of the rewritten relics, and the gauge over the hotbar.
     */
    private static final String[][] RELIC = {{"kokuhaku_weapon", "0"}, {"kokuhaku_weapon", "2"}, {"riha_weapon", "0"}, {"elseria_weapon", "1"},
        {"valeria_weapon", "0"}, {"nortia_weapon", "0"}, {"savior_weapon", "2"}, {"kurma_weapon", "0"}, {"teia_weapon", "2"}, {"bahamut_weapon", "0"},
        {"ouroboros_weapon", "2"}, {"yggdrasil_weapon", "2"}, {"demiurgos_weapon", "2"}, {"brutality_weapon", "2"}, {"lucifara_weapon", "1"},
        {"chaos_weapon", "1"}};

    private static int relicScenes(Minecraft mc, int from) {
        int at = from;
        Class<?> v9;
        try {
            v9 = Class.forName("jp.oror.reborn.relic.RelicV9");
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("relic: " + ex);
            return at;
        }
        int k = 0;
        for (String[] r : RELIC) {
            int slot = Integer.parseInt(r[1]);
            int windup, forming;
            try {
                Object[] ts = (Object[]) v9.getMethod("of", String.class).invoke(null, r[0]);
                Object t = ts[slot];
                windup = ((Number) t.getClass().getMethod("windup").invoke(t)).intValue();
                forming = ((Number) t.getClass().getMethod("forming").invoke(t)).intValue();
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("relic " + r[0] + "#" + slot + ": " + ex);
                continue;
            }
            int kk = k++;
            int t0 = at;
            String name = String.format(java.util.Locale.ROOT, "70_%02d_%s_%d", kk, r[0].replace("_weapon", ""), slot);
            PLAN.put(t0, () -> relicStage(mc, r[0]));
            PLAN.put(t0 + 25, () -> relicStart(mc, slot));
            PLAN.put(t0 + 25 + Math.max(2, windup - 3), () -> shot(mc, name + "_ready"));
            PLAN.put(t0 + 25 + windup + 4, () -> shot(mc, name + "_release"));
            PLAN.put(t0 + 25 + windup + 14, () -> shot(mc, name + "_later"));
            if (slot == 2) {
                PLAN.put(t0 + 25 + windup + Math.max(24, forming), () -> shot(mc, name + "_finish"));
            }
            at = t0 + 25 + windup + Math.max(30, forming + 20) + 20;
        }
        // the gauge over the hotbar, then two rewritten tooltips (a weapon's, a legend's)
        int g = at;
        PLAN.put(g, () -> {
            relicStage(mc, "kokuhaku_weapon");
            mc.options.hideGui = false;
        });
        PLAN.put(g + 20, () -> shot(mc, "71_relic_gauge"));
        // the play stands still while a screen is up: each tooltip screen takes its own picture and closes itself
        PLAN.put(g + 30, () -> mc.setScreen(new RelicTip(r("kokuhaku_weapon"), "72_tooltip_weapon")));
        PLAN.put(g + 32, () -> mc.setScreen(new RelicTip(r("kokuhaku_legend"), "73_tooltip_legend")));
        PLAN.put(g + 34, () -> mc.setScreen(new RelicTip(r("savior_charm"), "74_tooltip_charm")));
        PLAN.put(g + 36, () -> mc.setScreen(new RelicTip(r("riha_focus"), "75_tooltip_focus")));
        PLAN.put(g + 75, () -> {
            mc.setScreen(null);
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            mc.options.hideGui = true;
        });
        note("relic scenes planned to tick " + (g + 80));
        return g + 85;
    }

    /** (r117) All 123 techniques, how the body goes with them: from before and a little aside, while it gathers, at the stroke, and at the last movement. */
    private static int motionScenes(Minecraft mc, int from) {
        int at = from;
        Class<?> v9;
        List<String> weapons = new java.util.ArrayList<>();
        try {
            v9 = Class.forName("jp.oror.reborn.relic.RelicV9");
            for (Object k : ((java.util.Map<?, ?>) v9.getField("RELICS").get(null)).keySet()) {
                if (k.toString().endsWith("_weapon")) {
                    weapons.add(k.toString());
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("motions: " + ex);
            return at;
        }
        for (String w : weapons) {
            int t0 = at;
            PLAN.put(t0, () -> {
                relicStage(mc, w);
                mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
            });
            at += 22;
            for (int slot = 0; slot < 3; slot++) {
                int windup, forming, s = slot, a = at;
                try {
                    Object t = ((Object[]) v9.getMethod("of", String.class).invoke(null, w))[slot];
                    windup = ((Number) t.getClass().getMethod("windup").invoke(t)).intValue();
                    forming = ((Number) t.getClass().getMethod("forming").invoke(t)).intValue();
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("motions " + w + "#" + slot + ": " + ex);
                    continue;
                }
                String name = "90_" + w.replace("_weapon", "") + "_" + slot;
                PLAN.put(a, () -> relicStart(mc, s));
                if (slot > 0) {
                    PLAN.put(a + windup / 2, () -> shot(mc, name + "a"));
                }
                PLAN.put(a + windup + 1, () -> shot(mc, name + "b"));
                if (slot == 2) {
                    PLAN.put(a + windup + forming + 1, () -> shot(mc, name + "c"));
                }
                at = a + windup + (slot == 2 ? forming : 0) + 46;
            }
        }
        return at + 20;
    }

    /** (r117) Five crowning attacks through their acts: the stance, the gathering, the cut in black and white, the silence, the breaking, what is left. */
    private static int ultScenes(Minecraft mc, int from) {
        int at = from;
        for (String u : new String[] {"kokuhaku", "elseria", "ouroboros", "valeria", "teia"}) {
            int t0 = at;
            PLAN.put(t0, () -> relicStage(mc, u + "_weapon"));
            PLAN.put(t0 + 30, () -> mc.getSingleplayerServer().execute(() -> command(mc.getSingleplayerServer(), "execute as " + mc.player.getGameProfile().getName() + " at @s run oror ultimate " + u)));
            int k = 0;
            for (int t : new int[] {12, 34, 50, 62, 66, 76, 86, 92, 106}) {
                String name = "80_" + u + "_" + (++k);
                PLAN.put(t0 + 30 + t, () -> shot(mc, name));
            }
            at = t0 + 30 + 150;
        }
        return at;
    }

    private static net.minecraft.world.item.ItemStack r(String id) {
        try {
            Object items = Class.forName("jp.oror.reborn.CharacterRelics").getField("ITEMS").get(null);
            Object holder = ((java.util.Map<?, ?>) items).get(id);
            return new net.minecraft.world.item.ItemStack((net.minecraft.world.item.Item) holder.getClass().getMethod("get").invoke(holder));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("relic item " + id + ": " + ex);
            return net.minecraft.world.item.ItemStack.EMPTY;
        }
    }

    /** A screen that shows only a relic's tooltip, as the inventory shows it (the tooltip event's lines too). */
    private static final class RelicTip extends Screen {
        private final net.minecraft.world.item.ItemStack stack;
        private final String name;
        private int frames;

        RelicTip(net.minecraft.world.item.ItemStack stack, String name) {
            super(net.minecraft.network.chat.Component.literal("relic"));
            this.stack = stack;
            this.name = name;
        }

        @Override
        public void render(net.minecraft.client.gui.GuiGraphics g, int mx, int my, float partial) {
            g.fill(0, 0, this.width, this.height, 0xFF202028);
            g.renderTooltip(this.font, this.stack, 6, 14);
            // the CI client draws only a few frames a second: the popup watcher closes a screen after 100 ticks
            if (++this.frames == 6) {
                shot(Minecraft.getInstance(), this.name);
            } else if (this.frames == 10) {
                Minecraft.getInstance().setScreen(null);
            }
        }

        @Override
        public boolean isPauseScreen() {
            return false;
        }
    }

    /** (058) The player on the stage with the relic weapon, a husk ten blocks before it, seen from behind. */
    private static void relicStage(Minecraft mc, String weapon) {
        IntegratedServer server = mc.getSingleplayerServer();
        mc.options.hideGui = true;
        mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
        mc.player.getAbilities().flying = false;
        net.minecraft.world.item.ItemStack stack = r(weapon);
        String name = mc.player.getGameProfile().getName();
        server.execute(() -> {
            ServerLevel level = server.overworld();
            clearStage(level);
            // the throne scene left the player a spectator: a technique is never readied by one
            command(server, "gamemode creative " + name);
            command(server, "weather clear 1000000");
            command(server, "time set noon");
            command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 8", name, sx, sy + 0.1, sz + 2));
            ServerPlayer sp = server.getPlayerList().getPlayerByName(name);
            if (sp != null) {
                sp.getAbilities().flying = false;
                sp.onUpdateAbilities();
                sp.setItemInHand(InteractionHand.MAIN_HAND, stack.copy());
                sp.setHealth(sp.getMaxHealth());
            }
            net.minecraft.world.entity.Mob d = net.minecraft.world.entity.EntityType.HUSK.create(level);
            if (d != null) {
                d.moveTo(sx, (int) sy, sz + 9, 180F, 0F);
                d.setNoAi(true);
                d.setPersistenceRequired();
                d.addTag("oror_look");
                level.addFreshEntity(d);
            }
        });
    }

    private static void relicStart(Minecraft mc, int slot) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        server.execute(() -> {
            try {
                ServerPlayer sp = server.getPlayerList().getPlayerByName(name);
                Object ok = Class.forName("jp.oror.reborn.relic.RelicTech").getMethod("start", ServerPlayer.class, int.class, boolean.class)
                    .invoke(null, sp, slot, true);
                note("relic technique " + slot + " started: " + ok);
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("relic start: " + ex);
            }
        });
    }

    /** (057) The character alone on the stage (z + 10, facing the camera's side), a husk before it. */
    private static void wazaStage(Minecraft mc, String character) {
        IntegratedServer server = mc.getSingleplayerServer();
        mc.options.hideGui = true;
        server.execute(() -> {
            ServerLevel level = server.overworld();
            clearStage(level);
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 48, sy - 12, sz - 24, sx + 48, sy + 40, sz + 48),
                x -> x.getTags().contains("oror_look") || x.getTags().contains("oror_azazel"))) {
                e.discard();
            }
            command(server, "weather clear 1000000");
            command(server, "time set noon");
            try {
                java.util.Map<?, ?> types = (java.util.Map<?, ?>) Class.forName("jp.oror.reborn.OrorReborn").getField("TYPES").get(null);
                Object holder = types.get(character);
                // (r113) the realm's people and its court are not among the gods' types
                net.minecraft.world.entity.EntityType<?> type = holder == null
                    ? net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.get(net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", character))
                    : (net.minecraft.world.entity.EntityType<?>) holder.getClass().getMethod("get").invoke(holder);
                Entity e = type.create(level);
                if (e instanceof net.minecraft.world.entity.Mob m) {
                    m.moveTo(sx, (int) sy, sz + 10, 180F, 0F);
                    m.setYHeadRot(180F);
                    m.setYBodyRot(180F);
                    m.setPersistenceRequired();
                    m.addTag("oror_look");
                    level.addFreshEntity(m);
                    wazaCaster = m;
                    Class<?> supreme = Class.forName("jp.oror.reborn.SupremeEntity");
                    if (supreme.isInstance(m)) {
                        Class.forName("jp.oror.reborn.waza.WazaEngine").getMethod("testMode", supreme, boolean.class).invoke(null, m, true);
                    }
                }
                net.minecraft.world.entity.Mob d = net.minecraft.world.entity.EntityType.HUSK.create(level);
                if (d != null) {
                    d.moveTo(sx, (int) sy, sz + 10 - 4.5 - (wazaCaster == null ? 0 : wazaCaster.getBbWidth() * 0.5), 0F, 0F);
                    d.setNoAi(true);
                    d.setPersistenceRequired();
                    d.addTag("oror_look");
                    d.addTag("oror_waza_dummy");
                    level.addFreshEntity(d);
                    wazaDummy = d;
                }
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("waza stage " + character + ": " + ex);
            }
        });
    }

    /** (057) The camera at the character's right front, back far enough for its size. */
    private static void wazaView(Minecraft mc) {
        float big = 1F;
        try {
            if (wazaCaster != null) {
                big = (Float) Class.forName("jp.oror.reborn.client.GodScale").getMethod("of", String.class)
                    .invoke(null, net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(wazaCaster.getType()).getPath());
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            big = 1F;
        }
        // (r94) the great beasts drawn many times their hitbox: the camera stands back for the size drawn
        float h = (wazaCaster == null ? 2F : wazaCaster.getBbHeight()) * big;
        if (h < 1.2F) {
            // (r94) the small gods (Mels, half a block) close up, from above, so what they grow and wield can be seen
            view(mc, 1.3, 0.0, 10 - 1.9, 33F, 38F);
            return;
        }
        double back = 5 + h * 1.6;
        view(mc, back * 0.55, 1.2 + h * 0.55, 10 - back * 0.85, 33F, 8F);
        // (r94) the watching player struck by the technique wore its effects: their swirls drew at the eye as purple blocks
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        server.execute(() -> command(server, "effect clear " + name));
    }

    private static void wazaStart(Minecraft mc, String id) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            try {
                Class<?> book = Class.forName("jp.oror.reborn.waza.Waza");
                Object w = ((java.util.Map<?, ?>) book.getField("BY_ID").get(null)).get(id);
                // (r93) start(Mob, ...) since the royals cast too (it was start(SupremeEntity, ...): no technique was started)
                java.lang.reflect.Method start;
                try {
                    start = Class.forName("jp.oror.reborn.waza.WazaEngine").getMethod("start", net.minecraft.world.entity.Mob.class, book,
                        net.minecraft.world.entity.LivingEntity.class, boolean.class);
                } catch (NoSuchMethodException old) {
                    start = Class.forName("jp.oror.reborn.waza.WazaEngine").getMethod("start", Class.forName("jp.oror.reborn.SupremeEntity"), book,
                        net.minecraft.world.entity.LivingEntity.class, boolean.class);
                }
                start.invoke(null, wazaCaster, w, wazaDummy, true);
                note("waza " + id + " started on " + (wazaCaster == null ? "-" : wazaCaster.getName().getString()));
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("waza start " + id + ": " + ex);
            }
        });
    }

    /** (056) Azazel (an evoker made the rebel lord) alone on the stage, facing the camera's side. */
    private static void soloAzazel(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        mc.options.hideGui = true;
        server.execute(() -> {
            ServerLevel level = server.overworld();
            clearStage(level);
            command(server, "weather clear 1000000");
            command(server, "time set noon");
            net.minecraft.world.entity.monster.Evoker ev = net.minecraft.world.entity.EntityType.EVOKER.create(level);
            if (ev == null) {
                return;
            }
            ev.moveTo(sx, (int) sy, sz + 10, 180F, 0F);
            ev.setYHeadRot(180F);
            ev.setYBodyRot(180F);
            ev.setNoAi(true);
            ev.setInvulnerable(true);
            ev.setPersistenceRequired();
            ev.addTag("oror_look");
            ev.addTag("oror_azazel");
            try {
                Class.forName("jp.oror.reborn.king.RebelLord").getMethod("makeLord", net.minecraft.world.entity.Mob.class, boolean.class).invoke(null, ev, false);
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("azazel: " + ex);
            }
            level.addFreshEntity(ev);
            note(String.format(java.util.Locale.ROOT, "azazel on the stage: scale %.2f, name %s", ev.getScale(), ev.getCustomName() == null ? "-" : ev.getCustomName().getString()));
        });
    }

    /**
     * (056) Everything but the player taken off the stage: the soldiers, mages and creatures of the earlier scenes
     * (in the first look at the new Azazel they were still there, and set on him the moment he stood: he was not seen).
     */
    private static void clearStage(ServerLevel level) {
        for (Entity e : level.getEntities((Entity) null, new AABB(sx - 80, sy - 16, sz - 48, sx + 80, sy + 48, sz + 80),
            x -> !(x instanceof net.minecraft.world.entity.player.Player) && !x.getTags().contains("oror_azazel")
                && (x instanceof net.minecraft.world.entity.LivingEntity || x instanceof net.minecraft.world.entity.projectile.Projectile
                    || x instanceof net.minecraft.world.entity.item.ItemEntity || x instanceof net.minecraft.world.entity.LightningBolt
                    || x instanceof net.minecraft.world.entity.ExperienceOrb || x instanceof net.minecraft.world.entity.projectile.EvokerFangs))) {
            e.discard();
        }
    }

    /** (056) What the client draws Azazel with (his name is seen by the client; his tags are not), and where he stands. */
    private static void azazelSeen(Minecraft mc) {
        List<String> lines = new ArrayList<>();
        for (Entity e : mc.level.entitiesForRendering()) {
            if (e.getCustomName() != null && e.getCustomName().getString().contains("アザゼル")) {
                lines.add(String.format(java.util.Locale.ROOT, "%s at %.1f %.1f %.1f alive %s -> %s", e.getCustomName().getString(), e.getX() - sx,
                    e.getY() - sy, e.getZ() - sz, e.isAlive(), mc.getEntityRenderDispatcher().getRenderer(e).getClass().getName()));
            }
        }
        note("azazel seen: " + lines);
    }

    /** (056) One of Azazel's arts sent to him as the server sends it (its motion only: no one is struck). */
    private static void azazelArt(Minecraft mc, String id, int windup, int length) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            ServerLevel level = server.overworld();
            clearStage(level);
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 5, sy - 3, sz + 5, sx + 5, sy + 12, sz + 15),
                x -> x.getTags().contains("oror_azazel"))) {
                try {
                    Class.forName("jp.oror.reborn.show.TechniqueShow").getMethod("send", Entity.class, String.class, int.class, int.class, int.class, int.class)
                        .invoke(null, e, "move:azazel_" + id, 0, windup, length, -1);
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("azazel art " + id + ": " + ex);
                }
            }
        });
    }

    /** (055) One villager king alone on the stage in a form and stance. */
    private static void soloKing(Minecraft mc, int phase, int stance, float life) {
        IntegratedServer server = mc.getSingleplayerServer();
        mc.options.hideGui = true;
        server.execute(() -> {
            // the kings of the earlier scenes taken away outright: /kill only sends them back from death (they
            // return), and the divine one's storm stopped, so that one king alone stands in clear daylight
            ServerLevel level = server.overworld();
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 48, sy - 12, sz - 24, sx + 48, sy + 40, sz + 48),
                x -> x.getTags().contains("oror_look") || x.getType().toString().contains("villager_king")
                    || x instanceof net.minecraft.world.entity.monster.Vex || x instanceof net.minecraft.world.entity.LightningBolt)) {
                e.discard();
            }
            command(server, "weather clear 1000000");
            command(server, "time set noon");
            command(server, String.format(java.util.Locale.ROOT,
                "summon oror_supreme_bosses:villager_king %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\",\"oror_king_solo\"]}",
                sx, (int) sy, sz + 10));
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 5, sy - 3, sz + 5, sx + 5, sy + 12, sz + 15),
                x -> x.getTags().contains("oror_king_solo"))) {
                setForm(level, e, phase, stance, life, false);
            }
        });
    }

    /** (055) A move sent to the king on the stage, as the server sends it when he does it. */
    private static void kingMove(Minecraft mc, String id, int windup, int length) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            ServerLevel level = server.overworld();
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 5, sy - 3, sz + 5, sx + 5, sy + 12, sz + 15),
                x -> x.getTags().contains("oror_king_solo"))) {
                try {
                    Class.forName("jp.oror.reborn.show.TechniqueShow").getMethod("send", Entity.class, String.class, int.class, int.class, int.class, int.class)
                        .invoke(null, e, "move:king_" + id, 0, windup, length, -1);
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("king move " + id + ": " + ex);
                }
            }
        });
    }

    /** (055) Baal Zebul's veil of flies about the king on the stage. */
    private static void kingVeil(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            ServerLevel level = server.overworld();
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 5, sy - 3, sz + 5, sx + 5, sy + 12, sz + 15),
                x -> x.getTags().contains("oror_king_solo"))) {
                try {
                    Class<?> mobC = Class.forName("jp.oror.reborn.royal.RoyalMob");
                    Class.forName("jp.oror.reborn.king.KingSouls").getMethod("veil", mobC, ServerLevel.class, int.class).invoke(null, e, level, 240);
                    note("veil of flies cast");
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("king veil: " + ex);
                }
            }
        });
    }

    /** (054) One villager king on the stage, returning from death into the form: his film under way. */
    private static void kingFilm(Minecraft mc, int phase) {
        IntegratedServer server = mc.getSingleplayerServer();
        mc.options.hideGui = false;
        view(mc, 0, 2.2, 1.0, 0F, 6F);
        server.execute(() -> {
            command(server, "kill @e[tag=oror_look]");
            command(server, String.format(java.util.Locale.ROOT,
                "summon oror_supreme_bosses:villager_king %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\",\"oror_king_film\"]}",
                sx, (int) sy, sz + 10));
            ServerLevel level = server.overworld();
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 5, sy - 3, sz + 5, sx + 5, sy + 12, sz + 15),
                x -> x.getTags().contains("oror_king_film"))) {
                setForm(level, e, phase, 0, 1F, true);
            }
        });
    }

    private static void setForm(ServerLevel level, Entity e, int phase, int stance, float life, boolean film) {
        boolean scythe = stance != 0;
        try {
            Class<?> mobC = Class.forName("jp.oror.reborn.royal.RoyalMob");
            Class<?> forms = Class.forName("jp.oror.reborn.king.KingForms");
            Object sov = mobC.getMethod("sovereign").invoke(e);
            net.minecraft.nbt.CompoundTag t = new net.minecraft.nbt.CompoundTag();
            t.putInt("Phase", phase);
            sov.getClass().getMethod("load", net.minecraft.nbt.CompoundTag.class).invoke(sov, t);
            float field = ((Number) sov.getClass().getMethod("field").invoke(sov)).floatValue();
            mobC.getMethod("syncSovereign", float.class, int.class, boolean.class).invoke(e, field, phase, false);
            if (film) {
                forms.getMethod("reborn", mobC, int.class).invoke(null, e, phase);
            } else {
                forms.getMethod("strengthen", mobC, int.class).invoke(null, e, phase);
                forms.getMethod("arm", mobC, int.class).invoke(null, e, phase);
            }
            if (scythe) {
                Class.forName("jp.oror.reborn.king.KingDeeds").getMethod("switchStance", mobC, ServerLevel.class, int.class).invoke(null, e, level, stance);
            }
            if (life < 1F && !film) {
                java.lang.reflect.Field w = sov.getClass().getField("internalWrite");
                w.setBoolean(sov, true);
                ((LivingEntity) e).setHealth(((LivingEntity) e).getMaxHealth() * life);
                w.setBoolean(sov, false);
            }
            note(String.format(java.util.Locale.ROOT, "king form %d%s%s: scale %.2f, health %.0f/%.0f, holding %s", phase, scythe ? " (scythe)" : "",
                film ? " (film)" : "", ((LivingEntity) e).getScale(), ((LivingEntity) e).getHealth(), ((LivingEntity) e).getMaxHealth(),
                ((LivingEntity) e).getMainHandItem()));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("king form " + phase + ": " + ex);
        }
    }

    /** (059e) The mobs of the guard scene: a group of five on the left and five on the right, with what they hold. */
    private static final String[][] GUARDERS = {
        {"zombie", "iron_sword", ""}, {"skeleton", "bow", ""}, {"vindicator", "iron_axe", ""}, {"pillager", "crossbow", ""}, {"villager", "iron_sword", ""},
        {"husk", "iron_sword", "shield"}, {"piglin_brute", "golden_axe", ""}, {"wither_skeleton", "stone_sword", ""}, {"iron_golem", "", ""}, {"wolf", "", ""}};
    private static final String[] GUARD_MOMENTS = {"none", "guard", "parry", "block", "break", "parried"};
    /** (059f) OROR's own: five gods (three of the people's rigs, a beast's and a dragon's) and five of the kingdom's. */
    private static final String[][] OROR_GUARDERS = {
        {"oror_supreme_bosses:ferdinand"}, {"oror_supreme_bosses:riha"}, {"oror_supreme_bosses:valeria"}, {"oror_supreme_bosses:kurma"},
        // (r94) the royals armed as they stand in the capital (summoned bare, they took the unarmed boxer's guard)
        {"oror_supreme_bosses:bahamut"}, {"oror_supreme_bosses:kingdom_guard", "iron_sword", "shield"}, {"oror_supreme_bosses:imperial_guard", "iron_sword", ""},
        {"oror_supreme_bosses:royal_bodyguard", "diamond_sword", ""}, {"oror_supreme_bosses:villager_general", "netherite_sword", ""},
        {"oror_supreme_bosses:royal_mage", "iron_sword", ""}};

    /**
     * (059e) Each of a guard's moments on ten kinds of mob (MobGuard.demo: Epic Fight's animation where it animates the
     * mob, the pose of GuardPoses on Minecraft's models), the left five and the right five each seen from the front.
     */
    private static void guardScene(Minecraft mc, int t) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null || mc.player == null) {
            return;
        }
        if (t == 240) {
            spawnGuarders(mc, false);
            mc.options.hideGui = true;
            return;
        }
        int step = (t - 270) / 60, at = (t - 270) % 60;
        if (t < 270) {
            return;
        }
        // (059f) two rounds: the vanilla mobs (g..), then OROR's own gods and royals (o..)
        int round = step / GUARD_MOMENTS.length, moment0 = step % GUARD_MOMENTS.length;
        if (round >= 2) {
            if (t == 270 + 2 * GUARD_MOMENTS.length * 60 + 10) {
                finish(mc, "complete (guard only)");
            }
            return;
        }
        if (round == 1 && moment0 == 0 && at == 0) {
            spawnGuarders(mc, true);
        }
        String moment = GUARD_MOMENTS[moment0];
        String prefix = round == 0 ? "g" : "o";
        double side = round == 0 ? 6.6 : 6.8;
        if (at == 0) {
            view(mc, -side, round == 0 ? 0.9 : 1.3, round == 0 ? 14.0 : 15.0, 180F, 6F);
        } else if (at == 16 || at == 44) {
            demoGuard(mc, moment, at == 16);
        } else if ((at == 18 || at == 46) && (moment.equals("parry") || moment.equals("block") || moment.equals("break"))) {
            // (059f) the moment's effects (MobGuard.effects: the flash, the crits and sparks, the sweep), two ticks on
            shot(mc, String.format(java.util.Locale.ROOT, "%s%02d_%s_fx_%s", prefix, moment0 + 1, moment, at == 18 ? "a" : "b"));
        } else if (at == 28) {
            shot(mc, String.format(java.util.Locale.ROOT, "%s%02d_%s_a", prefix, moment0 + 1, moment));
        } else if (at == 30) {
            view(mc, side, round == 0 ? 0.9 : 1.3, round == 0 ? 14.0 : 15.0, 180F, 6F);
        } else if (at == 56) {
            shot(mc, String.format(java.util.Locale.ROOT, "%s%02d_%s_b", prefix, moment0 + 1, moment));
        }
    }

    /** (r65) The motions compared: Epic Fight's own (on husks, its body) and EfMotion's (a royal guard, an armed villager). */
    private static final String[] MOTIONS = {"efn:biped/nf_sword/nf_sword_auto1", "efn:biped/nf_sword/nf_sword_auto2", "efn:biped/nf_sword/nf_sword_auto3",
        "epicfight:biped/combat/sword_auto1", "epicfight:biped/skill/guard_sword", "epicfight:biped/skill/guard_sword_hit_active1",
        "epicfight:biped/skill/guard_sword_hit", "epicfight:biped/combat/hit_long",
        // (r65, the user: "ローリング回避とか スキル系色々あったでしょ") the dodges and the skills the mobs end their combos on
        "efn:biped/dodge/step_l", "efn:biped/dodge/dodge_b", "epicfight:biped/skill/roll_backward", "efn:biped/nf_skill/biped_flashblock1",
        "efn:biped/nf_sword/nf_sword_dash", "epicfightx:biped/skill/rushing_tempo1"};
    private static final int[] MOTION_SHOTS = {2, 5, 9, 14, 20};
    /** Left to right: Epic Fight's own facing the camera, OROR's two facing it, then the same three side on. */
    /**
     * (r65, run 2) Left and right of the player, facing the camera as the player does: the reference is the player's own
     * Epic Fight body (the husks did not play these animations as written: their chest, arm and thigh stayed near rest).
     */
    private static final String[][] MOTION_ROW = {{"oror_supreme_bosses:kingdom_guard", "0", "-1.7"}, {"villager", "0", "1.7"}};

    private static void motionScene(Minecraft mc, int t) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null || mc.player == null) {
            return;
        }
        if (t == 240) {
            mc.options.hideGui = true;
            server.execute(() -> {
                command(server, "time set noon");
                command(server, "weather clear 1000000");
                clearStageNow(server.overworld());
                for (int i = 0; i < MOTION_ROW.length; i++) {
                    String id = MOTION_ROW[i][0].contains(":") ? MOTION_ROW[i][0] : "minecraft:" + MOTION_ROW[i][0];
                    command(server, String.format(java.util.Locale.ROOT, "summon %s %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Invulnerable:1b,"
                        + "Rotation:[%sf,0f],HandItems:[{id:\"minecraft:iron_sword\",count:1},{}],Tags:[\"oror_look\",\"oror_look_motion\",\"oror_look_slot%d\"]}",
                        id, sx + Double.parseDouble(MOTION_ROW[i][2]), (int) sy, sz + 8, MOTION_ROW[i][1], i));
                }
                note("motion scene: " + MOTION_ROW.length);
            });
            return;
        }
        if (t == 250) {
            String name = mc.player.getGameProfile().getName();
            server.execute(() -> {
                command(server, "item replace entity " + name + " weapon.mainhand with minecraft:iron_sword");
                command(server, "gamemode survival " + name);
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %d %.2f 0 0", name, sx, (int) sy, sz + 8));
            });
            mc.player.getAbilities().flying = false;
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
            return;
        }
        int step = (t - 280) / 50, at = (t - 280) % 50;
        if (t < 280) {
            return;
        }
        if (step >= MOTIONS.length) {
            if (t == 280 + MOTIONS.length * 50 + 10) {
                finish(mc, "complete (motion only)");
            }
            return;
        }
        String anim = MOTIONS[step];
        if (at == 46) {
            // (r65) back to their places and their facing (Epic Fight's attacks step the body forward and turn it)
            String pname = mc.player.getGameProfile().getName();
            server.execute(() -> {
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %d %.2f 0 0", pname, sx, (int) sy, sz + 8));
                for (Entity e : server.overworld().getEntities((Entity) null, new AABB(sx - 20, sy - 4, sz - 4, sx + 20, sy + 8, sz + 20),
                    x -> x.getTags().contains("oror_look_motion"))) {
                    for (int i = 0; i < MOTION_ROW.length; i++) {
                        if (e.getTags().contains("oror_look_slot" + i)) {
                            float yaw = Float.parseFloat(MOTION_ROW[i][1]);
                            e.moveTo(sx + Double.parseDouble(MOTION_ROW[i][2]), (int) sy, sz + 8, yaw, 0F);
                            e.setYHeadRot(yaw);
                            if (e instanceof LivingEntity l) {
                                l.yBodyRot = yaw;
                                // (run 6) a villager let its sword fall in a swing: armed again each time
                                if (l.getMainHandItem().isEmpty()) {
                                    l.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
                                }
                            }
                        }
                    }
                }
            });
        }
        if (at == 0) {
            playMotion(mc, anim);
        }
        for (int k = 0; k < MOTION_SHOTS.length; k++) {
            if (at == MOTION_SHOTS[k]) {
                efPoseNote(mc, anim);
                shot(mc, String.format(java.util.Locale.ROOT, "m%02d_%s_t%02d", step + 1, anim.substring(anim.lastIndexOf('/') + 1), MOTION_SHOTS[k]));
            }
        }
    }

    /** (r65) Epic Fight's own pose of a husk now (its joints' local translation and turn), beside what EfMotion reads. */
    private static void efPoseNote(Minecraft mc, String anim) {
        String[] joints = {"Root", "Torso", "Chest", "Arm_R", "Hand_R", "Tool_R", "Thigh_R"};
        try {
            Class<?> caps = Class.forName("yesman.epicfight.world.capabilities.EpicFightCapabilities");
            Class<?> living = Class.forName("yesman.epicfight.world.capabilities.entitypatch.LivingEntityPatch");
            Method get = caps.getMethod("getEntityPatch", Entity.class, Class.class);
            float partial = mc.getTimer().getGameTimeDeltaPartialTick(true);
            for (Entity e : java.util.List.of((Entity) mc.player)) {
                Object patch = get.invoke(null, e, living);
                if (patch instanceof java.util.Optional<?> o) {
                    patch = o.orElse(null);
                }
                if (patch == null) {
                    continue;
                }
                Object animator = patch.getClass().getMethod("getAnimator").invoke(patch);
                Object pose = null;
                for (Method m : animator.getClass().getMethods()) {
                    if (m.getName().equals("getPose") && m.getParameterCount() == 1 && m.getParameterTypes()[0] == float.class) {
                        pose = m.invoke(animator, partial);
                        break;
                    }
                }
                StringBuilder b = new StringBuilder("efpose player x=" + String.format(java.util.Locale.ROOT, "%.1f yaw=%.0f", e.getX() - sx, e.getYRot()) + ": ");
                if (pose != null) {
                    java.util.Map<?, ?> data = null;
                    for (Method m : pose.getClass().getMethods()) {
                        if (m.getParameterCount() == 0 && java.util.Map.class.isAssignableFrom(m.getReturnType())) {
                            data = (java.util.Map<?, ?>) m.invoke(pose);
                            break;
                        }
                    }
                    if (data != null) {
                        for (String j : joints) {
                            Object jt = data.get(j);
                            if (jt == null) {
                                continue;
                            }
                            Object tr = jt.getClass().getMethod("translation").invoke(jt);
                            org.joml.Quaternionf q = (org.joml.Quaternionf) jt.getClass().getMethod("rotation").invoke(jt);
                            float tx = tr.getClass().getField("x").getFloat(tr), ty = tr.getClass().getField("y").getFloat(tr), tz = tr.getClass().getField("z").getFloat(tr);
                            b.append(String.format(java.util.Locale.ROOT, "%s t(%.2f,%.2f,%.2f) q(%.2f,%.2f,%.2f,%.2f) ", j, tx, ty, tz, q.x, q.y, q.z, q.w));
                        }
                    } else {
                        b.append("no map in ").append(pose.getClass().getName());
                    }
                } else {
                    b.append("no pose");
                }
                note(b.toString());
            }
            // and EfMotion's reading of the same animation, at the time OROR's own models are at
            Class<?> ef = Class.forName("jp.oror.reborn.client.EfMotion");
            Method now = ef.getMethod("nowAt", LivingEntity.class, float.class);
            Method locals = ef.getMethod("debugLocals", String.class, float.class, String[].class);
            for (Entity e : mc.level.getEntities((Entity) null, new AABB(sx - 20, sy - 4, sz - 4, sx + 20, sy + 8, sz + 20),
                x -> net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(x.getType()).getPath().equals("kingdom_guard"))) {
                Object at = now.invoke(null, e, partial);
                if (at != null) {
                    String s = at.toString();
                    float t = Float.parseFloat(s.substring(s.indexOf('@') + 1));
                    note("efmotion " + s + ": " + locals.invoke(null, anim, t, (Object) joints));
                    note("efdraw " + s + ": " + ef.getMethod("debugRender", String.class, float.class, String[].class)
                        .invoke(null, anim, t, (Object) new String[] {"Root", "Chest", "Arm_R", "Hand_R", "Tool_R"}));
                    break;
                }
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("efpose error " + ex);
        }
    }

    /** The animation on every mob of the motion scene at once: Epic Fight's own on the husks, EfMotion on OROR's models. */
    private static void playMotion(Minecraft mc, String anim) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            StringBuilder b = new StringBuilder("motion " + anim + ":");
            try {
                Class<?> caps = Class.forName("yesman.epicfight.world.capabilities.EpicFightCapabilities");
                Class<?> living = Class.forName("yesman.epicfight.world.capabilities.entitypatch.LivingEntityPatch");
                Class<?> manager = Class.forName("yesman.epicfight.api.animation.AnimationManager");
                Object accessor = manager.getMethod("byKey", String.class).invoke(null, anim);
                Method get = caps.getMethod("getEntityPatch", Entity.class, Class.class);
                for (Entity e : server.getPlayerList().getPlayers()) {
                    Object patch = get.invoke(null, e, living);
                    if (patch instanceof java.util.Optional<?> o) {
                        patch = o.orElse(null);
                    }
                    boolean played = false;
                    if (patch != null && accessor != null) {
                        for (Method m : patch.getClass().getMethods()) {
                            if (m.getName().equals("playAnimationSynchronized") && m.getParameterCount() == 2 && m.getParameterTypes()[0].isInstance(accessor)
                                && m.getParameterTypes()[1] == float.class) {
                                m.invoke(patch, accessor, 0F);
                                played = true;
                                break;
                            }
                        }
                    }
                    b.append(" player=").append(played);
                }
            } catch (ReflectiveOperationException | RuntimeException ex) {
                b.append(" error ").append(ex);
            }
            note(b.toString());
        });
        // OROR's models: on this client, the same tick
        try {
            Method start = Class.forName("jp.oror.reborn.client.EfMotion").getMethod("start", LivingEntity.class, String.class);
            int n = 0;
            for (Entity e : mc.level.getEntities((Entity) null, new AABB(sx - 12, sy - 4, sz + 4, sx + 12, sy + 6, sz + 12),
                x -> x instanceof LivingEntity && !(x instanceof net.minecraft.world.entity.player.Player))) {
                if (Boolean.TRUE.equals(start.invoke(null, e, anim))) {
                    n++;
                }
            }
            note("motion " + anim + ": oror models " + n);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("motion " + anim + ": oror error " + ex);
        }
    }

    /** The guard scene's row: the vanilla ten (round 0) or OROR's ten (round 1), five left and five right of the middle. */
    private static void spawnGuarders(Minecraft mc, boolean oror) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            command(server, "time set noon");
            command(server, "weather clear 1000000");
            clearStageNow(server.overworld());
            String[][] row = oror ? OROR_GUARDERS : GUARDERS;
            for (int i = 0; i < row.length; i++) {
                String[] g = row[i];
                double gap = oror ? 2.6 : 2.2;
                double x = sx + (i < 5 ? -(oror ? 12 : 11) + i * gap : (oror ? 1.6 : 2.2) + (i - 5) * gap);
                String id = g[0].contains(":") ? g[0] : "minecraft:" + g[0];
                StringBuilder extra = new StringBuilder();
                if (g.length > 1) {
                    extra.append(",HandItems:[").append(g[1].isEmpty() ? "{}" : "{id:\"minecraft:" + g[1] + "\",count:1}").append(",")
                        .append(g[2].isEmpty() ? "{}" : "{id:\"minecraft:" + g[2] + "\",count:1}").append("]");
                }
                command(server, String.format(java.util.Locale.ROOT, "summon %s %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Invulnerable:1b,"
                    + "Rotation:[0f,0f],Tags:[\"oror_look\",\"oror_look_guard\"]%s}", id, x, (int) sy, sz + 8, extra));
            }
            note("guard scene: " + row.length + (oror ? " OROR mobs" : " mobs"));
        });
    }

    /** Every mob of the guard scene shows the moment (forty ticks, for the frame to fall in its held part). */
    private static void demoGuard(Minecraft mc, String moment, boolean log) {
        if (moment.equals("none")) {
            return;
        }
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            StringBuilder b = new StringBuilder("guard " + moment + ":");
            try {
                Class<?> guard = Class.forName("jp.oror.reborn.combat.MobGuard");
                java.lang.reflect.Method demo = guard.getMethod("demo", LivingEntity.class, String.class, int.class);
                java.lang.reflect.Method describe = guard.getMethod("describe", net.minecraft.world.entity.Mob.class);
                for (Entity e : server.overworld().getEntities((Entity) null, new AABB(sx - 20, sy - 4, sz, sx + 20, sy + 6, sz + 16),
                    x -> x.getTags().contains("oror_look_guard"))) {
                    if (e instanceof net.minecraft.world.entity.Mob m) {
                        Object ef = demo.invoke(null, m, moment, 40);
                        b.append(" ").append(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).getPath())
                            .append("=").append(describe.invoke(null, m)).append(Boolean.TRUE.equals(ef) ? " ef" : "");
                    }
                }
            } catch (ReflectiveOperationException | RuntimeException ex) {
                b.append(" error ").append(ex);
            }
            if (log) {
                note(b.toString());
            }
        });
    }

    private static void duelScene(Minecraft mc, int t) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null || mc.player == null) {
            return;
        }
        String name = mc.player.getGameProfile().getName();
        if (t == 240) {
            StringBuilder e = new StringBuilder();
            String[][] seals = {{"minecraft:zombie", "ゾンビ"}, {"minecraft:iron_golem", "アイアンゴーレム"}, {"oror_supreme_bosses:ferdinand", "文明遊匠 フェルディナント"},
                {"minecraft:allay", "アレイ"}, {"minecraft:enderman", "エンダーマン"}, {"minecraft:wolf", "オオカミ"}, {"minecraft:skeleton", "スケルトン"},
                {"minecraft:pillager", "ピリジャー"}, {"minecraft:blaze", "ブレイズ"}};
            for (int i = 0; i < seals.length; i++) {
                e.append(i == 0 ? "" : ",").append("{EntityId:\"").append(seals[i][0]).append("\",DisplayName:\"").append(seals[i][1])
                    .append("\",Binding:[I;1,2,3,").append(i).append("],Owner:[I;9,9,9,9],Revision:0L,MobData:{}")
                    .append(i == 1 ? ",ActiveEntity:[I;5,6,7,8]" : "").append(i == 4 ? ",RevivePending:1b" : "").append("}");
            }
            String book = "dueldominion:dominion_grimoire[minecraft:custom_data={Entries:[" + e + "],Selected:0}]";
            String[] bar = {book, "dueldominion:spirit_effigy", "dueldominion:soul_archive", "dueldominion:bound_hair", "dueldominion:ofuda_healing",
                "dueldominion:ofuda_calamity", "dueldominion:ofuda_night_parade", "dueldominion:white_glove", "dueldominion:undead_ash"};
            server.execute(() -> {
                command(server, "time set noon");
                command(server, "weather clear 1000000");
                command(server, "gamemode survival " + name);
                for (int i = 0; i < bar.length; i++) {
                    command(server, "item replace entity " + name + " hotbar." + i + " with " + bar[i]);
                }
            });
            note("duel scene: hotbar given");
        } else if (t == 262) {
            mc.options.hideGui = false;
            mc.player.getInventory().selected = 0;
        } else if (t == 268) {
            shot(mc, "d01_duel_hotbar");
        } else if (t == 272) {
            mc.gameMode.useItem(mc.player, net.minecraft.world.InteractionHand.MAIN_HAND);
            note("duel scene: grimoire used, screen " + (mc.screen == null ? "none" : mc.screen.getClass().getName()));
        } else if (t == 275) {
            shot(mc, "d02_grimoire_opening");
        } else if (t == 292) {
            shot(mc, "d03_grimoire_open");
        } else if (t == 296 && mc.screen != null) {
            mc.screen.keyPressed(org.lwjgl.glfw.GLFW.GLFW_KEY_RIGHT, 0, 0);
        } else if (t == 299) {
            shot(mc, "d04_grimoire_turning");
        } else if (t == 310) {
            shot(mc, "d05_grimoire_page2");
        } else if (t == 312 && mc.screen != null) {
            mc.screen.keyPressed(org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT, 0, 0);
        } else if (t == 324 && mc.screen != null) {
            int w = mc.screen.width, h = mc.screen.height;
            mc.screen.mouseClicked((w - 256) / 2.0 + 30, (h - 180) / 2.0 - 8 + 7 + 18 + 36 + 12, 0);
        } else if (t == 328) {
            shot(mc, "d06_grimoire_chosen");
        } else if (t == 332) {
            mc.setScreen(null);
        } else if (t == 336) {
            // the reading pose, seen from the front (the book in use, as while it is open)
            mc.player.startUsingItem(net.minecraft.world.InteractionHand.MAIN_HAND);
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
            mc.options.hideGui = true;
        } else if (t == 346) {
            shot(mc, "d07_grimoire_reading_pose");
        } else if (t == 350) {
            mc.player.stopUsingItem();
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        } else if (t >= 360) {
            duelBattle(mc, t);
        }
    }

    // ------------------------------------------------------------------------------- (r71) a duel and the talismans, played

    private static int wonAt = -1, battleEnd = -1;
    private static java.util.function.IntConsumer screenDriver;
    private static boolean driverSaw;
    private static float ringYaw;
    private static final String[][] TALISMANS = {
        // name, item, offerings, the foe set before the player (or "-"), its side offset
        {"HEALING", "ofuda_healing", "1", "-", "0"},
        {"RETRIBUTION", "ofuda_retribution", "1", "vindicator", "0"},
        {"GUARDIAN", "ofuda_guardian", "1", "-", "0"},
        {"BINDING", "ofuda_binding", "1", "vindicator", "0"},
        {"MALICE_TRANSFER", "ofuda_malice_transfer", "3", "pillager", "0"},
        {"SOUL_SEEKER", "ofuda_soul_seeker", "3", "pillager", "0"},
        {"EXORCISM", "ofuda_exorcism", "3", "zombie", "0"},
        {"NIGHT_PARADE", "ofuda_night_parade", "3", "-", "0"},
        {"REVIVAL", "ofuda_revival", "3", "-", "0"},
        {"CALAMITY", "ofuda_calamity", "7", "vindicator", "0"}};
    private static final int TALISMAN_FROM = 1000, TALISMAN_STEP = 70;

    private static ServerPlayer serverPlayer(IntegratedServer server) {
        return server.getPlayerList().getPlayers().isEmpty() ? null : server.getPlayerList().getPlayers().get(0);
    }

    private static net.minecraft.world.entity.Mob clientNearest(Minecraft mc, Class<? extends net.minecraft.world.entity.Mob> type, double r) {
        net.minecraft.world.entity.Mob best = null;
        for (Entity e : mc.level.entitiesForRendering()) {
            if (type.isInstance(e) && e.isAlive() && e.distanceTo(mc.player) < r && (best == null || e.distanceTo(mc.player) < best.distanceTo(mc.player))) {
                best = (net.minecraft.world.entity.Mob) e;
            }
        }
        return best;
    }

    private static int slotOf(Minecraft mc, String id) {
        for (int i = 0; i < 36; i++) {
            if (net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(mc.player.getInventory().getItem(i).getItem()).toString().equals(id)) {
                return i;
            }
        }
        return -1;
    }

    /** The player in third person, looking along +z at what stands before it (the stage's middle, z + 2). */
    private static void stand(Minecraft mc, net.minecraft.client.CameraType camera) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 10", name, sx, sy, sz + 2)));
        mc.options.setCameraType(camera);
    }

    private static void duelBattle(Minecraft mc, int t) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        if (t == 360) {
            mc.options.hideGui = false;
            server.execute(() -> {
                ServerLevel level = server.overworld();
                for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
                    x -> !(x instanceof net.minecraft.world.entity.player.Player))) {
                    e.discard();
                }
                command(server, "gamemode survival " + name);
                command(server, "effect clear " + name);
                command(server, "clear " + name);
                command(server, "item replace entity " + name + " hotbar.0 with dueldominion:white_glove");
                command(server, "item replace entity " + name + " hotbar.1 with minecraft:iron_sword");
                command(server, "difficulty normal");
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 10", name, sx, sy, sz + 2));
                command(server, String.format(java.util.Locale.ROOT,
                    "summon minecraft:zombie %.1f %d %.1f {PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look_duel\"],ArmorItems:[{},{},{},{id:\"minecraft:leather_helmet\",count:1}]}", sx, (int) sy, sz + 7));
                note("duel battle: zombie set out");
            });
        } else if (t == 376) {
            mc.player.getInventory().selected = 0;
            Entity z = clientNearest(mc, net.minecraft.world.entity.monster.Zombie.class, 12);
            if (z != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, z.getEyePosition());
            }
            shot(mc, "d10_before_the_glove");
            mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);
            note("duel battle: glove thrown at " + (z == null ? "nothing" : z.getType().toShortString()));
        } else if (t == 380) {
            // (r71) onlookers: they should gather in a ring about the duel and cheer (OROR's DuelCrowd)
            server.execute(() -> {
                String[] who = {"villager {VillagerData:{profession:\"minecraft:farmer\",level:2,type:\"minecraft:plains\"}}",
                    "villager {VillagerData:{profession:\"minecraft:librarian\",level:2,type:\"minecraft:plains\"}}",
                    "villager {VillagerData:{profession:\"minecraft:weaponsmith\",level:2,type:\"minecraft:plains\"}}", "wandering_trader {}", "pillager {}",
                    "witch {}", "cow {}", "sheep {}"};
                for (int i = 0; i < who.length; i++) {
                    double ang = Math.PI * 2 * i / who.length;
                    String[] w = who[i].split(" ", 2);
                    command(server, String.format(java.util.Locale.ROOT, "summon minecraft:%s %.1f %d %.1f %s", w[0], sx + Math.cos(ang) * 11, (int) sy,
                        sz + 5 + Math.sin(ang) * 11, w[1].replace("{", "{PersistenceRequired:1b,").replace(",}", "}")));
                }
                note("duel battle: onlookers set out");
            });
        } else if (t == 384) {
            shot(mc, "d11_glove_thrown");
        } else if (t == 396) {
            shot(mc, "d12_duel_called");
            mc.player.getInventory().selected = 1;
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
        } else if (t > 396 && t < 900 && wonAt < 0) {
            net.minecraft.world.entity.Mob z = clientNearest(mc, net.minecraft.world.entity.monster.Zombie.class, 16);
            if (z != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, z.getEyePosition());
                if (t % 12 == 0 && z.distanceTo(mc.player) < 3.2) {
                    mc.gameMode.attack(mc.player, z);
                    mc.player.swing(InteractionHand.MAIN_HAND);
                }
                if (t % 12 == 6 && z.distanceTo(mc.player) >= 3.2) {
                    // closer, as a player would step in
                    server.execute(() -> {
                        ServerPlayer sp = serverPlayer(server);
                        if (sp != null) {
                            net.minecraft.world.phys.Vec3 d = z.position().subtract(sp.position()).normalize().scale(0.8);
                            sp.teleportTo(sp.getX() + d.x, sp.getY(), sp.getZ() + d.z);
                        }
                    });
                }
            } else if (t > 420) {
                wonAt = t;
                note("duel battle: the zombie is gone at " + t);
            }
            if (t == 427 || t == 487) {
                // the ring: the camera turned to the side, then behind (turned two ticks before its frame)
                mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
                ringYaw = mc.player.getYRot() + (t == 427 ? 70F : 160F);
            }
            if (t >= 427 && t <= 430 || t >= 487 && t <= 490) {
                mc.player.setYRot(ringYaw);
                mc.player.setYHeadRot(ringYaw);
                mc.player.setXRot(5F);
                if (t == 430 || t == 490) {
                    shot(mc, t == 430 ? "d13b_crowd_side" : "d13c_crowd_behind");
                } else {
                    return;
                }
            }
            if (t == 431 || t == 491) {
                mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            }
            if (t == 420) {
                shot(mc, "d13_duel_fight_a");
            } else if (t == 450) {
                mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
            } else if (t == 452) {
                shot(mc, "d14_duel_fight_front");
            } else if (t == 456) {
                mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            } else if (t % 40 == 0) {
                server.execute(() -> {
                    ServerPlayer sp = serverPlayer(server);
                    note(String.format(java.util.Locale.ROOT, "duel battle t%d: player hp %.1f/%.1f, zombie %s", t, sp == null ? -1F : sp.getHealth(),
                        sp == null ? -1F : sp.getMaxHealth(), z == null ? "-" : String.format(java.util.Locale.ROOT, "hp %.1f dist %.1f", z.getHealth(), z.distanceTo(mc.player))));
                });
            }
        } else if (wonAt > 0 && t == wonAt + 3) {
            shot(mc, "d15_duel_won");
        } else if (wonAt > 0 && t == wonAt + 5) {
            ringYaw = mc.player.getYRot() + 180F;
            mc.player.setYRot(ringYaw);
            mc.player.setYHeadRot(ringYaw);
        } else if (wonAt > 0 && t == wonAt + 8) {
            shot(mc, "d15b_crowd_cheers_the_end");
        } else if (wonAt > 0 && t == wonAt + 10) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            int seal = slotOf(mc, "dueldominion:bound_hair");
            note("duel battle: the seal book in slot " + seal);
            if (seal >= 0 && seal < 9) {
                mc.player.getInventory().selected = seal;
            }
        } else if (wonAt > 0 && t == wonAt + 16) {
            shot(mc, "d16_seal_book_in_hand");
        } else if (wonAt > 0 && t == wonAt + 20) {
            mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);
        } else if (wonAt > 0 && t == wonAt + 34) {
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            shot(mc, "d17_called_out");
        } else if (wonAt > 0 && t == wonAt + 40) {
            net.minecraft.world.entity.Mob z = clientNearest(mc, net.minecraft.world.entity.monster.Zombie.class, 12);
            note("duel battle: servant " + (z == null ? "not seen" : "seen"));
            // (r71) possession and fusion take an empty hand, as the summoning line now says
            mc.player.getInventory().selected = 8;
            if (z != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, z.getEyePosition());
                mc.gameMode.interact(mc.player, z, InteractionHand.MAIN_HAND);
            }
        } else if (wonAt > 0 && t == wonAt + 56) {
            shot(mc, "d18_possessed");
        } else if (wonAt > 0 && t == wonAt + 66) {
            server.execute(() -> {
                try {
                    Class.forName("jp.oror.dueldominion.PossessionManager").getMethod("exit", ServerPlayer.class).invoke(null, serverPlayer(server));
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("duel battle: exit " + ex);
                }
            });
        } else if (wonAt > 0 && t == wonAt + 76) {
            net.minecraft.world.entity.Mob z = clientNearest(mc, net.minecraft.world.entity.monster.Zombie.class, 12);
            mc.player.getInventory().selected = 8;
            if (z != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, z.getEyePosition());
                mc.player.setShiftKeyDown(true);
                mc.gameMode.interact(mc.player, z, InteractionHand.MAIN_HAND);
                mc.player.setShiftKeyDown(false);
            }
        } else if (wonAt > 0 && t == wonAt + 92) {
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            shot(mc, "d19_fused");
        } else if (wonAt > 0 && t == wonAt + 100) {
            server.execute(() -> {
                try {
                    Class.forName("jp.oror.dueldominion.PossessionManager").getMethod("exit", ServerPlayer.class).invoke(null, serverPlayer(server));
                } catch (ReflectiveOperationException | RuntimeException ex) {
                    note("duel battle: exit " + ex);
                }
            });
        } else if (wonAt > 0 && t == wonAt + 110) {
            shot(mc, "d20_back_from_fusion");
            battleEnd = t;
        } else if (t == 900 && wonAt < 0) {
            shot(mc, "d15_duel_not_won");
            note("duel battle: no win by 900");
            battleEnd = t;
        }
        // the talismans once the duel's part is over: their own clock, starting 40 ticks before TALISMAN_FROM
        if (battleEnd > 0 && t >= battleEnd + 10) {
            talismans(mc, t - (battleEnd + 10) + TALISMAN_FROM - 40);
        }
    }

    /** The effigies (形代): a vex bound by the player's own hand, then the ritual menu opened, then each talisman cast. */
    private static void talismans(Minecraft mc, int t) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        int at = TALISMAN_FROM - 40;
        if (t == at) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server.execute(() -> {
                ServerLevel level = server.overworld();
                for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
                    x -> !(x instanceof net.minecraft.world.entity.player.Player))) {
                    e.discard();
                }
                command(server, "clear " + name);
                command(server, "effect clear " + name);
                command(server, "item replace entity " + name + " hotbar.0 with dueldominion:spirit_effigy 8");
                command(server, "item replace entity " + name + " hotbar.1 with dueldominion:ofuda_healing 4");
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 15", name, sx, sy, sz + 2));
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:vex %.1f %.1f %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f]}",
                    sx, sy + 0.4, sz + 4));
            });
        } else if (t == at + 10) {
            mc.player.getInventory().selected = 0;
            Entity v = clientNearest(mc, net.minecraft.world.entity.monster.Vex.class, 8);
            if (v != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, v.position().add(0, 0.4, 0));
                mc.gameMode.interact(mc.player, v, InteractionHand.MAIN_HAND);
            }
            note("talismans: effigy used on " + (v == null ? "nothing" : "a vex"));
        } else if (t == at + 14) {
            shot(mc, "d21_effigy_binding");
        } else if (t == at + 24) {
            shot(mc, "d22_effigy_bound");
        } else if (t == at + 28) {
            mc.player.getInventory().selected = 1;
            mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);
        } else if (t == at + 36) {
            note("talismans: ritual screen " + (mc.screen == null ? "none" : mc.screen.getClass().getName()));
            shot(mc, "d23_ritual_menu");
        } else if (t == at + 39) {
            mc.setScreen(null);
        } else if (t >= TALISMAN_FROM) {
            int i = (t - TALISMAN_FROM) / TALISMAN_STEP, k = (t - TALISMAN_FROM) % TALISMAN_STEP;
            if (i >= TALISMANS.length) {
                orbitScene(mc, t - TALISMAN_FROM - TALISMANS.length * TALISMAN_STEP);
                return;
            }
            String[] tl = TALISMANS[i];
            String tag = String.format(java.util.Locale.ROOT, "d%02d_%s", 30 + i, tl[0].toLowerCase(java.util.Locale.ROOT));
            if (k == 0) {
                mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
                server.execute(() -> setTalisman(server, tl));
            } else if (k == 8) {
                server.execute(() -> castTalisman(server, tl));
            } else if (k == 11) {
                shot(mc, tag + "_a");
            } else if (k == 22) {
                // (r71) from the player's own eyes (the front camera stood inside the foe)
                mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            } else if (k == 24) {
                shot(mc, tag + "_b");
            } else if (k == 40) {
                mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            } else if (k == 42) {
                shot(mc, tag + "_c");
            } else if (k == 60) {
                server.execute(() -> afterTalisman(server, tl));
            }
        }
    }

    /**
     * (r71) A talisman through its own menu, as a player casts it: two vexes bound by hand, the binding talisman opened,
     * a bound effigy chosen (it should circle the player), the talisman clicked to confirm, the vindicator aimed at and the
     * talisman used (the effigies burn).
     */
    private static void orbitScene(Minecraft mc, int k) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        if (k == 0) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server.execute(() -> {
                ServerLevel level = server.overworld();
                for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
                    x -> !(x instanceof net.minecraft.world.entity.player.Player))) {
                    e.discard();
                }
                command(server, "clear " + name);
                command(server, "item replace entity " + name + " hotbar.0 with dueldominion:spirit_effigy 4");
                command(server, "item replace entity " + name + " hotbar.1 with dueldominion:ofuda_binding 2");
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 10", name, sx, sy, sz + 2));
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:vex %.1f %.1f %.1f {NoAI:1b,PersistenceRequired:1b}", sx - 1.2, sy + 0.4, sz + 4));
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:vex %.1f %.1f %.1f {NoAI:1b,PersistenceRequired:1b}", sx + 1.2, sy + 0.4, sz + 4));
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:vindicator %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f]}", sx, (int) sy, sz + 11));
            });
        } else if (k == 10 || k == 18) {
            mc.player.getInventory().selected = 0;
            List<Entity> vexes = new ArrayList<>();
            for (Entity e : mc.level.entitiesForRendering()) {
                if (e instanceof net.minecraft.world.entity.monster.Vex && e.isAlive() && e.distanceTo(mc.player) < 8) {
                    vexes.add(e);
                }
            }
            if (!vexes.isEmpty()) {
                Entity v = vexes.get(0);
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, v.position().add(0, 0.4, 0));
                mc.gameMode.interact(mc.player, v, InteractionHand.MAIN_HAND);
            }
            note("orbit: effigy on a vex (" + vexes.size() + " about)");
        } else if (k == 28) {
            mc.player.getInventory().selected = 1;
            mc.player.setXRot(10F);
            mc.player.setYRot(0F);
            screenDriver = n -> ritualMenu(mc, n);
            mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);
        } else if (k == 36) {
            note("orbit: back from the menu, screen " + (mc.screen == null ? "none" : mc.screen.getClass().getSimpleName()));
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
        } else if (k == 40) {
            shot(mc, "d25_orbit_front");
        } else if (k == 48) {
            shot(mc, "d26_orbit_front_later");
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
        } else if (k == 54) {
            shot(mc, "d27_orbit_aiming");
        } else if (k == 58) {
            Entity foe = null;
            for (Entity e : mc.level.entitiesForRendering()) {
                if (e instanceof net.minecraft.world.entity.monster.Vindicator && e.isAlive()) {
                    foe = e;
                }
            }
            if (foe != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, foe.getEyePosition());
            }
            mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);
            note("orbit: talisman used at " + (foe == null ? "nothing" : "the vindicator"));
        } else if (k == 61) {
            shot(mc, "d28_orbit_burn");
        } else if (k == 70) {
            shot(mc, "d29_orbit_after");
        } else if (k >= 80) {
            deserterScene(mc, k - 80);
        }
    }

    /**
     * (r72) The deserter's mark: the player marked (as if it had run from a duel), the mobs about it set on it together
     * with the highest arms; then killed, and its respawn camped by a hunting party.
     */
    private static void deserterScene(Minecraft mc, int k) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        if (k == 0) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server.execute(() -> {
                ServerLevel level = server.overworld();
                for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
                    x -> !(x instanceof net.minecraft.world.entity.player.Player))) {
                    e.discard();
                }
                command(server, "clear " + name);
                command(server, "effect give " + name + " minecraft:resistance 30 3 true");
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 10", name, sx, sy, sz + 2));
                String[] who = {"villager", "villager", "cow", "zombie", "skeleton", "pillager", "iron_golem", "wolf", "sheep"};
                for (int i = 0; i < who.length; i++) {
                    double ang = Math.PI * (0.15 + 0.7 * i / (who.length - 1));
                    command(server, String.format(java.util.Locale.ROOT, "summon minecraft:%s %.1f %d %.1f {PersistenceRequired:1b}", who[i],
                        sx + Math.cos(ang) * 9, (int) sy, sz + 2 + Math.sin(ang) * 9));
                }
                command(server, "oror deserter " + name + " mark");
                note("deserter: marked, the mobs set out");
            });
        } else if (k == 6) {
            shot(mc, "d40_deserter_marked");
        } else if (k == 30) {
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
        } else if (k == 34) {
            shot(mc, "d41_deserter_hunted");
        } else if (k == 60) {
            shot(mc, "d42_deserter_hunted_later");
            server.execute(() -> {
                ServerPlayer sp = serverPlayer(server);
                if (sp != null) {
                    StringBuilder b = new StringBuilder("deserter: on him");
                    for (net.minecraft.world.entity.Mob m : sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, sp.getBoundingBox().inflate(24),
                        m -> m.getTarget() == sp)) {
                        b.append(' ').append(m.getType().toShortString()).append('/').append(net.minecraft.core.registries.BuiltInRegistries.ITEM
                            .getKey(m.getMainHandItem().getItem()).getPath());
                    }
                    note(b.toString() + String.format(java.util.Locale.ROOT, "; player hp %.1f", sp.getHealth()));
                }
            });
        } else if (k == 66) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server.execute(() -> command(server, "kill " + name));
        } else if (k == 90) {
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
            note("deserter: respawned at " + mc.player.blockPosition().toShortString());
        } else if (k == 96) {
            shot(mc, "d43_deserter_respawn_camped");
        } else if (k == 120) {
            shot(mc, "d44_deserter_respawn_camped_later");
            server.execute(() -> {
                ServerPlayer sp = serverPlayer(server);
                if (sp != null) {
                    int n = sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, sp.getBoundingBox().inflate(16),
                        m -> m.getTags().contains("OrorDeserterHunter")).size();
                    note("deserter: hunters about the respawn " + n);
                    command(server, "oror deserter " + sp.getGameProfile().getName() + " clear");
                }
            });
        } else if (k >= 130) {
            staminaScene(mc, k - 130);
        }
    }

    /**
     * (r73) Stamina for everyone: the player emptied (exhausted: the screen's edges pulse red, the HUD's bar), a zombie
     * winded and a cow and a villager tired (their bars over their heads), seen from the front.
     */
    private static void staminaScene(Minecraft mc, int k) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        if (k == 0) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server.execute(() -> {
                ServerPlayer sp = serverPlayer(server);
                if (sp == null) {
                    return;
                }
                command(server, "gamemode survival " + name);
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 10", name, sx, sy, sz + 2));
                ServerLevel level = server.overworld();
                for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
                    x -> !(x instanceof net.minecraft.world.entity.player.Player))) {
                    e.discard();
                }
                for (String w : new String[]{"zombie", "cow", "villager"}) {
                    int i = w.equals("zombie") ? 0 : w.equals("cow") ? 1 : 2;
                    command(server, String.format(java.util.Locale.ROOT, "summon minecraft:%s %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f]%s}", w,
                        sx - 2.5 + i * 2.5, (int) sy, sz + 6.5, w.equals("zombie") ? ",ArmorItems:[{},{},{},{id:\"minecraft:leather_helmet\",count:1}]" : ""));
                }
                note("stamina: set out");
            });
        } else if (k == 6) {
            server.execute(() -> {
                try {
                    ServerPlayer sp = serverPlayer(server);
                    Class<?> ex = Class.forName("jp.oror.reborn.combat.Exhaustion"), ms = Class.forName("jp.oror.reborn.combat.MobStamina");
                    ex.getMethod("put", net.minecraft.world.entity.player.Player.class, float.class).invoke(null, sp, 0F);
                    ex.getMethod("check", net.minecraft.world.entity.player.Player.class).invoke(null, sp);
                    for (net.minecraft.world.entity.Mob m : sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, sp.getBoundingBox().inflate(12))) {
                        if (m instanceof net.minecraft.world.entity.npc.Villager || m instanceof net.minecraft.world.entity.monster.Zombie) {
                            // (r74) hurt too: the health bar and its pale trail over it
                            m.invulnerableTime = 0;
                            m.hurt(sp.serverLevel().damageSources().magic(), m.getMaxHealth() * 0.4F);
                        }
                        if (m instanceof net.minecraft.world.entity.monster.Zombie) {
                            ms.getMethod("empty", net.minecraft.world.entity.Mob.class).invoke(null, m);
                        } else {
                            ms.getMethod("drain", net.minecraft.world.entity.Mob.class, float.class).invoke(null, m,
                                (Float) ms.getMethod("max", net.minecraft.world.entity.Mob.class).invoke(null, m) * (m instanceof net.minecraft.world.entity.animal.Cow ? 0.5F : 0.8F));
                        }
                    }
                    float[] st = (float[]) ex.getMethod("of", net.minecraft.world.entity.player.Player.class).invoke(null, sp);
                    note(String.format(java.util.Locale.ROOT, "stamina: player %.1f/%.1f exhausted %s", st[0], st[1],
                        ex.getMethod("exhausted", LivingEntity.class).invoke(null, sp)));
                } catch (ReflectiveOperationException | RuntimeException e) {
                    note("stamina: " + e + (e.getCause() == null ? "" : " / " + e.getCause()));
                }
            });
        } else if (k == 16) {
            shot(mc, "d50_stamina_exhausted_hud");
        } else if (k == 24) {
            shot(mc, "d51_stamina_mob_bars");
        } else if (k == 26) {
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
        } else if (k == 30) {
            shot(mc, "d52_stamina_player_bar_front");
        } else if (k >= 40) {
            downScene(mc, k - 40);
        }
    }

    /** (r76) The down: a vindicator and a zombie broken (down, kneeling, stars), the vindicator struck (the critical blow), the zombie left to rise. */
    private static void downScene(Minecraft mc, int k) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        if (k == 0) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            server.execute(() -> {
                ServerLevel level = server.overworld();
                for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
                    x -> !(x instanceof net.minecraft.world.entity.player.Player))) {
                    e.discard();
                }
                command(server, "item replace entity " + name + " weapon.mainhand with minecraft:iron_sword");
                command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f 0 10", name, sx, sy, sz + 2));
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:vindicator %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f]}", sx - 1.2, (int) sy, sz + 4.5));
                command(server, String.format(java.util.Locale.ROOT,
                    "summon minecraft:zombie %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],ArmorItems:[{},{},{},{id:\"minecraft:leather_helmet\",count:1}]}",
                    sx + 2.2, (int) sy, sz + 6.5));
            });
        } else if (k == 8) {
            server.execute(() -> {
                try {
                    ServerPlayer sp = serverPlayer(server);
                    Class<?> ms = Class.forName("jp.oror.reborn.combat.MobStamina");
                    for (net.minecraft.world.entity.Mob m : sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, sp.getBoundingBox().inflate(12))) {
                        ms.getMethod("empty", net.minecraft.world.entity.Mob.class).invoke(null, m);
                    }
                    note("down: both broken, down " + Class.forName("jp.oror.reborn.combat.MobDown").getField("downs").get(null));
                } catch (ReflectiveOperationException | RuntimeException e) {
                    note("down: " + e + (e.getCause() == null ? "" : " / " + e.getCause()));
                }
            });
        } else if (k == 14) {
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
        } else if (k == 20) {
            shot(mc, "d60_down");
        } else if (k == 26) {
            net.minecraft.world.entity.Mob v = clientNearest(mc, net.minecraft.world.entity.monster.Vindicator.class, 10);
            if (v != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, v.getEyePosition());
                server.execute(() -> {
                    ServerPlayer sp = serverPlayer(server);
                    for (net.minecraft.world.entity.monster.Vindicator sv : sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.monster.Vindicator.class,
                        sp.getBoundingBox().inflate(10))) {
                        sp.teleportTo(sv.getX(), sv.getY(), sv.getZ() - 2.2);
                    }
                });
            }
        } else if (k == 30) {
            net.minecraft.world.entity.Mob v = clientNearest(mc, net.minecraft.world.entity.monster.Vindicator.class, 10);
            if (v != null) {
                mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, v.getEyePosition());
                float hp = v.getHealth();
                mc.gameMode.attack(mc.player, v);
                mc.player.swing(InteractionHand.MAIN_HAND);
                note("down: struck the vindicator at " + hp);
            }
        } else if (k == 32) {
            shot(mc, "d61_critical_blow");
        } else if (k == 38) {
            shot(mc, "d62_critical_after");
            server.execute(() -> {
                ServerPlayer sp = serverPlayer(server);
                for (net.minecraft.world.entity.Mob m : sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, sp.getBoundingBox().inflate(14))) {
                    note(String.format(java.util.Locale.ROOT, "down: %s hp %.1f/%.1f", m.getType().toShortString(), m.getHealth(), m.getMaxHealth()));
                }
            });
        } else if (k == 120) {
            mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            shot(mc, "d63_risen");
            server.execute(() -> {
                try {
                    ServerPlayer sp = serverPlayer(server);
                    Class<?> ms = Class.forName("jp.oror.reborn.combat.MobStamina"), md = Class.forName("jp.oror.reborn.combat.MobDown");
                    for (net.minecraft.world.entity.Mob m : sp.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, sp.getBoundingBox().inflate(14))) {
                        note(String.format(java.util.Locale.ROOT, "down: %s risen, down %s stamina %.2f", m.getType().toShortString(),
                            md.getMethod("isDown", LivingEntity.class).invoke(null, m), ms.getMethod("fraction", net.minecraft.world.entity.Mob.class).invoke(null, m)));
                    }
                } catch (ReflectiveOperationException | RuntimeException e) {
                    note("down: " + e);
                }
            });
        } else if (k == 130) {
            finish(mc, "complete (duel only)");
        }
    }

    /** The ritual menu worked while it is open: a bound effigy chosen, then the talisman clicked to confirm. */
    private static void ritualMenu(Minecraft mc, int n) {
        net.minecraft.world.inventory.AbstractContainerMenu menu = mc.player.containerMenu;
        if (n == 6) {
            StringBuilder b = new StringBuilder("orbit: menu " + (mc.screen == null ? "-" : mc.screen.getClass().getSimpleName()) + " slots");
            for (net.minecraft.world.inventory.Slot slot : menu.slots) {
                if (!slot.getItem().isEmpty()) {
                    b.append(' ').append(slot.index).append('=').append(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(slot.getItem().getItem()).getPath())
                        .append(slot.getItem().has(net.minecraft.core.component.DataComponents.CUSTOM_DATA) ? "*" : "");
                }
            }
            note(b.toString());
        } else if (n == 10) {
            for (net.minecraft.world.inventory.Slot slot : menu.slots) {
                if (net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(slot.getItem().getItem()).getPath().equals("spirit_effigy")
                    && slot.getItem().has(net.minecraft.core.component.DataComponents.CUSTOM_DATA)) {
                    mc.gameMode.handleInventoryMouseClick(menu.containerId, slot.index, 0, net.minecraft.world.inventory.ClickType.PICKUP, mc.player);
                    note("orbit: chose the effigy in slot " + slot.index);
                    break;
                }
            }
        } else if (n == 22) {
            shot(mc, "d24_ritual_chosen");
        } else if (n == 26) {
            for (net.minecraft.world.inventory.Slot slot : menu.slots) {
                if (net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(slot.getItem().getItem()).getPath().equals("ofuda_binding")) {
                    mc.gameMode.handleInventoryMouseClick(menu.containerId, slot.index, 0, net.minecraft.world.inventory.ClickType.PICKUP, mc.player);
                    note("orbit: talisman clicked in slot " + slot.index);
                    break;
                }
            }
        } else if (n == 60) {
            note("orbit: the menu still open after confirming; closed");
            shot(mc, "d24b_ritual_still_open");
            mc.setScreen(null);
        }
    }

    private static final List<Entity> TALISMAN_FOES = new ArrayList<>();

    private static void setTalisman(IntegratedServer server, String[] tl) {
        ServerLevel level = server.overworld();
        ServerPlayer sp = serverPlayer(server);
        if (sp == null) {
            return;
        }
        for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
            x -> !(x instanceof net.minecraft.world.entity.player.Player) && !(x instanceof net.minecraft.world.entity.Display))) {
            e.discard();
        }
        TALISMAN_FOES.clear();
        sp.teleportTo(level, sx, sy, sz + 2, 0F, 10F);
        sp.setHealth(sp.getMaxHealth());
        sp.removeAllEffects();
        if (tl[0].equals("HEALING")) {
            sp.setHealth(sp.getMaxHealth() * 0.35F);
        } else if (tl[0].equals("MALICE_TRANSFER")) {
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.DIG_SLOWDOWN, 600, 0));
            sp.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, 600, 0));
        }
        if (!tl[3].equals("-")) {
            net.minecraft.world.entity.EntityType<?> type = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.get(
                net.minecraft.resources.ResourceLocation.withDefaultNamespace(tl[3]));
            Entity m = type.create(level);
            if (m instanceof net.minecraft.world.entity.Mob mob) {
                mob.moveTo(sx, sy, sz + 6, 180F, 0F);
                mob.setNoAi(true);
                mob.setPersistenceRequired();
                // (a zombie at noon would burn by itself)
                mob.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.LEATHER_HELMET));
                level.addFreshEntity(mob);
                TALISMAN_FOES.add(mob);
            }
        }
        sp.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, new net.minecraft.world.phys.Vec3(sx, sy + 1.2, sz + 6));
        note("talisman " + tl[0] + ": set, foe " + tl[3]);
    }

    private static void castTalisman(IntegratedServer server, String[] tl) {
        ServerLevel level = server.overworld();
        ServerPlayer sp = serverPlayer(server);
        if (sp == null) {
            return;
        }
        try {
            Method bind = Class.forName("jp.oror.dueldominion.SpiritBinding").getMethod("bind", ServerPlayer.class, net.minecraft.world.entity.Mob.class);
            List<net.minecraft.world.item.ItemStack> spirits = new ArrayList<>();
            for (int n = 0; n < Integer.parseInt(tl[2]); n++) {
                net.minecraft.world.entity.Mob v = net.minecraft.world.entity.EntityType.VEX.create(level);
                v.moveTo(sp.getX() - 2, sp.getY() + 1, sp.getZ() - 2, 0F, 0F);
                v.setNoAi(true);
                level.addFreshEntity(v);
                net.minecraft.world.item.ItemStack token = (net.minecraft.world.item.ItemStack) bind.invoke(null, sp, v);
                if (!token.isEmpty()) {
                    spirits.add(token);
                } else if (!v.isRemoved()) {
                    v.discard();
                }
            }
            Class<?> tc = Class.forName("jp.oror.dueldominion.RitualPolicy$Talisman");
            @SuppressWarnings({"unchecked", "rawtypes"})
            Object talisman = Enum.valueOf((Class) tc, tl[0]);
            Class<?> rc = Class.forName("jp.oror.dueldominion.RitualCasting");
            net.minecraft.world.item.ItemStack ofuda = new net.minecraft.world.item.ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.get(
                net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("dueldominion", tl[1])));
            LivingEntity target = TALISMAN_FOES.isEmpty() ? null : (LivingEntity) TALISMAN_FOES.get(0);
            boolean needs = (Boolean) rc.getMethod("requiresTarget", tc).invoke(null, talisman);
            boolean ok = needs && target != null
                ? (Boolean) rc.getMethod("cast", ServerPlayer.class, tc, List.class, net.minecraft.world.item.ItemStack.class, LivingEntity.class)
                    .invoke(null, sp, talisman, spirits, ofuda, target)
                : (Boolean) rc.getMethod("cast", ServerPlayer.class, tc, List.class, net.minecraft.world.item.ItemStack.class).invoke(null, sp, talisman, spirits, ofuda);
            note(String.format(java.util.Locale.ROOT, "talisman %s: cast %b with %d spirits (asked %s), target %s, player hp %.1f", tl[0], ok, spirits.size(), tl[2],
                target == null ? "-" : target.getType().toShortString(), sp.getHealth()));
            if (tl[0].equals("RETRIBUTION") && target != null) {
                sp.invulnerableTime = 0;
                sp.hurt(sp.damageSources().mobAttack((LivingEntity) target), 3F);
            }
        } catch (ReflectiveOperationException | RuntimeException ex) {
            note("talisman " + tl[0] + ": " + ex + (ex.getCause() == null ? "" : " / " + ex.getCause()));
        }
    }

    private static void afterTalisman(IntegratedServer server, String[] tl) {
        ServerPlayer sp = serverPlayer(server);
        StringBuilder b = new StringBuilder("talisman " + tl[0] + ": after,");
        if (sp != null) {
            b.append(String.format(java.util.Locale.ROOT, " player hp %.1f effects %s", sp.getHealth(),
                sp.getActiveEffects().stream().map(x -> x.getEffect().getRegisteredName()).toList()));
        }
        for (Entity f : TALISMAN_FOES) {
            if (f instanceof LivingEntity le) {
                b.append(String.format(java.util.Locale.ROOT, "; foe %s alive %b hp %.1f effects %s", le.getType().toShortString(), le.isAlive(), le.getHealth(),
                    le.getActiveEffects().stream().map(x -> x.getEffect().getRegisteredName()).toList()));
            }
        }
        int near = server.overworld().getEntities((Entity) null, new AABB(sx - 12, sy - 3, sz - 10, sx + 12, sy + 8, sz + 14),
            x -> !(x instanceof net.minecraft.world.entity.player.Player)).size();
        b.append("; entities about ").append(near);
        note(b.toString());
    }

    static void command(IntegratedServer server, String command) {
        if (!server.isSameThread()) {                                   // (r119: a word given from the drawing thread took away a creature while the server was counting them, and brought the world down)
            server.execute(() -> command(server, command));
            return;
        }
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), command);
    }

    /** A white stage 40 blocks up, the royals on its back row and the villagers and trader on the front row. */
    private static void stage(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        String name = mc.player.getGameProfile().getName();
        sx = Math.floor(mc.player.getX()) + 0.5;
        sy = Math.floor(mc.player.getY()) + 40;
        sz = Math.floor(mc.player.getZ()) + 0.5;
        server.execute(() -> {
            for (String c : new String[]{"gamemode creative " + name, "time set 6000", "weather clear 100000", "gamerule doDaylightCycle false",
                "gamerule doWeatherCycle false", "gamerule doMobSpawning false", "effect give " + name + " minecraft:night_vision infinite 0 true"}) {
                command(server, c);
            }
            int x = (int) Math.floor(sx), y = (int) sy - 1, z = (int) Math.floor(sz);
            command(server, String.format("fill %d %d %d %d %d %d minecraft:white_concrete", x - 14, y, z - 4, x + 14, y, z + 22));
            command(server, String.format("fill %d %d %d %d %d %d minecraft:air", x - 14, y + 1, z - 4, x + 14, y + 8, z + 22));
            // the royals, z + 6, facing north toward the camera
            for (int i = 0; i < ROYALS.length; i++) {
                command(server, String.format(java.util.Locale.ROOT,
                    "summon oror_supreme_bosses:%s %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\"]}",
                    ROYALS[i], sx - 7 + i * 2, y + 1, sz + 6));
            }
            // the villagers and the trader, z + 16
            String[] people = {"villager", "villager", "villager", "villager", "wandering_trader", "wandering_trader"};
            String[] hands = {"minecraft:iron_sword", "minecraft:iron_axe", "minecraft:bow", "", "minecraft:iron_sword", ""};
            String[] professions = {"weaponsmith", "farmer", "fletcher", "librarian", "", ""};
            for (int i = 0; i < people.length; i++) {
                String data = "NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\"]"
                    + (hands[i].isEmpty() ? "" : ",HandItems:[{id:\"" + hands[i] + "\",count:1},{}]")
                    + (professions[i].isEmpty() ? "" : ",VillagerData:{profession:\"minecraft:" + professions[i] + "\",level:2,type:\"minecraft:plains\"}");
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:%s %.1f %d %.1f {%s}", people[i], sx - 5 + i * 2, y + 1, sz + 16, data));
            }
            note("stage at " + x + " " + y + " " + z);
        });
    }

    /**
     * (051) The forbidden vault's arms on a row in front of the camera, shown as in an inventory slot: the five king-slayers,
     * the vault's three blades, the railgun and the laser gun (the stage's people cleared away first).
     */
    private static void arms(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        String[] ids = {"kingslayer_sword", "kingslayer_axe", "kingslayer_bow", "kingslayer_crossbow", "kingslayer_trident", "azure_blade",
            "star_staff", "reverie_rapier", "railgun", "laser_gun"};
        server.execute(() -> {
            command(server, "kill @e[tag=oror_look]");
            for (int i = 0; i < ids.length; i++) {
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:item_display %.2f %.2f %.2f "
                        + "{item:{id:\"oror_supreme_bosses:%s\",count:1},item_display:\"gui\",billboard:\"center\",Tags:[\"oror_look\"],"
                        + "transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.9f,0.9f,0.9f]}}",
                    sx - 2.0 + (i % 5) * 1.0, sy + 1.9 - (i / 5) * 1.0, sz + 4.0, ids[i]));
            }
            note("arms on show");
        });
    }

    /** (052) The items whose sprites were placeholders, redrawn: twenty in four rows as they are seen in the world (their
     * 3D models; the inventory keeps the 2D icons), and an armour stand in the dragon coat and Teia's boots holding the
     * forge's repair tool and the squad banner. */
    private static void gear(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        String[] ids = {"star_shard", "dragon_core", "forge_core", "curse_residue", "world_thread", "rewind_talisman", "purifying_dew",
            "mana_crystal", "dungeon_key", "field_guide", "forge_tool", "dragon_coat", "teia_boots", "omniregistry_treasure", "villager_king_token",
            "focus_cell", "dodge_talon", "last_bloom", "parry_emblem", "squad_banner"};
        server.execute(() -> {
            command(server, "kill @e[tag=oror_look]");
            command(server, "kill @e[type=minecraft:item]");
            for (int i = 0; i < ids.length; i++) {
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:item_display %.2f %.2f %.2f "
                        + "{item:{id:\"oror_supreme_bosses:%s\",count:1},item_display:\"fixed\",Rotation:[200f,0f],Tags:[\"oror_look\"],"
                        + "transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.85f,0.85f,0.85f]}}",
                    sx - 2.0 + (i % 5) * 1.0, sy + 3.4 - (i / 5) * 1.0, sz + 5.0, ids[i]));
            }
            // the redrawn boss seals and sealed gates, on the floor either side of the row
            String[] blocks = {"bahamut_boss_seal", "elseria_boss_seal", "hephaistos_boss_seal", "teia_boss_seal", "yggdrasil_boss_seal",
                "ouroboros_boss_seal", "sword_gate", "laboratory_gate", "tragedy_gate", "lucifara_boss_seal", "kokuhaku_boss_seal", "valeria_boss_seal"};
            for (int i = 0; i < blocks.length; i++) {
                int x = (int) Math.floor(sx) + (i < 6 ? -9 + i : 4 + (i - 6));
                command(server, String.format(java.util.Locale.ROOT, "setblock %d %d %d oror_supreme_bosses:%s", x, (int) Math.floor(sy),
                    (int) Math.floor(sz) + 7, blocks[i]));
            }
            command(server, String.format(java.util.Locale.ROOT, "summon minecraft:armor_stand %.2f %d %.2f {ShowArms:1b,NoBasePlate:1b,"
                + "Rotation:[180f,0f],Tags:[\"oror_look\"],ArmorItems:[{id:\"oror_supreme_bosses:teia_boots\",count:1},{},"
                + "{id:\"oror_supreme_bosses:dragon_coat\",count:1},{}],HandItems:[{id:\"oror_supreme_bosses:forge_tool\",count:1},"
                + "{id:\"oror_supreme_bosses:squad_banner\",count:1}],Pose:{RightArm:[-60f,0f,0f],LeftArm:[-30f,10f,-10f]}}", sx + 3.6, (int) sy,
                sz + 3.2));
            note("gear on show");
        });
    }

    /** (052) The gear worn by the camera's player (through the patch's WornGear, Curios's slots): the rewind talisman
     * round the neck, the parry emblem on the left arm, the dodge talon on the right hand, the squad banner on the back,
     * the last bloom in the hair, all ready (their cooldowns cleared); or taken off again. */
    private static void wornGear(Minecraft mc, boolean on) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        server.execute(() -> {
            ServerPlayer p = server.getPlayerList().getPlayers().isEmpty() ? null : server.getPlayerList().getPlayers().get(0);
            if (p == null) {
                return;
            }
            if (on) {
                command(server, "kill @e[tag=oror_look]");
            }
            String[][] gear = {{"necklace", "rewind_talisman"}, {"bracelet", "parry_emblem"}, {"hands", "dodge_talon"}, {"back", "squad_banner"},
                {"head", "last_bloom"}};
            int worn = 0;
            try {
                Method wear = Class.forName("jp.oror.reborn.gear.WornGear").getMethod("wear", LivingEntity.class, String.class,
                    net.minecraft.world.item.ItemStack.class);
                for (String[] g : gear) {
                    net.minecraft.world.item.Item item = net.minecraft.core.registries.BuiltInRegistries.ITEM.get(
                        net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", g[1]));
                    p.getCooldowns().removeCooldown(item);
                    if ((boolean) wear.invoke(null, p, g[0], on ? new net.minecraft.world.item.ItemStack(item) : net.minecraft.world.item.ItemStack.EMPTY)) {
                        worn++;
                    }
                }
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("worn gear failed: " + ex);
            }
            p.setItemInHand(InteractionHand.MAIN_HAND, net.minecraft.world.item.ItemStack.EMPTY);
            note((on ? "gear worn: " : "gear taken off: ") + worn + " of " + gear.length);
        });
    }

    /** (052) The Nightfall gear put to work for the camera's player (its cooldowns started), so that its at-work and
     * recharging looks are what the row shows next. */
    private static void gearAtWork(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        server.execute(() -> {
            ServerPlayer p = server.getPlayerList().getPlayers().isEmpty() ? null : server.getPlayerList().getPlayers().get(0);
            if (p == null) {
                return;
            }
            String[][] gear = {{"parry_emblem", "100"}, {"dodge_talon", "60"}, {"squad_banner", "600"}, {"last_bloom", "3600"}};
            for (String[] g : gear) {
                p.getCooldowns().addCooldown(net.minecraft.core.registries.BuiltInRegistries.ITEM.get(
                    net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", g[0])), Integer.parseInt(g[1]));
            }
            note("gear at work");
        });
    }

    /** (051) Three of OROR's creatures and three of its people, as 0.17.27-0.17.29 drew and modelled them. */
    private static void creatures(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        String[] ids = {"bahamut", "kurma", "demiurgos", "valeria", "arcana", "teia"};
        server.execute(() -> {
            command(server, "kill @e[tag=oror_look]");
            for (int i = 0; i < ids.length; i++) {
                command(server, String.format(java.util.Locale.ROOT,
                    "summon oror_supreme_bosses:%s %.1f %d %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\"]}",
                    ids[i], sx - 10 + (i % 3) * 10 + (i >= 3 ? 5 : 0), (int) sy, sz + (i >= 3 ? 4 : 14)));
            }
            note("creatures on show");
        });
    }

    /**
     * (051) One fighter facing a vindicator across the stage (left and right of the camera), both with their AI: the
     * shots that follow catch how it moves, casts and strikes.
     */
    private static void duel(Minecraft mc, String who) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        server.execute(() -> {
            ServerLevel level = server.overworld();
            // the stage cleared: what earlier scenes set out (the royals' king survives /kill), and what they dropped
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 30, sy - 6, sz - 20, sx + 30, sy + 20, sz + 40),
                x -> x.getTags().contains("oror_look") || x instanceof net.minecraft.world.entity.item.ItemEntity
                    || x instanceof net.minecraft.world.entity.monster.Vindicator)) {
                e.discard();
            }
            command(server, String.format(java.util.Locale.ROOT,
                "summon oror_supreme_bosses:%s %.1f %d %.1f {PersistenceRequired:1b,Rotation:[-90f,0f],Tags:[\"oror_look\",\"oror_look_hero\"]}", who,
                sx - 1.8, (int) sy, sz + 6));
            command(server, String.format(java.util.Locale.ROOT, "summon minecraft:vindicator %.1f %d %.1f {PersistenceRequired:1b,Invulnerable:1b,"
                + "Rotation:[90f,0f],Tags:[\"oror_look\",\"oror_look_foe\"],HandItems:[{id:\"minecraft:iron_axe\",count:1},{}]}", sx + 1.8, (int) sy,
                sz + 6));
            note("duel: " + who);
        });
    }

    /**
     * (052) The duel's two set on each other, healed, and brought back to the stage if they have wandered off it, so that
     * the character keeps fighting (its techniques, big moves and guard) in front of the camera.
     */
    private static void engage(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (server == null) {
            return;
        }
        server.execute(() -> {
            ServerLevel level = server.overworld();
            net.minecraft.world.entity.Mob hero = null, foe = null;
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 24, sy - 4, sz - 16, sx + 24, sy + 12, sz + 30),
                x -> x.getTags().contains("oror_look") && x instanceof net.minecraft.world.entity.Mob)) {
                net.minecraft.world.entity.Mob m = (net.minecraft.world.entity.Mob) e;
                if (e.getTags().contains("oror_look_foe")) {
                    foe = m;
                } else if (e.getTags().contains("oror_look_hero")) {
                    hero = m;
                }
            }
            if (hero == null || foe == null) {
                note("engage: hero " + (hero != null) + " foe " + (foe != null));
                return;
            }
            for (net.minecraft.world.entity.Mob m : List.of(hero, foe)) {
                m.setHealth(m.getMaxHealth());
                if (Math.abs(m.getX() - sx) > 7 || Math.abs(m.getZ() - (sz + 6)) > 6 || Math.abs(m.getY() - sy) > 6) {
                    m.teleportTo(sx + (m == hero ? -1.8 : 1.8), sy, sz + 6);
                }
            }
            hero.setTarget(foe);
            foe.setTarget(hero);
            net.minecraft.nbt.CompoundTag data = hero.getPersistentData();
            note("engage: " + net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(hero.getType()).getPath() + " holds "
                + net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(hero.getMainHandItem().getItem()).getPath() + " dist "
                + String.format(java.util.Locale.ROOT, "%.1f", hero.distanceTo(foe)) + " move " + data.getString("ororMove") + " parries "
                + data.getInt("OrorParries") + "/" + data.getInt("RoyalParries") + " blocks " + data.getInt("OrorBlocks") + "/"
                + data.getInt("RoyalBlocks") + " cast " + data.getInt("OrorCastSequence"));
        });
    }

    /** The camera (the player, flying) at the stage's origin plus dx, dy, dz, turned to yaw, a little above the floor. */
    private static void view(Minecraft mc, double dx, double dy, double dz, float yaw, float pitch) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        mc.player.getAbilities().flying = true;
        server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "tp %s %.2f %.2f %.2f %.1f %.1f", name, sx + dx, sy + 0.2 + dy, sz + dz, yaw, pitch)));
    }

    /** Every entity of the row (the royals' row at z + 6 when row is 0, the villagers' at z + 16) swings its main hand. */
    private static void swing(Minecraft mc, int row) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            ServerLevel level = server.overworld();
            double z = sz + (row == 0 ? 6 : 16);
            int n = 0;
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 15, sy - 2, z - 1.5, sx + 15, sy + 4, z + 1.5),
                x -> x.getTags().contains("oror_look"))) {
                if (e instanceof LivingEntity l) {
                    l.swing(InteractionHand.MAIN_HAND, true);
                    n++;
                }
            }
            note("swing row " + row + ": " + n);
        });
    }

    private static void renderers(Minecraft mc) {
        List<String> lines = new ArrayList<>();
        for (Entity e : mc.level.entitiesForRendering()) {
            if (e.getTags().contains("oror_look") || e instanceof LivingEntity && e.distanceToSqr(mc.player) < 900) {
                lines.add(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()) + " -> "
                    + mc.getEntityRenderDispatcher().getRenderer(e).getClass().getName()
                    + (e instanceof LivingEntity l ? " holding " + l.getMainHandItem() : ""));
            }
        }
        note("renderers: " + lines);
    }

    /** To the capital's throne room (CitadelSites.capital() by reflection): the camera seven blocks in front of the throne. */
    private static void throne(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        server.execute(() -> {
            try {
                Class<?> sites = Class.forName("jp.oror.reborn.citadel.CitadelSites");
                Object site = sites.getMethod("capital").invoke(null);
                if (site == null) {
                    note("no capital");
                    return;
                }
                Method throne = site.getClass().getMethod("throne");
                throne.setAccessible(true);
                BlockPos t = (BlockPos) throne.invoke(site);
                note("throne " + t.toShortString());
                command(server, String.format("tp %s %d %d %d 180 10", name, t.getX(), t.getY() + 1, t.getZ() + 8));
                command(server, "gamemode spectator " + name);
            } catch (Throwable error) {
                note("throne lookup failed: " + error);
            }
        });
    }

    /**
     * Above the natural capital: dx, dz from its centre (the save's origin), height blocks over its ground, looking down
     * at 60 degrees toward the south. Shows whether the outer belt (runways, helipads) is open sky.
     */
    private static void overCapital(Minecraft mc, int dx, int dz, int height) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        server.execute(() -> {
            try {
                Class<?> sites = Class.forName("jp.oror.reborn.citadel.CitadelSites");
                Object site = sites.getMethod("capital").invoke(null);
                Method center = site.getClass().getMethod("center");
                center.setAccessible(true);
                BlockPos c = (BlockPos) center.invoke(site);
                command(server, String.format("tp %s %d %d %d 0 60", name, c.getX() + dx, c.getY() + height, c.getZ() + dz - height / 2));
                note("over the capital at " + (c.getX() + dx) + " " + (c.getZ() + dz));
            } catch (Throwable error) {
                note("capital lookup failed: " + error);
            }
        });
    }

    /** At dx, dy, dz from the natural capital's centre (the save's origin, at its ground level), facing yaw, pitch. */
    static void atCapital(Minecraft mc, int dx, int dy, int dz, float yaw, float pitch) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        mc.player.getAbilities().flying = true;                    // (r114: he fell on the roofs below, and the picture was of tiles)
        mc.player.onUpdateAbilities();
        mc.player.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        server.execute(() -> {
            try {
                Class<?> sites = Class.forName("jp.oror.reborn.citadel.CitadelSites");
                Object site = sites.getMethod("capital").invoke(null);
                Method center = site.getClass().getMethod("center");
                center.setAccessible(true);
                BlockPos c = (BlockPos) center.invoke(site);
                command(server, String.format(java.util.Locale.ROOT, "tp %s %d %d %d %.1f %.1f", name, c.getX() + dx, c.getY() + dy, c.getZ() + dz, yaw, pitch));
                note("at the capital " + (c.getX() + dx) + " " + (c.getY() + dy) + " " + (c.getZ() + dz));
            } catch (Throwable error) {
                note("capital lookup failed: " + error);
            }
        });
    }

    /** (r118) Into one of the great cities, hanging in the air at that place of it. */
    private static int[] pit() {
        try {
            Class<?> p = Class.forName("jp.oror.reborn.metro.MetroPlan");
            Object plan = p.getMethod("of", String.class).invoke(null, "jackpot");
            return (int[]) p.getMethod("mark", String.class).invoke(plan, "pit");
        } catch (ReflectiveOperationException e) {
            note("no pit: " + e);
            return null;
        }
    }

    /** What the far city costs in frames: at so many places, with it and without it, twice. */
    private static int frames(Minecraft mc, int at, int places) {
        Object[][] all = {{"jackpot", 4, 102, 720, 180F, -10F}, {"jackpot", -520, 430, 930, 208F, 14F}, {"purgatory", 0, 230, 1130, 180F, 0F}, {"terminus", 0, 110, 900, 180F, -10F}};
        for (Object[] v : java.util.Arrays.copyOf(all, places)) {
            PLAN.put(at, () -> inCity(mc, (String) v[0], (Integer) v[1], (Integer) v[2], (Integer) v[3], (Float) v[4], (Float) v[5]));
            for (int k = 0; k < 4; k++) {
                boolean on = k % 2 == 0;
                PLAN.put(at + 1100 + k * 160, () -> farCity(on));
                PLAN.put(at + 1250 + k * 160, () -> note("metrofps " + v[0] + " " + v[1] + " far " + on + " fps " + mc.getFps() + farDrawn()));
            }
            at += 1760;
        }
        return at;
    }

    private static String farDrawn() {
        try {
            Class<?> c = Class.forName("jp.oror.reborn.metro.client.MetroFar");
            return " pieces " + c.getField("drawn").getInt(null) + " in " + c.getField("calls").getInt(null) + " runs";
        } catch (ReflectiveOperationException e) {
            return "";
        }
    }

    static void farCity(boolean on) {
        try {
            Class.forName("jp.oror.reborn.metro.client.MetroFar").getField("on").setBoolean(null, on);
        } catch (ReflectiveOperationException e) {
            note("no far city to turn: " + e);
        }
    }

    static void inCity(Minecraft mc, String city, int x, int y, int z, float yaw, float pitch) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        mc.player.getAbilities().flying = true;
        mc.player.onUpdateAbilities();
        mc.player.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        server.execute(() -> {
            command(server, String.format(java.util.Locale.ROOT, "execute in oror_supreme_bosses:%s run tp %s %d %d %d %.1f %.1f", city, name, x, y, z, yaw, pitch));
            note("in " + city + " " + x + " " + y + " " + z);
        });
    }

    /** (059c) The living OROR kinds (not the placed gear, not projectiles), by name. */
    private static List<String> mobKinds() {
        List<String> out = new ArrayList<>();
        for (var en : net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.entrySet()) {
            net.minecraft.resources.ResourceLocation id = en.getKey().location();
            if (id.getNamespace().equals("oror_supreme_bosses") && en.getValue().getCategory() != net.minecraft.world.entity.MobCategory.MISC) {
                out.add(id.getPath());
            }
        }
        Collections.sort(out);
        return out;
    }

    /** (059c) The stage cleared, then a batch of OROR mobs in a row with their AI and, facing them, armed vindicators and zombies. */
    private static void mobBatch(Minecraft mc, List<String> batch) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            clearStageNow(server.overworld());
            for (int i = 0; i < batch.size(); i++) {
                command(server, String.format(java.util.Locale.ROOT,
                    "summon oror_supreme_bosses:%s %.1f %d %.1f {PersistenceRequired:1b,Rotation:[180f,0f],Tags:[\"oror_look\",\"oror_look_hero\"]}",
                    batch.get(i), sx - 9 + i * 3, (int) sy, sz + 8));
            }
            for (int i = 0; i < 6; i++) {
                String foe = i % 2 == 0 ? "vindicator" : "zombie";
                command(server, String.format(java.util.Locale.ROOT, "summon minecraft:%s %.1f %d %.1f {PersistenceRequired:1b,Rotation:[0f,0f],"
                    + "Tags:[\"oror_look\",\"oror_look_foe\"],HandItems:[{id:\"minecraft:iron_axe\",count:1},{}]}", foe, sx - 8 + i * 3.2, (int) sy,
                    sz + 15));
            }
            note("mob batch " + batch);
        });
    }

    private static void clearStageNow(ServerLevel level) {
        for (Entity e : level.getEntities((Entity) null, new AABB(sx - 40, sy - 30, sz - 30, sx + 40, sy + 30, sz + 50),
            x -> !(x instanceof ServerPlayer))) {
            e.discard();
        }
    }

    private static void clearMobs(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> clearStageNow(server.overworld()));
    }

    /** (059c) The batch's mobs and their foes set on each other, healed, and brought back onto the stage. */
    private static void setOn(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            ServerLevel level = server.overworld();
            List<net.minecraft.world.entity.Mob> heroes = new ArrayList<>(), foes = new ArrayList<>();
            for (Entity e : level.getEntities((Entity) null, new AABB(sx - 40, sy - 30, sz - 30, sx + 40, sy + 30, sz + 50),
                x -> x.getTags().contains("oror_look") && x instanceof net.minecraft.world.entity.Mob)) {
                // (059e) the dead left to fall: a foe killed and then given its health back lay red and flat on the stage
                // for the rest of the batch (the 059c frames), a corpse that never went
                if (((net.minecraft.world.entity.Mob) e).isDeadOrDying()) {
                    continue;
                }
                (e.getTags().contains("oror_look_foe") ? foes : heroes).add((net.minecraft.world.entity.Mob) e);
            }
            for (int i = 0; i < heroes.size(); i++) {
                net.minecraft.world.entity.Mob h = heroes.get(i);
                if (Math.abs(h.getX() - sx) > 13 || Math.abs(h.getZ() - (sz + 10)) > 12 || Math.abs(h.getY() - sy) > 8) {
                    h.teleportTo(sx - 9 + (i % 7) * 3, sy, sz + 8);
                }
                if (!foes.isEmpty()) {
                    net.minecraft.world.entity.Mob f = foes.get(i % foes.size());
                    h.setTarget(f);
                    f.setTarget(h);
                }
            }
            for (int i = 0; i < foes.size(); i++) {
                net.minecraft.world.entity.Mob f = foes.get(i);
                f.setHealth(f.getMaxHealth());
                if (Math.abs(f.getX() - sx) > 13 || Math.abs(f.getZ() - (sz + 10)) > 12 || Math.abs(f.getY() - sy) > 8) {
                    f.teleportTo(sx - 8 + (i % 6) * 3.2, sy, sz + 15);
                }
            }
        });
    }

    /**
     * (059c) Where the player is: the capital's chunks within four chunks compared with the template (CitadelIntegrity),
     * those of them the capital was never built in (no Royal Capital biome at their middle), the server's mean tick time
     * and the entities within 160 blocks by kind.
     */
    // ------------------------------------------------------------------------------------------------------ (r84) tour

    private static final List<BlockPos> TOUR_VILLAGES = new java.util.concurrent.CopyOnWriteArrayList<>();
    private static final List<String> TOUR_NAMES = new java.util.concurrent.CopyOnWriteArrayList<>();
    private static final int[] TOUR_GROUND = new int[16];
    private static volatile boolean tourSearched;

    private static void tourScene(Minecraft mc, int t) {
        if (t != 3) {
            return;
        }
        mc.options.hideGui = true;
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        server.execute(() -> {
            command(server, "effect give " + name + " minecraft:resistance infinite 4 true");
        });
        PLAN.put(20, () -> where(mc, "spawn"));
        // a camera that stays where it is put (a creative player fell from each view to the ground)
        PLAN.put(662, () -> server.execute(() -> command(server, "gamemode spectator " + name)));
        PLAN.put(60, () -> shotWhenDrawn("t01_spawn", 60, 460));
        PLAN.put(660, () -> tourAudit(mc, "spawn (the summoning chamber, standing still)"));
        PLAN.put(670, () -> server.execute(() -> {
            ServerPlayer pl = server.getPlayerList().getPlayers().get(0);
            BlockPos at = pl.blockPosition();
            int y = server.overworld().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.getX(), at.getZ());
            command(server, String.format(java.util.Locale.ROOT, "tp %s %d %d %d 0 35", name, at.getX(), y + 25, at.getZ() - 30));
        }));
        PLAN.put(700, () -> shotWhenDrawn("t02_spawn_above", 700, 1100));
        PLAN.put(1110, () -> findVillages(mc));
        PLAN.put(1400, () -> planVillages(mc, 1400, 0));
    }

    private static void where(Minecraft mc, String label) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            ServerPlayer pl = server.getPlayerList().getPlayers().get(0);
            BlockPos at = pl.blockPosition();
            note("where " + label + " " + at.toShortString() + " biome "
                + server.overworld().getBiome(at).unwrapKey().map(k -> k.location().toString()).orElse("?"));
        });
    }

    /** The nearest villages of each kind about the spawn (vanilla's tag and any other mod's structure named a village). */
    private static void findVillages(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            try {
                ServerLevel level = server.overworld();
                BlockPos spawn = level.getSharedSpawnPos();
                var reg = level.registryAccess().registryOrThrow(net.minecraft.core.registries.Registries.STRUCTURE);
                var gen = level.getChunkSource().getGenerator();
                List<net.minecraft.core.HolderSet<net.minecraft.world.level.levelgen.structure.Structure>> wanted = new ArrayList<>();
                reg.getTag(net.minecraft.tags.StructureTags.VILLAGE).ifPresent(wanted::add);
                for (var e : reg.entrySet()) {
                    String id = e.getKey().location().toString();
                    if (!e.getKey().location().getNamespace().equals("minecraft") && (id.contains("village") || id.contains("town"))) {
                        wanted.add(net.minecraft.core.HolderSet.direct(reg.wrapAsHolder(e.getValue())));
                    }
                }
                BlockPos[] from = {spawn, spawn.offset(1500, 0, 0), spawn.offset(0, 0, 1500), spawn.offset(-1500, 0, 0)};
                for (int i = 0; i < wanted.size() && TOUR_VILLAGES.size() < 6; i++) {
                    for (BlockPos f : (i == 0 ? from : new BlockPos[]{spawn})) {
                        if (TOUR_VILLAGES.size() >= 6) {
                            break;
                        }
                        var found = gen.findNearestMapStructure(level, wanted.get(i), f, 64, false);
                        if (found == null) {
                            continue;
                        }
                        BlockPos p = found.getFirst();
                        boolean seen = false;
                        for (BlockPos q : TOUR_VILLAGES) {
                            seen |= q.distManhattan(p) < 64;
                        }
                        if (!seen) {
                            TOUR_VILLAGES.add(p);
                            TOUR_NAMES.add(found.getSecond().unwrapKey().map(k -> k.location().toString()).orElse("?"));
                        }
                    }
                }
                // (r85) and two of OROR's citadels, how the land round them is shaped (TerrainFit: no mountain hollowed over them)
                List<net.minecraft.core.Holder<net.minecraft.world.level.levelgen.structure.Structure>> citadels = new ArrayList<>();
                for (var e : reg.entrySet()) {
                    if (e.getKey().location().getNamespace().equals("oror_supreme_bosses") && e.getKey().location().getPath().endsWith("_citadel")) {
                        citadels.add(reg.wrapAsHolder(e.getValue()));
                    }
                }
                if (!citadels.isEmpty()) {
                    var set = net.minecraft.core.HolderSet.direct(citadels);
                    for (BlockPos f : new BlockPos[]{spawn, spawn.offset(-1500, 0, 1500)}) {
                        var found = gen.findNearestMapStructure(level, set, f, 100, false);
                        if (found != null && TOUR_VILLAGES.stream().noneMatch(q -> q.distManhattan(found.getFirst()) < 64)) {
                            TOUR_VILLAGES.add(found.getFirst());
                            TOUR_NAMES.add(found.getSecond().unwrapKey().map(k -> k.location().toString()).orElse("?"));
                        }
                    }
                }
                note("tour villages " + TOUR_NAMES + " at " + TOUR_VILLAGES.stream().map(BlockPos::toShortString).toList());
            } catch (Throwable error) {
                note("tour villages failed: " + error);
            } finally {
                tourSearched = true;
            }
        });
    }

    private static void planVillages(Minecraft mc, int at, int tries) {
        if (!tourSearched && tries < 20) {
            PLAN.put(at + 200, () -> planVillages(mc, at + 200, tries + 1));
            return;
        }
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        int t = at + 10;
        for (int i = 0; i < TOUR_VILLAGES.size(); i++) {
            int k = i;
            BlockPos c = TOUR_VILLAGES.get(i);
            String tag = String.format(java.util.Locale.ROOT, "t1%d_%s", i, TOUR_NAMES.get(i).replaceAll("^.*[:/]", ""));
            int b = t;
            PLAN.put(b, () -> command(server, String.format(java.util.Locale.ROOT, "tp %s %d 200 %d 0 90", name, c.getX(), c.getZ())));
            PLAN.put(b + 120, () -> server.execute(() -> {
                ServerLevel level = server.overworld();
                int y = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, c.getX(), c.getZ());
                TOUR_GROUND[k] = y;
                command(server, String.format(java.util.Locale.ROOT, "tp %s %d %d %d 0 55", name, c.getX(), y + 48, c.getZ() - 34));
                note("village " + k + " " + TOUR_NAMES.get(k) + " ground " + y);
            }));
            PLAN.put(b + 160, () -> shotWhenDrawn(tag + "_aerial", b + 160, b + 600));
            PLAN.put(b + 610, () -> server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "tp %s %d %d %d -45 12", name,
                c.getX() - 26, TOUR_GROUND[k] + 9, c.getZ() - 26))));
            PLAN.put(b + 650, () -> shotWhenDrawn(tag + "_sw", b + 650, b + 1000));
            PLAN.put(b + 1010, () -> server.execute(() -> command(server, String.format(java.util.Locale.ROOT, "tp %s %d %d %d 135 12", name,
                c.getX() + 26, TOUR_GROUND[k] + 9, c.getZ() + 26))));
            PLAN.put(b + 1050, () -> shotWhenDrawn(tag + "_ne", b + 1050, b + 1400));
            PLAN.put(b + 1410, () -> villageScan(mc, k));
            PLAN.put(b + 1650, () -> tourAudit(mc, "village " + k + " " + TOUR_NAMES.get(k)));
            t += 1670;
        }
        int c0 = t;
        PLAN.put(c0, () -> overCapital(mc, 0, 0, 120));
        PLAN.put(c0 + 40, () -> shotWhenDrawn("t30_capital_above", c0 + 40, c0 + 600));
        PLAN.put(c0 + 610, () -> atCapital(mc, 0, 7, -204, 180F, 20F));
        PLAN.put(c0 + 650, () -> shotWhenDrawn("t31_capital_road", c0 + 650, c0 + 1100));
        // (r86) the capital's weapons on the land: a field gun's emplacement and a tank's hardstand out in the east belt
        PLAN.put(c0 + 1110, () -> atCapital(mc, 548, 6, -418, -135F, 22F));
        PLAN.put(c0 + 1150, () -> shotWhenDrawn("t32_capital_field_gun", c0 + 1150, c0 + 1500));
        PLAN.put(c0 + 1510, () -> atCapital(mc, 546, 7, -136, -135F, 22F));
        PLAN.put(c0 + 1550, () -> shotWhenDrawn("t33_capital_field_tank", c0 + 1550, c0 + 1900));
        PLAN.put(c0 + 1950, () -> tourAudit(mc, "capital (the east belt's field positions)"));
        // the spawn again, its chunks made long since: what it costs to stand there once the world has settled
        PLAN.put(c0 + 2050, () -> server.execute(() -> {
            BlockPos sp = server.overworld().getSharedSpawnPos();
            command(server, String.format(java.util.Locale.ROOT, "tp %s %d %d %d 0 30", name, sp.getX(), sp.getY() + 1, sp.getZ()));
        }));
        PLAN.put(c0 + 3250, () -> tourAudit(mc, "spawn again (after the tour)"));
        PLAN.put(c0 + 3350, () -> finish(mc, "complete (tour)"));
        note("tour planned to tick " + (c0 + 3350));
    }

    private static final java.util.Map<UUID, double[]> STAND_LAST = new java.util.HashMap<>();
    private static final java.util.Map<String, Integer> STAND_HITS = new java.util.concurrent.ConcurrentHashMap<>();
    private static final java.util.Map<UUID, Integer> STAND_HIT_BY = new java.util.concurrent.ConcurrentHashMap<>();
    private static boolean standListening;
    private static final int STAND_FROM = 1200, STAND_LEN = 7200;

    private static String typeOf(Entity e) {
        return net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString();
    }

    private static volatile long tickStart;
    private static final List<String> SPIKES = new ArrayList<>();

    private static void standScene(Minecraft mc, int t) {
        IntegratedServer server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().getName();
        if (t == 3) {
            mc.options.hideGui = true;
            if (!standListening) {
                standListening = true;
                NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent e) -> {
                    Entity by = e.getSource().getEntity();
                    if (e.getEntity() instanceof ServerPlayer && by != null && by != e.getEntity()) {
                        STAND_HITS.merge(typeOf(by) + (e.getSource().getDirectEntity() != by ? " (shot)" : ""), 1, Integer::sum);
                        STAND_HIT_BY.merge(by.getUUID(), 1, Integer::sum);
                    }
                });
                // (r98, the user: "デバッグして まだ下げれる"; r97's stand: ticks of 100-180 ms now and then) each server tick
                // over 60 ms, by the wall clock, so that the profile's samples in those ticks can be told apart
                NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Pre e) -> tickStart = System.nanoTime());
                NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e) -> {
                    long ns = System.nanoTime() - tickStart;
                    if (tickStart != 0 && ns > 60_000_000L && SPIKES.size() < 5000) {
                        java.time.LocalTime end = java.time.LocalTime.now();
                        java.time.LocalTime start = end.minusNanos(ns);
                        synchronized (SPIKES) {
                            SPIKES.add(start + " " + end + " " + (ns / 1_000_000L));
                        }
                    }
                });
            }
            server.execute(() -> {
                for (String c : new String[]{"difficulty normal", "gamemode survival " + name, "effect give " + name + " minecraft:resistance infinite 4 true",
                    "effect give " + name + " minecraft:saturation infinite 0 true", "effect give " + name + " minecraft:regeneration infinite 4 true",
                    "gamerule doDaylightCycle false", "time set 14000", "weather clear 100000"}) {
                    command(server, c);
                }
                ServerLevel level = server.overworld();
                BlockPos spawn = level.getSharedSpawnPos();
                // (r97) dry open ground near the spawn (the first stand was on a river's bed, under water): the nearest
                // column whose top is a solid block with no fluid over it
                BlockPos sp = spawn;
                int y = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, sp.getX(), sp.getZ());
                search:
                for (int r = 0; r <= 96; r += 4) {
                    for (int dx = -r; dx <= r; dx += 4) {
                        for (int dz = -r; dz <= r; dz += 4) {
                            if (Math.max(Math.abs(dx), Math.abs(dz)) != r) {
                                continue;
                            }
                            int x = spawn.getX() + dx, z = spawn.getZ() + dz;
                            int top = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                            BlockPos ground = new BlockPos(x, top - 1, z);
                            // (r97b) not a tall building's roof (the second stand was at y 253, over a tower)
                            if (top < 140 && level.getFluidState(ground).isEmpty() && level.getFluidState(ground.above()).isEmpty()
                                && level.getBlockState(ground).isFaceSturdy(level, ground, net.minecraft.core.Direction.UP)
                                && level.canSeeSky(ground.above())) {
                                sp = ground.above();
                                y = top;
                                break search;
                            }
                        }
                    }
                }
                command(server, String.format(java.util.Locale.ROOT, "tp %s %d %d %d 0 20", name, sp.getX(), y, sp.getZ()));
                note("stand at " + sp.getX() + " " + y + " " + sp.getZ() + " biome "
                    + level.getBiome(new BlockPos(sp.getX(), y, sp.getZ())).unwrapKey().map(k -> k.location().toString()).orElse("?"));
            });
            PLAN.put(400, () -> shotWhenDrawn("s01_stand", 400, 900));
        }
        if (t == STAND_FROM) {
            server.execute(() -> {
                server.startTimeProfiler();
                note("stand: the server's profiler started");
            });
        }
        if (t >= STAND_FROM && t <= STAND_FROM + STAND_LEN && t % 20 == 0) {
            boolean report = t > STAND_FROM && (t - STAND_FROM) % 200 == 0;
            int fps = mc.getFps();
            server.execute(() -> standSample(server, report, fps));
        }
        if (t == STAND_FROM + 1800) {
            PLAN.put(t + 1, () -> shotWhenDrawn("s02_stand_night", t + 1, t + 400));
        }
        if (t == STAND_FROM + STAND_LEN + 20) {
            server.execute(() -> {
                try {
                    var results = server.stopTimeProfiler();
                    Path dir = mc.gameDirectory.toPath().resolve("look");
                    Files.createDirectories(dir);
                    Files.writeString(dir.resolve("server_profile.txt"), results.getProfilerResults(), StandardCharsets.UTF_8);
                    note(String.format(java.util.Locale.ROOT, "stand: profile of %d ticks over %.1f s saved", results.getTickDuration(), results.getNanoDuration() / 1e9));
                } catch (Throwable error) {
                    note("stand: profile failed " + error);
                }
                java.util.List<java.util.Map.Entry<String, Integer>> hits = new ArrayList<>(STAND_HITS.entrySet());
                hits.sort((x, y) -> y.getValue() - x.getValue());
                note("stand: blows on the player by kind over the window " + hits);
            });
        }
        if (t == STAND_FROM + STAND_LEN + 60) {
            audit(mc, "stand end");
        }
        if (t == STAND_FROM + STAND_LEN + 200) {
            finish(mc, "complete (stand)");
        }
    }

    /** Every second: each mob within 40 blocks, where it is and how far it has turned; every ten seconds a summary. */
    private static void standSample(IntegratedServer server, boolean report, int fps) {
        try {
            ServerLevel level = server.overworld();
            ServerPlayer pl = server.getPlayerList().getPlayers().get(0);
            List<net.minecraft.world.entity.Mob> mobs = level.getEntitiesOfClass(net.minecraft.world.entity.Mob.class, pl.getBoundingBox().inflate(40), Entity::isAlive);
            // per mob: x and z at the window's start, turning summed, last yaw, seconds near the player while after it
            for (var m : mobs) {
                double[] s = STAND_LAST.computeIfAbsent(m.getUUID(), k -> new double[]{m.getX(), m.getZ(), 0, m.getYRot(), 0});
                s[2] += Math.abs(net.minecraft.util.Mth.wrapDegrees(m.getYRot() - (float) s[3]));
                s[3] = m.getYRot();
                if (m.getTarget() == pl && m.distanceTo(pl) < 3.5F) {
                    s[4]++;
                }
            }
            if (!report) {
                return;
            }
            int hostile = 0, after = 0, stuck = 0, spinning = 0, closeNoBlow = 0, blows = 0;
            java.util.Map<String, int[]> kinds = new java.util.TreeMap<>();
            List<String> odd = new ArrayList<>();
            List<String> idle = new ArrayList<>();
            java.util.Set<UUID> alive = new java.util.HashSet<>();
            for (var m : mobs) {
                alive.add(m.getUUID());
                double[] s = STAND_LAST.get(m.getUUID());
                double moved = Math.sqrt((m.getX() - s[0]) * (m.getX() - s[0]) + (m.getZ() - s[1]) * (m.getZ() - s[1]));
                int hit = STAND_HIT_BY.getOrDefault(m.getUUID(), 0);
                boolean enemy = m instanceof net.minecraft.world.entity.monster.Enemy;
                boolean onMe = m.getTarget() == pl;
                float dist = m.distanceTo(pl);
                int[] k = kinds.computeIfAbsent(typeOf(m), x -> new int[6]);
                k[0]++;
                String why = null;
                if (enemy) {
                    hostile++;
                }
                if (onMe) {
                    after++;
                    k[1]++;
                    blows += hit;
                    k[2] += hit;
                    if (dist > 4 && moved < 1.0 && hit == 0) {
                        stuck++;
                        k[3]++;
                        why = "after the player but stood";
                    } else if (s[4] >= 5 && hit == 0) {
                        closeNoBlow++;
                        k[4]++;
                        why = "next to the player, no blow";
                    }
                }
                if (s[2] > 1440 && moved < 2) {
                    spinning++;
                    k[5]++;
                    why = (why == null ? "" : why + ", ") + String.format(java.util.Locale.ROOT, "turned %.0f deg in place", s[2]);
                }
                if (why == null && enemy && !onMe && dist < 24 && idle.size() < 6) {
                    List<String> goals = new ArrayList<>();
                    for (var g : m.goalSelector.getAvailableGoals()) {
                        if (g.isRunning()) {
                            goals.add(g.getGoal().getClass().getSimpleName());
                        }
                    }
                    List<String> targets = new ArrayList<>();
                    for (var g : m.targetSelector.getAvailableGoals()) {
                        targets.add(g.getGoal().getClass().getSimpleName() + (g.isRunning() ? "*" : ""));
                    }
                    idle.add(String.format(java.util.Locale.ROOT, "%s dist %.1f dy %.1f seen %b target %s moved %.1f noAi %b persistent %b goals %s targetGoals %s",
                        typeOf(m), dist, m.getY() - pl.getY(), m.hasLineOfSight(pl), m.getTarget() == null ? "none" : typeOf(m.getTarget()), moved,
                        m.isNoAi(), m.isPersistenceRequired(), goals, targets));
                }
                if (why != null && odd.size() < 8) {
                    List<String> goals = new ArrayList<>();
                    for (var g : m.goalSelector.getAvailableGoals()) {
                        if (g.isRunning()) {
                            goals.add(g.getGoal().getClass().getSimpleName());
                        }
                    }
                    odd.add(String.format(java.util.Locale.ROOT, "%s %s dist %.1f moved %.1f seen %b noAi %b navDone %b hand %s goals %s at %s",
                        typeOf(m), why, dist, moved, m.hasLineOfSight(pl), m.isNoAi(), m.getNavigation().isDone(),
                        net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(m.getMainHandItem().getItem()).getPath(), goals,
                        m.blockPosition().toShortString()));
                }
                s[0] = m.getX();
                s[1] = m.getZ();
                s[2] = 0;
                s[4] = 0;
            }
            STAND_LAST.keySet().retainAll(alive);
            STAND_HIT_BY.clear();
            long sum = 0, max = 0;
            long[] times;
            try {
                times = (long[]) net.minecraft.server.MinecraftServer.class.getMethod("getTickTimesNanos").invoke(server);
            } catch (NoSuchMethodException none) {
                java.lang.reflect.Field f = net.minecraft.server.MinecraftServer.class.getDeclaredField("tickTimesNanos");
                f.setAccessible(true);
                times = (long[]) f.get(server);
            }
            for (long v : times) {
                sum += v;
                max = Math.max(max, v);
            }
            int all = 0;
            for (Entity e : level.getAllEntities()) {
                all++;
            }
            StringBuilder b = new StringBuilder();
            kinds.forEach((kind, k) -> {
                if (k[1] > 0 || k[5] > 0 || k[0] >= 4) {
                    b.append(kind).append('=').append(k[0]).append("/after ").append(k[1]).append("/blows ").append(k[2])
                        .append(k[3] > 0 ? "/stood " + k[3] : "").append(k[4] > 0 ? "/noblow " + k[4] : "").append(k[5] > 0 ? "/spin " + k[5] : "").append("; ");
                }
            });
            note(String.format(java.util.Locale.ROOT, "stand %d fps %d mspt %.1f max %.1f entities %d mobs40 %d hostile %d after %d blows %d stood %d noblow %d spin %d | %s",
                level.getDayTime() % 24000, fps, sum / 1e6 / times.length, max / 1e6, all, mobs.size(), hostile, after, blows, stuck, closeNoBlow, spinning, b));
            for (String o : odd) {
                note("stand odd: " + o);
            }
            for (String o : idle) {
                note("stand idle hostile: " + o);
            }
            // (r101, the user: "バグで重い部分とか極端な部分") every fifth note, the world's entities by kind, with the oldest of each
            // kind: a kind that only grows, or whose entities live far longer than they should, is a leak
            if (standKindsN++ % 5 == 0) {
                java.util.Map<String, int[]> census = new java.util.HashMap<>();
                for (Entity e : level.getAllEntities()) {
                    int[] c = census.computeIfAbsent(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString(), x -> new int[2]);
                    c[0]++;
                    c[1] = Math.max(c[1], e.tickCount);
                }
                List<java.util.Map.Entry<String, int[]>> top = new ArrayList<>(census.entrySet());
                top.sort((x, y) -> y.getValue()[0] - x.getValue()[0]);
                StringBuilder k = new StringBuilder();
                for (java.util.Map.Entry<String, int[]> en : top.subList(0, Math.min(25, top.size()))) {
                    k.append(en.getKey()).append('=').append(en.getValue()[0]).append(" (oldest ").append(en.getValue()[1] / 20).append("s) ");
                }
                note("stand kinds: " + k);
                // the dropped items by item, with the oldest's age as the item counts it (despawns at 6000; -32768 never)
                java.util.Map<String, int[]> items = new java.util.HashMap<>();
                for (Entity e : level.getAllEntities()) {
                    if (e instanceof net.minecraft.world.entity.item.ItemEntity it) {
                        int[] c = items.computeIfAbsent(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(it.getItem().getItem()).toString(), x -> new int[]{0, Integer.MIN_VALUE, 0, 0});
                        c[0]++;
                        c[1] = Math.max(c[1], it.getAge());
                        if (it.getAge() < 0) {
                            c[2]++;
                        }
                        if (it.isInWater()) {
                            c[3]++;
                        }
                    }
                }
                List<java.util.Map.Entry<String, int[]>> ti = new ArrayList<>(items.entrySet());
                ti.sort((x, y) -> y.getValue()[0] - x.getValue()[0]);
                StringBuilder ib = new StringBuilder();
                for (java.util.Map.Entry<String, int[]> en : ti.subList(0, Math.min(15, ti.size()))) {
                    int[] v = en.getValue();
                    ib.append(en.getKey()).append('=').append(v[0]).append(" (age ").append(v[1]).append(v[2] > 0 ? ", never " + v[2] : "").append(v[3] > 0 ? ", water " + v[3] : "").append(") ");
                }
                note("stand items: " + ib);
            }
            // (r98) falling blocks round the player (108 were left at the end of r97's stand): what, how old, where, why
            try {
                java.util.List<net.minecraft.world.entity.item.FallingBlockEntity> falling = level.getEntitiesOfClass(
                    net.minecraft.world.entity.item.FallingBlockEntity.class, pl.getBoundingBox().inflate(64));
                if (!falling.isEmpty()) {
                    java.util.Map<String, Integer> byBlock = new java.util.TreeMap<>();
                    int old = 0, still = 0, noGravity = 0;
                    for (var f : falling) {
                        byBlock.merge(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(f.getBlockState().getBlock()).toString(), 1, Integer::sum);
                        if (f.time > 100) {
                            old++;
                        }
                        if (f.getDeltaMovement().lengthSqr() < 1e-6) {
                            still++;
                        }
                        if (f.isNoGravity()) {
                            noGravity++;
                        }
                    }
                    var f0 = falling.get(0);
                    note(String.format(java.util.Locale.ROOT, "stand falling blocks: %d (older than 5 s %d, still %d, no gravity %d) %s; first %s at %.1f %.1f %.1f age %d motion %s tags %s",
                        falling.size(), old, still, noGravity, byBlock, f0.getBlockState(), f0.getX(), f0.getY(), f0.getZ(), f0.time,
                        f0.getDeltaMovement(), f0.getTags()));
                }
            } catch (Throwable error) {
                note("stand falling blocks failed: " + error);
            }
            try {
                var state = level.getChunkSource().getLastSpawnState();
                if (state != null) {
                    StringBuilder c = new StringBuilder("stand spawn caps: chunks " + state.getSpawnableChunkCount());
                    for (net.minecraft.world.entity.MobCategory cat : net.minecraft.world.entity.MobCategory.values()) {
                        if (cat == net.minecraft.world.entity.MobCategory.MISC) {
                            continue;
                        }
                        c.append(' ').append(cat.getName()).append(' ').append(state.getMobCategoryCounts().getInt(cat)).append('/')
                            .append(cat.getMaxInstancesPerChunk() * state.getSpawnableChunkCount() / 289);
                    }
                    note(c.toString());
                }
            } catch (Throwable error) {
                note("stand spawn caps failed: " + error);
            }
        } catch (Throwable error) {
            note("stand sample failed: " + error);
        }
    }

    /** The server's tick time and entities (audit) and this client's frame rate. */
    private static void tourAudit(Minecraft mc, String label) {
        note("fps " + mc.getFps() + " at " + label);
        try {
            Class<?> vt = Class.forName("jp.oror.reborn.perf.VillagerThrottle");
            Object said;
            try {
                said = vt.getMethod("summary").invoke(null);
            } catch (NoSuchMethodException older) {
                said = vt.getField("skipped").get(null);
            }
            note("villager brain ticks passed over so far " + said);
        } catch (Throwable none) {
            note("villager brain ticks: no throttle in this jar");
        }
        audit(mc, "tour " + label);
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            try {
                ServerLevel level = server.overworld();
                ServerPlayer pl = server.getPlayerList().getPlayers().get(0);
                java.util.Map<String, Integer> items = new java.util.TreeMap<>(), falling = new java.util.TreeMap<>();
                List<String> where = new ArrayList<>(), fallAt = new ArrayList<>(), shotAt = new ArrayList<>();
                java.util.Map<String, Integer> shots = new java.util.TreeMap<>();
                for (Entity e : level.getEntities((Entity) null, pl.getBoundingBox().inflate(160), x -> true)) {
                    if (e instanceof net.minecraft.world.entity.item.ItemEntity it) {
                        items.merge(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(it.getItem().getItem()).toString() + " age<" + (it.getAge() / 1200 + 1) + "m", it.getItem().getCount(), Integer::sum);
                        if (where.size() < 6) {
                            where.add(e.blockPosition().toShortString());
                        }
                    } else if (e instanceof net.minecraft.world.entity.item.FallingBlockEntity fb) {
                        falling.merge(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(fb.getBlockState().getBlock()).toString()
                            + (fb.onGround() ? " grounded" : "") + " t" + (fb.time / 100) + "00", 1, Integer::sum);
                        if (fallAt.size() < 6) {
                            fallAt.add(e.blockPosition().toShortString());
                        }
                    } else if (e instanceof net.minecraft.world.entity.projectile.Projectile pr) {
                        // whose shots fly about (the capital's stop: 153 cannon shells), how old, moving or not
                        Entity owner = pr.getOwner();
                        Entity ride = owner == null ? null : owner.getVehicle();
                        shots.merge(net.minecraft.world.entity.EntityType.getKey(e.getType()).getPath() + " by "
                            + (owner == null ? "none" : net.minecraft.world.entity.EntityType.getKey(owner.getType()).getPath())
                            + (ride == null ? "" : " on " + net.minecraft.world.entity.EntityType.getKey(ride.getType()).getPath())
                            + " age<" + (e.tickCount / 200 + 1) * 10 + "s" + (e.getDeltaMovement().lengthSqr() < 1.0E-4 ? " still" : ""), 1, Integer::sum);
                        if (shotAt.size() < 6) {
                            shotAt.add(e.blockPosition().toShortString());
                        }
                    }
                }
                note("loose at " + label + ": items " + items + " at " + where + " falling " + falling + " at " + fallAt);
                note("shots at " + label + ": " + shots + " at " + shotAt);
            } catch (Throwable error) {
                note("loose failed: " + error);
            }
        });
    }

    /**
     * What stands in and over a village: the other structures whose pieces cross its own, and blocks sitting on its paths
     * (a path block with something solid on it: a road blocked).
     */
    private static void villageScan(Minecraft mc, int k) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            StringBuilder b = new StringBuilder("village scan " + k + " " + TOUR_NAMES.get(k));
            try {
                ServerLevel level = server.overworld();
                BlockPos c = TOUR_VILLAGES.get(k);
                var reg = level.registryAccess().registryOrThrow(net.minecraft.core.registries.Registries.STRUCTURE);
                java.util.Set<net.minecraft.world.level.levelgen.structure.StructureStart> starts = java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<>());
                net.minecraft.world.level.ChunkPos cc = new net.minecraft.world.level.ChunkPos(c);
                for (int dx = -6; dx <= 6; dx++) {
                    for (int dz = -6; dz <= 6; dz++) {
                        if (level.getChunkSource().getChunkNow(cc.x + dx, cc.z + dz) != null) {
                            starts.addAll(level.structureManager().startsForStructure(new net.minecraft.world.level.ChunkPos(cc.x + dx, cc.z + dz), s -> true));
                        }
                    }
                }
                net.minecraft.world.level.levelgen.structure.StructureStart village = null;
                for (var s : starts) {
                    String id = String.valueOf(reg.getKey(s.getStructure()));
                    if (id.equals(TOUR_NAMES.get(k)) && (village == null || s.getBoundingBox().isInside(c.atY(s.getBoundingBox().minY() + 1)))) {
                        village = s;
                    }
                }
                List<String> others = new ArrayList<>();
                for (var s : starts) {
                    String id = String.valueOf(reg.getKey(s.getStructure()));
                    if (s == village) {
                        continue;
                    }
                    int crossing = 0;
                    if (village != null) {
                        for (var p : s.getPieces()) {
                            for (var q : village.getPieces()) {
                                if (p.getBoundingBox().intersects(q.getBoundingBox())) {
                                    crossing++;
                                    break;
                                }
                            }
                        }
                    }
                    others.add(id + (crossing > 0 ? " CROSSES " + crossing + " pieces" : ""));
                }
                b.append(" pieces ").append(village == null ? "?" : village.getPieces().size()).append(" others ").append(others);
                if (village != null) {
                    java.util.Map<String, Integer> foreign = new java.util.TreeMap<>();
                    for (var piece : village.getPieces()) {
                        if (piece instanceof net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece pe) {
                            Object element = pe.getElement();
                            // (r84) Lithostitched's wrapper hides the piece it places: unwrapped by its fields
                            for (int depth = 0; depth < 3 && element.getClass().getName().contains("Delegating"); depth++) {
                                Object inner = null;
                                for (java.lang.reflect.Field f : element.getClass().getDeclaredFields()) {
                                    if (net.minecraft.world.level.levelgen.structure.pools.StructurePoolElement.class.isAssignableFrom(f.getType())) {
                                        f.setAccessible(true);
                                        inner = f.get(element);
                                        break;
                                    }
                                }
                                if (inner == null) {
                                    break;
                                }
                                element = inner;
                            }
                            String el = String.valueOf(element);
                            java.util.regex.Matcher mm = java.util.regex.Pattern.compile("([a-z0-9_.-]+:[a-z0-9_/.-]+)").matcher(el);
                            String id = mm.find() ? mm.group(1) : el;
                            if (!id.startsWith("minecraft:")) {
                                foreign.merge(id + " @" + piece.getBoundingBox().getCenter().toShortString(), 1, Integer::sum);
                            }
                        }
                    }
                    b.append(" foreignPieces ").append(foreign);
                }
                java.util.Map<String, Integer> onPaths = new java.util.TreeMap<>();
                List<String> samples = new ArrayList<>();
                int paths = 0;
                if (village != null) {
                    BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
                    java.util.Set<Long> seen = new java.util.HashSet<>();
                    for (var piece : village.getPieces()) {
                        var box = piece.getBoundingBox();
                        for (int x = box.minX(); x <= box.maxX(); x++) {
                            for (int z = box.minZ(); z <= box.maxZ(); z++) {
                                for (int y = box.minY() - 2; y <= box.maxY() + 2; y++) {
                                    q.set(x, y, z);
                                    if (!level.isLoaded(q) || !level.getBlockState(q).is(net.minecraft.world.level.block.Blocks.DIRT_PATH) || !seen.add(q.asLong())) {
                                        continue;
                                    }
                                    paths++;
                                    var up = level.getBlockState(q.above());
                                    if (!up.isAir() && !up.canBeReplaced()) {
                                        String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(up.getBlock()).toString();
                                        onPaths.merge(id, 1, Integer::sum);
                                        if (samples.size() < 12) {
                                            samples.add(id + "@" + q.above().toShortString());
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                b.append(" pathBlocks ").append(paths).append(" onPaths ").append(onPaths).append(" e.g. ").append(samples);
            } catch (Throwable error) {
                b.append(" failed: ").append(error);
            }
            note(b.toString());
        });
    }

    private static void audit(Minecraft mc, String label) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            StringBuilder b = new StringBuilder("audit " + label);
            try {
                ServerLevel level = server.overworld();
                ServerPlayer pl = server.getPlayerList().getPlayers().get(0);
                BlockPos at = pl.blockPosition();
                b.append(" at ").append(at.toShortString());
                Class<?> sites = Class.forName("jp.oror.reborn.citadel.CitadelSites");
                Object site = sites.getMethod("capital").invoke(null);
                Class<?> siteClass = Class.forName("jp.oror.reborn.citadel.CitadelSites$Site");
                int chunkX = (Integer) siteClass.getMethod("chunkX").invoke(site), chunkZ = (Integer) siteClass.getMethod("chunkZ").invoke(site);
                int ground = (Integer) siteClass.getMethod("ground").invoke(site);
                net.minecraft.world.level.ChunkPos here = new net.minecraft.world.level.ChunkPos(at);
                List<net.minecraft.world.level.ChunkPos> chunks = new ArrayList<>();
                List<String> unbuilt = new ArrayList<>();
                int loaded = 0;
                for (int dx = -4; dx <= 4; dx++) {
                    for (int dz = -4; dz <= 4; dz++) {
                        int cx = here.x + dx, cz = here.z + dz;
                        int sxx = cx - chunkX - 40, szz = cz - chunkZ - 40;
                        if (sxx < -40 || sxx >= 40 || szz < -40 || szz >= 40) {
                            continue;
                        }
                        net.minecraft.world.level.chunk.LevelChunk c = level.getChunkSource().getChunkNow(cx, cz);
                        if (c == null) {
                            continue;
                        }
                        loaded++;
                        chunks.add(new net.minecraft.world.level.ChunkPos(cx, cz));
                        var biome = level.getBiome(new BlockPos(cx * 16 + 8, ground + 1, cz * 16 + 8));
                        if (!biome.unwrapKey().map(k -> k.location().toString().equals("oror_supreme_bosses:royal_capital")).orElse(false)) {
                            unbuilt.add(sxx + "," + szz + "=" + biome.unwrapKey().map(k -> k.location().getPath()).orElse("?"));
                        }
                    }
                }
                b.append(" chunks ").append(loaded).append(" unbuilt ").append(unbuilt.size()).append(unbuilt.isEmpty() ? "" : " " + unbuilt);
                Method scan = Class.forName("jp.oror.reborn.citadel.CitadelIntegrity").getMethod("scan", ServerLevel.class, siteClass, List.class);
                String result = (String) scan.invoke(null, level, site, chunks);
                b.append(" integrity ").append(result.length() > 1500 ? result.substring(0, 1500) : result);
            } catch (Throwable error) {
                b.append(" failed: ").append(error);
            }
            try {
                long[] times;
                try {
                    times = (long[]) net.minecraft.server.MinecraftServer.class.getMethod("getTickTimesNanos").invoke(server);
                } catch (NoSuchMethodException none) {
                    java.lang.reflect.Field f = net.minecraft.server.MinecraftServer.class.getDeclaredField("tickTimesNanos");
                    f.setAccessible(true);
                    times = (long[]) f.get(server);
                }
                long sum = 0, max = 0;
                for (long v : times) {
                    sum += v;
                    max = Math.max(max, v);
                }
                b.append(String.format(java.util.Locale.ROOT, " mspt %.1f max %.1f", sum / 1e6 / times.length, max / 1e6));
            } catch (Throwable error) {
                b.append(" mspt ?");
            }
            try {
                ServerLevel level = server.overworld();
                ServerPlayer pl = server.getPlayerList().getPlayers().get(0);
                java.util.Map<String, Integer> kinds = new java.util.HashMap<>();
                int all = 0, near = 0;
                for (Entity e : level.getAllEntities()) {
                    all++;
                    if (e.distanceToSqr(pl) < 160 * 160) {
                        near++;
                        kinds.merge(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString(), 1, Integer::sum);
                    }
                }
                List<java.util.Map.Entry<String, Integer>> top = new ArrayList<>(kinds.entrySet());
                top.sort((x, y) -> y.getValue() - x.getValue());
                b.append(" entities ").append(all).append(" near ").append(near).append(' ').append(top.subList(0, Math.min(10, top.size())));
            } catch (Throwable error) {
                b.append(" entities ?");
            }
            note(b.toString());
        });
    }

    /** (059) Strikes the king's AT field as the server would tell it (ATFieldRenderer.hit): from the camera's side
     * and two others, drawn on this client only. */
    private static void fieldHit(Minecraft mc) {
        try {
            Class<?> royal = Class.forName("jp.oror.reborn.royal.RoyalMob");
            Entity king = null;
            for (Entity e : mc.level.entitiesForRendering()) {
                if (royal.isInstance(e) && "KING".equals(String.valueOf(royal.getMethod("role").invoke(e)))) {
                    king = e;
                    break;
                }
            }
            if (king == null) {
                note("field: no king in sight");
                return;
            }
            Method hit = Class.forName("jp.oror.reborn.royal.ATFieldRenderer").getMethod("hit", int.class, float.class, float.class, float.class, float.class);
            net.minecraft.world.phys.Vec3 d = mc.player.getEyePosition().subtract(king.getBoundingBox().getCenter()).normalize();
            hit.invoke(null, king.getId(), (float) d.x, (float) d.y, (float) d.z, 0.4F);
            hit.invoke(null, king.getId(), (float) (d.x + 0.7), (float) (d.y + 0.4), (float) d.z, 0.2F);
            hit.invoke(null, king.getId(), (float) (d.x - 0.6), (float) (d.y - 0.2), (float) (d.z + 0.3), 0.2F);
            Object field = royal.getMethod("atField").invoke(king), breached = royal.getMethod("atBreached").invoke(king);
            note("field: struck " + king.getId() + " field=" + field + " breached=" + breached + " dist=" + Math.round(mc.player.distanceTo(king)));
        } catch (Throwable error) {
            note("field hit failed: " + error);
        }
    }

    /** Where the king is against his throne, from the server. */
    private static void king(Minecraft mc) {
        IntegratedServer server = mc.getSingleplayerServer();
        server.execute(() -> {
            try {
                Class<?> sites = Class.forName("jp.oror.reborn.citadel.CitadelSites");
                Object site = sites.getMethod("capital").invoke(null);
                Method throne = site.getClass().getMethod("throne");
                throne.setAccessible(true);
                BlockPos t = (BlockPos) throne.invoke(site);
                ServerLevel level = server.overworld();
                List<String> found = new ArrayList<>();
                for (Entity e : level.getEntities((Entity) null, new AABB(t).inflate(30), x -> x.getType().toString().contains("villager_king"))) {
                    found.add(String.format(java.util.Locale.ROOT, "king at %.1f %.1f %.1f (throne %s, %.2f blocks)", e.getX(), e.getY(), e.getZ(),
                        t.toShortString(), Math.sqrt(e.distanceToSqr(t.getX() + 0.5, t.getY(), t.getZ() + 0.5))));
                }
                note(found.isEmpty() ? "no king within 30 blocks of the throne" : String.join("; ", found));
                // (r65) the whole capital's people with a player in it (the dedicated server's CITADEL-SELFTEST finds none
                // since 11/11: without a player its forced chunks never tick their entities, so it puts none in)
                java.util.TreeMap<String, Integer> census = new java.util.TreeMap<>();
                for (Entity e : level.getEntities((Entity) null, new AABB(t).inflate(260, 80, 260),
                    x -> x.getType().toString().contains("oror_supreme_bosses") || x instanceof net.minecraft.world.entity.npc.Villager)) {
                    census.merge(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath(), 1, Integer::sum);
                }
                note("capital census " + census);
            } catch (Throwable error) {
                note("king lookup failed: " + error);
            }
        });
    }

    private static boolean loading(Screen screen) {
        return screen instanceof LevelLoadingScreen || screen instanceof ReceivingLevelScreen || screen instanceof GenericMessageScreen
            || screen instanceof ProgressScreen;
    }

    private static void popup(Minecraft mc, Screen screen) {
        if (screen instanceof net.minecraft.client.gui.screens.DeathScreen && onScreen == 20) {
            // why: the death message is one of the screen's components
            for (java.lang.reflect.Field f : screen.getClass().getDeclaredFields()) {
                if (net.minecraft.network.chat.Component.class.isAssignableFrom(f.getType())) {
                    try {
                        f.setAccessible(true);
                        Object c = f.get(screen);
                        note("death: " + (c instanceof net.minecraft.network.chat.Component comp ? comp.getString() : c));
                    } catch (Exception e) {
                        note("death message unreadable: " + e);
                    }
                }
            }
            shot(mc, "death_" + total);
            if (mc.player != null) {
                mc.player.respawn();
            }
            mc.setScreen(null);
            return;
        }
        if (screen.getClass().getSimpleName().equals("PactScreen") && onScreen == 20) {
            // (057) a contract offered: photographed, then refused by closing it (nothing is owed)
            shot(mc, "62_pact_screen");
            screen.onClose();
            return;
        }
        if (onScreen == 100) {
            shot(mc, "popup_" + screen.getClass().getSimpleName());
            if (!press(screen, PROCEED)) {
                screen.onClose();
            }
        } else if (onScreen == 160) {
            mc.setScreen(null);
        }
    }

    private static boolean press(Screen screen, Set<String> keys) {
        for (GuiEventListener child : screen.children()) {
            if (child instanceof AbstractButton button && button.active && button.getMessage().getContents() instanceof TranslatableContents text
                && keys.contains(text.getKey())) {
                note("press " + text.getKey());
                button.onPress();
                return true;
            }
        }
        return false;
    }

    static void shot(Minecraft mc, String name) {
        note("screenshot " + name);
        Screenshot.grab(mc.gameDirectory, name + ".png", mc.getMainRenderTarget(), message -> {
        });
    }

    static void finish(Minecraft mc, String result) {
        phase = Phase.DONE;
        note("finished: " + result);
        try {
            Path dir = mc.gameDirectory.toPath().resolve("look");
            Files.createDirectories(dir);
            synchronized (log) {
                Files.write(dir.resolve("result.txt"), new ArrayList<>(log), StandardCharsets.UTF_8);
            }
            synchronized (SPIKES) {
                if (!SPIKES.isEmpty()) {
                    Files.write(dir.resolve("spikes.txt"), new ArrayList<>(SPIKES), StandardCharsets.UTF_8);
                }
            }
        } catch (Exception error) {
            LOG.error("[look] cannot write the result", error);
        }
        mc.stop();
    }

    static void note(String line) {
        log.add(total + " " + line);
        LOG.info("[look] {}", line);
    }
}
