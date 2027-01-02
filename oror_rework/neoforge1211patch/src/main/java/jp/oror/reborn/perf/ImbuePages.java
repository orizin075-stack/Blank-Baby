package jp.oror.reborn.perf;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.item.Item;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ") Any scroll may be laid into any weapon; but the recipe book (JEI) was given a page for each of the pack's weapons with every spell at every level on it, eight hundred thousand made-up things
 * that lay in the memory (four hundred megabytes) and were all made again at every joining of a world. One weapon keeps the whole list, so that every scroll still leads to the page; the others show eight spells as an example.
 */
public final class ImbuePages {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Perf");
    private static final int SHOWN = 8;
    private static Item whole;

    private ImbuePages() {
    }

    public static synchronized List<?> few(Item weapon, List<?> all) {
        if (whole == null) {
            whole = weapon;
            LOG.info("IMBUE-PAGES {} keeps the whole list of {} spells, every other weapon shows {}", weapon, all.size(), SHOWN);
        }
        if (weapon == whole || all.size() <= SHOWN) {
            return all;
        }
        List<Object> few = new ArrayList<>(SHOWN);
        int from = Math.floorMod(Item.getId(weapon) * 7, all.size());   // (not the same eight on every page)
        for (int i = 0; i < SHOWN; i++) {
            few.add(all.get((from + i * all.size() / SHOWN) % all.size()));
        }
        return few;
    }
}
