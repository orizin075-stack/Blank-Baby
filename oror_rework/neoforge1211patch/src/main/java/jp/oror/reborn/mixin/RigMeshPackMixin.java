package jp.oror.reborn.mixin;

import java.io.InputStream;
import jp.oror.reborn.client.MeshPack;
import jp.oror.reborn.client.RigModel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** (r113) The rigs' meshes are packed in the jar: unpacked as they are read (MeshPack). */
@Mixin(value = RigModel.class, remap = false)
public abstract class RigMeshPackMixin {
    @Redirect(method = "loadMesh", at = @At(value = "INVOKE", target = "Ljava/lang/Class;getResourceAsStream(Ljava/lang/String;)Ljava/io/InputStream;"))
    private static InputStream oror$unpacked(Class<?> c, String path) {
        return MeshPack.open(c.getResourceAsStream(path));
    }
}
