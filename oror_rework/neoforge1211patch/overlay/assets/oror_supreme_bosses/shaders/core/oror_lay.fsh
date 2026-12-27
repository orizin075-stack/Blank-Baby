#version 150

// (r117) How a sky of the great arts comes over the picture and goes from it: it opens from a point of light; at the end it breaks like a pane, and through the pieces the world is seen again.
uniform sampler2D Sky;
uniform vec4 Come;       // how far it is open 0..1, how far it is broken 0..1, whiteness, strength
uniform vec4 Eye;        // the point (0..1), the picture's shape, seed
uniform vec4 Tint;

in vec2 vUv;

out vec4 fragColor;

vec2 h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
vec2 seat(vec2 id) { return id + 0.5 + 0.42 * (h2(id + Eye.w) * 2.0 - 1.0); }

void main() {
    vec2 shape = vec2(Eye.z, 1.0), p = vUv * shape, e = Eye.xy * shape;
    float open = Come.x, broken = Come.y;
    vec3 c = vec3(0.0);
    float a = 1.0;
    if (broken > 0.0) {
        const float N = 5.5;
        vec2 q = p * N, best = vec2(0.0);
        float top = -1.0, edge = 0.0;
        vec2 id = floor(q);
        for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
            vec2 n = id + vec2(float(i), float(j)), s = seat(n), h = h2(n + 7.0 + Eye.w), dir = s - e * N;
            float d = length(dir), late = clamp((broken * 1.35 - d * 0.035 * (0.6 + h.x)) / 1.0, 0.0, 1.0), go = late * late;
            vec2 at = s + normalize(dir + 1.0e-3) * go * (1.3 + 2.2 * h.x) + vec2(0.0, -go * go * 1.3);
            float turn = go * (h.y - 0.5) * 3.4, size = max(1.0 - go * 0.85, 0.02), cs = cos(turn), sn = sin(turn);
            vec2 back = mat2(cs, sn, -sn, cs) * (q - at) / size + s;
            float mine = length(back - s), near = 9.0;                  // is this point still in its own piece?
            vec2 b = floor(back);
            for (int l = -1; l <= 1; l++) for (int k = -1; k <= 1; k++) { vec2 m = b + vec2(float(k), float(l)); if (m != n) near = min(near, length(back - seat(m))); }
            if (near > mine && 1.0 - go + h.x * 0.01 > top) { top = 1.0 - go + h.x * 0.01; best = back / N / shape; edge = (near - mine); }
        }
        if (top < 0.0) {
            a = 0.0;
        } else {
            float glint = exp(-edge * 34.0) * smoothstep(0.0, 0.05, broken);
            vec2 fringe = (best - Eye.xy) * 0.012 * smoothstep(0.0, 0.3, broken);
            c = vec3(texture(Sky, best + fringe).r, texture(Sky, best).g, texture(Sky, best - fringe).b) * (0.75 + 0.35 * smoothstep(0.0, 0.4, edge)) + mix(Tint.rgb, vec3(1.0), 0.65) * glint * 1.6;
            a = smoothstep(0.02, 0.10, top - 0.01);
        }
    } else {
        c = texture(Sky, vUv).rgb;
        if (open < 1.0) {
            vec2 t = p - e;
            float r = length(t), go = open * open * 1.6, ang = atan(t.y, t.x), ray = 0.75 + 0.5 * h2(vec2(floor(ang * 26.0), 3.0)).x;
            a = smoothstep(go, go - 0.05 - 0.10 * open, r * ray);
            c += mix(Tint.rgb, vec3(1.0), 0.6) * exp(-abs(r * ray - go) * 16.0) * 2.0 * (1.0 - open * 0.6);
        }
    }
    c = mix(c, vec3(1.0), clamp(Come.z, 0.0, 1.0));
    float v = length((vUv - 0.5) * vec2(1.0, 0.9));
    c *= 1.0 - 0.38 * smoothstep(0.35, 0.80, v) * (1.0 - Come.z);
    fragColor = vec4(c, a * Come.w);
}
