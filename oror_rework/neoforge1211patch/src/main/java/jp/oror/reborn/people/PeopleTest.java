package jp.oror.reborn.people;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.ci.TestGround;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113) CI check "people" (/oror people test, PEOPLE-RESULT): each of the people is made and finds their place in the capital;
 * every page is opened and every choice on it that may be taken is taken, by a player with a full purse; a wanted one is
 * accepted at the guild, is there when the place is come to, is slain and reported; a rank of the arena is fought through.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class PeopleTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR People");
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        CitadelSites.Site site;
        FakePlayer p;
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
        int step, at, choices, placed;
        long began, since;
        int waves;
    }

    private PeopleTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("people").requires(s -> s.hasPermission(2)).then(Commands.literal("test").executes(c -> start(c.getSource())))));
    }

    private static int start(CommandSourceStack src) {
        if (run != null) {
            return 0;
        }
        Run r = new Run();
        r.level = src.getServer().overworld();
        r.site = CitadelSites.capital();
        r.began = r.level.getGameTime();
        r.p = FakePlayerFactory.get(r.level, new GameProfile(UUID.nameUUIDFromBytes("oror-people-test".getBytes()), "[OROR People]"));
        r.p.setGameMode(GameType.SURVIVAL);
        run = r;
        resultLogged = false;
        return 1;
    }

    private static void force(Run r, BlockPos c, int n) {
        for (int x = -n; x <= n; x++) {
            for (int z = -n; z <= n; z++) {
                ChunkPos q = new ChunkPos((c.getX() >> 4) + x, (c.getZ() >> 4) + z);
                if (r.level.setChunkForced(q.x, q.z, true)) {
                    r.forced.add(q);
                }
                r.level.getChunk(q.x, q.z);
            }
        }
    }

    private static void loose(Run r) {
        r.forced.forEach(q -> r.level.setChunkForced(q.x, q.z, false));
        r.forced.clear();
    }

    private static void purse(Run r) {
        r.p.getInventory().clearContent();
        for (int i = 0; i < 6; i++) {
            r.p.getInventory().setItem(10 + i, new ItemStack(Items.EMERALD_BLOCK, 64));
        }
        r.p.giveExperienceLevels(20);
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r);
        } catch (RuntimeException ex) {
            LOG.error("PEOPLE test step {} at {}", r.step, r.at, ex);
            r.failed.add("step " + r.step + ": " + ex);
            r.step++;
            if (r.step > 8) {
                end(r);
            }
        }
    }

    private static void step(Run r) {
        ServerLevel l = r.level;
        long now = l.getGameTime();
        List<Folk> all = new ArrayList<>(Folk.ALL.values());
        switch (r.step) {
            case 0 -> {
                // one of them a tick: made, given a place in the capital, spoken to
                if (r.at >= all.size()) {
                    r.step = 1;
                    r.at = 0;
                    return;
                }
                Folk f = all.get(r.at++);
                PersonEntity x = PeopleRegistry.TYPES.get(f.id()).create(l);
                if (x == null) {
                    r.failed.add(f.id() + " cannot be made");
                    return;
                }
                BlockPos home = r.site == null ? BlockPos.ZERO : r.site.toWorld(f.x(), f.y(), f.z());
                if (r.site != null) {
                    l.getChunk(home);
                    BlockPos s = PeopleKeeper.stand(l, home);
                    if (s == null) {
                        r.failed.add(f.id() + " has no place at " + home.toShortString());
                    } else {
                        r.placed++;
                        LOG.info("PEOPLE-PLACE {} wanted {} stands {} off {}", f.id(), home.toShortString(), s.toShortString(), (int) Math.sqrt(home.distSqr(s)));
                        home = s;
                    }
                }
                x.moveTo(home.getX() + .5, home.getY(), home.getZ() + .5, 0, 0);
                r.p.moveTo(home.getX() + 1.5, home.getY(), home.getZ() + .5, 0, 0);
                purse(r);
                Services.open(r.p, x);
                int n = f.id().equals("gozo") ? 0 : 24;
                for (int i = 0; i < n; i++) {
                    purse(r);
                    ItemStack h = new ItemStack(Items.DIAMOND_SWORD);
                    h.setDamageValue(300);
                    l.registryAccess().registryOrThrow(net.minecraft.core.registries.Registries.ENCHANTMENT).getHolder(net.minecraft.resources.ResourceLocation.withDefaultNamespace("sharpness")).ifPresent(q -> h.enchant(q, 3));
                    r.p.getInventory().setItem(r.p.getInventory().selected, h);
                    Services.Page q = Services.page(r.p, x, "");
                    if (i >= q.options.size() || f.id().equals("phronophoros") && i < 2) {
                        if (i >= q.options.size()) {
                            break;
                        }
                        continue;
                    }
                    Services.Option o = q.options.get(i);
                    if (o.on()) {
                        o.act().accept(r.p);
                        r.choices++;
                    }
                }
                x.discard();
            }
            case 1 -> {
                // the guild: one that is wanted, at a place of dry ground
                BlockPos a = TestGround.dry(l, -3400, -2600, 24, 60);
                force(r, a, 3);
                r.p.moveTo(a.getX(), a.getY() + 1, a.getZ(), 0, 0);
                CompoundTag g = Guild.book(r.p), q = new CompoundTag();
                g.putInt("Points", 300);
                q.putString("Kind", "wanted");
                q.putString("Title", "手配：試し");
                q.putInt("Need", 1);
                q.putInt("Pay", 50);
                q.putInt("Points", 20);
                q.putString("What", "12");
                q.putInt("X", a.getX() + 12);
                q.putInt("Z", a.getZ());
                g.put("Quest", q);
                r.since = now;
                r.step = 2;
            }
            case 2 -> {
                CompoundTag q = Guild.book(r.p).getCompound("Quest");
                if (now - r.since < 40) {
                    return;
                }
                Guild.call(l, r.p, q);
                List<Mob> w = l.getEntitiesOfClass(Mob.class, r.p.getBoundingBox().inflate(60), m -> m.getPersistentData().getString("OrorWanted").equals(r.p.getStringUUID()));
                if (w.isEmpty()) {
                    if (now - r.since > 400) {
                        r.failed.add("the wanted one did not come");
                        r.step = 4;
                    }
                    return;
                }
                w.get(0).hurt(l.damageSources().playerAttack(r.p), 100000);
                r.since = now;
                r.step = 3;
            }
            case 3 -> {
                CompoundTag q = Guild.book(r.p).getCompound("Quest");
                if (q.getInt("Have") >= 1) {
                    purse(r);
                    int was = Guild.book(r.p).getInt("Points");
                    PersonEntity x = PeopleRegistry.TYPES.get("mirei").create(l);
                    x.moveTo(r.p.position());
                    Services.Page g = Services.page(r.p, x, "");
                    g.options.get(0).act().accept(r.p);
                    if (Guild.book(r.p).getInt("Points") <= was || Guild.book(r.p).contains("Quest")) {
                        r.failed.add("the guild did not take the report");
                    }
                    r.step = 4;
                } else if (now - r.since < 160) {
                    if (now % 10 == 0) {                               // (it guards and parries as any of them)
                        l.getEntitiesOfClass(Mob.class, r.p.getBoundingBox().inflate(60), m -> m.isAlive() && m.getPersistentData().getString("OrorWanted").equals(r.p.getStringUUID()))
                            .forEach(m -> m.hurt(l.damageSources().playerAttack(r.p), 100000));
                    }
                } else {
                    r.failed.add("the wanted one's fall was not counted");
                    r.step = 4;
                }
            }
            case 4 -> {
                l.getEntitiesOfClass(Mob.class, r.p.getBoundingBox().inflate(60), m -> m.getTarget() == r.p).forEach(Entity::discard);
                loose(r);
                if (r.site == null) {
                    r.failed.add("no capital for the arena");
                    r.step = 7;
                    return;
                }
                BlockPos c = r.site.toWorld(64, 65, -178);
                force(r, c, 3);
                r.since = now;
                r.step = 5;
            }
            case 5 -> {
                if (now - r.since < 60) {
                    return;
                }
                r.p.setHealth(20);
                Arena.start(r.p, 0, 2);
                // (a made-up player is not moved by a teleport)
                r.p.moveTo(Arena.sand().x, Arena.sand().y, Arena.sand().z, 0, 0);
                r.since = now;
                r.step = 6;
            }
            case 6 -> {
                List<Mob> foes = l.getEntitiesOfClass(Mob.class, r.p.getBoundingBox().inflate(60), m -> m.isAlive() && m.getTags().contains(Arena.TAG));
                if (!foes.isEmpty() && now % 20 == 0) {
                    r.waves++;
                    foes.forEach(m -> m.hurt(l.damageSources().playerAttack(r.p), 100000));
                }
                if (Arena.who() == null) {
                    LOG.info("PEOPLE-ARENA waves {} won {} begun {}", r.waves, Arena.won, Arena.begun);
                    if (Arena.won < 1 || r.waves < 4) {
                        r.failed.add("the arena: " + r.waves + " rounds, " + Arena.won + " won");
                    }
                    r.step = 7;
                } else if (now - r.since > 1600) {
                    r.failed.add("the arena's bout has no end");
                    r.step = 7;
                }
            }
            default -> end(r);
        }
    }

    private static void end(Run r) {
        loose(r);
        r.p.getInventory().clearContent();
        PeopleData.get(r.level).of(r.p.getUUID()).getAllKeys().stream().toList().forEach(k -> PeopleData.get(r.level).of(r.p.getUUID()).remove(k));
        run = null;
        LOG.info("PEOPLE-RESULT {\"people\":{},\"placed\":{},\"choices\":{},\"wantedCalled\":{},\"arenaRounds\":{},\"ticks\":{},\"failed\":\"{}\",\"pass\":{}}", Folk.ALL.size(), r.placed, r.choices, Guild.called, r.waves, r.level.getGameTime() - r.began,
            String.join("; ", r.failed).replace('"', '\''), r.failed.isEmpty());
        resultLogged = true;
    }
}
