package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/**
 * (r121) What one plays with one's own hands and feet. Boats on the track of ice, twice round, against three that the house sends (they grow faster with every win) and whoever else is there; and the hall of leaps, from stone to stone over the water against
 * the clock.
 */
final class MetroSport {
    static final int ICE = 100, WAIT = 300, LAPS = 2;
    private static final String[] RIVAL = {"北風のテル", "氷上のミオ", "最終コーナーのゴロウ"};
    private static final String[] WOOD = {"spruce", "cherry", "dark_oak"};
    private static final double[] PAYS = {3, 1.5, 1, 0, 0, 0, 0, 0};

    private static final class Racer {
        String name;
        UUID who;                                                       // null: one of the house's
        Entity boat, man;
        double at, pace;                                                // (the house's) how far along the line of gates, in gates
        int gate;                                                       // gates passed
        long done, astray;
        int slow, push;
        boolean tail, head, out;
    }

    private static final List<Racer> RUN = new ArrayList<>();
    private static long starts = -1, off = -1;
    private static int came;

    private MetroSport() {
    }

    // ---- the line of the ice

    private static int gates(int[] m) {
        return (m.length - 3) / 2;
    }

    /** That many gates along the way (and a part of one), on a smooth line. */
    static Vec3 on(int[] m, double t) {
        int n = gates(m), i = Math.floorMod((int) Math.floor(t), n);
        double f = t - Math.floor(t);
        double[] q = new double[2];
        for (int k = 0; k < 2; k++) {
            double a = m[3 + Math.floorMod(i - 1, n) * 2 + k], b = m[3 + i * 2 + k], c = m[3 + (i + 1) % n * 2 + k], d = m[3 + (i + 2) % n * 2 + k];
            q[k] = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f);
        }
        return new Vec3(q[0] + .5, m[0], q[1] + .5);
    }

    static void ice(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        CompoundTag f = MetroHouse.file(l, p.getUUID()), c = MetroHouse.city(l);
        boolean in = RUN.stream().anyMatch(r -> p.getUUID().equals(r.who));
        int tail = MetroDealer.bag(l, p.getUUID(), "Tail"), head = MetroDealer.bag(l, p.getUUID(), "Head");
        MetroWorks.chose(q, 11, new ItemStack(Items.OAK_BOAT), in ? "§7もう申し込んでいる" : off >= 0 ? "§7いま走っている" : "§a出走する（" + ICE + "枚）", "2周。店の舟3そうと、ほかの申込者が相手\n1着 3倍・2着 1.5倍・3着 1倍　賞金は一日8回まで\n勝つたびに、店の舟が少し速くなる（いま＋" + Math.min(10, f.getInt("IceRun")) * 3 + "％）", t -> {
            if (off < 0 && enter(t, l, false, false)) {
                t.closeContainer();
            }
        });
        MetroWorks.chose(q, 13, new ItemStack(Items.FEATHER, Math.clamp(tail, 1, 64)), tail > 0 ? "§b追い風札を使って出走" : "§7追い風札は持っていない", "2周目の初めに、強い追い風\n街のどこかにいる売人が売っている", t -> {
            if (off < 0 && MetroDealer.bag(l, t.getUUID(), "Tail") > 0 && enter(t, l, true, false)) {
                MetroDealer.bag(l, t.getUUID(), "Tail", -1);
                t.closeContainer();
            }
        });
        MetroWorks.chose(q, 15, new ItemStack(Items.PHANTOM_MEMBRANE, Math.clamp(head, 1, 64)), head > 0 ? "§d向かい風札を使って出走" : "§7向かい風札は持っていない", "2周目の半ば、先頭の舟に向かい風", t -> {
            if (off < 0 && MetroDealer.bag(l, t.getUUID(), "Head") > 0 && enter(t, l, false, true)) {
                MetroDealer.bag(l, t.getUUID(), "Head", -1);
                t.closeContainer();
            }
        });
        MetroWorks.chose(q, 22, new ItemStack(Items.CLOCK), "§eあなたの最速 " + seconds(f.getInt("IceBest")), "この都の記録 " + seconds(c.getInt("IceRec")) + (c.contains("IceRec") ? "（" + c.getString("IceWho") + "）" : ""), t -> {
        });
        MetroMenu.open(p, "氷上の舟", 3, q);
    }

    private static String seconds(int ticks) {
        return ticks == 0 ? "――" : String.format(Locale.ROOT, "%.2f秒", ticks / 20.0);
    }

    private static boolean enter(ServerPlayer p, ServerLevel l, boolean tail, boolean head) {
        if (RUN.stream().anyMatch(r -> p.getUUID().equals(r.who)) || RUN.size() > 4 || !MetroChips.stake(p, l, ICE)) {
            return false;
        }
        Racer r = new Racer();
        r.who = p.getUUID();
        r.name = p.getGameProfile().getName();
        r.tail = tail;
        r.head = head;
        RUN.add(r);
        if (starts < 0) {
            starts = l.getGameTime() + WAIT;
            MetroHouse.all(l, "§b《氷上の舟》§e" + r.name + "§f が申し込みました。§7" + WAIT / 20 + "秒後に発走――いまなら一緒に走れます");
        }
        MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_BELL.value(), 1F);
        return true;
    }

    /** (the pictures) He alone, at once. */
    static void now(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        over();
        if (enter(p, l, false, false)) {
            starts = l.getGameTime() + 60;
        }
    }

    private static void go(ServerLevel l, int[] m) {
        off = l.getGameTime();
        came = 0;
        RUN.removeIf(r -> MetroHouse.guest(l, r.who) == null && !MetroTaboo.trial);
        if (RUN.isEmpty()) {
            clear();
            return;
        }
        double hard = RUN.stream().mapToInt(r -> Math.min(10, MetroHouse.file(l, r.who).getInt("IceRun"))).max().orElse(0) * .03;
        for (int i = 0; i < 3; i++) {
            Racer r = new Racer();
            r.name = RIVAL[i];
            r.pace = (.083 + i * .004) * (1 + hard) * (.97 + l.getRandom().nextDouble() * .06);
            RUN.add(r);
        }
        for (int i = 0; i < RUN.size(); i++) {
            Racer r = RUN.get(i);
            Vec3 a = on(m, -.25 - i / 2 * .32), b = on(m, .2 - i / 2 * .32), d = b.subtract(a).normalize();
            Vec3 at = a.add(new Vec3(-d.z, 0, d.x).scale(i % 2 == 0 ? 1.6 : -1.6));
            float yaw = (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90;
            r.at = -.25 - i / 2 * .32;
            r.boat = MetroTaboo.show(l, "{id:\"minecraft:boat\",Type:\"" + (r.who != null ? "birch" : WOOD[i % 3]) + "\",Invulnerable:1b" + (r.who == null ? ",NoGravity:1b,CustomNameVisible:1b,CustomName:'\"" + r.name + "\"'" : "") + "}", at.x, at.y, at.z);
            r.boat.moveTo(at.x, at.y, at.z, yaw, 0);
            if (r.who == null) {
                r.man = MetroTaboo.show(l, "{id:\"minecraft:villager\",NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,VillagerData:{type:\"minecraft:snow\",profession:\"minecraft:fisherman\",level:2}}", at.x, at.y, at.z);
                r.man.startRiding(r.boat, true);
            } else {
                ServerPlayer p = MetroHouse.guest(l, r.who);
                if (p != null) {
                    p.stopRiding();
                    p.teleportTo(l, at.x, at.y, at.z, yaw, 0);
                    p.startRiding(r.boat, true);
                    MetroHouse.title(p, "§a発走！", "", 16);
                }
            }
        }
        Vec3 c = on(m, 0);
        MetroHouse.sound(l, c, SoundEvents.FIREWORK_ROCKET_LARGE_BLAST, 4F, 1F);
    }

    private static double far(Racer r) {
        return r.done > 0 ? 1000 - r.done / 1000.0 : r.who == null ? r.at : r.gate + r.at;
    }

    private static void skating(ServerLevel l, int[] m) {
        int n = gates(m);
        long t = l.getGameTime() - off;
        Racer lead = RUN.stream().filter(r -> !r.out).max(Comparator.comparingDouble(MetroSport::far)).orElse(null);
        for (Racer r : RUN) {
            if (r.out || r.done > 0 && r.who != null) {
                continue;
            }
            double round = (r.who == null ? r.at : r.gate) / (double) n;
            if (r.who == null) {
                Vec3 a = on(m, r.at), b = on(m, r.at + .5), c = on(m, r.at + 1.4), d = b.subtract(a).normalize(), e = c.subtract(b).normalize();
                double bend = Math.max(.62, 1 - (1 - d.dot(e)) * 1.5), start = Math.min(1, t / 50.0);
                r.at += r.pace * bend * start * (r.slow-- > 0 ? .55 : 1);
                float yaw = (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90;
                double side = (RUN.indexOf(r) % 3 - 1) * 1.5;
                r.boat.moveTo(a.x - d.z * side, a.y, a.z + d.x * side, yaw, 0);
                if (t % 4 == 0) {
                    l.sendParticles(ParticleTypes.SNOWFLAKE, a.x, a.y + .1, a.z, 2, .3, .05, .3, .01);
                }
            } else {
                ServerPlayer p = MetroHouse.guest(l, r.who);
                if (p == null && !MetroTaboo.trial || p != null && p.getVehicle() != r.boat && ++r.astray > 100) {
                    r.out = true;
                    MetroHouse.bar(p, "§7棄権した");
                    continue;
                }
                if (p == null) {
                    continue;
                }
                Vec3 g = on(m, r.gate + 1), at = p.position();
                double d = Math.hypot(g.x - at.x, g.z - at.z);
                for (int k = 2; k <= 3 && d >= 7.5; k++) {              // (at full speed two gates may lie between one look and the next)
                    Vec3 o = on(m, r.gate + k);
                    if (Math.hypot(o.x - at.x, o.z - at.z) < 7.5) {
                        r.gate += k - 1;
                        d = 0;
                    }
                }
                if (d < 7.5) {
                    r.gate++;
                    if (r.gate % n == 0 && r.gate < n * LAPS) {
                        MetroHouse.title(p, "§e最終周", "", 20);
                        MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_BELL.value(), 1.4F);
                        r.push = r.tail ? 50 : 0;
                    }
                    if (r.head && r.gate == n + n / 2 && lead != null && lead != r) {
                        lead.slow = 80;
                        MetroHouse.bar(p, "§d先頭の" + lead.name + "に、向かい風！");
                    }
                }
                r.at = Math.clamp(1 - d / 13, 0, .99);
                if (r.push > 0 && r.push-- % 3 == 0) {
                    Vec3 w = on(m, r.gate + 1).subtract(at).multiply(1, 0, 1).normalize().scale(.9);
                    r.boat.setDeltaMovement(r.boat.getDeltaMovement().scale(.6).add(w));
                    r.boat.hurtMarked = true;
                    MetroHouse.sparks(l, ParticleTypes.CLOUD, at, 3, .3, .02);
                }
                if (r.slow > 0 && r.slow-- % 10 == 0) {
                    r.boat.setDeltaMovement(r.boat.getDeltaMovement().scale(.35));
                    r.boat.hurtMarked = true;
                }
                if (t % 5 == 0) {
                    long place = 1 + RUN.stream().filter(o -> o != r && !o.out && far(o) > far(r)).count();
                    MetroHouse.bar(p, "§b" + (r.gate / n + 1) + "周目　§fいま §e§l" + place + "位§r　§7" + String.format(Locale.ROOT, "%.1f秒", t / 20.0));
                }
            }
            if ((r.who == null ? r.at >= n * LAPS : r.gate >= n * LAPS) && r.done == 0) {
                r.done = t;
                arrived(l, r, ++came);
            }
        }
        boolean all = RUN.stream().filter(r -> r.who != null).allMatch(r -> r.out || r.done > 0);
        if (all && t > 0 && RUN.stream().filter(r -> r.who != null).allMatch(r -> r.out || t - r.done > 60) || t > 3600 || t < 0) {
            clear();
        }
    }

    private static void arrived(ServerLevel l, Racer r, int place) {
        if (r.who == null) {
            return;
        }
        ServerPlayer p = MetroHouse.guest(l, r.who);
        CompoundTag f = MetroHouse.file(l, r.who), c = MetroHouse.city(l);
        boolean paid = place <= 3 && MetroHouse.daily(l, r.who, "Ice", 8);
        int won = paid ? (int) (ICE * PAYS[place - 1]) : 0;
        MetroChips.won(l, r.who, won);
        MetroAudit.note(l, r.who, "ICE", ICE, won, place + "着 " + seconds((int) r.done));
        f.putInt("IceRun", place == 1 ? f.getInt("IceRun") + 1 : Math.max(0, f.getInt("IceRun") - 1));
        boolean best = f.getInt("IceBest") == 0 || r.done < f.getInt("IceBest"), rec = !c.contains("IceRec") || r.done < c.getInt("IceRec");
        if (best) {
            f.putInt("IceBest", (int) r.done);
        }
        if (rec) {
            c.putInt("IceRec", (int) r.done);
            c.putString("IceWho", r.name);
        }
        MetroHouse.kept(l);
        MetroHouse.title(p, place == 1 ? "§6§l1着！" : "§f" + place + "着", "§e" + (won > 0 ? "+" + won + "枚　" : "") + "§7" + seconds((int) r.done) + (rec ? "　§d都の新記録！" : best ? "　§a自己最速" : ""), 60);
        MetroHouse.sound(p, place == 1 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, 1F);
        if (p != null && place == 1) {
            MetroPlay.points(p, l, 3);
        }
        MetroHouse.all(l, "§b《氷上の舟》§e" + r.name + "§f " + place + "着 " + seconds((int) r.done));
    }

    private static void clear() {
        for (Racer r : RUN) {
            if (r.man != null) {
                r.man.discard();
            }
            if (r.boat != null) {
                r.boat.ejectPassengers();
                r.boat.discard();
            }
        }
        RUN.clear();
        starts = off = -1;
    }

    // ---- the hall of leaps

    private static final class Leap {
        long since;
        int stake, stop;
        Vec3 was;
    }

    private static final Map<UUID, Leap> LEAPS = new LinkedHashMap<>();
    private static final int[] PAR = {500, 700, 1000, 2400};
    private static final double[] GIVES = {3, 2, 1.2};

    private static Vec3 place(int[] m, int i) {
        return new Vec3(m[1 + i * 3] + .5, m[2 + i * 3], m[3 + i * 3] + .5);
    }

    private static Vec3 stop(MetroPlan plan, int i) {
        return i == 0 ? place(plan.mark("leaps_start"), 0) : place(plan.mark("leaps_stops"), i - 1);
    }

    static void leap(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        CompoundTag f = MetroHouse.file(l, p.getUUID()), c = MetroHouse.city(l);
        for (int i = 0; i < 3; i++) {
            int n = new int[] {50, 200, 500}[i];
            MetroWorks.chose(q, 10 + i * 2, new ItemStack(Items.RABBIT_FOOT, i + 1), "§e" + n + "枚で跳ぶ", PAR[0] / 20 + "秒以内 3倍・" + PAR[1] / 20 + "秒以内 2倍・" + PAR[2] / 20 + "秒以内 1.2倍\n水に落ちたら、直前の緑の足場から\n賞金は一日6回まで。体にかかった効果は、始める前に消える", t -> {
                if (!LEAPS.containsKey(t.getUUID()) && MetroChips.stake(t, l, n)) {
                    begin(t, l, n);
                }
            });
        }
        MetroWorks.chose(q, 16, new ItemStack(Items.CLOCK), "§eあなたの最速 " + seconds(f.getInt("LeapBest")), "この都の記録 " + seconds(c.getInt("LeapRec")) + (c.contains("LeapRec") ? "（" + c.getString("LeapWho") + "）" : "") + "\n賭けずに練習するのは、いつでも自由", t -> {
        });
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, "跳び渡りの館", 3, q);
    }

    private static void begin(ServerPlayer p, ServerLevel l, int n) {
        Leap a = new Leap();
        a.stake = n;
        a.since = l.getGameTime() + 60;
        MetroPlan plan = MetroHouse.plan(l);
        LEAPS.put(p.getUUID(), a);
        p.closeContainer();
        p.stopRiding();
        p.removeAllEffects();
        Vec3 s = stop(plan, 0);
        MetroHouse h = MetroHouse.of(plan, "leaps_desk", 0, 1, 35);
        p.teleportTo(l, s.x, s.y, s.z, h.north(), 10);
        a.was = s;
    }

    private static void leaping(ServerLevel l, MetroPlan plan) {
        long now = l.getGameTime();
        int[] e = plan.mark("leaps_end"), s = plan.mark("leaps_start");
        LEAPS.entrySet().removeIf(x -> {
            ServerPlayer p = MetroHouse.guest(l, x.getKey());
            Leap a = x.getValue();
            if (p == null) {
                return true;
            }
            long t = now - a.since;
            Vec3 at = p.position();
            if (t < 0) {
                Vec3 b = stop(plan, 0);
                if (at.distanceToSqr(b) > 2.5) {
                    p.teleportTo(l, b.x, b.y, b.z, java.util.Set.of(), p.getYRot(), p.getXRot());
                }
                if (-t % 20 == 0) {
                    MetroHouse.title(p, "§e" + -t / 20, "", 12);
                    MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_HAT.value(), 1F);
                }
                a.was = b;
                return false;
            }
            if (t == 0) {
                MetroHouse.title(p, "§a跳べ！", "", 12);
                MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_BELL.value(), 1.5F);
            }
            boolean wings = p.isFallFlying() || p.getAbilities().flying || at.subtract(a.was).horizontalDistanceSqr() > 36;
            a.was = at;
            if (wings || t > PAR[3] || at.distanceToSqr(place(e, 0)) > 120 * 120) {
                MetroAudit.note(l, x.getKey(), "LEAP", a.stake, 0, wings ? "失格" : "時間切れ");
                MetroHouse.title(p, wings ? "§c失格" : "§7時間切れ", wings ? "§7自分の足だけで跳ぶこと" : "", 40);
                return true;
            }
            if (at.y < s[2] - 1.9) {                                    // in the water
                Vec3 b = stop(plan, a.stop);
                p.teleportTo(l, b.x, b.y, b.z, java.util.Set.of(), p.getYRot(), p.getXRot());
                p.setDeltaMovement(0, 0, 0);
                p.hurtMarked = true;
                p.fallDistance = 0;
                a.was = b;
                MetroHouse.sound(p, SoundEvents.PLAYER_SPLASH, 1F);
                return false;
            }
            if (a.stop < 2 && at.distanceToSqr(stop(plan, a.stop + 1)) < 4) {
                a.stop++;
                MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_CHIME.value(), 1F + a.stop * .2F);
            }
            if (a.stop == 2 && at.distanceToSqr(place(e, 0)) < 3) {
                landed(l, p, a, (int) t);
                return true;
            }
            if (t % 5 == 0) {
                MetroHouse.bar(p, String.format(Locale.ROOT, "§e%.1f秒　§7足場 %d/2", t / 20.0, a.stop));
            }
            return false;
        });
    }

    private static void landed(ServerLevel l, ServerPlayer p, Leap a, int t) {
        UUID id = p.getUUID();
        int k = t <= PAR[0] ? 0 : t <= PAR[1] ? 1 : t <= PAR[2] ? 2 : 3, won = k < 3 && MetroHouse.daily(l, id, "Leap", 6) ? (int) (a.stake * GIVES[k]) : 0;
        MetroChips.won(l, id, won);
        MetroAudit.note(l, id, "LEAP", a.stake, won, seconds(t));
        CompoundTag f = MetroHouse.file(l, id), c = MetroHouse.city(l);
        boolean best = f.getInt("LeapBest") == 0 || t < f.getInt("LeapBest"), rec = !c.contains("LeapRec") || t < c.getInt("LeapRec");
        if (best) {
            f.putInt("LeapBest", t);
        }
        if (rec) {
            c.putInt("LeapRec", t);
            c.putString("LeapWho", p.getGameProfile().getName());
            MetroHouse.all(l, "§6《跳び渡り》§e" + p.getGameProfile().getName() + "§f が新記録 " + seconds(t));
        }
        MetroHouse.kept(l);
        MetroHouse.title(p, "§6§l踏破！", "§e" + (won > 0 ? "+" + won + "枚　" : "") + "§7" + seconds(t) + (rec ? "　§d都の新記録！" : best ? "　§a自己最速" : ""), 50);
        MetroHouse.sound(p, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, 1F);
        MetroHouse.sparks(l, ParticleTypes.TOTEM_OF_UNDYING, p.position().add(0, 1, 0), 60, .6, .3);
        MetroPlay.points(p, l, won > 0 ? 3 : 1);
        int[] d = MetroHouse.plan(l).mark("leaps_desk");
        p.teleportTo(l, d[1] + .5, d[2], d[3] + .5, java.util.Set.of(), p.getYRot(), 0);
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        if (!LEAPS.isEmpty()) {
            leaping(l, plan);
        }
        if (starts < 0) {
            return;
        }
        int[] m = plan.mark("ice");
        long now = l.getGameTime();
        if (off >= 0) {
            skating(l, m);
        } else if (now >= starts || starts - now > WAIT) {
            go(l, m);
        } else if ((starts - now) % 20 == 0) {
            for (Racer r : RUN) {
                ServerPlayer p = MetroHouse.guest(l, r.who);
                MetroHouse.bar(p, "§b発走まで " + (starts - now) / 20 + "秒　§7申し込み " + RUN.size() + "人");
                if (starts - now <= 60) {
                    MetroHouse.sound(p, SoundEvents.NOTE_BLOCK_HAT.value(), 1F);
                }
            }
        }
    }

    /** What he is at, for his board; null nothing. */
    static String doing(UUID id) {
        return LEAPS.containsKey(id) ? "跳び渡り" : RUN.stream().anyMatch(r -> id.equals(r.who)) ? "氷上の舟" : null;
    }

    static void over() {
        clear();
        LEAPS.clear();
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        int[] m = plan.mark("ice");
        int n = gates(m), wet = 0;
        double way = 0;
        for (double t = 0; t < n; t += .25) {                           // the whole line lies on ice, with room to both sides
            Vec3 a = on(m, t), b = on(m, t + .25);
            way += a.distanceTo(b);
            BlockPos q = BlockPos.containing(a).below();
            if (l.isLoaded(q) && !l.getBlockState(q).is(net.minecraft.tags.BlockTags.ICE)) {
                wet++;
            }
        }
        if (wet > 0 || way < 500) {
            bad.add("the track of ice: " + wet + " places off the ice, " + (int) way + " long");
        }
        over();
        UUID id = p.getUUID();
        int had = MetroChips.has(l, id);
        ice(p, l);
        MetroMenu.last.get(0).does().accept(p);
        if (RUN.size() != 1 || starts < 0) {
            bad.add("nobody is entered: " + RUN.size());
            return bad;
        }
        go(l, m);
        long real = off;
        int boats = (int) RUN.stream().filter(r -> r.boat != null && !r.boat.isRemoved()).count(), ends = 0;
        List<Entity> all = new ArrayList<>();
        RUN.forEach(r -> {
            all.add(r.boat);
            if (r.man != null) {
                all.add(r.man);
            }
        });
        List<Racer> house = RUN.stream().filter(r -> r.who == null).toList();
        for (int i = 1; i < 3000 && ends < 3; i++) {
            off = real - i;
            skating(l, m);
            ends = (int) house.stream().filter(r -> r.done > 0).count();
        }
        long first = house.stream().mapToLong(r -> r.done).min().orElse(0), last = house.stream().mapToLong(r -> r.done).max().orElse(0);
        org.slf4j.LoggerFactory.getLogger("OROR Metro").info("METRO-ICE {\"long\":{},\"gates\":{},\"first\":{},\"last\":{}}", (int) way, n, first / 20.0, last / 20.0);
        if (boats != 4 || ends != 3 || first < 700 || last > 2400) {
            bad.add("the boats: " + boats + ", home " + ends + " in " + first + " to " + last);
        }
        clear();
        if (all.stream().anyMatch(e -> !e.isRemoved())) {
            bad.add("boats are left on the ice");
        }
        for (int i = 0; i < 4; i++) {
            Vec3 a = i < 3 ? stop(plan, i) : place(plan.mark("leaps_end"), 0);
            BlockPos q = BlockPos.containing(a);
            if (l.getBlockState(q.below()).isAir() || !l.getBlockState(q).getCollisionShape(l, q).isEmpty()) {
                bad.add("the leaps, place " + i + ": " + l.getBlockState(q) + " on " + l.getBlockState(q.below()));
            }
        }
        Leap a = new Leap();
        a.stake = 200;
        MetroHouse.file(l, id).remove("LeapDay");
        had = MetroChips.has(l, id);
        landed(l, p, a, 600);
        if (MetroChips.has(l, id) != had + 400) {
            bad.add("the leaps pay " + (MetroChips.has(l, id) - had) + " for 200 in 30 seconds");
        }
        LEAPS.clear();
        return bad;
    }
}
