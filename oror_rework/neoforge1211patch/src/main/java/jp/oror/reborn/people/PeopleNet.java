package jp.oror.reborn.people;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.loading.FMLEnvironment;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** (r113) A talk with one of the people: what they say and what may be asked of them; the player's choice. The server keeps the talk. */
@EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
public final class PeopleNet {
    private PeopleNet() {
    }

    private static ResourceLocation rl(String p) {
        return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", p);
    }

    public record Choice(String label, String hint, boolean on) {
    }

    /** serial: the page; who: the person's entity; an empty title closes. */
    public record Talk(int serial, int who, String title, String name, String line, List<Choice> choices) implements CustomPacketPayload {
        public static final Type<Talk> TYPE = new Type<>(rl("people_talk"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Talk> CODEC = StreamCodec.ofMember(Talk::write, Talk::read);

        private void write(RegistryFriendlyByteBuf b) {
            b.writeVarInt(this.serial);
            b.writeVarInt(this.who);
            b.writeUtf(this.title, 128);
            b.writeUtf(this.name, 128);
            b.writeUtf(this.line, 1024);
            b.writeVarInt(this.choices.size());
            for (Choice c : this.choices) {
                b.writeUtf(c.label, 256);
                b.writeUtf(c.hint, 512);
                b.writeBoolean(c.on);
            }
        }

        private static Talk read(RegistryFriendlyByteBuf b) {
            int s = b.readVarInt(), w = b.readVarInt();
            String t = b.readUtf(128), n = b.readUtf(128), l = b.readUtf(1024);
            int k = Math.min(64, b.readVarInt());
            List<Choice> c = new ArrayList<>();
            for (int i = 0; i < k; i++) {
                c.add(new Choice(b.readUtf(256), b.readUtf(512), b.readBoolean()));
            }
            return new Talk(s, w, t, n, l, c);
        }

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    /** index -1: the talk is closed. */
    public record Choose(int serial, int index) implements CustomPacketPayload {
        public static final Type<Choose> TYPE = new Type<>(rl("people_choose"));
        public static final StreamCodec<RegistryFriendlyByteBuf, Choose> CODEC = StreamCodec.ofMember((c, b) -> {
            b.writeVarInt(c.serial);
            b.writeVarInt(c.index + 1);
        }, b -> new Choose(b.readVarInt(), b.readVarInt() - 1));

        @Override
        public Type<? extends CustomPacketPayload> type() {
            return TYPE;
        }
    }

    @SubscribeEvent
    public static void register(RegisterPayloadHandlersEvent e) {
        var r = e.registrar("oror_people_1").optional();
        r.playToClient(Talk.TYPE, Talk.CODEC, (p, c) -> c.enqueueWork(() -> {
            if (FMLEnvironment.dist.isClient()) {
                jp.oror.reborn.people.client.TalkScreen.show(p);
            }
        }));
        r.playToServer(Choose.TYPE, Choose.CODEC, (p, c) -> c.enqueueWork(() -> {
            if (c.player() instanceof ServerPlayer sp) {
                Services.chosen(sp, p.serial(), p.index());
            }
        }));
    }
}
