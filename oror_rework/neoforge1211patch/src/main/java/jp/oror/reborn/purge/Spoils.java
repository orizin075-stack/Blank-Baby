package jp.oror.reborn.purge;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.RealmBridge;
import jp.oror.reborn.king.KingCourt;
import jp.oror.reborn.king.RebelPact;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemContainerContents;

/** (r113, the user: "襲撃者側のプレイヤーは地獄を見る その代わり勝てば莫大な利益を得れる") What a purge leaves to those who come out of it on top. */
final class Spoils {
    private Spoils() {
    }

    /** The army's war chest, a shulker box full: more boxes and richer ones for the greater places, and one for each general who fell. */
    static List<ItemStack> chest(ServerLevel l, int tier, int generals) {
        List<ItemStack> boxes = new ArrayList<>();
        RandomSource r = l.random;
        int n = new int[] {1, 1, 2, 4}[tier];
        for (int b = 0; b < n; b++) {
            List<ItemStack> in = new ArrayList<>();
            add(in, new ItemStack(Items.EMERALD_BLOCK, 64), 1 + tier);
            add(in, new ItemStack(Items.GOLD_BLOCK, 32 + r.nextInt(33)), tier);
            add(in, new ItemStack(Items.IRON_BLOCK, 64), tier);
            add(in, new ItemStack(Items.DIAMOND_BLOCK, 4 + 4 * tier + r.nextInt(5)), 1);
            add(in, new ItemStack(Items.NETHERITE_INGOT, 2 + 2 * tier), 1);
            add(in, new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 1 + tier), 1);
            add(in, new ItemStack(Items.GOLDEN_APPLE, 16), 1);
            add(in, new ItemStack(Items.TOTEM_OF_UNDYING), tier);
            add(in, new ItemStack(Items.EXPERIENCE_BOTTLE, 64), tier);
            add(in, new ItemStack(Items.GUNPOWDER, 64), 1);
            for (int i = 0; i < 1 + tier; i++) {
                add(in, RealmBridge.gun(l, Math.min(4, 1 + tier)), 1);
            }
            boxes.add(box(Items.YELLOW_SHULKER_BOX.getDefaultInstance(), "王国の軍資金" + (n > 1 ? "（" + (b + 1) + "／" + n + "）" : ""), in));
        }
        for (int g = 0; g < generals; g++) {
            List<ItemStack> in = new ArrayList<>();
            add(in, new ItemStack(Items.NETHERITE_BLOCK), 1);
            add(in, new ItemStack(Items.DIAMOND_BLOCK, 16), 1);
            add(in, new ItemStack(Items.EMERALD_BLOCK, 64), 2);
            add(in, new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 4), 1);
            add(in, new ItemStack(Items.NETHER_STAR), 1);
            boxes.add(box(Items.RED_SHULKER_BOX.getDefaultInstance(), "将軍の遺した軍旗箱", in));
        }
        return boxes;
    }

    private static void add(List<ItemStack> in, ItemStack s, int times) {
        for (int i = 0; i < times && in.size() < 27 && !s.isEmpty(); i++) {
            in.add(s.copy());
        }
    }

    private static ItemStack box(ItemStack box, String name, List<ItemStack> in) {
        box.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(in));
        box.set(DataComponents.CUSTOM_NAME, Component.literal(name).withStyle(s -> s.withColor(ChatFormatting.GOLD).withItalic(false)));
        return box;
    }

    static void give(ServerPlayer p, ItemStack s) {
        if (!p.getInventory().add(s)) {
            p.drop(s, false);
        }
    }

    /** One who stood with the raiders and held. */
    static int rebel(ServerLevel l, ServerPlayer p, int tier, int generals) {
        List<ItemStack> all = chest(l, tier, generals);
        all.forEach(s -> give(p, s));
        p.giveExperiencePoints(1500 * tier + 1000 * generals);
        RebelPact.addFavour(p, 20 * tier + 10 * generals);
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 12000, 1));
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 12000, 0));
        p.sendSystemMessage(Component.literal("【大戦果】王国の軍資金をすべて奪い取った！（箱" + all.size() + "個、叛逆者の信用 +" + (20 * tier + 10 * generals) + "）").withStyle(ChatFormatting.GOLD));
        l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 0.8F);
        return all.size();
    }

    /** One who marched with the kingdom. */
    static void loyal(ServerLevel l, ServerPlayer p, int tier, boolean asked) {
        give(p, new ItemStack(Items.EMERALD_BLOCK, 8 * tier + (asked ? 8 : 0)));
        give(p, new ItemStack(Items.GOLDEN_APPLE, 2 * tier));
        give(p, new ItemStack(Items.DIAMOND, 3 * tier));
        p.giveExperiencePoints(300 * tier);
        p.addEffect(new MobEffectInstance(MobEffects.HERO_OF_THE_VILLAGE, 48000, tier));
        KingCourt.favour(p, 5 * tier);
        p.sendSystemMessage(Component.literal("【凱旋】" + (asked ? "あなたの標が、王国を勝利に導いた。" : "王国と共に戦った。") + "褒美と、村の英雄の称号が贈られた").withStyle(ChatFormatting.GREEN));
    }
}
