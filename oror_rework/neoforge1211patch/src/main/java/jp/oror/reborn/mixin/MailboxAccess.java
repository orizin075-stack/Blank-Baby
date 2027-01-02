package jp.oror.reborn.mixin;

import net.minecraft.util.thread.ProcessorMailbox;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** (r119) The next of a letter box's letters opened now (perf.EntityLoads). */
@Mixin(ProcessorMailbox.class)
public interface MailboxAccess {
    @Invoker("pollTask")
    boolean oror$next();
}
