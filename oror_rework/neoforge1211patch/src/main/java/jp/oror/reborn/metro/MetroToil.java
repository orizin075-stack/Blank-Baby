package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.AttachFace;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

/**
 * (r121) The screw works: where one who has lost everything earns the first chips back. A needle runs to and fro over the bench; the lever is drawn when it stands on the green. Who works well has the foreman's trust; and behind the iron door at
 * the back the balls of the great machine are cast.
 */
final class MetroToil {
    private static final int WIDE = 21, TRUST = 40, BUNDLE = 12;

    private static final class Shift {
        BlockPos at;
        long since;
        int mark, run, made, paid;
    }

    private static final Map<UUID, Shift> AT = new HashMap<>();
    /** Iron doors that somebody has opened, and when they fall shut. */
    private static final Map<BlockPos, Long> OPEN = new HashMap<>();
    private static final Map<UUID, Long> CAST = new HashMap<>();

    private MetroToil() {
    }

    static MetroHouse house(MetroPlan plan) {
        return MetroHouse.of(plan, "screws_desk", 0, 1, 9);
    }

    /** The lever of a bench (told by what it stands on, so that the client knows it too). */
    static boolean bench(net.minecraft.world.level.Level l, BlockPos at, BlockState s) {
        return s.is(Blocks.LEVER) && s.getValue(BlockStateProperties.ATTACH_FACE) == AttachFace.FLOOR && l.getBlockState(at.below()).is(Blocks.POLISHED_BLACKSTONE);
    }

    /** The lever of the current under the great machine. */
    static boolean mains(net.minecraft.world.level.Level l, BlockPos at, BlockState s) {
        return s.is(Blocks.LEVER) && s.getValue(BlockStateProperties.ATTACH_FACE) == AttachFace.WALL && l.getBlockState(at.relative(s.getValue(BlockStateProperties.HORIZONTAL_FACING).getOpposite())).is(Blocks.IRON_BLOCK);
    }

    /** The beam of the pins, beside it: a button of stone on iron. */
    static boolean beam(net.minecraft.world.level.Level l, BlockPos at, BlockState s) {
        return s.is(Blocks.STONE_BUTTON) && s.getValue(BlockStateProperties.ATTACH_FACE) == AttachFace.WALL && l.getBlockState(at.relative(s.getValue(BlockStateProperties.HORIZONTAL_FACING).getOpposite())).is(Blocks.IRON_BLOCK);
    }

    static int needle(long t, int run) {
        double v = .55 + Math.min(12, run) * .045, q = t * v % (2 * (WIDE - 1));
        return (int) Math.round(q < WIDE ? q : 2 * (WIDE - 1) - q);
    }

