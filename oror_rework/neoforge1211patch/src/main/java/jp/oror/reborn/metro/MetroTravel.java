package jp.oror.reborn.metro;

import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.monster.piglin.PiglinAi;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** (r118) To the great cities and back: who stands on a door's light for two seconds is taken there, and by the round before a city's gate he comes back to where he left; and what a city says to one who walks in it. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroTravel {
    private static final String FROM = "OrorMetroFrom";
    /** How many tenths of a second somebody has stood on a light; the quarter he was last told of; the last firm ground under him. */
    private static final Map<UUID, Integer> STOOD = new HashMap<>();
    private static final Map<UUID, String> TOLD = new HashMap<>();
    private static final Map<UUID, BlockPos> FIRM = new HashMap<>();

    private MetroTravel() {
    }

    @SubscribeEvent
    public static void tick(PlayerTickEvent.Post e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || p.tickCount % 4 != 0 || p.isSpectator()) {
            return;
        }
        Metro here = Metro.at(p.level());
        if (here != null) {
            inside(p, p.serverLevel(), here);
        } else if (p.tickCount % 8 == 0) {
            door(p, p.serverLevel());
        }
    }

    @SubscribeEvent
    public static void gone(PlayerEvent.PlayerLoggedOutEvent e) {
        STOOD.remove(e.getEntity().getUUID());
        TOLD.remove(e.getEntity().getUUID());
        FIRM.remove(e.getEntity().getUUID());
    }

    // ------------------------------------------------------------------------------------------------- the doors outside
    private static void door(ServerPlayer p, ServerLevel l) {
        Metro m = l.dimension() == Level.NETHER ? Metro.PURGATORY : l.dimension() == Level.END ? Metro.TERMINUS : l.dimension() == Level.OVERWORLD ? Metro.JACKPOT : null;
        MetroGate.Piece g = m == null ? null : gate(l, p.blockPosition(), m);
        if (g == null) {
            STOOD.remove(p.getUUID());
            return;
        }
        if (TOLD.put(p.getUUID(), "door") == null) {
            p.displayClientMessage(Component.literal("§6" + m.title + "への" + (m == Metro.JACKPOT ? "駅" : "関門") + "　§7光の上に2秒立つと、都へ着きます"), true);
        }
        if (Math.abs(p.getX() - g.x - .5) > 2 || Math.abs(p.getZ() - g.z - .5) > 2 || Math.abs(p.getY() - g.y - 1) > 2) {
            STOOD.remove(p.getUUID());
            return;
        }
        if (stand(p, l, 5)) {
            m.send(p);
        }
    }

    /** The door that stands about that place; null: none. */
    static MetroGate.Piece gate(ServerLevel l, BlockPos at, Metro m) {
        Structure s = l.registryAccess().registryOrThrow(Registries.STRUCTURE).get(MetroGate.key(m));
        if (s == null || !l.hasChunkAt(at)) {
            return null;
        }
        StructureStart st = l.structureManager().getStructureAt(at, s);
        return st.isValid() && st.getPieces().get(0) instanceof MetroGate.Piece g ? g : null;
    }

    /** Has he stood there long enough? Tells him so meanwhile, by light and by sound. */
    private static boolean stand(ServerPlayer p, ServerLevel l, int steps) {
        int n = STOOD.merge(p.getUUID(), 1, Integer::sum);
        ParticleOptions mote = ParticleTypes.END_ROD;
        for (int i = 0; i < 8; i++) {
            double a = i * Math.PI / 4 + n * .3;
            l.sendParticles(mote, p.getX() + Math.cos(a) * 1.6, p.getY() + .2 + n * .3, p.getZ() + Math.sin(a) * 1.6, 1, 0, 0, 0, 0);
        }
        l.playSound(null, p.blockPosition(), SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.PLAYERS, .7F, .7F + n * .15F);
        if (n < steps) {
            return false;
        }
        STOOD.remove(p.getUUID());
        return true;
    }

    // ------------------------------------------------------------------------------------------------- there
    /** Before he goes: where he comes from, and what the city asks of him. */
    static void leaving(ServerPlayer p, Metro to) {
        if (Metro.at(p.level()) == null) {
            CompoundTag t = new CompoundTag();
            t.putString("In", p.level().dimension().location().toString());
            t.putLong("At", p.blockPosition().asLong());
            p.getPersistentData().put(FROM, t);
        }
        if (to == Metro.PURGATORY && !PiglinAi.isWearingGold(p) && !p.isCreative()) {      // SG-P56: gold is lent to him who has none
            ItemStack s = new ItemStack(Items.GOLDEN_BOOTS);
            s.set(DataComponents.CUSTOM_NAME, Component.literal("貸与の金靴"));
            if (!p.getInventory().add(s)) {
                p.drop(s, false);
            }
            p.sendSystemMessage(Component.literal("§6黄金門の係：§f「金を身につけていないと、街の者が身構えます。これをお貸ししましょう」§7（金の防具を1つ以上着けてください）"));
        }
    }

    private static void inside(ServerPlayer p, ServerLevel l, Metro m) {
        if (!(l.getChunkSource().getGenerator() instanceof MetroGenerator g)) {
            return;
        }
        MetroPlan plan = g.plan();
        int x = p.getBlockX(), z = p.getBlockZ();
        // the way back
        int[] out = plan.mark("leave");
        if (out != null && Math.abs(x - out[0]) <= 2 && Math.abs(z - out[2]) <= 2 && Math.abs(p.getY() - out[1]) < 4) {
            p.displayClientMessage(Component.literal("§7元の世界へ戻ります……"), true);
            if (stand(p, l, 10)) {
                back(p);
            }
            return;
        }
        STOOD.remove(p.getUUID());
        if (out != null && p.tickCount % 12 == 0 && p.distanceToSqr(out[0] + .5, out[1], out[2] + .5) < 1600) {
            for (int i = 0; i < 6; i++) {
                double a = i * Math.PI / 3 + p.tickCount * .02;
                l.sendParticles(p, ParticleTypes.END_ROD, true, out[0] + .5 + Math.cos(a) * 2.4, out[1] + .3 + p.getRandom().nextDouble() * 2, out[2] + .5 + Math.sin(a) * 2.4, 1, 0, 0, 0, 0);
            }
        }
        // what this quarter is called
        if (p.tickCount % 20 == 0) {
            String q = plan.quarter(x, z);
            if (!q.isEmpty() && !q.equals(TOLD.put(p.getUUID(), q))) {
                p.displayClientMessage(Component.literal("§e― " + q + " ―"), true);
            }
        }
        rescue(p, l, m, plan);
    }

    /** SG-E: over the void nobody is lost: the rising wind slows a fall, and who has fallen past the island is set back on the last firm ground. */
    private static void rescue(ServerPlayer p, ServerLevel l, Metro m, MetroPlan plan) {
        if (m != Metro.TERMINUS || p.isCreative()) {
            return;
        }
        if (p.onGround() && plan.kind(p.getBlockX(), p.getBlockZ()) != 2) {
            FIRM.put(p.getUUID(), p.blockPosition());
        }
        if (p.fallDistance > 9 && !p.isFallFlying() && !p.hasEffect(MobEffects.SLOW_FALLING)) {
            p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 80, 0, false, false));
            l.sendParticles(ParticleTypes.CLOUD, p.getX(), p.getY() - 1, p.getZ(), 12, .6, .2, .6, .08);
            l.playSound(null, p.blockPosition(), SoundEvents.ELYTRA_FLYING, SoundSource.PLAYERS, .25F, 1.6F);
        }
        if (p.getY() < plan.mark("below", Integer.MIN_VALUE) + 6 || p.getY() < 60 && plan.kind(p.getBlockX(), p.getBlockZ()) != 1 && p.fallDistance > 3 && FIRM.containsKey(p.getUUID()) && FIRM.get(p.getUUID()).getY() - p.getY() > 60) {
            BlockPos at = FIRM.getOrDefault(p.getUUID(), new BlockPos(m.x, 97, m.z));
            p.fallDistance = 0;
            p.teleportTo(l, at.getX() + .5, at.getY() + .2, at.getZ() + .5, Set.of(), p.getYRot(), p.getXRot());
            l.playSound(null, at, SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 1F, .8F);
            p.displayClientMessage(Component.literal("§d救助の上昇流に受け止められた"), true);
        }
    }

    static void back(ServerPlayer p) {
        CompoundTag t = p.getPersistentData().getCompound(FROM);
        ServerLevel to = p.server.overworld();
        BlockPos at = to.getSharedSpawnPos();
        if (t.contains("In")) {
            ServerLevel w = p.server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(t.getString("In"))));
            if (w != null) {
                to = w;
                at = BlockPos.of(t.getLong("At"));
            }
        }
        p.teleportTo(to, at.getX() + .5, at.getY() + .1, at.getZ() + .5, Set.of(), p.getYRot(), p.getXRot());
        p.setPortalCooldown();
    }

    /** What stands before one's eyes on arriving. */
    static void greet(ServerPlayer p, Metro m) {
        TOLD.remove(p.getUUID());
        p.connection.send(new ClientboundSetTitlesAnimationPacket(12, 70, 24));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(switch (m) {
            case PURGATORY -> "§6黄金をまとう者を、この国は歓迎する";
            case TERMINUS -> "§d目を合わせすぎぬこと。それが、ここの礼";
            default -> "§e今夜も、塔は眠らない";
        })));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(m.title)));
    }
}
