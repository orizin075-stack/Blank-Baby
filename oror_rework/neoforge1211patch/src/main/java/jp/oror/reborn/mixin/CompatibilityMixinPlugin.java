package jp.oror.reborn.mixin;

import java.util.List;
import java.util.Map;
import java.util.Set;
import net.neoforged.fml.loading.LoadingModList;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.TypeInsnNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/**
 * Applies a mixin only when the mods it needs are present.
 *
 * 0.17.25: the mixins on Nightfall's and Indestructible's classes (or that call them) are skipped without those mods.
 * The config is "required", so before, a profile where SETUP_NIGHTFALL.cmd had not been run, or an update without the
 * Indestructible compatibility jar, stopped at start-up on a mixin error instead of loading and saying what is missing.
 *
 * (r100) After the mixins on Entity are applied, Lionfish API's handler in Entity.move (it looks at twelve blocks round a
 * falling living entity's feet for a fluid it might stand on, every tick) asks {@code FluidGate.living} in place of its
 * own "is a living entity" test, so it passes over an entity with no fluid at all in the blocks it would look at, as it
 * passes over an entity that is not living (see FluidGate).
 *
 * (r104) After the mixins on LivingEntity are applied, TACZ's shooter tick handler first asks {@code TaczRest.rest},
 * and returns at once when it says the entity is a mob at rest with no TACZ gun (see TaczRest).
 */
public final class CompatibilityMixinPlugin implements IMixinConfigPlugin {
    private static final Map<String, String> NEEDS = Map.ofEntries(
        Map.entry("OfflinePatreonMixin", "tenshilib"),
        Map.entry("NightfallAAADepthMixin", "aaa_particles"),
        Map.entry("NightfallMenuReadinessMixin", "fancymenu"),
        Map.entry("NightfallMenuBootstrapMixin", "fancymenu"),
        Map.entry("NightfallOptionalBookEntryMixin", "patchouli"),
        Map.entry("NightfallGuardInputMixin", "efn"),
        Map.entry("NightfallParryWeaponsMixin", "efn"),
        Map.entry("NightfallGradualHealMixin", "efn"),
        Map.entry("NightfallEnemyGoalsMixin", "indestructible"),
        Map.entry("NightfallEnemyParryWindowMixin", "indestructible"),
        Map.entry("NightfallEnemyRecoveryMixin", "indestructible"),
        Map.entry("NightfallIntegratedProviderMixin", "indestructible"),
        Map.entry("NightfallNativeParryFeedbackMixin", "indestructible"),
        Map.entry("LionfishFluidGateMixin", "lionfishapi"),
        Map.entry("TaczRestMixin", "tacz"),
        Map.entry("FlatBiomeMixin", "biolith"),
        Map.entry("PoseQuietMixin", "fancymenu"),
        Map.entry("NearCavesMixin", "alexscaves"),
        Map.entry("GeoCubeQuickMixin", "geckolib"),
        Map.entry("DroneTellMixin", "sbwdroneconfig"),
        Map.entry("ParachuteStageMixin", "superbwarfare"),
        Map.entry("FarSyncMixin", "superbwarfare"),
        Map.entry("FarReadMixin", "superbwarfare"),
        Map.entry("VehicleSyncMixin", "superbwarfare"),
        Map.entry("IronsImbuePagesMixin", "irons_spellbooks"),
        Map.entry("MahouTradeMixin", "mahoutsukai"));

    @Override
    public boolean shouldApplyMixin(String target, String mixin) {
        String name = mixin.substring(mixin.lastIndexOf('.') + 1);
        if (name.equals("SuppressionConfigSyncMixin")) {
            LoadingModList mods = LoadingModList.get();
            return mods != null && mods.getMods().stream()
                .anyMatch(mod -> mod.getModId().equals("suppressionmod") && mod.getVersion().toString().equals("1.2.0"));
        }
        if (name.equals("FootWatchMixin")) {
            return !System.getProperty("oror.ci", "").isBlank();
        }
        String needed = NEEDS.get(name);
        return needed == null || loaded(needed);
    }

