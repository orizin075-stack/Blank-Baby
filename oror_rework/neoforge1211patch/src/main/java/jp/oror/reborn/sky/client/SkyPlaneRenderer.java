package jp.oror.reborn.sky.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import jp.oror.reborn.sky.ShipPlan;
import jp.oror.reborn.sky.SkyPlane;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;

/** (r117) A carrier's little aircraft: laid into the card's memory once as the ships are, drawn at half the size, leaning into its turns. */
public final class SkyPlaneRenderer extends EntityRenderer<SkyPlane> {
    public SkyPlaneRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(SkyPlane e) {
        return InventoryMenu.BLOCK_ATLAS;
    }

    @Override
    public boolean shouldRender(SkyPlane e, Frustum f, double x, double y, double z) {
        return e.shouldRenderAtSqrDistance(e.distanceToSqr(x, y, z)) && f.isVisible(e.getBoundingBoxForCulling().inflate(4));
    }

    @Override
    public void render(SkyPlane e, float yaw, float partial, PoseStack ps, MultiBufferSource buf, int light) {
        ShipPlan p = e.plan();
        if (p == null) {
            return;
        }
        ps.pushPose();
        ps.translate(0, 0.9, 0);
        ps.mulPose(Axis.YP.rotationDegrees(-Mth.rotLerp(partial, e.yRotO, e.getYRot())));
        ps.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partial, e.xRotO, e.getXRot())));
        ps.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(partial, e.rollO, e.roll)));
        ps.scale(SkyPlane.SCALE, SkyPlane.SCALE, SkyPlane.SCALE);
        SkyShipRenderer.body(p, ps);
        SkyShipRenderer.wheels(p, ps, buf, light, e.dark(), (e.tickCount + partial) * 2.6F);
        ps.popPose();
        super.render(e, yaw, partial, ps, buf, light);
    }
}
