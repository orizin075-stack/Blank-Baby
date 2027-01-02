package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.atomic.AtomicInteger;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.level.ChunkDataEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r121) A city built anew is built anew for everybody: a piece of it that was laid down by an older plan, and lies in somebody's world already, would stand there for ever, with the new houses' doors and desks marked where none are. Each piece bears the number of the plan
 * it was laid by; when one of an older plan is called for it is laid again. What somebody kept there in a chest is not lost: the city's cashiers have it.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroRenew {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Metro");
    static final String STAMP = "OrorCityBuilt";
    /** Things taken out of such chests, on their way into the city's book (pieces are read beside the world's own thread). */
    private static final ConcurrentLinkedQueue<CompoundTag> FOUND = new ConcurrentLinkedQueue<>();
    public static final AtomicInteger RENEWED = new AtomicInteger();

    private MetroRenew() {
    }

    private static int built(Level l) {
        return l instanceof ServerLevel s && s.getChunkSource().getGenerator() instanceof MetroGenerator g ? g.plan().mark("built", 0) : 0;
    }

    @SubscribeEvent
    public static void saved(ChunkDataEvent.Save e) {
        if (e.getLevel() instanceof ServerLevel l && Metro.at(l) != null) {
            e.getData().putInt(STAMP, built(l));
        }
    }

    /** Is that piece, as it was written, of an older city than this? What is in its chests goes to the cashiers. */
    public static boolean old(ServerLevel l, CompoundTag t) {
        if (Metro.at(l) == null || t.getInt(STAMP) >= built(l)) {
            return false;
        }
        ListTag all = t.getList("block_entities", Tag.TAG_COMPOUND);
        for (int i = 0; i < all.size(); i++) {
            ListTag in = all.getCompound(i).getList("Items", Tag.TAG_COMPOUND);
            for (int k = 0; k < in.size(); k++) {
                FOUND.add(in.getCompound(k).copy());
            }
        }
        if (RENEWED.incrementAndGet() % 200 == 1) {
            LOG.info("METRO-RENEW {} pieces of {} laid anew, {} things kept", RENEWED, Metro.at(l).id, FOUND.size());
        }
        return true;
    }

    static void tick(ServerLevel l) {
        if (FOUND.isEmpty()) {
            return;
        }
        CompoundTag c = MetroHouse.city(l);
        ListTag kept = c.getList("Kept", Tag.TAG_COMPOUND);
        for (CompoundTag t = FOUND.poll(); t != null; t = FOUND.poll()) {
            kept.add(t);
        }
        c.put("Kept", kept);
        MetroHouse.kept(l);
    }

    static int kept(ServerLevel l) {
        return MetroHouse.city(l).getList("Kept", Tag.TAG_COMPOUND).size();
    }

    /** All of it back into his hands. */
    static void back(ServerPlayer p, ServerLevel l) {
        List<ItemStack> all = new ArrayList<>();
        ListTag kept = MetroHouse.city(l).getList("Kept", Tag.TAG_COMPOUND);
        for (int i = 0; i < kept.size(); i++) {
            ItemStack.parse(l.registryAccess(), kept.getCompound(i)).ifPresent(all::add);
        }
        MetroHouse.city(l).remove("Kept");
        MetroHouse.kept(l);
        all.forEach(s -> MetroWorks.give(p, s));
        MetroHouse.say(p, "§f改装の前に街の箱に入っていた品、" + all.size() + "点をお返ししました");
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, ServerLevel other) {
        List<String> bad = new ArrayList<>();
        CompoundTag t = new CompoundTag(), b = new CompoundTag();
        ListTag in = new ListTag(), of = new ListTag();
        CompoundTag s = (CompoundTag) new ItemStack(net.minecraft.world.item.Items.DIAMOND, 7).save(l.registryAccess());
        s.putByte("Slot", (byte) 3);
        in.add(s);
        b.put("Items", in);
        of.add(b);
        t.put("block_entities", of);
        int now = built(l);
        boolean old = old(l, t), same = old(other, t);
        t.putInt(STAMP, now);
        boolean again = old(l, t);
        tick(l);
        int n = kept(l);
        p.getInventory().clearContent();
        back(p, l);
        if (now < 121 || !old || same || again || n < 1 || p.getInventory().countItem(net.minecraft.world.item.Items.DIAMOND) != 7 || kept(l) != 0) {
            bad.add("a piece of the old city: built " + now + ", old " + old + ", elsewhere " + same + ", again " + again + ", kept " + n + ", back " + p.getInventory().countItem(net.minecraft.world.item.Items.DIAMOND));
        }
        p.getInventory().clearContent();
        return bad;
    }
}
