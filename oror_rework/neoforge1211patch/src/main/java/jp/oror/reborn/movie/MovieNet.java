package jp.oror.reborn.movie;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** (r113) What the server tells of a film or a domain, and the one thing a player answers: that they have seen enough. */
@EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
public final class MovieNet {
    private MovieNet() {
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", path);
    }

    /** kind: intro, fall, gate, domain (each with the camera), card (its name only), awake (its name, a jolt). yaw: the way it looks. */
    public record Play(String kind, String who, int entity, double x, double y, double z, float yaw, float tall, float wide, int length) implements CustomPacketPayload {
        public static final Type<Play> TYPE = new Type<>(rl("movie_play"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Play> CODEC = StreamCodec.ofMember(Play::write, Play::read);

        private void write(RegistryFriendlyByteBuf b) {
            b.writeUtf(this.kind, 16);
            b.writeUtf(this.who, 64);
            b.writeVarInt(this.entity + 1);
            b.writeDouble(this.x);
            b.writeDouble(this.y);
            b.writeDouble(this.z);
            b.writeFloat(this.yaw);
            b.writeFloat(this.tall);
            b.writeFloat(this.wide);
            b.writeVarInt(this.length);
        }

        private static Play read(RegistryFriendlyByteBuf b) {
            return new Play(b.readUtf(16), b.readUtf(64), b.readVarInt() - 1, b.readDouble(), b.readDouble(), b.readDouble(), b.readFloat(), b.readFloat(), b.readFloat(), b.readVarInt());
        }

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /** The player has skipped the film of this entity. */
    public record Skip(int entity) implements CustomPacketPayload {
        public static final Type<Skip> TYPE = new Type<>(rl("movie_skip"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Skip> CODEC = StreamCodec.ofMember((s, b) -> b.writeVarInt(s.entity + 1), b -> new Skip(b.readVarInt() - 1));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /**
     * A domain: state 0 closing, 1 open, 2 two of them at odds, 3 gone, 4 broken. wedges: how much is left of each of its four
     * wedges (their places are worked out from turn); shield: those who stand in a small domain of their own.
     */
    public record Domain(int id, String who, int owner, double x, double y, double z, float radius, int state, int age, int life, float turn, int[] wedges, int[] shield) implements CustomPacketPayload {
        public static final Type<Domain> TYPE = new Type<>(rl("domain"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Domain> CODEC = StreamCodec.ofMember(Domain::write, Domain::read);

        private void write(RegistryFriendlyByteBuf b) {
            b.writeVarInt(this.id);
            b.writeUtf(this.who, 64);
            b.writeVarInt(this.owner + 1);
            b.writeDouble(this.x);
            b.writeDouble(this.y);
            b.writeDouble(this.z);
            b.writeFloat(this.radius);
            b.writeByte(this.state);
            b.writeVarInt(this.age);
            b.writeVarInt(this.life);
            b.writeFloat(this.turn);
            b.writeVarIntArray(this.wedges);
            b.writeVarIntArray(this.shield);
        }

        private static Domain read(RegistryFriendlyByteBuf b) {
            return new Domain(b.readVarInt(), b.readUtf(64), b.readVarInt() - 1, b.readDouble(), b.readDouble(), b.readDouble(), b.readFloat(), b.readByte(), b.readVarInt(), b.readVarInt(), b.readFloat(),
                b.readVarIntArray(8), b.readVarIntArray(256));
        }

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    @SubscribeEvent
    public static void register(RegisterPayloadHandlersEvent e) {
        var r = e.registrar("oror_movie_1").optional();
        r.playToClient(Play.TYPE, Play.CODEC, (p, c) -> c.enqueueWork(() -> {
            if (FMLEnvironment.dist.isClient()) {
                jp.oror.reborn.movie.client.MovieClient.play(p);
            }
        }));
        r.playToClient(Domain.TYPE, Domain.CODEC, (p, c) -> c.enqueueWork(() -> {
            if (FMLEnvironment.dist.isClient()) {
                jp.oror.reborn.movie.client.DomainClient.receive(p);
            }
        }));
        r.playToServer(Skip.TYPE, Skip.CODEC, (p, c) -> c.enqueueWork(() -> {
            if (c.player() instanceof ServerPlayer sp) {
                Movies.skipped(sp, p.entity());
            }
        }));
    }
}
