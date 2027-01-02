package jp.oror.look;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.stream.Collectors;

/** (r120) How many orders to draw a picture takes, and how many corners they carry, told apart by who gives them: what a real graphics card and its driver pay for, and a processor's own clock here does not show. */
public final class DrawCount {
    public static boolean on;
    private static long orders, corners, buffers, screens;
    private static final Map<String, long[]> WHO = new HashMap<>();
    private static final StackWalker WALK = StackWalker.getInstance();

    private DrawCount() {
    }

    public static void drawn(int count) {
        if (!on) {
            return;
        }
        orders++;
        corners += count;
        if ((orders & 63) == 0) {
            String by = WALK.walk(s -> s.map(f -> f.getClassName().substring(f.getClassName().lastIndexOf('.') + 1) + "." + f.getMethodName())
                .filter(f -> !f.matches("(DrawCount|GlStateManager|RenderSystem|BufferUploader|VertexBuffer|RenderType|RenderType\\$.*|MultiBufferSource.*|GuiGraphics|DrawCountMixin)\\..*") && !f.contains("$mixinextras") && !f.contains("Lambda"))
                .limit(3).collect(Collectors.joining(" < ")));
            long[] n = WHO.computeIfAbsent(by, k -> new long[2]);
            n[0] += 64;
            n[1] += 64L * count;
        }
    }

    public static void bound() {
        if (on) {
            buffers++;
        }
    }

    public static void screen() {
        if (on) {
            screens++;
        }
    }

    public static void begin() {
        orders = corners = buffers = screens = 0;
        WHO.clear();
        on = true;
    }

    public static void end(String what, int pictures) {
        on = false;
        int n = Math.max(1, pictures);
        Look.note(String.format(Locale.ROOT, "DRAWS %s orders %d a picture, corners %d, buffers changed %d, whole screens %d (without the land's, which Sodium draws itself)", what, orders / n, corners / n, buffers / n, screens / n));
        WHO.entrySet().stream().sorted((a, b) -> Long.compare(b.getValue()[0], a.getValue()[0])).limit(28).forEach(e -> Look.note(String.format(Locale.ROOT, "DRAWS   %6.1f orders %8d corners  %s", (double) e.getValue()[0] / n, e.getValue()[1] / n, e.getKey())));
    }
}
