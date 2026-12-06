package jp.oror.reborn.client;

import java.util.Map;

/**
 * (r94, the user: "サイズは大きいやつは馬鹿でかくしていいんやで") The great beasts drawn at the sizes their texts give - Kurma a
 * mountain range, Yggdrasil a tree into the sky, Bahamut and Enkou leviathans - while their hitboxes stay at the sizes
 * that rise in their citadels and take their techniques (a hitbox that large left them sealed and their blows missing).
 * The factor scales the whole rig about its root, which stands on the ground, so they keep their feet.
 */
public final class GodScale {
    /** Drawn height over hitbox height: Kurma 40 blocks, Yggdrasil 60, Bahamut 26, Chaos 16, Enkou 12. */
    private static final Map<String, Float> SCALE = Map.of(
        "kurma", 40F / 3F, "yggdrasil", 60F / 7F, "bahamut", 26F / 3F, "chaos", 16F / 3F, "enkou", 12F / 2.8F);

    private GodScale() {
    }

    public static float of(String key) {
        Float f = key == null ? null : SCALE.get(key);
        return f == null ? 1F : f;
    }
}
