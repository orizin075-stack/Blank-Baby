package jp.oror.reborn.people.client;

import com.mojang.blaze3d.vertex.PoseStack;
import jp.oror.reborn.client.RigModel;
import jp.oror.reborn.people.PeopleRegistry;
import jp.oror.reborn.people.PersonEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** (r113) The people drawn by their rigs (tools/mc/people3d.py), as the gods are. */
public final class PersonRenderer extends MobRenderer<PersonEntity, PersonRenderer.Rig> {
    static final class Rig extends RigModel<PersonEntity> {
        Rig(String key) {
            super(key, -1);
        }

        @Override
        public void setupAnim(PersonEntity e, float swing, float amount, float age, float yaw, float pitch) {
            this.animate(e, swing, amount, age, yaw, pitch, 0, 0F, 0, 0);
            jp.oror.reborn.client.GodMotion.stand(this, this.key, e, age, e.isSleeping() ? 1F : amount);        // (r113) as each of them stands
        }
    }

    private PersonRenderer(EntityRendererProvider.Context c, String id) {
        super(c, new Rig(id), 0.4F);
        this.addLayer(new Glow(this));
    }

    @Override
    public ResourceLocation getTextureLocation(PersonEntity e) {
        return this.model.texture;
    }

    @Override
    protected void scale(PersonEntity e, PoseStack pose, float partial) {
        float s = e.getBbHeight() / Math.max(0.01F, e.getScale()) * 16F / Math.max(1F, this.model.height);
        pose.scale(s, s, s);
    }

    private static final class Glow extends RenderLayer<PersonEntity, Rig> {
        Glow(RenderLayerParent<PersonEntity, Rig> p) {
            super(p);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource b, int light, PersonEntity e, float swing, float amount, float partial, float age, float yaw, float pitch) {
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
            PeopleRegistry.TYPES.forEach((id, t) -> {
                if (RigModel.has(id)) {
                    e.registerEntityRenderer(t, c -> new PersonRenderer(c, id));
                } else {
                    e.registerEntityRenderer(t, NoopRenderer::new);
                }
            });
        }
    }
}
