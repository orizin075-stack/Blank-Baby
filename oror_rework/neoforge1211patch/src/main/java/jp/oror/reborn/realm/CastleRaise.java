package jp.oror.reborn.realm;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/** (r114) /oror castle 和: one of the ten countries' castles before him who asks, in a few seconds, on the ground as it is there; for a look at them, and for whoever wants to live in one. It belongs to nobody. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class CastleRaise {
    public static final Map<String, String> NAMES = new LinkedHashMap<>();

    static {
        String[] n = {"西", "folk", "和", "folk_wa", "江戸", "folk_wa", "雅", "folk_heian", "平安", "folk_heian", "華", "folk_kara", "砂", "folk_sand", "赤土", "folk_terra", "北", "folk_snow", "密林", "folk_jungle", "闇", "dark", "灰", "dark_ash", "氷", "dark_ice"};
        for (int i = 0; i < n.length; i += 2) {
            NAMES.put(n[i], n[i + 1]);
        }
    }

    private record Going(ServerLevel l, Realm r, Works w, long since) {
    }

    private static final List<Going> GOING = new ArrayList<>();

    /** Asked for where the land is not there yet: it is begun by itself as soon as it has come. */
    private record Asked(CommandSourceStack by, String name, BlockPos mid, int wide, long until) {
    }

    private static final List<Asked> ASKED = new ArrayList<>();
    /** For the client's look at them: how many are not yet done. */
    public static volatile int left;

    private CastleRaise() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("castle").requires(s -> s.hasPermission(2)).then(Commands.argument("country", StringArgumentType.greedyString()).suggests((c, b) -> {
            NAMES.keySet().forEach(b::suggest);
            return b.buildFuture();
        }).executes(c -> raise(c.getSource(), StringArgumentType.getString(c, "country").trim())))));
    }

    private static int raise(CommandSourceStack s, String name) {
        return raise(s, name, true);
    }

    private static int raise(CommandSourceStack s, String name, boolean first) {
        String style = NAMES.getOrDefault(name.replace("の国", ""), name);
        ServerLevel l = s.getLevel();
        if (!NAMES.containsValue(style) || l != l.getServer().overworld()) {
            s.sendFailure(Component.literal(NAMES.containsValue(style) ? "お城を建てられるのはオーバーワールドだけです" : "国の名前は " + String.join("・", NAMES.keySet()) + " のどれかです"));
            return 0;
        }
        BlockPos at = BlockPos.containing(s.getPosition());
        Realm r = new Realm(UUID.randomUUID(), style.startsWith("dark"), at);
        r.style = style;
        r.store = 1.0E9;
        r.grand = Plan.grand(l, r);
        Plan p = Plan.of(l, r, "keep");
        if (p == null) {
            s.sendFailure(Component.literal("設計図が読めませんでした"));
            return 0;
        }
        Direction d = Direction.fromYRot(s.getRotation().y);
        Lot lot = new Lot();
        lot.plan = "keep";
        lot.turn = switch (d) {
            case NORTH -> 0;
            case EAST -> 1;
            case SOUTH -> 2;
            default -> 3;
        };
        lot.w = p.width(lot.turn);
        lot.d = p.depth(lot.turn);
        lot.h = p.h;
        BlockPos mid = at.relative(d, 14 + p.d / 2);
        lot.x = mid.getX() - lot.w / 2;
        lot.z = mid.getZ() - lot.d / 2;
        if (!l.hasChunksAt(new BlockPos(lot.x - 14, 0, lot.z - 14), new BlockPos(lot.x + lot.w + 14, 0, lot.z + lot.d + 14))) {
            // (r114, seen in the client's look at them: of eleven castles one stood, the others were told to ask again) it waits for the land itself
            int wide = Math.max(6, Realms.wide(p.w, p.d) + 1);
            Realms.land(l, mid, wide);
            if (first) {
                ASKED.add(new Asked(s, name, mid, wide, l.getGameTime() + 1200));
                left = GOING.size() + ASKED.size();
                s.sendSuccess(() -> Component.literal("その先の土地を読み込んでいます。読み込めたら、そのまま建て始めます"), false);
            }
            return first ? 1 : 0;
        }
        List<Integer> g = new ArrayList<>();
        for (int x = lot.x; x < lot.x + lot.w; x += 4) {
            for (int z = lot.z; z < lot.z + lot.d; z += 4) {
                int y = Land.ground(l, x, z);
                int[] w = y == Land.WET ? Land.water(l, x, z) : null;
                if (y != Land.BUILT && (y != Land.WET || w != null)) {
                    g.add(w != null ? w[0] + 1 : y);
                }
            }
        }
        java.util.Collections.sort(g);
        lot.y = g.isEmpty() ? at.getY() - 1 : g.get(g.size() * 6 / 10);
        if (lot.y + p.h > l.getMaxBuildHeight() - 2) {
            s.sendFailure(Component.literal("ここは高すぎて、塔が空の上限を越えてしまいます"));
            return 0;
        }
        GOING.add(new Going(l, r, new Works(l, r, lot, p), l.getGameTime()));
        left = GOING.size();
        s.sendSuccess(() -> Component.literal("お城を建てています（" + p.w + "×" + p.d + "、高さ" + p.h + "）"), true);
        return 1;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        for (Iterator<Asked> it = ASKED.iterator(); it.hasNext(); ) {
            Asked a = it.next();
            ServerLevel l = a.by.getLevel();
            if (l.getGameTime() % 20 != 0) {
                continue;
            }
            Realms.land(l, a.mid, a.wide);
            if (raise(a.by, a.name, false) != 0) {
                it.remove();
            } else if (l.getGameTime() > a.until) {
                a.by.sendFailure(Component.literal("土地が読み込めなかったので、お城を建てるのをやめました"));
                it.remove();
            }
        }
        for (Iterator<Going> it = GOING.iterator(); it.hasNext(); ) {
            Going g = it.next();
            boolean done;
            try {
                Realms.land(g.l, g.w.last, 6);
                done = g.w.work(g.l, g.r, 1200, false);
            } catch (RuntimeException ex) {
                Realms.LOG.error("CASTLE-RAISE", ex);
                done = true;
            }
            if (done) {
                Realms.LOG.info("CASTLE-RAISED {\"style\":\"{}\",\"ticks\":{}}", g.r.style, g.l.getGameTime() - g.since);
                it.remove();
            }
        }
        left = GOING.size() + ASKED.size();
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        GOING.clear();
        ASKED.clear();
        left = 0;
    }
}
