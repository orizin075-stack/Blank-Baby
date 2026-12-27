package jp.oror.reborn.sky;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.List;
import java.util.UUID;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/** (r116) The ships' coming into the world: their kind, their crews, and /oror ship launch 西 for whoever wants to see one at once. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class SkyFleet {
    public static final String CREW = "OrorSkyCrew";
    private static final int HANDS = 7;

    private SkyFleet() {
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
    public static final class Types {
        private Types() {
        }

        @SubscribeEvent
        public static void register(RegisterEvent e) {
            e.register(Registries.ENTITY_TYPE, h -> {
                SkyShip.TYPE = EntityType.Builder.<SkyShip>of(SkyShip::new, MobCategory.MISC).sized(10F, 10F).fireImmune().clientTrackingRange(24).updateInterval(2).setShouldReceiveVelocityUpdates(false)
                    .build("oror_supreme_bosses:sky_battleship");
                h.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "sky_battleship"), SkyShip.TYPE);
                SkyPlane.TYPE = EntityType.Builder.<SkyPlane>of(SkyPlane::new, MobCategory.MISC).sized(3.4F, 1.8F).fireImmune().clientTrackingRange(16).updateInterval(2).setShouldReceiveVelocityUpdates(false).noSummon()
                    .build("oror_supreme_bosses:sky_plane");
                h.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "sky_plane"), SkyPlane.TYPE);
                CastleWard.TYPE = EntityType.Builder.<CastleWard>of(CastleWard::new, MobCategory.MISC).sized(1F, 1F).fireImmune().clientTrackingRange(18).updateInterval(10).setShouldReceiveVelocityUpdates(false).noSummon()
                    .build("oror_supreme_bosses:castle_ward");
                h.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "castle_ward"), CastleWard.TYPE);
            });
        }
    }

    /** A ship of that country in the air there, its crew aboard; null if it has none. */
    public static SkyShip launch(ServerLevel l, String style, Vec3 at, float yaw, BlockPos home, UUID realm) {
        ShipPlan p = ShipPlan.of(style);
        SkyShip s = p == null ? null : SkyShip.TYPE.create(l);
        if (s == null) {
            return null;
        }
        s.style(style);
        s.home = home;
        s.realm = realm;
        s.moveTo(at.x, at.y, at.z, yaw, 0);
        if (!l.addFreshEntity(s)) {
            return null;
        }
        for (int i = 0; i < Math.min(HANDS, p.crew.size() + 1); i++) {
            EntityType<?> t = s.dark() ? i == 0 ? EntityType.EVOKER : EntityType.PILLAGER : BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kingdom_guard"));
            if (!(t.create(l) instanceof Mob m)) {
                continue;
            }
            m.moveTo(at.x, at.y, at.z, yaw, 0);
            m.finalizeSpawn(l, l.getCurrentDifficultyAt(BlockPos.containing(at)), MobSpawnType.EVENT, null);
            m.setPersistenceRequired();
            m.setNoAi(true);
            m.addTag(CREW);
            if (realm != null) {
                m.getPersistentData().putUUID("OrorRealm", realm);
            }
            jp.oror.reborn.royal.Livery.put(m, style.equals(ShipPlan.ROYAL) ? "folk" : style);
            if (m instanceof Raider r) {
                r.setCanJoinRaid(false);
            }
            if (l.addFreshEntity(m) && !m.startRiding(s, true)) {
                m.discard();
            }
        }
        ShipPlan.LOG.info("SKYSHIP-UP {\"style\":\"{}\",\"at\":\"{}\",\"crew\":{},\"guns\":{}}", style, BlockPos.containing(at).toShortString(), s.getPassengers().size(), p.side.size());
        return s;
    }

    /** With an army that comes against a kingdom's castle, now and then: a ship of the other side, for four minutes. */
    public static SkyShip raider(ServerLevel l, BlockPos castle, boolean dark, int reach) {
        List<String> of = ShipPlan.ALL.stream().filter(c -> c.startsWith("dark") == dark).toList();
        double a = l.random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 12; i++) {
            int x = castle.getX() + (int) (Math.cos(a + i * .5) * 125), z = castle.getZ() + (int) (Math.sin(a + i * .5) * 125);
            if (!l.isPositionEntityTicking(new BlockPos(x, 0, z))) {
                continue;
            }
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
            float yaw = (float) Math.toDegrees(Math.atan2(-(castle.getX() - x), castle.getZ() - z));
            SkyShip s = launch(l, of.get(l.random.nextInt(of.size())), new Vec3(x + .5, y + 62, z + .5), yaw, castle, null);
            if (s != null) {
                s.visits(l.getGameTime() + 4800);
                s.land = reach;
            }
            return s;
        }
        return null;
    }

    /** Those who were aboard go on on their own feet. */
    static void lost(ServerLevel l, SkyShip s) {
        if (s.capital() != null) {
            Flagship.lost(l, s.capital(), s);
        }
        if (s.realm() != null) {
            jp.oror.reborn.realm.SkyDock.lost(l, s.realm());
        }
        l.getEntitiesOfClass(Mob.class, s.getBoundingBox().inflate(50), m -> m.getTags().contains(CREW)).forEach(m -> {
            m.setNoAi(false);
            m.removeTag(CREW);
        });
        ShipPlan.LOG.info("SKYSHIP-LOST {\"style\":\"{}\",\"at\":\"{}\",\"shots\":{},\"flak\":{},\"bombs\":{},\"hits\":{}}", s.style(), s.blockPosition().toShortString(), s.shots, s.flak, s.bombs, s.hits);
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("ship").requires(s -> s.hasPermission(2)).then(Commands.literal("launch")
            .then(Commands.argument("country", StringArgumentType.greedyString()).suggests((c, b) -> {
                jp.oror.reborn.realm.CastleRaise.NAMES.keySet().forEach(b::suggest);
                List.of("要塞", "空母", "闇の空母", "闇の移動要塞").forEach(b::suggest);
                return b.buildFuture();
            }).executes(c -> up(c.getSource(), StringArgumentType.getString(c, "country").trim()))))
            // (r117) every ward about is struck in many places, or broken: to see what it looks like
            .then(Commands.literal("strike").requires(s -> s.hasPermission(2)).executes(c -> strike(c.getSource(), false)))
            .then(Commands.literal("break").requires(s -> s.hasPermission(2)).executes(c -> strike(c.getSource(), true)))
            .then(Commands.literal("show").requires(s -> s.hasPermission(2)).then(Commands.argument("country", StringArgumentType.greedyString()).executes(c -> still(c.getSource(), StringArgumentType.getString(c, "country").trim()))))));
    }

    private static int strike(CommandSourceStack s, boolean all) {
        int n = 0;
        for (net.minecraft.world.entity.Entity e : s.getLevel().getEntities((net.minecraft.world.entity.Entity) null, new net.minecraft.world.phys.AABB(BlockPos.containing(s.getPosition())).inflate(260), x -> x instanceof Ward.Bearer)) {
            Ward w = ((Ward.Bearer) e).ward();
            double a = s.getLevel().random.nextDouble() * Math.PI * 2;
            w.takes(s.getLevel(), all ? Float.MAX_VALUE : 1F, w.mid.add(Math.cos(a) * w.a, s.getLevel().random.nextGaussian() * w.b * .4, Math.sin(a) * w.c));
            n++;
        }
        return n;
    }

    /** Lying still just there, to be looked at. */
    private static int still(CommandSourceStack s, String style) {
        SkyShip ship = launch(s.getLevel(), named(style), s.getPosition(), 0, BlockPos.containing(s.getPosition()), null);
        if (ship != null) {
            ship.lie();
        }
        return ship == null ? 0 : 1;
    }

    private static String named(String name) {
        return switch (name) {
            case "要塞", "王都" -> ShipPlan.ROYAL;
            case "空母" -> ShipPlan.CARRIER;
            case "闇の空母" -> ShipPlan.DARK_CARRIER;
            case "闇の移動要塞", "移動要塞" -> ShipPlan.DARK_FORT;
            default -> jp.oror.reborn.realm.CastleRaise.NAMES.getOrDefault(name.replace("の国", ""), name);
        };
    }

    private static int up(CommandSourceStack s, String name) {
        String style = named(name);
        ServerLevel l = s.getLevel();
        BlockPos at = BlockPos.containing(s.getPosition());
        int g = l.getHeight(Heightmap.Types.MOTION_BLOCKING, at.getX(), at.getZ());
        SkyShip ship = launch(l, style, new Vec3(at.getX() + .5, Math.max(g, at.getY()) + 38, at.getZ() + 40.5), 90, at.atY(g), null);
        if (ship == null) {
            s.sendFailure(Component.literal("その国の飛行戦艦はまだありません"));
            return 0;
        }
        s.sendSuccess(() -> Component.literal(ship.kind().say + "が空に上がりました"), true);
        return 1;
    }
}