    static void pull(ServerPlayer p, ServerLevel l, BlockPos at) {
        long now = l.getGameTime();
        Shift s = AT.get(p.getUUID());
        if (s == null || !s.at.equals(at)) {
            if (AT.values().stream().anyMatch(q -> q.at.equals(at))) {
                MetroHouse.bar(p, "§7この台では、ほかの人が働いています");
                return;
            }
            s = new Shift();
            s.at = at.immutable();
            AT.put(p.getUUID(), s);
            s.since = now;
            s.mark = 4 + l.getRandom().nextInt(WIDE - 8);
            MetroHouse.title(p, "§6ねじ作り", "§7針が緑に来たら、レバーを引く", 30);
            return;
        }
        if (now - s.since < 4) {
            return;
        }
        int off = Math.abs(needle(now - s.since, s.run) - s.mark), pay = off <= 1 ? 3 : off <= 3 ? 1 : 0;
        Vec3 c = Vec3.atCenterOf(at);
        if (pay > 0) {
            s.run = pay == 3 ? s.run + 1 : Math.max(0, s.run - 2);
            pay += pay == 3 && s.run % 10 == 0 ? 20 : 0;
            CompoundTag f = MetroHouse.file(l, p.getUUID());
            f.putInt("Screws", f.getInt("Screws") + (off <= 1 ? 1 : 0));
            f.putInt("Trust", f.getInt("Trust") + (off <= 1 ? 1 : 0));
            MetroChips.add(l, p.getUUID(), pay);
            MetroCard.did(l, p.getUUID(), "toil", off <= 1 ? 1 : 0);
            s.made++;
            s.paid += pay;
            MetroHouse.sparks(l, off <= 1 ? ParticleTypes.WAX_ON : ParticleTypes.CRIT, c, off <= 1 ? 10 : 4, .2, .1);
            MetroHouse.sound(l, c, off <= 1 ? SoundEvents.SMITHING_TABLE_USE : SoundEvents.GRINDSTONE_USE, .7F, off <= 1 ? 1.4F : 1F);
        } else {
            s.run = 0;
            MetroHouse.sparks(l, ParticleTypes.LARGE_SMOKE, c, 5, .15, .01);
            MetroHouse.sound(l, c, SoundEvents.ITEM_BREAK, .8F, .8F);
        }
        MetroHouse.bar(p, pay == 0 ? "§c折れた……" : off <= 1 ? "§a良品！ §e+" + pay + "枚　§7続けて" + s.run + "本" : "§f並 §e+" + pay + "枚");
        s.since = now + 6;
        s.mark = 3 + l.getRandom().nextInt(WIDE - 6);
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        long now = l.getGameTime();
        if (!AT.isEmpty() && now % 2 == 0) {
            AT.entrySet().removeIf(e -> {
                ServerPlayer p = MetroHouse.guest(l, e.getKey());
                Shift s = e.getValue();
                if (p == null || p.distanceToSqr(Vec3.atCenterOf(s.at)) > 30 || now - s.since > 240) {
                    MetroHouse.bar(p, "§7お疲れさま。今日の手間賃 §e" + s.paid + "枚§7（" + s.made + "本）");
                    return true;
                }
                if (now >= s.since) {
                    int at = needle(now - s.since, s.run);
                    StringBuilder b = new StringBuilder();
                    for (int i = 0; i < WIDE; i++) {
                        int off = Math.abs(i - s.mark);
                        b.append(i == at ? "§f┃" : (off <= 1 ? "§a" : off <= 3 ? "§e" : "§8") + "│");
                    }
                    MetroHouse.bar(p, b.toString());
                }
                return false;
            });
        }
        if (!OPEN.isEmpty()) {
            OPEN.entrySet().removeIf(e -> {
                if (e.getValue() > now) {
                    return false;
                }
                swing(l, e.getKey(), false);
                return true;
            });
        }
        if (!CAST.isEmpty() && now % 10 == 0) {
            CAST.entrySet().removeIf(e -> {
                ServerPlayer p = MetroHouse.guest(l, e.getKey());
                MetroHouse h = house(plan);
                Vec3 c = h.out(0, 2.5, -20);
                if (p == null || p.position().distanceToSqr(c) > 90) {
                    MetroHouse.bar(p, "§7手を離した。型は、もとのまま");
                    return true;
                }
                long left = e.getValue() - now;
                MetroHouse.sparks(l, ParticleTypes.LAVA, c, 3, .3, 0);
                MetroHouse.sound(l, c, SoundEvents.ANVIL_USE, .5F, 1.6F);
                MetroHouse.bar(p, "§6型を書き換えている…… " + (left / 20 + 1));
                if (left > 0) {
                    return false;
                }
                MetroMire.done(l, "Small");
                MetroDealer.bag(l, p.getUUID(), "Mould", -1);
                MetroHouse.say(p, "§6玉の型を、髪の毛ひとすじだけ細く書き換えた。§f――明日からの玉は、これで鋳られる");
                MetroHouse.sound(l, c, SoundEvents.SMITHING_TABLE_USE, 1F, .7F);
                if (l.getRandom().nextInt(4) == 0) {
                    MetroDealer.noise(p, l);
                }
                return true;
            });
        }
    }

    private static void swing(ServerLevel l, BlockPos at, boolean open) {
        BlockState s = l.getBlockState(at);
        if (s.getBlock() instanceof DoorBlock d && s.getValue(DoorBlock.OPEN) != open) {
            d.setOpen(null, l, s, at, open);
        }
    }

    /** An iron door of the city: the two that lead to secrets open to him who has the key, or comes from within. */
    static boolean door(ServerPlayer p, ServerLevel l, MetroPlan plan, BlockPos at) {
        MetroHouse m = MetroMire.house(plan), s = house(plan);
        boolean mire = m != null && at.distManhattan(m.block(-23, 1, -1)) <= 1, works = s != null && at.distManhattan(s.block(10, 1, -15)) <= 1;
        if (!mire && !works) {
            return false;
        }
        Vec3 q = (mire ? m : s).in(p.position());
        boolean within = q.z < (mire ? -1 : -15), may = within || p.isCreative() || (mire ? MetroDealer.bag(l, p.getUUID(), "Key") > 0 : MetroHouse.file(l, p.getUUID()).getInt("Trust") >= TRUST);
        BlockPos foot = l.getBlockState(at.below()).is(Blocks.IRON_DOOR) ? at.below() : at.immutable();
        if (!may) {
            MetroHouse.bar(p, mire ? "§7鍵がかかっている。§8（関係者以外立入禁止）" : "§7鍵がかかっている。§f職長「腕の確かな者しか入れねえ」§8（良品 " + MetroHouse.file(l, p.getUUID()).getInt("Trust") + "/" + TRUST + "本）");
            MetroHouse.sound(p, SoundEvents.CHAIN_HIT, .8F);
            return true;
        }
        swing(l, foot, true);
        OPEN.put(foot, l.getGameTime() + 60);
        return true;
    }

