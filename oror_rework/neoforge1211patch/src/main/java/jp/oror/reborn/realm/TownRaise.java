package jp.oror.reborn.realm;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r114, the user: "街も同じ感じで作っていって") /oror town 和: a whole town of one of the ten countries about him who asks, walls, streets and all, in half a minute, laid out on the land as it is there by the same rules by which the
 * villages grow. It belongs to nobody: for a look at it, or for whoever wants to live in one.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class TownRaise {
    /** The great ones first, for they need the most room. */
    private static final String[] WHAT = {"square", "clear:1", "tavern", "store", "barracks", "forge", "workshop", "tower", "home_3", "home_2", "home_3", "home_2", "home_1", "home_3", "home_2", "home_1", "home_3", "home_2", "home_1", "home_2", "bastion",
        "bastion", "field", "field", "battery", "battery", "gate:0", "gate:1", "gate:2", "gate:3", "corner:0", "corner:1", "corner:2", "corner:3", "home_1", "home_2", "home_1", "run:0", "run:1", "run:2", "run:3"};

    private static final class Going {
        ServerLevel l;
        Realm r;
        Works work;
        int n, built, none;
        long since;
        boolean settled;
    }

    private static Going now;

    private TownRaise() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("town").requires(s -> s.hasPermission(2)).then(Commands.argument("country", StringArgumentType.greedyString()).suggests((c, b) -> {
            CastleRaise.NAMES.keySet().forEach(b::suggest);
            return b.buildFuture();
        }).executes(c -> raise(c.getSource(), StringArgumentType.getString(c, "country").trim())))));
        // (r114) one building by itself, its corner where one stands: to look at it, inside and out
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("plan").requires(s -> s.hasPermission(2)).then(Commands.argument("country", StringArgumentType.word()).then(Commands.argument("plan", StringArgumentType.word())
            .executes(c -> one(c.getSource(), StringArgumentType.getString(c, "country"), StringArgumentType.getString(c, "plan")))))));
    }

    private static int one(CommandSourceStack s, String style, String name) {
        BlockPos at = BlockPos.containing(s.getPosition());
        Realm r = new Realm(UUID.randomUUID(), style.startsWith("dark"), at);
        r.style = style;
        Plan p = Plan.of(s.getLevel(), r, name);
        if (p == null) {
            s.sendFailure(Component.literal("その建物はありません"));
            return 0;
        }
        for (Plan.Part q : p.parts) {
            s.getLevel().setBlock(p.at(q, 0, at.getX(), at.getY(), at.getZ()), q.state(), 18);
        }
        Realms.LOG.info("PLAN-SET {} {} {}x{}x{} at {}", style, name, p.w, p.h, p.d, at.toShortString());
        return 1;
    }

    private static int raise(CommandSourceStack s, String name) {
        String style = CastleRaise.NAMES.getOrDefault(name.replace("の国", ""), name);
        ServerLevel l = s.getLevel();
        if (!CastleRaise.NAMES.containsValue(style) || l != l.getServer().overworld()) {
            s.sendFailure(Component.literal(CastleRaise.NAMES.containsValue(style) ? "町を建てられるのはオーバーワールドだけです" : "国の名前は " + String.join("・", CastleRaise.NAMES.keySet()) + " のどれかです"));
            return 0;
        }
        if (now != null) {
            s.sendFailure(Component.literal("前の町をまだ建てています。終わるまで待ってください"));
            return 0;
        }
        BlockPos at = BlockPos.containing(s.getPosition());
        Going g = new Going();
        g.l = l;
        g.r = new Realm(UUID.randomUUID(), style.startsWith("dark"), at);
        g.r.style = style;
        g.r.store = 1.0E9;
        g.since = l.getGameTime();
        now = g;
        s.sendSuccess(() -> Component.literal("町を建てています（" + (g.r.half * 2 + 1) + "マス四方）。30秒ほどかかります"), true);
        return 1;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Going g = now;
        if (g == null) {
            return;
        }
        try {
            if (!step(g)) {
                return;
            }
        } catch (RuntimeException ex) {
            Realms.LOG.error("TOWN-RAISE", ex);
        }
        Realms.LOG.info("TOWN-RAISED {\"style\":\"{}\",\"built\":{},\"noGround\":{},\"ticks\":{}}", g.r.style, g.built, g.none, g.l.getGameTime() - g.since);
        now = null;
    }

    /** True when it stands, or never will. */
    private static boolean step(Going g) {
        ServerLevel l = g.l;
        Realm r = g.r;
        int h = r.half + 14;
        Realms.land(l, r.center, (h >> 4) + 2);
        if (!l.hasChunksAt(r.center.offset(-h, 0, -h), r.center.offset(h, 0, h))) {
            return l.getGameTime() - g.since > 2400;
        }
        if (!g.settled) {
            int y = Land.ground(l, r.center.getX(), r.center.getZ());
            r.center = r.center.atY(y == Land.WET || y == Land.BUILT ? r.center.getY() - 1 : y);
            r.settled = g.settled = true;
        }
        if (g.work != null) {
            if (g.work.work(l, r, 1400, false)) {
                g.work.lot().done = true;
                r.lots.add(g.work.lot());
                Terrace.prop(l, r, g.work.lot());
                Terrace.hollows(l, r, g.work.lot());
                if (g.work.lot().plan.equals("battery") && r.id != null) {
                    Battery.man(l, r, g.work.lot());
                }
                g.work = null;
                g.built++;
            }
            return false;
        }
        if (g.n >= WHAT.length) {                                       // (r114, "余白多すぎん") and then whatever is bare between them
            g.work = Infill.finish(l, r);
            return g.work == null;
        }
        String w = WHAT[g.n++], name = Realms.planName(w);
        int arg = w.indexOf(':') < 0 ? 0 : w.charAt(w.length() - 1) - '0';
        Plan p = Lot.bare(w) ? null : Plan.of(l, r, name);
        Lot lot = null;
        if (Lot.bare(w) || name.equals("square")) {
            lot = new Lot();
            lot.w = p == null ? 1 : p.w;
            lot.h = p == null ? 1 : p.h;
            lot.d = p == null ? 1 : p.d;
            lot.x = r.center.getX() - (p == null ? 0 : p.w / 2);
            lot.y = r.center.getY();
            lot.z = r.center.getZ() - (p == null ? 0 : p.d / 2);
        }
        for (int t = 0; t < 4 && lot == null && p != null; t++) {
            r.tries = t;
            lot = switch (name) {
                case "gate" -> Realms.edge(l, r, p, w, new int[] {0, r.half, 0, -r.half}[arg], new int[] {-r.half, 0, r.half, 0}[arg], new int[] {2, 3, 0, 1}[arg], 16);
                case "corner" -> Realms.edge(l, r, p, w, arg == 1 || arg == 2 ? r.half : -r.half, arg >= 2 ? r.half : -r.half, arg == 0 || arg == 1 ? 0 : 2, 18);
                case "bastion" -> Realms.bastion(l, r, p);
                case "battery" -> Battery.place(l, r, p, 1 + t);
                case "field" -> Land.find(l, r, w, p, 14, r.half - 8, 4 + 2 * t);
                default -> Realms.street(l, r, w, p, 6 + 2 * t, 11, r.half - 6, 6 + 2 * t);
            };
        }
        r.tries = 0;
        if (lot == null) {
            g.none++;
            return false;
        }
        lot.plan = w;
        g.work = new Works(l, r, lot, p);
        return false;
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        now = null;
    }
}
