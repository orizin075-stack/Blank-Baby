package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

/**
 * (r118, A1-5, A2-5, A3-7) Where the eight fight: each in his own hall of his city, and only if one asks for it: in the middle of the hall one sneaks for two seconds. The city goes on whoever wins. Who has fallen is not to be met
 * again for three days; while the king of the End is down his soldiers go without his armour.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroFight {
    private static final String[] ROLE = {"mage", "general", "king"};
    private static final long REST = 72000;
    private static final Map<UUID, Integer> ASKED = new HashMap<>();
    private static final Map<UUID, Long> SHOWN = new HashMap<>();
    /** Since when nobody has been in a boss's hall. */
    private static final Map<UUID, Long> ALONE = new HashMap<>();

    private MetroFight() {
    }

    /** The hall of that role in the city: x, y, z of its middle, half its width, half its depth, its height; null: none. */
    static int[] hall(MetroPlan p, int role) {
        return p.mark(ROLE[role]);
    }

    private static boolean in(int[] h, Vec3 p, double more) {
        return Math.abs(p.x - h[0]) < h[3] + more && Math.abs(p.z - h[2]) < h[4] + more && p.y > h[1] - 8 && p.y < h[1] + h[5];
    }

    @SubscribeEvent
    public static void tick(LevelTickEvent.Post e) {
        if (!(e.getLevel() instanceof ServerLevel l) || l.getGameTime() % 10 != 0 || l.players().isEmpty()) {
            return;
        }
        Metro m = Metro.at(l);
        if (m == null || !(l.getChunkSource().getGenerator() instanceof MetroGenerator g)) {
            return;
        }
        for (int role = 0; role < 3; role++) {
            MetroBoss.Who w = MetroBoss.of(m, role);
            int[] h = w == null ? null : hall(g.plan(), role);
            if (h == null) {
                continue;
            }
            List<ServerPlayer> near = l.players().stream().filter(p -> in(h, p.position(), 0)).toList();
            MetroTaboo.things(l, w, h, near);
            near.forEach(p -> asks(l, p, w, h));
        }
    }

    static MetroBoss there(ServerLevel l, MetroBoss.Who w, int[] h) {
        List<MetroBoss> q = l.getEntitiesOfClass(MetroBoss.class, new net.minecraft.world.phys.AABB(h[0] - h[3] - 40, h[1] - 60, h[2] - h[4] - 40, h[0] + h[3] + 40, h[1] + h[5] + 60, h[2] + h[4] + 40), b -> b.who == w && b.isAlive());
        return q.isEmpty() ? null : q.get(0);
    }

    private static void asks(ServerLevel l, ServerPlayer p, MetroBoss.Who w, int[] h) {
        if (p.isSpectator() || there(l, w, h) != null) {
            ASKED.remove(p.getUUID());
            return;
        }
        MetroLaw law = MetroLaw.of(l);
        long until = law.file(MetroLife.CITY).getLong("Down_" + w.id()), now = l.getGameTime();
        double d = Math.hypot(p.getX() - h[0] - .5, p.getZ() - h[2] - .5);
        boolean rests = until > now;
        if (!rests) {
            for (int i = 0; i < 5; i++) {
                double a = i * Math.PI * 2 / 5 + now * .04;
                l.sendParticles(p, light(w), true, h[0] + .5 + Math.cos(a) * 2.6, h[1] + .4 + (now / 10 + i) % 8 * .5, h[2] + .5 + Math.sin(a) * 2.6, 1, 0, 0, 0, 0);
            }
        }
        if (now - SHOWN.getOrDefault(p.getUUID(), 0L) > 200 && d < 40) {
            SHOWN.put(p.getUUID(), now);
            p.displayClientMessage(Component.literal(rests ? "§7" + w.name() + "は、いま席を空けています（あと" + (until - now) / 24000 + "日ほど）" : "§f中央の光の中で§e2秒しゃがむ§fと、§c" + w.name() + "§fに挑みます"), true);
        }
        if (rests || d > 3 || !p.isShiftKeyDown() || Math.abs(p.getY() - h[1]) > 3) {
            ASKED.remove(p.getUUID());
            return;
        }
        if (ASKED.merge(p.getUUID(), 1, Integer::sum) >= 4) {
            ASKED.remove(p.getUUID());
            MetroBoss b = call(l, w, h, p);
            if (b != null) {
                MetroTaboo.met(l, w, h, b, p);
            }
        }
    }

    private static ParticleOptions light(MetroBoss.Who w) {
        return w.city() == Metro.PURGATORY ? ParticleTypes.FLAME : ParticleTypes.END_ROD;
    }

    static MetroBoss call(ServerLevel l, MetroBoss.Who w, int[] h, ServerPlayer p) {
        MetroBoss b = MetroBoss.TYPES.get(w.id()).create(l);
        if (b == null) {
            return null;
        }
        BlockPos at = new BlockPos(h[0], h[1], h[2] - Math.min(24, h[4] / 2));
        for (int i = 0; i < 12 && !l.noCollision(b.getType().getSpawnAABB(at.getX() + .5, at.getY(), at.getZ() + .5)); i++) {
            at = i % 2 == 0 ? at.south(2 + i) : at.above();
        }
        b.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, 0, 0);
        b.restrictTo(new BlockPos(h[0], h[1], h[2]), Math.min(h[3], h[4]));
        l.addFreshEntity(b);
        for (int k = 0; k < 90; k++) {
            double a = k * .5, r = 6 - k * .06;
            l.sendParticles(light(w), at.getX() + .5 + Math.cos(a) * r, at.getY() + k * .08, at.getZ() + .5 + Math.sin(a) * r, 2, .05, .05, .05, .01);
        }
        l.playSound(null, at, SoundEvents.END_PORTAL_SPAWN, SoundSource.HOSTILE, 2F, .8F);
        if (!MetroTaboo.trial && p != null) {                           // (his own film, once for each who has not seen it lately: he stands still till it is over)
            jp.oror.reborn.movie.Movies.intro(l, b, (float) Math.toDegrees(Math.atan2(-(p.getX() - b.getX()), p.getZ() - b.getZ())));
        }
        if (p != null && b.foe(p)) {
            b.setTarget(p);
        }
        return b;
    }

    static void title(ServerPlayer p, String a, String b, int in, int stay, int out) {
        p.connection.send(new ClientboundSetTitlesAnimationPacket(in, stay, out));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(b)));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(a)));
    }

    /** Every tick of his: he keeps to his hall; with nobody there for a minute he goes home. */
    static void hold(ServerLevel l, MetroBoss b) {
        if (Metro.at(l) != b.who.city() || !(l.getChunkSource().getGenerator() instanceof MetroGenerator g) || b.tickCount % 20 != 0) {
            return;
        }
        int[] h = hall(g.plan(), b.who.role());
        if (h == null) {
            return;
        }
        if (!in(h, b.position(), 6)) {
            b.teleportTo(h[0] + .5, h[1] + .1, h[2] + .5);
            b.fallDistance = 0;
            l.playSound(null, b.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, 1.5F, .7F);
        }
        long now = l.getGameTime();
        if (l.players().stream().anyMatch(p -> !p.isSpectator() && p.isAlive() && in(h, p.position(), 30))) {
            ALONE.remove(b.getUUID());
        } else if (now - ALONE.computeIfAbsent(b.getUUID(), k -> now) > 1200) {
            ALONE.remove(b.getUUID());
            helpers(l, b).forEach(net.minecraft.world.entity.Entity::discard);
            b.discard();
        }
    }

    private static List<Mob> helpers(ServerLevel l, MetroBoss b) {
        return new ArrayList<>(l.getEntitiesOfClass(Mob.class, b.getBoundingBox().inflate(120), x -> jp.oror.reborn.waza.Casters.summoner(x) == b.getId()));
    }

    /** A new measure begins: those near are thrown back, without harm. */
    static void wave(ServerLevel l, MetroBoss b, int measure) {
        for (ServerPlayer p : l.players()) {
            double d = p.distanceTo(b);
            if (d < 60) {
                title(p, measure == 1 ? "§6第二の相" : "§c最後の相", "§f" + b.who.name(), 6, 34, 12);
            }
            if (d < 9 && b.foe(p)) {
                Vec3 v = p.position().subtract(b.position()).multiply(1, 0, 1).normalize().scale(1.3);
                p.push(v.x, .45, v.z);
                p.hurtMarked = true;
            }
        }
        for (int i = 0; i < 72; i++) {
            double a = i * Math.PI / 36;
            l.sendParticles(light(b.who), b.getX() + Math.cos(a) * 2, b.getY() + .6, b.getZ() + Math.sin(a) * 2, 0, Math.cos(a), .05, Math.sin(a), .6);
        }
    }

    /** What he leaves, and what it means for his city. */
    static void fallen(ServerLevel l, MetroBoss b, DamageSource by) {
        MetroBoss.Who w = b.who;
        if (!MetroTaboo.last(b)) {
            return;
        }
        MetroTaboo.won(l, b);
        helpers(l, b).forEach(net.minecraft.world.entity.Entity::discard);
        drop(l, b, new ItemStack(Items.NETHERITE_INGOT, w.role() == 2 ? 8 : 4));
        drop(l, b, new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, w.role() == 2 ? 3 : 1));
        drop(l, b, new ItemStack(Items.GOLD_BLOCK, w.city() == Metro.TERMINUS ? 8 : 24));
        drop(l, b, new ItemStack(w.role() == 2 ? Items.NETHER_STAR : Items.DIAMOND_BLOCK, w.role() == 2 ? 2 : 6));
        Item sign = switch (w.id()) {
            case "end_mage" -> Items.ENDER_EYE;
            case "end_general" -> Items.ECHO_SHARD;
            case "end_king" -> Items.DRAGON_BREATH;
            case "hell_mage" -> Items.BLAZE_POWDER;
            case "hell_general" -> Items.HEAVY_CORE;
            case "hell_king" -> Items.TOTEM_OF_UNDYING;
            case "luck_king" -> Items.PAPER;
            default -> Items.AMETHYST_SHARD;
        };
        ItemStack s = new ItemStack(sign);
        s.set(DataComponents.CUSTOM_NAME, Component.literal("§6" + w.name() + "の証"));
        s.set(DataComponents.LORE, new ItemLore(List.of(Component.literal("§7" + w.city().title + "にて、これを倒した者に"), Component.literal("§8「" + w.word() + "」"))));
        s.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
        drop(l, b, s);
        if (Metro.at(l) != w.city()) {
            return;
        }
        MetroLaw law = MetroLaw.of(l);
        CompoundTag c = law.file(MetroLife.CITY);
        c.putLong("Down_" + w.id(), l.getGameTime() + REST);
        if (w.id().equals("end_king")) {
            c.putBoolean("KingFell", true);
        }
        law.setDirty();
        boolean king = w.role() == 2;
        for (ServerPlayer p : l.players()) {
            if (b.distanceToSqr(p) < 160 * 160) {
                CompoundTag f = law.file(p.getUUID());
                f.putInt("Beat_" + w.id(), f.getInt("Beat_" + w.id()) + 1);
                law.pardon(p.getUUID());
                title(p, "§6討伐　" + w.name(), king ? w.id().equals("end_king") ? "§7王権の加護が、兵たちから消えていく" : "§7玉座は空いた。それでも、街の灯は消えない" : "§7その名は、都に語り継がれる", 10, 80, 30);
            } else {
                p.displayClientMessage(Component.literal("§6《" + w.city().title + "》" + w.name() + "が倒れた"), false);
            }
        }
        l.playSound(null, b.blockPosition(), SoundEvents.BELL_RESONATE, SoundSource.HOSTILE, 4F, .6F);
        l.playSound(null, b.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.HOSTILE, 2F, 1F);
    }

    static void drop(ServerLevel l, MetroBoss b, ItemStack s) {
        ItemEntity i = new ItemEntity(l, b.getX(), b.getY() + 1, b.getZ(), s);
        i.setUnlimitedLifetime();
        i.setInvulnerable(true);
        l.addFreshEntity(i);
    }

    /** The king's armour comes back with the king. */
    static boolean kingFell(ServerLevel l) {
        CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY);
        return c.getBoolean("KingFell") && c.getLong("Down_end_king") > l.getGameTime();
    }
}
