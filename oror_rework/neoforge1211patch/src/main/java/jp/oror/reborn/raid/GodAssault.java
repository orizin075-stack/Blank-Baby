package jp.oror.reborn.raid;

import com.mojang.brigadier.arguments.BoolArgumentType;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import jp.oror.reborn.CharacterSpec;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.worldgen.StructureGuard;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "神の襲撃はランダムに一体か二体が襲ってくるイベント", "七禍来襲の内から選んでね") 神の襲撃: at random, one or two of the seven come to where a player is and attack - the town he is in, or himself where there is
 * none. It is nobody's punishment (that is taboo.Judgment) and not all the seven at once (Calamity). Twenty seconds' warning; five minutes, or as long as it is fought; GodInvasion
 * drives each of them. /oror godraid enabled false ends it for good.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class GodAssault {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    private static final int OMEN = 400, LASTS = 6000, REST = 72000;

    static final class Coming {
        ServerLevel level;
        BlockPos middle;
        long at;
        List<String> gods;
        final List<SupremeEntity> came = new ArrayList<>();
    }

    static Coming now;
    /** The last ones that came (the check looks at them). */
    static List<SupremeEntity> last = List.of();

    private GodAssault() {
    }

    static final class Memory extends SavedData {
        boolean off;
        long next;

        static Memory of(ServerLevel l) {
            return l.getServer().overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(Memory::new, Memory::load, null), "oror_god_assault");
        }

        private static Memory load(CompoundTag t, HolderLookup.Provider p) {
            Memory m = new Memory();
            m.off = t.getBoolean("Off");
            m.next = t.getLong("Next");
            return m;
        }

        @Override
        public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
            t.putBoolean("Off", this.off);
            t.putLong("Next", this.next);
            return t;
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel l = e.getServer().overworld();
        if (l == null || !l.tickRateManager().runsNormally()) {
            return;
        }
        long t = l.getGameTime();
        Coming c = now;
        if (c != null) {
            if (t >= c.at) {
                now = null;
                arrive(c, t);
            } else if (t % 40 == 0) {
                c.level.playSound(null, c.middle, SoundEvents.WARDEN_HEARTBEAT, SoundSource.HOSTILE, 6F, 0.6F);
            }
            return;
        }
        if (t % 1200 == 907) {
            chance(l, t);
        }
    }

    /** About once in a week that a player spends in the world, and never twice in three days. */
    private static void chance(ServerLevel l, long t) {
        Memory m = Memory.of(l);
        if (m.off || t < m.next || l.getDayTime() < 3 * 24000L || l.getDifficulty() == Difficulty.PEACEFUL || Calamity.wrath() || WildRaid.now != null || l.random.nextInt(140) != 0) {
            return;
        }
        List<ServerPlayer> all = new ArrayList<>(l.players());
        all.removeIf(p -> p.isCreative() || p.isSpectator() || !p.isAlive() || StructureGuard.inside(l, p.blockPosition()) && Calamity.place(l, p.blockPosition()) == null
            || l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getBlockX(), p.getBlockZ()) - p.getBlockY() > 8);
        if (!all.isEmpty()) {
            begin(l, all.get(l.random.nextInt(all.size())), l.random.nextInt(5) < 3 ? 1 : 2, OMEN);
        }
    }

    static Coming begin(ServerLevel l, ServerPlayer p, int many, int omen) {
        if (now != null) {
            return null;
        }
        List<String> ids = new ArrayList<>();
        for (String[] s : Calamity.SEVEN) {
            ids.add(s[0]);
        }
        Collections.shuffle(ids, new Random(l.random.nextLong()));
        Coming c = new Coming();
        c.level = l;
        c.gods = List.copyOf(ids.subList(0, many));
        c.at = l.getGameTime() + omen;
        Calamity.Place at = Calamity.place(l, p.blockPosition());
        c.middle = at != null && at.middle().closerThan(p.blockPosition(), 96) ? at.middle() : p.blockPosition();
        now = c;
        Memory m = Memory.of(l);
        m.next = l.getGameTime() + REST;
        m.setDirty();
        StringBuilder who = new StringBuilder();
        c.gods.forEach(id -> who.append(who.isEmpty() ? "" : "　と　").append(CharacterSpec.ALL.get(id).name));
        for (ServerPlayer q : l.players()) {
            if (q.blockPosition().closerThan(c.middle, 200)) {
                title(q, "§4§l神の襲撃", "§c" + who);
                q.sendSystemMessage(Component.literal("【神の襲撃】" + who + "が、ここへ向かってくる。あと" + omen / 20 + "秒").withStyle(ChatFormatting.DARK_RED));
            }
        }
        l.playSound(null, c.middle, SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE, 6F, 0.7F);
        jp.oror.reborn.movie.Movies.sky(l, c.gods.get(0), net.minecraft.world.phys.Vec3.atCenterOf(c.middle), 200, omen + 300, null);      // (r117) its own sky goes before it
        LOG.info("GOD-ASSAULT {\"gods\":\"{}\",\"at\":\"{}\",\"people\":{},\"in\":{}}", c.gods, c.middle.toShortString(), GodInvasion.residents(l, c.middle, 96).size(), omen);
        return c;
    }

    private static void arrive(Coming c, long t) {
        for (String id : c.gods) {
            SupremeEntity g = GodInvasion.begin(c.level, id, c.middle);
            if (g == null) {
                continue;
            }
            g.getPersistentData().getCompound(GodInvasion.KEY).putLong("Until", t + LASTS);
            Whim.play(g);
            c.came.add(g);
            String words = Calamity.words(id);
            for (ServerPlayer q : c.level.players()) {
                if (q.blockPosition().closerThan(c.middle, 200)) {
                    q.sendSystemMessage(Component.literal("§5" + g.spec.name + "：§f「" + words + "」"));
                }
            }
        }
        last = List.copyOf(c.came);
        if (!c.came.isEmpty()) {
            AllOut.rise(c.level, Calamity.place(c.level, c.middle));
            KingStand.rise(c.level, c.middle, 200);
        }
        LOG.info("GOD-ASSAULT-CAME {\"gods\":{},\"of\":{}}", c.came.size(), c.gods.size());
    }

    private static void title(ServerPlayer p, String big, String small) {
        if (p.connection == null) {
            return;
        }
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 70, 20));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(small)));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(big)));
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        now = null;
        last = List.of();
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("godraid").requires(s -> s.hasPermission(2))
            .then(Commands.literal("random").executes(c -> {
                ServerPlayer p = c.getSource().getPlayerOrException();
                return p.level().dimension() == Level.OVERWORLD && begin(p.serverLevel(), p, 1 + p.getRandom().nextInt(2), OMEN) != null ? 1 : 0;
            }).then(Commands.argument("many", IntegerArgumentType.integer(1, 2)).executes(c -> {
                ServerPlayer p = c.getSource().getPlayerOrException();
                return p.level().dimension() == Level.OVERWORLD && begin(p.serverLevel(), p, IntegerArgumentType.getInteger(c, "many"), OMEN) != null ? 1 : 0;
            })))
            .then(Commands.literal("enabled").then(Commands.argument("on", BoolArgumentType.bool()).executes(c -> {
                Memory m = Memory.of(c.getSource().getServer().overworld());
                m.off = !BoolArgumentType.getBool(c, "on");
                m.setDirty();
                c.getSource().sendSuccess(() -> Component.literal(m.off ? "神の襲撃は、もうひとりでには起こりません" : "神の襲撃が、ときどき起こるようになりました"), true);
                return 1;
            })))));
    }
}
