package jp.oror.reborn.client;

import com.mojang.blaze3d.platform.GlUtil;
import com.mojang.blaze3d.systems.TimerQuery;
import com.mojang.brigadier.CommandDispatcher;
import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collection;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Options;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.HoverEvent;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.entity.Entity;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r120, the user: "バカみたいに重いから軽量化") What makes the game heavy on the player's own computer cannot be seen from here: the graphics card, the memory given, the processor. {@code /omosa} (or {@code /重さ}) looks for twenty seconds and says it in a few lines:
 * who holds the picture up (graphics card, processor, the world, the memory), and which mods work hardest. The long form goes to the clipboard with one click, to be pasted into the talk. Nothing is sent anywhere, and nothing runs while nobody asks.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class Omosa {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Omosa");
    private static final int SECONDS = 20, EVERY = 20;
    private static Run run;

    private Omosa() {
    }

    @SubscribeEvent
    public static void commands(RegisterClientCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> d = event.getDispatcher();
        for (String name : new String[] {"omosa", "重さ"}) {
            d.register(Commands.literal(name).executes(c -> begin(SECONDS) ? 1 : 0)
                .then(Commands.literal("軽く").executes(c -> lighter() ? 1 : 0)).then(Commands.literal("karuku").executes(c -> lighter() ? 1 : 0))
                .then(Commands.literal("戻す").executes(c -> back() ? 1 : 0)).then(Commands.literal("modosu").executes(c -> back() ? 1 : 0)));
        }
    }

    /** True: it has begun. */
    public static boolean begin(int seconds) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || run != null) {
            say(Component.literal(run != null ? "いま測っています。" : "ワールドに入ってから使ってください。").withStyle(ChatFormatting.GRAY));
            return false;
        }
        run = new Run(mc, seconds);
        say(Component.literal("重さを" + seconds + "秒 測ります。ふつうに動いてください。").withStyle(ChatFormatting.YELLOW));
        return true;
    }

    private static java.nio.file.Path kept() {
        return Minecraft.getInstance().gameDirectory.toPath().resolve("config").resolve("oror_omosa_before.txt");
    }

    /** Only when the player asks for it: the settings a weak graphics card feels most, lowered; what they were is written down first. */
    private static boolean lighter() {
        Options o = Minecraft.getInstance().options;
        try {
            if (!Files.exists(kept())) {
                Files.createDirectories(kept().getParent());
                Files.writeString(kept(), String.join(" ", String.valueOf(o.renderDistance().get()), String.valueOf(o.cloudStatus().get().ordinal()), String.valueOf(o.graphicsMode().get().ordinal()), String.valueOf(o.entityShadows().get()),
                    String.valueOf(o.particles().get().ordinal()), String.valueOf(o.biomeBlendRadius().get()), String.valueOf(o.entityDistanceScaling().get()), String.valueOf(o.mipmapLevels().get())));
            }
        } catch (java.io.IOException e) {
            say(Component.literal("いまの設定を控えられなかったので、変えませんでした。").withStyle(ChatFormatting.RED));
            return false;
        }
        set(Math.min(o.renderDistance().get(), 6), net.minecraft.client.CloudStatus.OFF, net.minecraft.client.GraphicsStatus.FAST, false, net.minecraft.client.ParticleStatus.MINIMAL, 0, Math.min(o.entityDistanceScaling().get(), 0.5), o.mipmapLevels().get());
        say(Component.literal("軽い設定にしました（描画距離・雲・影・粒・画質）。見た目は少し簡単になります。　").withStyle(ChatFormatting.GREEN).append(button("[元に戻す]", "/omosa modosu")));
        return true;
    }

    private static boolean back() {
        try {
            String[] q = Files.readString(kept()).trim().split(" ");
            set(Integer.parseInt(q[0]), net.minecraft.client.CloudStatus.values()[Integer.parseInt(q[1])], net.minecraft.client.GraphicsStatus.values()[Integer.parseInt(q[2])], Boolean.parseBoolean(q[3]),
                net.minecraft.client.ParticleStatus.values()[Integer.parseInt(q[4])], Integer.parseInt(q[5]), Double.parseDouble(q[6]), Integer.parseInt(q[7]));
            Files.delete(kept());
            say(Component.literal("元の設定に戻しました。").withStyle(ChatFormatting.GREEN));
            return true;
        } catch (java.io.IOException | RuntimeException e) {
            say(Component.literal("戻す設定がありません。").withStyle(ChatFormatting.GRAY));
            return false;
        }
    }

    private static void set(int distance, net.minecraft.client.CloudStatus clouds, net.minecraft.client.GraphicsStatus graphics, boolean shadows, net.minecraft.client.ParticleStatus particles, int blend, double creatures, int mipmaps) {
        Minecraft mc = Minecraft.getInstance();
        Options o = mc.options;
        o.renderDistance().set(distance);
        o.cloudStatus().set(clouds);
        o.graphicsMode().set(graphics);
        o.entityShadows().set(shadows);
        o.particles().set(particles);
        o.biomeBlendRadius().set(blend);
        o.entityDistanceScaling().set(creatures);
        if (!o.mipmapLevels().get().equals(mipmaps)) {
            o.mipmapLevels().set(mipmaps);
        }
        o.save();
        mc.levelRenderer.allChanged();
    }

    private static net.minecraft.network.chat.MutableComponent button(String word, String command) {
        return Component.literal(word).withStyle(s -> s.withColor(ChatFormatting.AQUA).withUnderlined(true).withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, command)));
    }

    /** The last long form, for the trial. */
    public static String last = "";

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void before(RenderFrameEvent.Pre event) {
        if (run != null) {
            run.before();
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void after(RenderFrameEvent.Post event) {
        if (run != null) {
            run.after();
        }
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        Run r = run;
        if (r != null && (r.tick() || Minecraft.getInstance().player == null)) {
            run = null;
            r.over = true;
            if (Minecraft.getInstance().player != null) {
                try {
                    r.tell();
                } catch (RuntimeException e) {
                    LOG.warn("the report", e);
                }
            }
        }
    }

    @SubscribeEvent
    public static void left(ClientPlayerNetworkEvent.LoggingOut event) {
        if (run != null) {
            run.over = true;
            run = null;
        }
    }

    private static void say(Component c) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.gui != null) {
            mc.gui.getChat().addMessage(c);
        }
    }

    private static final class Run {
        private final Minecraft mc;
        private final long from = System.nanoTime(), until;
        private final List<long[]> frames = new ArrayList<>();                 // {whole, processor} of each picture, nanoseconds
        private final List<Long> gpu = new ArrayList<>();
        private final ArrayDeque<TimerQuery.FrameProfile> asked = new ArrayDeque<>();
        private final Map<String, Integer> what = new HashMap<>(), whose = new HashMap<>(), world = new HashMap<>();
        private final long gcTimes, gcMillis;
        private long began, ended, worldSum, worldWorst, worldTicks, lowest = Long.MAX_VALUE, highest;
        private int looks, worldLooks, lastServerTick = -1;
        private boolean timing;
        volatile boolean over;

        Run(Minecraft mc, int seconds) {
            this.mc = mc;
            this.until = this.from + seconds * 1_000_000_000L;
            long[] g = gc();
            this.gcTimes = g[0];
            this.gcMillis = g[1];
            if (ManagementFactory.getOperatingSystemMXBean() instanceof com.sun.management.OperatingSystemMXBean os) {
                os.getCpuLoad();                                                       // (the first answer only begins the count)
                os.getProcessCpuLoad();
            }
            Thread drawing = Thread.currentThread();
            IntegratedServer s = mc.getSingleplayerServer();
            Thread server = s == null ? null : s.getRunningThread();
            Thread watch = new Thread(() -> this.watch(drawing, server), "OROR Omosa");
            watch.setDaemon(true);
            watch.start();
        }

        private static long[] gc() {
            long n = 0, t = 0;
            for (GarbageCollectorMXBean b : ManagementFactory.getGarbageCollectorMXBeans()) {
                if (!b.getName().contains("Concurrent")) {
                    n += Math.max(0, b.getCollectionCount());
                    t += Math.max(0, b.getCollectionTime());
                }
            }
            return new long[] {n, t};
        }

        void before() {
            long now = System.nanoTime();
            if (this.began != 0) {
                this.frames.add(new long[] {now - this.began, this.ended - this.began});
            }
            this.began = now;
            while (!this.asked.isEmpty() && this.asked.peek().isDone()) {
                this.gpu.add(this.asked.poll().get());
            }
            this.timing = false;
            if (this.asked.size() < 4 && !this.mc.getDebugOverlay().showDebugScreen()) {       // (the game measures the card itself while its own debug screen is open, and only one can)
                TimerQuery.getInstance().ifPresent(q -> {
                    q.beginProfile();
                    this.timing = true;
                });
            }
        }

        void after() {
            if (this.timing) {
                TimerQuery.getInstance().ifPresent(q -> this.asked.add(q.endProfile()));
                this.timing = false;
            }
            this.ended = System.nanoTime();
        }

        boolean tick() {
            IntegratedServer s = this.mc.getSingleplayerServer();
            if (s != null && s.getTickCount() != this.lastServerTick) {
                this.lastServerTick = s.getTickCount();
                long[] all = s.getTickTimesNanos();
                long t = all[Math.floorMod(this.lastServerTick, all.length)];
                this.worldSum += t;
                this.worldTicks++;
                this.worldWorst = Math.max(this.worldWorst, t);
            }
            long used = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();
            this.lowest = Math.min(this.lowest, used);
            this.highest = Math.max(this.highest, used);
            return System.nanoTime() > this.until;
        }

        /** Another thread looks over the shoulder of the two that count, fifty times a second. */
        private void watch(Thread drawing, Thread server) {
            try {
                while (!this.over && System.nanoTime() < this.until + 2_000_000_000L) {
                    StackTraceElement[] a = drawing.getStackTrace();
                    if (a.length > 0) {
                        synchronized (this.what) {
                            this.looks++;
                            this.what.merge(part(a), 1, Integer::sum);
                            owner(a).ifPresent(m -> this.whose.merge(m, 1, Integer::sum));
                        }
                    }
                    if (server != null) {
                        StackTraceElement[] b = server.getStackTrace();
                        if (b.length > 0 && !asleep(b)) {
                            synchronized (this.what) {
                                this.worldLooks++;
                                owner(b).ifPresent(m -> this.world.merge(m, 1, Integer::sum));
                            }
                        }
                    }
                    Thread.sleep(EVERY);
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }

        private static boolean asleep(StackTraceElement[] s) {
            for (int i = 0; i < Math.min(6, s.length); i++) {
                String m = s[i].getMethodName();
                if (m.equals("park") || m.equals("parkNanos") || m.equals("waitForTasks")) {
                    return true;
                }
            }
            return false;
        }

        /** Which of the game's own works that is. */
        private static String part(StackTraceElement[] s) {
            Set<String> in = new HashSet<>();
            for (StackTraceElement e : s) {
                String c = e.getClassName();
                in.add(c.substring(c.lastIndexOf('.') + 1) + "." + e.getMethodName());
            }
            if (in.contains("GLFW.glfwSwapBuffers") || in.contains("RenderSystem.flipFrame")) {
                return "画面の切り替え待ち（GPU・垂直同期）";
            }
            if (in.contains("RenderSystem.limitDisplayFPS") || in.contains("FramerateLimitTracker.limitDisplayFPS")) {
                return "上限FPSまでの待ち";
            }
            if (in.contains("Minecraft.tick")) {
                return in.contains("ParticleEngine.tick") ? "粒と煙を動かす" : in.contains("ClientLevel.tickEntities") ? "生き物を動かす（画面側）" : "1ティックごとの処理";
            }
            if (in.contains("LevelRenderer.renderEntity")) {
                return "生き物を描く";
            }
            if (in.contains("ParticleEngine.render")) {
                return "粒と煙を描く";
            }
            if (in.contains("Gui.render")) {
                return "体力や地図などの表示";
            }
            if (in.contains("GameRenderer.renderItemInHand")) {
                return "手と武器を描く";
            }
            if (in.contains("LevelRenderer.renderSectionLayer") || in.contains("LevelRenderer.setupRender") || in.contains("LevelRenderer.compileSections")) {
                return "土地を描く";
            }
            if (in.contains("LevelRenderer.renderLevel")) {
                return "そのほかの描画";
            }
            return in.contains("GameRenderer.render") ? "そのほかの描画" : "そのほか";
        }

        /** The mod on top of that work. */
        private static java.util.Optional<String> owner(StackTraceElement[] s) {
            for (StackTraceElement e : s) {
                String m = e.getModuleName(), f = e.getMethodName();
                int at = f.indexOf('$');
                if (at > 0) {                                                          // (a mixin's work stands in the game's own class, with its mod's name in the middle: handler$abc000$somemod$what)
                    String[] q = f.split("\\$");
                    if (q.length >= 4 && ModList.get().isLoaded(q[2])) {
                        return java.util.Optional.of(q[2]);
                    }
                }
                if (m != null && !m.equals("minecraft") && !m.equals("neoforge") && ModList.get().isLoaded(m)) {
                    return java.util.Optional.of(m);
                }
            }
            return java.util.Optional.empty();
        }

        private static double ms(double nanos) {
            return nanos / 1e6;
        }

        private static String one(double v) {
            return String.format(Locale.ROOT, v >= 100 ? "%.0f" : "%.1f", v);
        }

        void tell() {
            if (this.frames.size() < 5) {
                say(Component.literal("測れませんでした（画面が止まっていたようです）。").withStyle(ChatFormatting.GRAY));
                return;
            }
            double[] whole = this.frames.stream().mapToDouble(f -> ms(f[0])).sorted().toArray();
            double mean = Arrays.stream(whole).average().orElse(1), cpu = this.frames.stream().mapToDouble(f -> ms(f[1])).average().orElse(0), card = this.gpu.stream().mapToDouble(Omosa.Run::ms).average().orElse(-1);
            double slow = Arrays.stream(whole, (int) (whole.length * 0.99), whole.length).average().orElse(mean), worst = whole[whole.length - 1];
            long hitches = Arrays.stream(whole).filter(v -> v > 100 && v > mean * 3).count();
            long[] g = gc();
            double seconds = (System.nanoTime() - this.from) / 1e9, gcShare = (g[1] - this.gcMillis) / (seconds * 10);
            long max = Runtime.getRuntime().maxMemory() >> 20, low = this.lowest >> 20, high = this.highest >> 20;
            double world = this.worldTicks == 0 ? -1 : ms((double) this.worldSum / this.worldTicks), worldWorst = ms(this.worldWorst);
            Options o = this.mc.options;
            int capped = o.framerateLimit().get();
            boolean held = o.enableVsync().get() || capped < 260;
            List<String> why = new ArrayList<>();
            double fps = 1000 / mean;
            if (fps >= 55 || held && Math.max(cpu, card) < mean * 0.7) {
                why.add(held ? "画面は上限いっぱい出ています（余裕あり）" : "画面は十分な速さです");
            } else if (card >= mean * 0.65 && card >= cpu * 0.8) {
                why.add("原因はGPU（グラフィック）→ 描画距離を下げる、シェーダーを切る");
            } else if (cpu >= mean * 0.5) {
                why.add("原因はCPU（描く準備）→ 記録の「重い順」で分かります");
            } else {
                why.add("描く以外の処理か、ほかのアプリが画面を待たせています");
            }
            if (world > 45) {
                why.add("ワールドの計算が追いついていません（50msまで）");
            }
            if (gcShare > 4 || low > max * 0.8) {
                why.add("メモリ不足 → 割り当てを " + (max < 5500 ? "6144MB" : "8192MB") + " に");
            }
            if (hitches > 0) {
                why.add("一瞬止まったのは " + hitches + " 回（最長 " + one(worst) + "ms）");
            }
            List<String> t = new ArrayList<>();
            t.add("【重さの記録】" + ModList.get().getModContainerById("oror_supreme_bosses").map(c -> c.getModInfo().getVersion().toString()).orElse("?") + "　" + one(seconds) + "秒");
            t.add("画面：平均 " + one(1000 / mean) + " FPS、遅いほう1% " + one(1000 / slow) + " FPS、いちばん長い1コマ " + one(worst) + "ms");
            t.add("1コマの内わけ：全体 " + one(mean) + "ms ／ CPU " + one(cpu) + "ms ／ GPU " + (card < 0 ? "測れず" : one(card) + "ms"));
            t.add("ワールドの計算：" + (world < 0 ? "（サーバー側なので測れません）" : "1ティック 平均 " + one(world) + "ms、最大 " + one(worldWorst) + "ms"));
            t.add("メモリ：" + low + "〜" + high + " ／ 割り当て " + max + "MB、片付け " + (g[0] - this.gcTimes) + "回 " + (g[1] - this.gcMillis) + "ms");
            synchronized (this.what) {
                t.add("画面側の重い順：" + top(this.what, this.looks, 6, false));
                t.add("画面側のMOD：" + top(this.whose, this.looks, 10, true));
                if (this.worldLooks > 0) {
                    t.add("ワールド側のMOD：" + top(this.world, this.worldLooks, 10, true));
                }
            }
            Map<String, Integer> who = new HashMap<>();
            int all = 0;
            for (Entity e : this.mc.level.entitiesForRendering()) {
                who.merge(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath(), 1, Integer::sum);
                all++;
            }
            t.add("まわりの生き物：" + all + "体（" + top(who, 0, 8, false) + "）、粒 " + this.mc.particleEngine.countParticles());
            t.add("場所：" + this.mc.level.dimension().location() + " " + this.mc.player.blockPosition().toShortString());
            t.add("PC：" + GlUtil.getRenderer() + " ／ " + GlUtil.getCpuInfo() + " ／ 画面 " + this.mc.getWindow().getWidth() + "x" + this.mc.getWindow().getHeight());
            t.add("PC全体：" + this.whole(max, why));
            t.add("設定：描画距離 " + o.renderDistance().get() + "、計算距離 " + o.simulationDistance().get() + "、画質 " + o.graphicsMode().get() + "、粒 " + o.particles().get() + "、上限 " + (capped >= 260 ? "なし" : capped) + "、垂直同期 " + (o.enableVsync().get() ? "入" : "切"));
            if (why.isEmpty()) {
                why.add("はっきりした詰まりはありません");
            }
            t.add("判定：" + String.join("。", why));
            last = String.join("\n", t);
            LOG.info("OMOSA\n{}", last);
            try {
                Files.write(this.mc.gameDirectory.toPath().resolve("omosa.txt"), (last + "\n").getBytes(StandardCharsets.UTF_8));
            } catch (java.io.IOException | RuntimeException e) {
                LOG.warn("omosa.txt: {}", e.toString());
            }
            // (the chat shows ten short lines: all of it shall be in sight at once)
            say(Component.literal("【診断】" + one(fps) + " FPS（遅い時 " + one(1000 / slow) + "）").withStyle(ChatFormatting.GOLD));
            say(Component.literal("CPU " + one(cpu) + "ms／GPU " + (card < 0 ? "？" : one(card) + "ms")).withStyle(ChatFormatting.WHITE));
            say(Component.literal("世界 " + (world < 0 ? "？" : one(world) + "ms") + "　メモリ " + one(high / 1024.0) + "/" + Math.round(max / 1024.0) + "GB").withStyle(ChatFormatting.WHITE));
            int told = 0;
            for (String w : why) {
                if (++told > 3) {
                    break;                                              // (the rest stands in the record)
                }
                int to = w.indexOf(" → ");
                say(Component.literal("・" + (to < 0 ? w : w.substring(0, to))).withStyle(ChatFormatting.YELLOW));
                if (to >= 0) {
                    say(Component.literal("　" + w.substring(to + 1)).withStyle(ChatFormatting.WHITE));
                }
            }
            MutableComponent row = Component.empty();
            if (fps < 55 && card >= mean * 0.5 && !Files.exists(kept())) {
                row.append(button("[軽い設定]", "/omosa karuku").copy().withStyle(x -> x.withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal("描画距離・雲・影・粒・画質を軽くします。\nあとで /omosa 戻す で元に戻せます。"))))).append(Component.literal("　"));
            }
            row.append(Component.literal("[記録をコピー]").withStyle(s -> s.withColor(ChatFormatting.AQUA).withUnderlined(true).withClickEvent(new ClickEvent(ClickEvent.Action.COPY_TO_CLIPBOARD, last))
                .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Component.literal("クリックでコピー。そのまま会話に貼り付けられます。\n（ゲームのフォルダの omosa.txt にも保存しました）")))));
            say(row);
        }

        /** The computer's own memory and how busy it is, the game's share and everybody's. */
        private String whole(long max, List<String> why) {
            try {
                if (ManagementFactory.getOperatingSystemMXBean() instanceof com.sun.management.OperatingSystemMXBean os) {
                    long all = os.getTotalMemorySize() >> 20, free = os.getFreeMemorySize() >> 20;
                    double mine = os.getProcessCpuLoad() * 100, busy = os.getCpuLoad() * 100;
                    if (max > all * 0.7) {
                        why.add("割り当て " + max + "MB は、メモリ " + all + "MB のPCには多すぎます → 半分くらいに");
                    } else if (free < 700) {
                        why.add("PCの空きメモリが " + free + "MB だけ → ほかのアプリを閉じる");
                    }
                    if (busy - mine > 30) {
                        why.add("ほかのアプリがCPUを " + Math.round(busy - mine) + "% 使用中 → 閉じる");
                    }
                    return "メモリ " + all + "MB（空き " + free + "MB）、CPU 全体 " + Math.round(busy) + "%（このゲーム " + Math.round(mine) + "%）、" + Runtime.getRuntime().availableProcessors() + "スレッド";
                }
            } catch (RuntimeException | LinkageError e) {
                LOG.warn("the computer itself: {}", e.toString());
            }
            return "分かりません";
        }

        private static String top(Map<String, Integer> m, int of, int n, boolean names) {
            StringBuilder b = new StringBuilder();
            Collection<Map.Entry<String, Integer>> all = m.entrySet().stream().sorted((x, y) -> y.getValue() - x.getValue()).limit(n).toList();
            for (Map.Entry<String, Integer> e : all) {
                String name = names ? ModList.get().getModContainerById(e.getKey()).map(c -> c.getModInfo().getDisplayName()).orElse(e.getKey()) : e.getKey();
                b.append(b.isEmpty() ? "" : "、").append(name).append(' ').append(of > 0 ? Math.round(100f * e.getValue() / of) + "%" : String.valueOf(e.getValue()));
            }
            return b.isEmpty() ? "なし" : b.toString();
        }
    }
}
