package jp.oror.reborn.metro;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.Arrays;
import java.util.Set;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/** (r118) The three great cities (docs/three_capitals_v2_4_761.md): each lies in a world of its own, so that no old world changes and nothing of them stirs until somebody goes there. */
public enum Metro {
    /** The Great Purgatory Kingdom: one comes in from the south, over the sea of fire, to the first gate. */
    PURGATORY("purgatory", "偉大煉獄王国", 0, 1090, 180F),
    /** The Citadel of the End: before the violet gate. */
    TERMINUS("terminus", "終焉城塞都市", 0, 1040, 180F),
    /** The City that Never Sleeps: at the great ring station. */
    JACKPOT("jackpot", "不夜賭都グランド・ジャックポット", 0, 1210, 180F);

    public final String id, title;
    public final int x, z;
    public final float yaw;
    public final ResourceKey<Level> key;

    Metro(String id, String title, int x, int z, float yaw) {
        this.id = id;
        this.title = title;
        this.x = x;
        this.z = z;
        this.yaw = yaw;
        this.key = ResourceKey.create(Registries.DIMENSION, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", id));
    }

    public static Metro of(String id) {
        return Arrays.stream(values()).filter(m -> m.id.equals(id)).findFirst().orElse(null);
    }

    /** The city that world is; null: none. */
    public static Metro at(Level level) {
        return Arrays.stream(values()).filter(m -> m.key.equals(level.dimension())).findFirst().orElse(null);
    }

    public ServerLevel level(net.minecraft.server.MinecraftServer s) {
        return s.getLevel(this.key);
    }

    /** Where one arrives: on the ground there, or on what stands on it. */
    public BlockPos arrival(ServerLevel l) {
        int[] a = l.getChunkSource().getGenerator() instanceof MetroGenerator g ? g.plan().mark("arrive") : null;
        if (a != null) {
            l.getChunk(a[0] >> 4, a[2] >> 4);
            return new BlockPos(a[0], a[1], a[2]);
        }
        l.getChunk(this.x >> 4, this.z >> 4);
        return new BlockPos(this.x, l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, this.x, this.z), this.z);
    }

    public boolean send(ServerPlayer p) {
        ServerLevel l = level(p.server);
        if (l == null) {
            return false;
        }
        BlockPos at = arrival(l);
        MetroTravel.leaving(p, this);
        p.teleportTo(l, at.getX() + .5, at.getY(), at.getZ() + .5, Set.of(), this.yaw, 0);
        MetroTravel.greet(p, this);
        return true;
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
    public static final class Registry {
        private Registry() {
        }

        @SubscribeEvent
        public static void register(RegisterEvent e) {
            e.register(Registries.STRUCTURE_TYPE, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "metro_gate"), () -> MetroGate.TYPE);
            e.register(Registries.STRUCTURE_PIECE, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "metro_gate"), () -> MetroGate.PIECE);
            e.register(Registries.CHUNK_GENERATOR, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "metro"), () -> MetroGenerator.CODEC);
        }
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses")
    public static final class Words {
        private Words() {
        }

        /** /oror metro &lt;city&gt;: there; /oror metro &lt;city&gt; x z: to that place of it. */
        @SubscribeEvent
        public static void commands(RegisterCommandsEvent e) {
            e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("metro").requires(s -> s.hasPermission(2))
                .then(Commands.literal("table").executes(c -> MetroTables.nearest(c.getSource().getPlayerOrException()))
                    .then(Commands.literal("play").executes(c -> MetroTables.demo(c.getSource().getPlayerOrException())))
                    .then(Commands.argument("game", StringArgumentType.word()).executes(c -> MetroTables.seek(c.getSource().getPlayerOrException(), StringArgumentType.getString(c, "game")))))
                .then(Commands.literal("demo").then(Commands.argument("what", StringArgumentType.word()).executes(c -> MetroWorks.demo(c.getSource().getPlayerOrException(), StringArgumentType.getString(c, "what")))))
                .then(Commands.literal("counter").then(Commands.argument("kind", StringArgumentType.word()).executes(c -> MetroWorks.visit(c.getSource().getPlayerOrException(), StringArgumentType.getString(c, "kind")))))
                .then(Commands.argument("city", StringArgumentType.word()).suggests((c, b) -> SharedSuggestionProvider.suggest(Arrays.stream(values()).map(m -> m.id), b)).executes(c -> go(c.getSource(), StringArgumentType.getString(c, "city"))))));
        }

        private static int go(CommandSourceStack s, String city) {
            Metro m = of(city);
            if (m == null || !(s.getEntity() instanceof ServerPlayer p) || !m.send(p)) {
                s.sendFailure(Component.literal("その都はありません"));
                return 0;
            }
            s.sendSuccess(() -> Component.literal(m.title), false);
            return 1;
        }
    }
}
