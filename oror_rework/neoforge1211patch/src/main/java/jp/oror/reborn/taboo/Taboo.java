package jp.oror.reborn.taboo;

import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.king.KingCourt;
import jp.oror.reborn.people.PersonEntity;
import jp.oror.reborn.purge.Purge;
import jp.oror.reborn.royal.ForbiddenArms;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * (r113, the user: "神様襲撃のイベントも実装して 禁忌を犯したからぶっ殺すねみたいな") What the gods do not forgive, and how much of it a player has on him: a god slain, the king slain, the
 * people slaughtered, a forbidden arm taken up, the forbidden book opened. At sixty he is warned; at a hundred a god comes down to kill him (Judgment). A point goes by itself
 * for every minute he lives quietly. It is kept through death and restarts with the player.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Taboo {
    static final String KEY = "OrorTaboo";
    static final double WARN = 60, FULL = 100;

    /** A taboo: its name, its weight. */
    enum Sin {
        DEICIDE("神殺し", 40), REGICIDE("王殺し", 100), SLAUGHTER("民の虐殺", 5), FORBIDDEN("禁忌の武具", 60), TOME("禁書の開封", 100);

        final String title;
        final double weight;

        Sin(String title, double weight) {
            this.title = title;
            this.weight = weight;
        }
    }

    private Taboo() {
    }

    // ------------------------------------------------------------------------------------- what is on him
    static CompoundTag of(Player p) {
        CompoundTag kept = p.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG);
        p.getPersistentData().put(Player.PERSISTED_NBT_TAG, kept);
        CompoundTag t = kept.getCompound(KEY);
        kept.put(KEY, t);
        return t;
    }

    public static double points(Player p) {
        return of(p).getDouble("Points");
    }

    /** The taboo that weighs most on him. */
    static Sin worst(Player p) {
        CompoundTag t = of(p);
        Sin most = Sin.SLAUGHTER;
        for (Sin s : Sin.values()) {
            if (t.getDouble(s.name()) > t.getDouble(most.name())) {
                most = s;
            }
        }
        return most;
    }

    static void clear(Player p) {
        CompoundTag t = of(p);
        for (Sin s : Sin.values()) {
            t.remove(s.name());
        }
        t.remove("Points");
        t.remove("Warned");
    }

    static void add(ServerPlayer p, Sin s, double weight) {
        if (p.isCreative() || p.isSpectator() || Judgment.off(p.serverLevel())) {
            return;
        }
        CompoundTag t = of(p);
        double was = t.getDouble("Points"), is = Math.min(200, was + weight);
        t.putDouble("Points", is);
        t.putDouble(s.name(), t.getDouble(s.name()) + weight);
        if (is >= FULL && was < FULL) {
            p.sendSystemMessage(Component.literal("【禁忌】" + s.title + "――罪が満ちた。天がお前を見つけた").withStyle(ChatFormatting.DARK_RED));
            p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.WARDEN_HEARTBEAT, SoundSource.HOSTILE, 3F, 0.6F);
        } else if (is >= WARN && !t.getBoolean("Warned")) {
            t.putBoolean("Warned", true);
            p.sendSystemMessage(Component.literal("【禁忌】" + s.title + "――どこかで神が、お前の名を口にした（罪 " + (int) is + "／100）").withStyle(ChatFormatting.DARK_PURPLE));
            p.sendSystemMessage(Component.literal("　100に届けば、殺しに来る。静かに暮らせば、罪は少しずつ薄れる（/oror sins で確認）").withStyle(ChatFormatting.GRAY));
            p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.WARDEN_NEARBY_CLOSEST, SoundSource.HOSTILE, 3F, 0.7F);
        }
    }

    // ------------------------------------------------------------------------------------- what is a taboo
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void death(LivingDeathEvent e) {
        LivingEntity v = e.getEntity();
        if (v.level().isClientSide || !(e.getSource().getEntity() instanceof ServerPlayer p) || v == p) {
            return;
        }
        if (v instanceof SupremeEntity g) {
            if (g.owner == null && !g.getTags().contains(Judgment.TAG)) {        // the one sent to judge him is no new sin
                add(p, Sin.DEICIDE, Sin.DEICIDE.weight);
            }
        } else if (KingCourt.isKing(v)) {
            add(p, Sin.REGICIDE, Sin.REGICIDE.weight);
        } else if (v instanceof Villager || v instanceof PersonEntity) {
            add(p, Sin.SLAUGHTER, Sin.SLAUGHTER.weight);
        } else if (v instanceof RoyalMob && !Purge.under(p)) {                   // soldiers who came for his life are no taboo
            add(p, Sin.SLAUGHTER, 2);
        }
    }

    @SubscribeEvent
    public static void live(PlayerTickEvent.Post e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || p.tickCount % 100 != 0) {
            return;
        }
        CompoundTag t = of(p);
        if (p.tickCount % 1200 == 0 && t.getDouble("Points") > 0 && !Judgment.on(p)) {
            double is = Math.max(0, t.getDouble("Points") - 1);
            t.putDouble("Points", is);
            if (is < WARN - 20) {
                t.remove("Warned");
            }
            if (is <= 0) {
                clear(p);
            }
        }
        if (!t.getBoolean("Armed")) {
            for (ItemStack s : p.getInventory().items) {
                if (!s.isEmpty() && ForbiddenArms.kingslayer(s)) {
                    t.putBoolean("Armed", true);                                 // once in a life
                    add(p, Sin.FORBIDDEN, Sin.FORBIDDEN.weight);
                    break;
                }
            }
        }
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("sins").executes(c -> {
            ServerPlayer p = c.getSource().getPlayerOrException();
            CompoundTag t = of(p);
            StringBuilder b = new StringBuilder();
            for (Sin s : Sin.values()) {
                if (t.getDouble(s.name()) > 0) {
                    b.append(b.isEmpty() ? "" : "、").append(s.title);
                }
            }
            int n = (int) t.getDouble("Points");
            c.getSource().sendSuccess(() -> Component.literal(n <= 0 ? "§7背負った罪はありません" : "§5罪 " + n + "／100§7　" + b + (n >= FULL ? "　§4神がこちらへ向かっています" : "")), false);
            return n;
        })));
    }
}
