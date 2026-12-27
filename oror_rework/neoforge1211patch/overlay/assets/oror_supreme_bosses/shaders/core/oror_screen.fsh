#version 150

// (r117) What a great blow does to the whole picture, only while it lasts: a flash, the colours torn apart, lines that run to the blow, the colour drained, one or two frames in black and white.
uniform sampler2D Scene;
uniform vec4 Flash;      // colour, strength
uniform vec4 Veil;       // colour, strength (from the edges inward)
uniform vec4 Mix;        // colours apart, lines, drained, black and white (below nought: turned about)
uniform vec4 Eye;        // where the blow is (0..1), the picture's shape, the clock

in vec2 vUv;

out vec4 fragColor;

float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

void main() {
    vec2 to = vUv - Eye.xy;
    float r = length(to * vec2(Eye.z, 1.0));
    vec2 way = to / max(r, 1.0e-4);
    vec3 c;
    float lines = Mix.y;
    if (lines > 0.001) {                                // drawn toward the blow: the middle stays sharp
        float pull = lines * 0.11 * smoothstep(0.12, 0.95, r);
        c = vec3(0.0);
        float sum = 0.0;
        for (int i = 0; i < 9; i++) {
            float k = float(i) / 8.0, w = 1.0 - 0.6 * k;
            c += texture(Scene, vUv - to * pull * k).rgb * w;
            sum += w;
        }
        c /= sum;
    } else {
        c = texture(Scene, vUv).rgb;
    }
    if (Mix.x > 0.001) {
        vec2 d = way * Mix.x * 0.014 * smoothstep(0.0, 0.7, r);
        c.r = mix(c.r, texture(Scene, vUv + d).r, 0.85);
        c.b = mix(c.b, texture(Scene, vUv - d).b, 0.85);
    }
    float grey = dot(c, vec3(0.299, 0.587, 0.114));
    c = mix(c, vec3(grey) * 0.82, clamp(Mix.z, 0.0, 1.0));
    float veil = Veil.a * smoothstep(0.25, 1.05, r);
    c = mix(c, Veil.rgb, clamp(veil, 0.0, 1.0));
    float ink = abs(Mix.w);
    if (ink > 0.001) {
        float ang = atan(to.y, to.x * Eye.z), ray = hash(vec2(floor(ang * 46.0), floor(Eye.w * 14.0)));
        float streak = step(0.62, ray) * smoothstep(0.3 + 0.35 * hash(vec2(floor(ang * 46.0), 3.0)), 0.95, r);
        float e = smoothstep(0.40, 0.52, grey + 0.05);
        e = Mix.w < 0.0 ? 1.0 - e : e;
        e = mix(e, 1.0 - e, streak * 0.9);
        c = mix(c, vec3(e), clamp(ink, 0.0, 1.0));
    }
    c = mix(c, Flash.rgb, clamp(Flash.a, 0.0, 1.0));
    fragColor = vec4(c, 1.0);
}
