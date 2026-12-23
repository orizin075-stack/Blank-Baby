package jp.oror.reborn.people.client;

import java.util.List;
import jp.oror.reborn.people.PeopleNet;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.neoforge.network.PacketDistributor;

/** (r113) The talk on the screen: the one spoken to on the left, what they say, what may be asked on the right, by the wheel if it is much. */
public final class TalkScreen extends Screen {
    private static final int ROW = 27;
    private PeopleNet.Talk talk;
    private int age;
    private double scroll;
    private boolean told;

    private TalkScreen(PeopleNet.Talk t) {
        super(Component.literal(t.name()));
        this.talk = t;
    }

    public static void show(PeopleNet.Talk t) {
        Minecraft mc = Minecraft.getInstance();
        if (t.title().isEmpty() && t.name().isEmpty()) {
            if (mc.screen instanceof TalkScreen s) {
                s.told = true;
                mc.setScreen(null);
            }
            return;
        }
        if (mc.screen instanceof TalkScreen s) {
            boolean same = s.talk.line().equals(t.line());
            s.talk = t;
            s.scroll = 0;
            if (!same) {
                s.age = 0;
            }
        } else if (mc.screen == null) {
            mc.setScreen(new TalkScreen(t));
        }
    }

    @Override
    public void tick() {
        this.age++;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        if (!this.told) {
            this.told = true;
            PacketDistributor.sendToServer(new PeopleNet.Choose(this.talk.serial(), -1));
        }
        super.removed();
    }

    // ------------------------------------------------------------------------------------- where all is
    private int left() {
        return Math.max(8, this.width / 2 - 210);
    }

    private int right() {
        return Math.min(this.width - 8, this.width / 2 + 210);
    }

    private int split() {
        return this.left() + Math.min(130, (this.right() - this.left()) * 34 / 100);
    }

    private int top() {
        return Math.max(12, this.height / 2 - 112);
    }

    private int bottom() {
        return Math.min(this.height - 12, this.height / 2 + 112);
    }

    private int listTop() {
        return this.top() + 70;
    }

    private int most() {
        return Math.max(0, this.talk.choices().size() * ROW - (this.bottom() - 8 - this.listTop()));
    }

    private int over(double mx, double my) {
        if (mx < this.split() + 8 || mx > this.right() - 8 || my < this.listTop() || my > this.bottom() - 8) {
            return -1;
        }
        int i = (int) ((my - this.listTop() + this.scroll) / ROW);
        return i >= 0 && i < this.talk.choices().size() && (my - this.listTop() + this.scroll) % ROW < ROW - 3 ? i : -1;
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double dx, double dy) {
        this.scroll = Mth.clamp(this.scroll - dy * ROW, 0, this.most());
        return true;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        int i = this.over(mx, my);
        if (button == 0 && i >= 0 && this.talk.choices().get(i).on()) {
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1F));
            PacketDistributor.sendToServer(new PeopleNet.Choose(this.talk.serial(), i));
            return true;
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (this.minecraft != null && this.minecraft.options.keyInventory.matches(key, scan)) {
            this.onClose();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    // ------------------------------------------------------------------------------------- drawn
    @Override
    public void renderBackground(GuiGraphics g, int mx, int my, float partial) {
        g.fillGradient(0, 0, this.width, this.height, 0x50000000, 0xA0000000);
        int l = this.left(), r = this.right(), t = this.top(), b = this.bottom(), s = this.split();
        g.fill(l, t, r, b, 0xE0181420);
        g.fill(l, t, s, b, 0x60403050);
        g.fill(l, t, r, t + 1, 0xFFD8B060);
        g.fill(l, b - 1, r, b, 0xFFD8B060);
        g.fill(l, t, l + 1, b, 0xFFD8B060);
        g.fill(r - 1, t, r, b, 0xFFD8B060);
        g.fill(s, t + 6, s + 1, b - 6, 0x80D8B060);
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float partial) {
        super.render(g, mx, my, partial);
        int l = this.left(), r = this.right(), t = this.top(), b = this.bottom(), s = this.split();
        Entity who = this.minecraft == null || this.minecraft.level == null ? null : this.minecraft.level.getEntity(this.talk.who());
        if (who instanceof LivingEntity e) {
            int size = (int) Math.min((b - t - 50) / Math.max(1F, e.getBbHeight()) * 0.86F, (s - l) * 0.62F);
            InventoryScreen.renderEntityInInventoryFollowsMouse(g, l + 4, t + 8, s - 4, b - 34, size, 0.0625F, mx, my, e);
        }
        g.drawCenteredString(this.font, this.talk.title(), (l + s) / 2, b - 28, 0xD8B060);
        g.drawCenteredString(this.font, this.talk.name(), (l + s) / 2, b - 16, 0xFFFFFF);
        // what they say, letter by letter
        String said = this.talk.line();
        int n = Math.min(said.length(), (int) ((this.age + partial) * 1.6F));
        List<FormattedCharSequence> rows = this.font.split(Component.literal(said.substring(0, n)), r - s - 22);
        for (int i = 0; i < Math.min(5, rows.size()); i++) {
            g.drawString(this.font, rows.get(i), s + 12, t + 12 + i * 11, 0xF0E8DC, false);
        }
        int over = this.over(mx, my);
        g.enableScissor(s + 4, this.listTop() - 1, r - 4, b - 7);
        for (int i = 0; i < this.talk.choices().size(); i++) {
            PeopleNet.Choice c = this.talk.choices().get(i);
            int y = (int) (this.listTop() + i * ROW - this.scroll);
            if (y < this.listTop() - ROW || y > b) {
                continue;
            }
            boolean on = c.on();
            g.fill(s + 8, y, r - 10, y + ROW - 3, !on ? 0x30FFFFFF : i == over ? 0x90D8B060 : 0x50604878);
            g.fill(s + 8, y, s + 10, y + ROW - 3, on ? 0xFFD8B060 : 0x60808080);
            g.drawString(this.font, this.font.plainSubstrByWidth(c.label(), r - s - 30), s + 15, y + 3, on ? 0xFFFFFF : 0x909090, false);
            g.drawString(this.font, this.font.plainSubstrByWidth(c.hint(), r - s - 30), s + 15, y + 13, on ? 0xB8B0C8 : 0x707070, false);
        }
        g.disableScissor();
        int most = this.most();
        if (most > 0) {
            int h = b - 8 - this.listTop(), bar = Math.max(12, h * h / (h + most)), y = this.listTop() + (int) ((h - bar) * this.scroll / most);
            g.fill(r - 7, this.listTop(), r - 5, b - 8, 0x40FFFFFF);
            g.fill(r - 7, y, r - 5, y + bar, 0xFFD8B060);
        }
        if (over >= 0 && this.font.width(this.talk.choices().get(over).hint()) > r - s - 30) {
            g.renderTooltip(this.font, this.font.split(Component.literal(this.talk.choices().get(over).hint()), 220), mx, my);
        }
    }
}