    private static boolean loaded(String modId) {
        LoadingModList mods = LoadingModList.get();
        return mods != null && mods.getMods().stream().anyMatch(mod -> mod.getModId().equals(modId));
    }

    @Override
    public void onLoad(String mixinPackage) {
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public void acceptTargets(Set<String> mine, Set<String> others) {
    }

    @Override
    public List<String> getMixins() {
        return null;
    }

    @Override
    public void preApply(String target, ClassNode node, String mixin, IMixinInfo info) {
    }

    @Override
    public void postApply(String target, ClassNode node, String mixin, IMixinInfo info) {
        if (mixin.endsWith(".LionfishFluidGateMixin")) {
            gateLionfish(node);
        } else if (mixin.endsWith(".TaczRestMixin")) {
            gateTacz(node);
        } else if (mixin.endsWith(".FlatBiomeMixin")) {
            shortBiomes(node);
        } else if (mixin.endsWith(".NearCavesMixin")) {
            nearCaves(node);
        } else if (mixin.endsWith(".PoseQuietMixin")) {
            quietPoses(node);
        }
    }

    private static void quietPoses(ClassNode node) {
        int n = 0;
        for (MethodNode m : node.methods) {
            if (!m.name.contains("$fancymenu$after_") || !m.desc.endsWith("Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V") || (m.access & Opcodes.ACC_STATIC) != 0) {
                continue;
            }
            org.objectweb.asm.tree.InsnList gate = new org.objectweb.asm.tree.InsnList();
            org.objectweb.asm.tree.LabelNode go = new org.objectweb.asm.tree.LabelNode();
            gate.add(new org.objectweb.asm.tree.FieldInsnNode(Opcodes.GETSTATIC, "jp/oror/reborn/perf/InLevel", "now", "Z"));
            gate.add(new org.objectweb.asm.tree.JumpInsnNode(Opcodes.IFEQ, go));
            gate.add(new org.objectweb.asm.tree.InsnNode(Opcodes.RETURN));
            gate.add(go);
            m.instructions.insert(gate);
            m.maxStack = Math.max(m.maxStack, 1);
            n++;
        }
        org.slf4j.LoggerFactory.getLogger("OROR Perf").info("POSE-QUIET {} of FancyMenu's handlers on every model's joints rest while the world is drawn", n);
    }

    private static void shortBiomes(ClassNode node) {
        org.slf4j.Logger log = org.slf4j.LoggerFactory.getLogger("OROR Perf");
        String pair = "com/terraformersmc/biolith/api/biome/BiolithFittestNodes";
        int n = 0;
        for (MethodNode m : node.methods) {
            for (AbstractInsnNode insn = m.instructions.getFirst(); insn != null; insn = insn.getNext()) {
                if (insn instanceof MethodInsnNode call && call.getOpcode() == Opcodes.INVOKESTATIC && call.owner.equals("com/terraformersmc/biolith/impl/compat/VanillaCompat") && call.name.equals("getBiome")
                    && call.desc.equals("(Lnet/minecraft/world/level/biome/Climate$TargetPoint;Lnet/minecraft/world/level/biome/Climate$ParameterList;)L" + pair + ";")) {
                    call.owner = "jp/oror/reborn/worldgen/FlatClimate";
                    call.name = "biome";
                    call.desc = "(Lnet/minecraft/world/level/biome/Climate$TargetPoint;Lnet/minecraft/world/level/biome/Climate$ParameterList;)Ljava/lang/Object;";
                    m.instructions.insert(call, new TypeInsnNode(Opcodes.CHECKCAST, pair));
                    n++;
                }
            }
        }
        log.info("BIOME-FLAT Biolith's search for the kind of land asked the short way at {} place(s)", n);
    }

    private static void nearCaves(ClassNode node) {
        int n = 0;
        for (MethodNode m : node.methods) {
            if (!m.name.endsWith("$ac_findGenerationPoint")) {
                continue;
            }
            for (AbstractInsnNode insn = m.instructions.getFirst(); insn != null; insn = insn.getNext()) {
                if (insn instanceof MethodInsnNode call && call.getOpcode() == Opcodes.INVOKEVIRTUAL && call.owner.equals("net/minecraft/world/level/biome/BiomeSource") && call.name.equals("getBiomesWithin")
                    && call.desc.equals("(IIIILnet/minecraft/world/level/biome/Climate$Sampler;)Ljava/util/Set;")) {
                    call.setOpcode(Opcodes.INVOKESTATIC);
                    call.owner = "jp/oror/reborn/worldgen/NearCaves";
                    call.name = "within";
                    call.desc = "(Lnet/minecraft/world/level/biome/BiomeSource;IIIILnet/minecraft/world/level/biome/Climate$Sampler;)Ljava/util/Set;";
                    n++;
                }
            }
        }
        org.slf4j.LoggerFactory.getLogger("OROR Perf").info("NEAR-CAVES {} question(s) of Alex's Caves in {}", n, node.name.substring(node.name.lastIndexOf('/') + 1));
    }

    private static void gateTacz(ClassNode node) {
        org.slf4j.Logger log = org.slf4j.LoggerFactory.getLogger("OROR Perf");
        for (MethodNode m : node.methods) {
            if (!m.name.contains("tacz") || !m.name.endsWith("onTickServerSide")
                || !m.desc.equals("(Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")
                || (m.access & Opcodes.ACC_STATIC) != 0) {
                continue;
            }
            org.objectweb.asm.tree.InsnList gate = new org.objectweb.asm.tree.InsnList();
            org.objectweb.asm.tree.LabelNode go = new org.objectweb.asm.tree.LabelNode();
            gate.add(new org.objectweb.asm.tree.VarInsnNode(Opcodes.ALOAD, 0));
            gate.add(new MethodInsnNode(Opcodes.INVOKESTATIC, "jp/oror/reborn/perf/TaczRest", "rest", "(Ljava/lang/Object;)Z", false));
            gate.add(new org.objectweb.asm.tree.JumpInsnNode(Opcodes.IFEQ, go));
            gate.add(new org.objectweb.asm.tree.InsnNode(Opcodes.RETURN));
            gate.add(go);
            m.instructions.insert(gate);
            m.maxStack = Math.max(m.maxStack, 1);
            log.info("TACZ-REST TACZ's shooter tick asks first whether the entity is at rest ({})", m.name);
            return;
        }
        log.warn("TACZ-REST TACZ's shooter tick handler not found in LivingEntity; left as it is");
    }

    private static void gateLionfish(ClassNode node) {
        org.slf4j.Logger log = org.slf4j.LoggerFactory.getLogger("OROR Perf");
        for (MethodNode m : node.methods) {
            if (!m.name.contains("lionfishapi") || !m.name.endsWith("fluidCollision")
                || !m.desc.equals("(Lnet/minecraft/world/phys/Vec3;)Lnet/minecraft/world/phys/Vec3;")) {
                continue;
            }
            for (AbstractInsnNode insn = m.instructions.getFirst(); insn != null; insn = insn.getNext()) {
                if (insn.getOpcode() == Opcodes.INSTANCEOF
                    && ((TypeInsnNode) insn).desc.equals("net/minecraft/world/entity/LivingEntity")) {
                    m.instructions.set(insn, new MethodInsnNode(Opcodes.INVOKESTATIC, "jp/oror/reborn/perf/FluidGate",
                        "living", "(Ljava/lang/Object;)Z", false));
                    log.info("LIONFISH-GATE Lionfish's fluid look under a falling entity passes over dry ground ({})", m.name);
                    return;
                }
            }
        }
        log.warn("LIONFISH-GATE Lionfish's fluid handler not found in Entity; left as it is");
    }
}
