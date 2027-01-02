package jp.oror.reborn.metro;

import java.util.List;
import java.util.function.Consumer;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemLore;

/** (r118) What a counter of the great cities lays before one: a chest's window in which every thing is a word to choose; nothing can be taken out of it or put in. */
final class MetroMenu extends ChestMenu {
    /** What lies in that place, and what comes of choosing it. */
    record Choice(int slot, ItemStack icon, Consumer<ServerPlayer> does) {
    }

    private final Choice[] at;
    private String title = "";
    /** (the checks) What was last laid before anybody. */
    static List<Choice> last = List.of();
    /** With which hand it was chosen: 0 the left button, 1 the right one. */
    static int button;

    private MetroMenu(int id, Inventory inv, int rows, List<Choice> choices) {
        super(rows == 3 ? MenuType.GENERIC_9x3 : rows == 4 ? MenuType.GENERIC_9x4 : MenuType.GENERIC_9x6, id, inv, new SimpleContainer(rows * 9), rows);
        this.at = new Choice[rows * 9];
        for (Choice c : choices) {
            this.at[c.slot] = c;
            this.getContainer().setItem(c.slot, c.icon);
        }
    }

    static void open(ServerPlayer p, String title, int rows, List<Choice> choices) {
        if (MetroTaboo.trial) {
            last = choices;
            return;
        }
        p.openMenu(new SimpleMenuProvider((id, inv, q) -> new MetroMenu(id, inv, rows, choices), Component.literal(title)));
    }

    boolean titled(String s) {
        return this.title.equals(s);
    }

    /** The same window laid anew, where it still stands open under that name; else another. */
    static void redo(ServerPlayer p, String title, int rows, List<Choice> choices) {
        if (!MetroTaboo.trial && p.containerMenu instanceof MetroMenu m && m.at.length == rows * 9 && m.title.equals(title)) {
            java.util.Arrays.fill(m.at, null);
            for (int i = 0; i < m.at.length; i++) {
                m.getContainer().setItem(i, ItemStack.EMPTY);
            }
            for (Choice c : choices) {
                m.at[c.slot] = c;
                m.getContainer().setItem(c.slot, c.icon);
            }
            m.broadcastChanges();
            return;
        }
        open(p, title, rows, choices);
        if (p.containerMenu instanceof MetroMenu m) {
            m.title = title;
        }
    }

    static ItemStack icon(ItemStack s, String name, String... says) {
        s = s.copy();
        s.set(DataComponents.CUSTOM_NAME, Component.literal("§r§f" + name));
        s.set(DataComponents.LORE, new ItemLore(java.util.Arrays.stream(says).filter(q -> !q.isEmpty()).map(q -> (Component) Component.literal("§r§7" + q)).toList()));
        s.set(DataComponents.HIDE_ADDITIONAL_TOOLTIP, net.minecraft.util.Unit.INSTANCE);
        return s;
    }

    @Override
    public void clicked(int slot, int button, ClickType type, Player player) {
        if (slot >= 0 && slot < this.at.length && this.at[slot] != null && player instanceof ServerPlayer p && (type == ClickType.PICKUP || type == ClickType.QUICK_MOVE)) {
            MetroMenu.button = button;
            this.at[slot].does.accept(p);
        }
        this.sendAllDataToRemote();
    }

    @Override
    public ItemStack quickMoveStack(Player p, int slot) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean stillValid(Player p) {
        return p.isAlive();
    }
}
