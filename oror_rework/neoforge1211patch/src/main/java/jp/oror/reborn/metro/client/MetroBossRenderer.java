package jp.oror.reborn.metro.client;

import com.mojang.blaze3d.vertex.PoseStack;
import jp.oror.reborn.client.RigModel;
import jp.oror.reborn.metro.MetroBoss;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** (r118) The eight great ones drawn by their rigs (tools/mc/bosses118.py): their techniques move them as the gods' do. */
public final class MetroBossRenderer extends MobRenderer<MetroBoss, MetroBossRenderer.Rig> {
    static final class Rig extends RigModel<MetroBoss> {
        Rig(String key) {
            super(key, -1);
        }

        @Override
        public void setupAnim(MetroBoss e, float swing, float amount, float age, float yaw, float pitch) {
            this.animate(e, swing, amount, age, yaw, pitch, 0, 0F, 0, 0);
            jp.oror.reborn.waza.client.WazaClient.Play w = jp.oror.reborn.waza.client.WazaClient.playing(e.getId());
            if (w != null) {
                float time = e.level().getGameTime() - w.start() + age - (int) age;
                if (time >= 0 && time <= w.w().length()) {
                    jp.oror.reborn.show.WazaPoses.apply(this, w.w(), time, w.seed());
                    return;
                }
            }
            jp.oror.reborn.client.GodMotion.stand(this, this.key, e, age, amount);
        }
    }

    private MetroBossRenderer(EntityRendererProvider.Context c, String id) {
        super(c, new Rig(id), .7F);
        this.addLayer(new Glow(this));
    }

    @Override
    public ResourceLocation getTextureLocation(MetroBoss e) {
        return this.model.texture;
    }

    @Override
    protected void scale(MetroBoss e, PoseStack pose, float partial) {
        float s = e.getBbHeight() / Math.max(.01F, e.getScale()) * 16F / Math.max(1F, this.model.height);
        pose.scale(s, s, s);
    }

    private static final class Glow extends RenderLayer<MetroBoss, Rig> {
        Glow(RenderLayerParent<MetroBoss, Rig> p) {
            super(p);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource b, int light, MetroBoss e, float swing, float amount, float partial, float age, float yaw, float pitch) {
            Rig m = this.getParentModel();
            if (m.glowTexture != null) {
                m.renderGlow(pose, b.getBuffer(RenderType.eyes(m.glowTexture)), OverlayTexture.NO_OVERLAY);
            }
        }
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
    static final class Registry {
        private Registry() {
        }

        @SubscribeEvent
        public static void renderers(EntityRenderersEvent.RegisterRenderers e) {
            MetroBoss.TYPES.forEach((id, t) -> e.registerEntityRenderer(t, c -> new MetroBossRenderer(c, id)));
        }
    }
}
