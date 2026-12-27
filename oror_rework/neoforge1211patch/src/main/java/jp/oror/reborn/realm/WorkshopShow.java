package jp.oror.reborn.realm;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.HopperBlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/** (r116) /oror workshop show 和: the workshop of that country where one stands, five of its people in it, and what they need in its chest. They work until the world is closed; it is no village's. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class WorkshopShow {
    private record Shown(ServerLevel l, Realm r) {
    }

    private static final List<Shown> SHOWN = new ArrayList<>();

    private WorkshopShow() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("workshop").then(Commands.literal("show").requires(s -> s.hasPermission(2))
            .then(Commands.argument("country", StringArgumentType.greedyString()).suggests((c, b) -> {
                CastleRaise.NAMES.keySet().forEach(b::suggest);
                return b.buildFuture();
            }).executes(c -> show(c.getSource(), StringArgumentType.getString(c, "country").trim()))))));
    }

    private static int show(CommandSourceStack s, String name) {
        String style = CastleRaise.NAMES.getOrDefault(name.replace("の国", ""), name);
        ServerLevel l = s.getLevel();
        BlockPos at = BlockPos.containing(s.getPosition());
        Realm r = new Realm(UUID.randomUUID(), style.startsWith("dark"), at);
        r.style = style;
        r.store = 5000;
        r.head = 12;
        Plan p = CastleRaise.NAMES.containsValue(style) && Workshop.present() ? Plan.of(l, r, "workshop") : null;
        if (p == null) {
            s.sendFailure(Component.literal(Workshop.present() ? "国の名前は " + String.join("・", CastleRaise.NAMES.keySet()) + " です" : "Createが入っていません"));
            return 0;
        }
        Lot lot = new Lot();
        lot.plan = "workshop";
        lot.x = at.getX();
        lot.y = at.getY();
        lot.z = at.getZ();
        lot.w = p.w;
        lot.h = p.h;
        lot.d = p.d;
        lot.done = true;
        for (Plan.Part q : p.parts) {
            BlockPos b = p.at(q, 0, lot.x, lot.y, lot.z);
            l.setBlock(b, q.state(), 18);
            BlockEntity be = q.be() == null ? null : l.getBlockEntity(b);
            if (be != null) {
                be.loadWithComponents(q.be(), l.registryAccess());
                be.setChanged();
            }
        }
        r.lots.add(lot);
        stock(l, r);
        for (int i = 0; i < 5; i++) {
            Mob m = r.dark ? EntityType.VINDICATOR.create(l) : EntityType.VILLAGER.create(l);
            m.moveTo(lot.x + p.w * .5 - 4 + 2 * i, lot.y + 1, lot.z + p.d + 1.5, 180, 0);
            m.setPersistenceRequired();
            m.getPersistentData().putUUID(Realms.KEY, r.id);
            l.addFreshEntity(m);
        }
        SHOWN.add(new Shown(l, r));
        s.sendSuccess(() -> Component.literal("機械工房を建てました。昼のあいだ、村人が働きます"), false);
        return 1;
    }

    /** In the first of its chests, what the machines take. */
    static void stock(ServerLevel l, Realm r) {
        List<RandomizableContainerBlockEntity> chests = Keeper.chests(l, r);
        if (!chests.isEmpty()) {
            for (ItemStack st : List.of(new ItemStack(Items.WHEAT, 32), new ItemStack(Items.IRON_INGOT, 24), new ItemStack(Items.ANDESITE, 16), new ItemStack(Items.IRON_NUGGET, 16), new ItemStack(Items.SPRUCE_LOG, 8), new ItemStack(Items.BEEF, 16))) {
                HopperBlockEntity.addItem(null, chests.get(0), st, null);
            }
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        for (Shown s : SHOWN) {
            if (!s.l.isPositionEntityTicking(s.r.center)) {
                continue;
            }
            s.r.shop.climb();
            if (s.l.getGameTime() % 5 == 0) {
                s.r.shop.tick(s.l, s.r, s.l.getGameTime());
            }
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        SHOWN.clear();
    }
}
