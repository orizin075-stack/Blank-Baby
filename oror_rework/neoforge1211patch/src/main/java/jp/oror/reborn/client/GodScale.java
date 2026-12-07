package jp.oror.reborn.client;

import java.util.Map;

/**
 * (r94, the user: "サイズは大きいやつは馬鹿でかくしていいんやで") The great beasts drawn at the sizes their texts give - Kurma a
 * mountain range, Yggdrasil a tree into the sky, Bahamut and Enkou leviathans - while their hitboxes stay at the sizes
 * that rise in their citadels and take their techniques (a hitbox that large left them sealed and their blows missing).
 * The factor scales the whole rig about its root, which stands on the ground, so they keep their feet.
 */
public final class GodScale {
    /**
     * Drawn height over hitbox height: Kurma 12 blocks, Yggdrasil 14, Bahamut 10, Chaos 7, Enkou 7. (r94, the user:
     * "デカすぎるのもどうかと思う描画できなくてバグるよ") No more than about fourteen blocks: the 40-60 block ones went past what
     * the game draws well (pieces cut off by near walls and chunks, flicker at the edge of the view).
     */
    private static final Map<String, Float> SCALE = Map.of(
        "kurma", 12F / 3F, "yggdrasil", 14F / 7F, "bahamut", 10F / 3F, "chaos", 7F / 3F, "enkou", 7F / 2.8F);

    private GodScale() {
    }

    public static float of(String key) {
        Float f = key == null ? null : SCALE.get(key);
        return f == null ? 1F : f;
    }
}