    static void desk(ServerPlayer p, ServerLevel l) {
        CompoundTag f = MetroHouse.file(l, p.getUUID());
        int n = f.getInt("Screws"), thin = MetroDealer.bag(l, p.getUUID(), "Thin");
        List<MetroMenu.Choice> q = new ArrayList<>();
        MetroWorks.chose(q, 11, new ItemStack(Items.LEVER), "§e仕事のしかた", "台のレバーを引くと始まる。針が§a緑§7のときに引けば良品\n良品 3枚・並 1枚。良品が10本続くたびに +20枚\n手を止めるか、台を離れると終わり。何度でも働ける", t -> {
        });
        MetroWorks.chose(q, 13, new ItemStack(Items.IRON_NUGGET, Math.clamp(n, 1, 64)), "§f手もとの良品 " + n + "本", "職長の信用 " + f.getInt("Trust") + "/" + TRUST + (f.getInt("Trust") >= TRUST ? "\n§a奥の鋳場に入ってよいと言われている" : ""), t -> {
        });
        MetroWorks.chose(q, 15, new ItemStack(Items.LIGHTNING_ROD), n >= BUNDLE ? "§e細いねじを作ってもらう" : "§7細いねじ（良品" + BUNDLE + "本いる）", "良品" + BUNDLE + "本を、髪の毛ほど細く削り直す\nいま " + thin + "包み\n§8「こんな細いもの、何に使うんだい」", t -> {
            CompoundTag g = MetroHouse.file(l, t.getUUID());
            if (g.getInt("Screws") >= BUNDLE) {
                g.putInt("Screws", g.getInt("Screws") - BUNDLE);
                MetroDealer.bag(l, t.getUUID(), "Thin", 1);
                MetroHouse.sound(t, SoundEvents.GRINDSTONE_USE, 1.5F);
                desk(t, l);
            }
        });
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, "ねじ工場", 3, q);
    }

    /** At the press behind the iron door. */
    static void press(ServerPlayer p, ServerLevel l) {
        if (MetroMire.has(l, "Small")) {
            MetroHouse.bar(p, "§7型は、もう書き換えられている");
        } else if (MetroDealer.bag(l, p.getUUID(), "Mould") <= 0) {
            MetroHouse.say(p, "§f玉の型だ。大きさは、差し込まれた型紙のとおりに決まる。§8（別の型紙があれば……）");
        } else if (CAST.putIfAbsent(p.getUUID(), l.getGameTime() + 160) == null) {
            MetroHouse.sound(p, SoundEvents.PISTON_EXTEND, .7F);
        }
    }

    static void over() {
        AT.clear();
        OPEN.clear();
        CAST.clear();
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        int[] b = plan.mark("screws_bench");
        for (int i = 1; b != null && i < b.length; i += 3) {
            BlockPos at = new BlockPos(b[i], b[i + 1], b[i + 2]);
            if (!bench(l, at, l.getBlockState(at))) {
                bad.add("no bench at " + at.toShortString() + ": " + l.getBlockState(at));
            }
        }
        BlockPos at = new BlockPos(b[1], b[2], b[3]);
        UUID id = p.getUUID();
        p.setPos(at.getX() + .5, at.getY() - 1, at.getZ() + 2);
        int had = MetroChips.has(l, id), made = MetroHouse.file(l, id).getInt("Screws");
        pull(p, l, at);
        Shift s = AT.get(id);
        long real = l.getGameTime();
        int good = 0;
        for (int i = 0; i < 12; i++) {
            int t = 4;
            while (Math.abs(needle(t, s.run) - s.mark) > 0 && t < 200) {
                t++;
            }
            s.since = real - t;
            pull(p, l, at);
            good++;
        }
        int now = MetroChips.has(l, id);
        if (now != had + good * 3 + 20 || MetroHouse.file(l, id).getInt("Screws") != made + good || s.run != good) {
            bad.add("the bench: " + good + " screws, chips " + had + " -> " + now + ", run " + s.run);
        }
        AT.clear();
        MetroHouse h = house(plan);
        BlockPos door = h.block(10, 1, -15);
        MetroHouse.file(l, id).putInt("Trust", 0);
        p.setPos(h.out(10, 1, -12).x, h.y() + 1, h.out(10, 1, -12).z);
        door(p, l, plan, door);
        boolean shut = !l.getBlockState(door).is(Blocks.IRON_DOOR) || l.getBlockState(door).getValue(DoorBlock.OPEN);
        MetroHouse.file(l, id).putInt("Trust", TRUST);
        door(p, l, plan, door);
        if (shut || !l.getBlockState(door).getValue(DoorBlock.OPEN)) {
            bad.add("the iron door: " + shut + ", " + l.getBlockState(door));
        }
        swing(l, door, false);
        OPEN.clear();
        return bad;
    }
}
