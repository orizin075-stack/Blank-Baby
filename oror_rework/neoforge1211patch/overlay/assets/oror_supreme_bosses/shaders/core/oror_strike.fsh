#version 150

// (r117) The light of the weapons. Every shape is drawn twice with this: Pass 0 lays what is dark in it over the world (a cut is seen against a bright sky by its darkness), Pass 1 adds its light.
uniform float Pass;
uniform float Clock;

in vec4 vTint;
in vec2 vUv;
in vec4 vLife;

out vec4 fragColor;

float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float fbm(vec2 p) {
    return noise(p) * 0.55 + noise(p * 2.13 + 7.1) * 0.3 + noise(p * 4.31 + 3.7) * 0.15;
}

float bell(float x, float w) {
    x /= w;
    return exp(-x * x);
}

// a colour's neighbour on the wheel: the veins in the light
vec3 lean(vec3 c) {
    vec3 k = vec3(c.g * 0.35 + c.r * 0.65, c.b * 0.35 + c.g * 0.45, c.r * 0.45 + c.b * 0.75);
    return mix(k, vec3(max(max(k.r, k.g), k.b)), 0.1);
}

void main() {
    float u = vUv.x, v = vUv.y, age = clamp(vLife.x, 0.0, 1.0), seed = vLife.y, power = vLife.w;
    int kind = int(vLife.z + 0.5);
    vec3 tint = vTint.rgb, vein = lean(tint), hot = mix(vec3(1.0), tint, 0.12);
    float dark = 0.0;
    vec3 light = vec3(0.0), body = tint * 0.05;
    float t = Clock;

    if (kind == 0 || kind == 1) {                       // 0 a cut: it opens from its tail to its head and frays from the tail; 1 a crescent on its way
        float open = kind == 1 ? 1.0 : 1.0 - pow(1.0 - min(age / 0.2, 1.0), 2.0);
        float gone = kind == 1 ? smoothstep(0.72, 1.0, age) : pow(max(age - 0.24, 0.0) / 0.76, 1.25);
        float torn = fbm(vec2(u * 5.0 + seed, v * 2.4 - t * 0.7));
        float along = kind == 1 ? bell(u - 0.5, 0.42) : smoothstep(0.0, 0.3, u) * (1.0 - smoothstep(open - 0.05, open, u));
        along *= smoothstep(gone * 1.3 - 0.32 * torn - 0.02, gone * 1.3 + 0.1 - 0.32 * torn, kind == 1 ? 0.5 - abs(u - 0.5) + 0.5 : u);
        float full = kind == 1 ? 1.0 - abs(u - 0.5) * 1.7 : mix(0.3, 1.0, smoothstep(0.0, 0.5, u)) * (1.0 - 0.45 * smoothstep(0.68, 1.0, u));
        full *= kind == 1 ? 1.0 : 1.0 - 0.94 * smoothstep(open - 0.3, open, u);      // drawn to a point, as a blade is
        float inner = 1.0 - full * (0.86 - 0.34 * torn - 0.45 * gone);
        float shape = along * smoothstep(inner, inner + 0.09, v) * (1.0 - smoothstep(0.975, 1.0, v));
        float rush = noise(vec2(u * 2.2 - t * 3.0 + seed, v * 34.0));
        float crack = pow(1.0 - abs(fbm(vec2(u * 9.0 - t * 0.8, v * 5.0 + seed)) * 2.0 - 1.0), 14.0);
        float keep = 1.0 - smoothstep(0.55, 1.0, age);
        dark = shape * smoothstep(0.02, 0.35, v - inner + 0.12) * (1.0 - 0.75 * smoothstep(0.88, 0.96, v)) * keep * 0.92;
        light = hot * bell(v - 0.945, 0.022) * 2.3 + tint * bell(v - 0.93, 0.085) * 1.25 + tint * pow(rush, 5.0) * smoothstep(inner, 0.95, v) * 1.7 + vein * crack * 1.3 + tint * bell(v - inner - 0.05, 0.035) * 0.5;
        light *= shape * mix(1.0, keep, 0.8) * power;
        float tip = kind == 1 ? 0.0 : bell(u - open + 0.03, 0.035) * bell(v - 0.95, 0.035) * (1.0 - smoothstep(0.2, 0.34, age));
        light += hot * tip * 3.0;
    } else if (kind == 2) {                             // a beam: v across it, u along (in blocks)
        float x = abs(v - 0.5) * 2.0, wob = fbm(vec2(u * 0.55 - t * 6.0, v * 3.0 + seed)) - 0.5;
        float life = smoothstep(0.0, 0.1, age) * (1.0 - smoothstep(0.7, 1.0, age));
        float w = (0.15 + 0.05 * sin(t * 31.0 + seed)) * life * (1.0 + wob * 0.6);
        float coil = bell(v - 0.5 - 0.23 * sin(u * 1.7 - t * 11.0 + seed), 0.028) + bell(v - 0.5 + 0.2 * sin(u * 2.3 - t * 8.0 + 1.3), 0.022) + 0.8 * pow(noise(vec2(u * 0.9 - t * 9.0, v * 16.0)), 6.0);
        dark = smoothstep(0.95, 0.45, x + wob * 0.5) * 0.7 * life * smoothstep(w, w + 0.3, x);
        light = hot * smoothstep(w, w * 0.35, x) * 2.2 + tint * bell(x - w, 0.13) * 1.3 + mix(vein, vec3(1.0), 0.35) * coil * smoothstep(1.0, 0.6, x) * 1.5 + tint * bell(x, 0.42) * (0.55 + 0.5 * wob);
        light *= life * power;
    } else if (kind == 3) {                             // what a blow sends over the ground: v outward, u round
        float ray = fbm(vec2(u * 26.0 + seed, v * 1.2)), fine = noise(vec2(u * 90.0 + seed, v * 2.0));
        float keep = 1.0 - smoothstep(0.35, 1.0, age);
        float front = bell(v - 0.93, 0.035 + 0.05 * age);
        float dust = smoothstep(0.25 + 0.4 * age, 0.95, v) * (1.0 - smoothstep(0.95, 1.0, v)) * smoothstep(0.35, 0.75, ray + 0.25 * v);
        dark = dust * 0.7 * keep;
        light = (hot * front * 1.9 + tint * dust * (0.35 + fine * 0.8) + vein * pow(ray, 6.0) * 3.0 * dust) * keep * power;
        light *= 1.0 - smoothstep(0.985, 1.0, v);
    } else if (kind == 4) {                             // a splinter of glass: v, u over its face
        vec2 e = min(vUv, 1.0 - vUv);
        float rim = bell(min(e.x, e.y), 0.035), sheen = bell(fract(u * 0.7 + v * 0.7 + seed * 0.13 - t * 0.6) - 0.5, 0.07);
        float keep = 1.0 - smoothstep(0.5, 1.0, age);
        dark = 0.3 * keep;
        light = (hot * rim * 1.4 + tint * 0.28 + mix(tint, vec3(1.0), 0.5) * sheen * 1.1) * keep * power;
    } else if (kind == 5) {                             // the star of a blow that lands
        vec2 p = vUv * 2.0 - 1.0;
        float r = length(p), a = atan(p.y, p.x), grow = 1.0 - pow(1.0 - min(age / 0.3, 1.0), 3.0), keep = 1.0 - smoothstep(0.25, 1.0, age);
        float arm = max(bell(p.y, 0.018 + 0.05 * (1.0 - abs(p.x))) * smoothstep(1.0, 0.0, abs(p.x)), bell(p.x, 0.012 + 0.03 * (1.0 - abs(p.y))) * smoothstep(0.75, 0.0, abs(p.y)));
        float cell = floor(a * 6.37 + seed), long_ = grow * (0.35 + 0.65 * hash(vec2(cell, seed)));
        float spokes = bell(fract(a * 6.37 + seed) - 0.5, 0.12 + 0.2 * hash(vec2(cell, 3.0 + seed)) * (1.0 - r)) * smoothstep(long_, long_ * 0.3, r) * smoothstep(0.02, 0.2, r) * step(0.25, hash(vec2(cell, 9.0))) * smoothstep(0.5, 0.33, abs(fract(a * 6.37 + seed) - 0.5));
        float ring = bell(r - grow * (0.86 + 0.05 * noise(vec2(a * 5.0, seed))), 0.012 + 0.02 * age) * smoothstep(0.35, 0.75, noise(vec2(a * 2.6 + seed, 4.0)));
        dark = smoothstep(grow, grow * 0.5, r) * 0.45 * keep * (1.0 - smoothstep(0.0, 0.4, age));
        light = (hot * bell(r, 0.16 * keep + 0.01) * 2.4 + hot * arm * 1.8 + mix(tint, vec3(1.0), 0.25 * (1.0 - r)) * spokes * 1.9 + tint * ring * 0.9) * keep * power;
    } else if (kind == 6) {                             // a tear in the air: u along it, v across; what is behind it is night, with stars
        float x = abs(v - 0.5) * 2.0, o = smoothstep(0.0, 0.14, age) * (1.0 - smoothstep(0.62, 1.0, age));
        float wide = pow(max(1.0 - abs(u * 2.0 - 1.0), 0.0), 0.8) * o * (0.6 + 0.28 * fbm(vec2(u * 11.0 + seed, 2.0)));
        float jag = (noise(vec2(u * 34.0 + seed, floor(v + 0.5) * 7.0)) - 0.5) * 0.2;
        jag *= smoothstep(0.0, 0.25, wide);
        float ends = smoothstep(0.0, 0.05, u) * smoothstep(1.0, 0.95, u) * (1.0 - smoothstep(0.86, 1.0, x));
        float in_ = 1.0 - smoothstep(wide - 0.05 + jag, wide + 0.02 + jag, x);
        vec2 g = vec2(u * 60.0, v * 26.0);
        float star = step(0.93, hash(floor(g) + seed)) * bell(length(fract(g) - 0.5), 0.2);
        dark = in_;
        body = tint * 0.03 + vein * 0.16 * pow(fbm(vec2(u * 6.0 - t * 0.2, v * 4.0 + t * 0.1)), 2.0);
        light = (hot * bell(x - wide - jag, 0.045) * 2.0 + tint * bell(x - wide - jag, 0.2) * 1.0) * step(0.02, wide) * ends * power + vec3(1.0) * star * in_ * 0.9 * o;
    }

    float a = vTint.a;
    if (Pass < 0.5) {
        if (dark * a < 0.01) {
            discard;
        }
        fragColor = vec4(body, clamp(dark * a, 0.0, 1.0));
    } else {
        vec3 c = light * a;
        c = c / (1.0 + max(max(c.r, c.g), c.b) * 0.22);
        if (max(max(c.r, c.g), c.b) < 0.006) {
            discard;
        }
        fragColor = vec4(c, 1.0);
    }
}
