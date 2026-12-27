#version 150

// Places nobody built: 0 the hall without end; 1 the cloud stars are born in; 2 a storm under a high moon; 3 the lights over the ice; 4 the tree of light; 5 the deep; 6 the mirrors within mirrors; 7 the road between.
// (r117, the user: "最新のMODのエフェクトやムービーとかも調べてみて　桁違いだから") What the skies of the great arts and of the gods have in common. Everything is reckoned, nothing is a picture.
uniform float Kind;
uniform float Clock;
uniform float Age;       // 0..1: how far the shot is
uniform float Seed;
uniform vec4 Tint;       // the one's own colour, strength of the whole
uniform vec4 Other;      // its second colour; w: how much of the world shows through where nothing is
uniform vec3 CamP;
uniform vec3 CamX;
uniform vec3 CamY;
uniform vec3 CamZ;
uniform vec2 Lens;       // tangent of half the view's height, width to height

in vec2 vUv;

out vec4 fragColor;

float hash1(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float hash3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
vec3 hash33(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }

float noise3(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash3(i), hash3(i + vec3(1, 0, 0)), f.x), mix(hash3(i + vec3(0, 1, 0)), hash3(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(hash3(i + vec3(0, 0, 1)), hash3(i + vec3(1, 0, 1)), f.x), mix(hash3(i + vec3(0, 1, 1)), hash3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

const mat3 TURN = mat3(0.00, 0.80, 0.60, -0.80, 0.36, -0.48, -0.60, -0.48, 0.64);

float fbm3(vec3 p, int n) {
    float s = 0.0, a = 0.5, t = 0.0;
    for (int i = 0; i < n; i++) {
        s += a * noise3(p);
        t += a;
        p = TURN * p * 2.03;
        a *= 0.5;
    }
    return s / t;
}

mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }

// the stars: points in the cells the view goes by, small and hard, few of them great, each of its own warmth
vec3 stars(vec3 d) {
    vec3 c = vec3(0.0);
    for (int k = 0; k < 3; k++) {
        float s = 38.0 + 47.0 * float(k);
        vec3 p = d * s, i = floor(p);
        vec3 h = hash33(i + float(k) * 17.0);
        if (h.x > 0.93) {
            vec3 at = normalize(i + 0.25 + 0.5 * hash33(i + 5.0));
            float r = length(cross(d, at)) * s, b = pow(hash1(h.y * 91.0 + h.z), 9.0) * 3.4 + 0.13;
            float tw = 0.75 + 0.25 * sin(Clock * (1.0 + 3.0 * h.z) + h.y * 40.0);
            c += mix(vec3(1.0, 0.72, 0.5), vec3(0.62, 0.78, 1.0), h.z) * b * tw * (exp(-r * r * 90.0) * 1.6 + exp(-r * 7.0) * 0.10 * b);
        }
    }
    return c;
}

// the river of stars across it, with its dark lanes
vec3 river(vec3 d) {
    vec3 q = d;
    q.yz = rot(0.9 + Seed) * q.yz;
    q.xy = rot(0.5) * q.xy;
    float band = exp(-q.y * q.y * 9.0), core = exp(-dot(q.xy - vec2(0.0, 0.0), q.xy) * 3.0) * step(0.0, q.z);
    float dust = fbm3(q * 5.0 + 3.0, 5), lane = smoothstep(0.46, 0.60, fbm3(q * vec3(4.0, 9.0, 4.0) + 11.0, 5)) * exp(-q.y * q.y * 46.0), fine = pow(noise3(q * 130.0), 7.0) * 1.6;
    vec3 c = mix(mix(vec3(0.34, 0.42, 0.72), Tint.rgb, 0.3), vec3(1.0, 0.76, 0.52), core) * band * (0.08 + 1.5 * pow(dust, 2.2) + fine * dust) * (0.55 + 1.5 * core);
    return c * (1.0 - 0.85 * lane);
}

vec3 heaven(vec3 d) { return stars(d) + river(d) * 0.62 + mix(Tint.rgb, Other.rgb, 0.5 + 0.5 * d.y) * 0.035 * fbm3(d * 2.0 + Seed, 3); }

vec3 way(vec2 uv) {
    if (Lens.x < 0.0) {                                             // all round at once, to be laid on a dome: u about it, v from its crown down; CamX, CamY, CamZ are then the images of the world's own axes
        float a = uv.x * 6.2831853, t = uv.y * 3.1415927;
        return normalize(CamX * (sin(t) * cos(a)) + CamY * cos(t) + CamZ * (sin(t) * sin(a)));
    }
    vec2 q = (uv * 2.0 - 1.0) * vec2(Lens.x * Lens.y, Lens.x);
    return normalize(CamZ + CamX * q.x + CamY * q.y);
}

// where a ball is met (near, far; x < 0: not at all)
vec2 ball(vec3 o, vec3 d, vec3 c, float r) {
    vec3 q = o - c;
    float b = dot(q, d), h = b * b - dot(q, q) + r * r;
    return h < 0.0 ? vec2(-1.0) : vec2(-b - sqrt(h), -b + sqrt(h));
}

// the light as an eye takes it: bright things go white without going flat, and a grain that hides the steps in the dark
vec4 seen(vec3 c, float solid) {
    c *= Tint.a;
    c = c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14);
    c = max(mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, 1.28), 0.0);      // (the curve takes the colour out of what is bright)
    c += (hash3(vec3(gl_FragCoord.xy, fract(Clock) * 60.0)) - 0.5) / 160.0;
    return vec4(max(c, 0.0), clamp(max(solid, 1.0 - Other.w), 0.0, 1.0));
}


// ---- 0: pillars and pointed vaults to the end of sight, light that falls between them, a floor like still water
float hallAt(vec3 p) {
    vec2 q = abs(mod(p.xz + 4.0, 8.0) - 4.0);                       // the nearest pillar's own place
    vec2 a = 4.0 - q;
    float r = length(a), ang = atan(a.y, a.x), flute = 0.045 * cos(ang * 12.0);
    float pillar = r - 0.62 - flute * smoothstep(9.4, 8.6, p.y) - 0.34 * smoothstep(0.9, 0.1, p.y) - 0.30 * smoothstep(8.8, 9.8, p.y);
    float cx = length(vec2(q.x + 1.1, max(p.y - 9.6, 0.0))) - 5.1, cz = length(vec2(q.y + 1.1, max(p.y - 9.6, 0.0))) - 5.1;
    float vault = -min(cx, cz) * 0.8, rib = max(-min(cx, cz) - 0.22, min(abs(q.x - q.y) * 0.7, min(a.x, a.y)) - 0.13);
    return min(min(pillar, vault), rib * 0.8);
}

vec4 hall(vec3 o, vec3 d) {
    vec3 c = vec3(0.0), beam = normalize(vec3(0.45, -0.72, 0.30));
    float gain = 1.0;
    for (int b = 0; b < 2; b++) {
        float t = 0.02, hit = 0.0, shaft = 0.0;
        float fl = d.y < 0.0 ? -o.y / d.y : 1.0e5;
        for (int i = 0; i < 74; i++) {
            vec3 p = o + d * t;
            float h = hallAt(p);
            vec3 q = p - beam * (p.y - 12.0) / beam.y;
            shaft += smoothstep(0.35, 0.0, abs(abs(mod(q.x + 4.0, 8.0) - 4.0) - 1.4)) * smoothstep(1.2, 0.2, abs(mod(q.z + 4.0, 8.0) - 4.0)) * exp(-t * 0.022) * min(max(h, 0.05), 1.4) * (0.15 + 1.3 * pow(noise3(p * 0.7 + Clock * 0.15), 2.0));
            if (h < 0.004 * t + 0.002) { hit = 1.0; break; }
            t += h * 0.9;
            if (t > min(fl, 95.0)) break;
        }
        vec3 far_ = Tint.rgb * (0.16 + 0.35 * pow(max(d.z, 0.0), 8.0)) + mix(Tint.rgb, vec3(1.0), 0.4) * 3.4 * pow(max(d.z, 0.0), 180.0);
        vec3 col = far_;
        bool floor_ = fl < t || fl < 95.0 && hit < 0.5;
        if (floor_) t = fl;
        vec3 p = o + d * t;
        if (hit > 0.5 && !floor_) {
            vec2 e = vec2(0.012, 0.0);
            vec3 n = normalize(vec3(hallAt(p + e.xyy) - hallAt(p - e.xyy), hallAt(p + e.yxy) - hallAt(p - e.yxy), hallAt(p + e.yyx) - hallAt(p - e.yyx)));
            float ao = clamp(hallAt(p + n * 0.6) / 0.6, 0.0, 1.0), vein = pow(1.0 - abs(fbm3(p * 0.8 + 3.0, 5) * 2.0 - 1.0), 10.0);
            vec3 stone = mix(vec3(0.58, 0.56, 0.60), vec3(0.24, 0.24, 0.30), 0.5 * noise3(p * 0.5)) + mix(Other.rgb, vec3(1.0, 0.85, 0.5), 0.4) * vein * 0.8;
            col = stone * (0.02 + 0.10 * ao) * mix(Other.rgb, vec3(1.0), 0.3) + stone * pow(max(dot(n, -beam), 0.0), 1.5) * vec3(1.0, 0.90, 0.74) * 0.5 * ao + far_ * pow(1.0 - max(dot(n, -d), 0.0), 3.0) * 0.35 * ao;
            float band = smoothstep(0.05, 0.0, abs(p.y - 8.9)) + smoothstep(0.05, 0.0, abs(p.y - 1.05));
            col += mix(Other.rgb, vec3(1.0, 0.8, 0.4), 0.5) * band * 1.2;
        } else if (floor_) {
            vec2 g = abs(fract(p.xz / 2.0) - 0.5);
            col = vec3(0.012) + mix(Other.rgb, vec3(1.0, 0.8, 0.4), 0.5) * smoothstep(0.485, 0.495, max(g.x, g.y)) * 0.18;
        }
        col = mix(far_, col, exp(-t * 0.026));
        col += mix(vec3(1.0, 0.94, 0.84), Tint.rgb, 0.3) * shaft * 0.16;
        c += gain * col;
        if (!floor_) break;
        gain *= 0.12 + 0.75 * pow(1.0 - max(-d.y, 0.0), 5.0);
        d = normalize(vec3(d.x, -d.y, d.z) + 0.010 * (hash33(floor(p * 40.0)) - 0.5) + 0.02 * vec3(noise3(p * 2.0 + Clock * 0.3) - 0.5, 0.0, noise3(p.zxy * 2.0) - 0.5));
        o = p + vec3(0.0, 0.01, 0.0);
    }
    return vec4(c * 0.9, 1.0);
}

// ---- 1: gas in curtains, lit from within by the stars it is making; dark pillars stand before it
vec4 cradle(vec3 o, vec3 d) {
    if (Lens.x < 0.0) d = normalize(vec3(d.xy, abs(d.z) * 0.8 + 0.45));      // (on a dome it stands all round)
    vec3 s0 = vec3(0.6, 0.35, 5.2), s1 = vec3(-1.9, -0.5, 6.6), s2 = vec3(2.3, -1.0, 7.4), c = heaven(d) * 1.1;
    for (int k = 4; k >= 0; k--) {                                  // sheets, the farthest first
        float f = float(k), z = 4.0 + 1.5 * f, s = (z - o.z) / max(d.z, 0.05);
        vec3 p = o + d * s, q = vec3(p.xy * (0.30 + 0.05 * f), f * 3.7 + Seed);
        vec3 w = vec3(fbm3(q * 1.6 + Clock * 0.008, 4), fbm3(q.yxz * 1.6 + 5.0, 4), 0.0) - 0.5;
        float gas = fbm3(q * 1.5 + w * 2.6, 6), fold = pow(1.0 - abs(fbm3(q * 1.9 + w * 3.4 + 7.0, 6) * 2.0 - 1.0), 5.0), wall = smoothstep(0.42, 0.66, gas);
        float l = 1.9 / (0.5 + dot(p.xy - s0.xy, p.xy - s0.xy) + abs(z - s0.z)) + 1.3 / (0.5 + dot(p.xy - s1.xy, p.xy - s1.xy) + abs(z - s1.z)) + 1.3 / (0.5 + dot(p.xy - s2.xy, p.xy - s2.xy) + abs(z - s2.z));
        vec3 col = mix(Other.rgb, Tint.rgb, smoothstep(0.36, 0.62, fbm3(q * 0.9 + 3.0 + w, 4)));
        float ink = smoothstep(0.52, 0.66, fbm3(vec3(p.x * 0.75, p.y * 0.30 + 2.0, f * 5.0 + Seed) + w * 1.2, 5)) * step(f, 2.5);
        float rim = smoothstep(0.0, 0.5, ink) * smoothstep(1.0, 0.5, ink);
        c = mix(c, col * (0.015 + 0.10 * gas), wall * 0.62);
        c += col * (fold * (0.10 + 0.75 * l) + wall * gas * 0.22 * l) + mix(col, vec3(1.0, 0.85, 0.7), 0.6) * fold * fold * l * 0.7;
        c = mix(c, vec3(0.010, 0.006, 0.012) + col * 0.03, ink * 0.93) + mix(col, vec3(1.0, 0.8, 0.6), 0.5) * rim * l * 0.55;
        if (k == 0 || k == 2) {
            vec3 st = k == 0 ? s0 : s1;
            for (int j = 0; j < 2; j++) {
                if (j == 1) { if (k == 0) break; st = s2; }
                vec3 m = normalize(st - o) - d;
                float r = length(m), g = k == 0 ? 1.0 : 0.55;
                c += vec3(1.0, 0.94, 0.88) * g * (0.00022 / (r * r + 0.00005) + 0.7 * exp(-abs(m.x) * 520.0) * exp(-abs(m.y) * 15.0) + 0.7 * exp(-abs(m.y) * 520.0) * exp(-abs(m.x) * 11.0));
            }
        }
    }
    return vec4(c, 1.0);
}

// ---- 2: above the clouds; the lightning walks inside them, and one bolt comes up
vec4 storm(vec3 o, vec3 d) {
    vec3 moonAt = normalize(vec3(0.35, 0.42, 1.0)), c = heaven(d) * 0.8;
    float m = dot(d, moonAt);
    c += vec3(0.85, 0.92, 1.0) * (smoothstep(0.9990, 0.9993, m) * 2.2 * (0.7 + 0.3 * noise3(d * 90.0)) + pow(max(m, 0.0), 260.0) * 0.5 + pow(max(m, 0.0), 14.0) * 0.07);
    float beat = floor(Clock * 1.7), go = fract(Clock * 1.7), fl = exp(-go * 5.0) * (0.6 + 0.4 * sin(go * 60.0));
    vec3 at = vec3((hash1(beat) - 0.5) * 26.0, -1.4, 9.0 + hash1(beat + 3.0) * 20.0), at2 = vec3((hash1(beat + 7.0) - 0.5) * 30.0, -1.6, 14.0 + hash1(beat + 9.0) * 16.0);
    if (d.y < 0.12) {
        float t0 = max((0.9 - o.y) / d.y, 0.0), t = d.y < 0.0 ? t0 : 0.0, clear = 1.0;
        t += 0.4 * hash3(vec3(gl_FragCoord.xy, Clock));
        for (int i = 0; i < 58; i++) {
            vec3 p = o + d * t;
            float st = 0.16 + t * 0.028;
            if (p.y < 1.0 && p.y > -4.0) {
                vec3 q = p * vec3(0.42, 0.62, 0.42) + vec3(Clock * 0.05, 0.0, Clock * 0.02);
                float hgt = fbm3(vec3(q.x * 0.7, 0.0, q.z * 0.7), 4) * 3.4 - 2.2, den = smoothstep(0.0, 0.9, hgt - p.y + (fbm3(q * 2.2, 5) - 0.5) * 2.3);
                if (den > 0.01) {
                    float lit = clamp((hgt - p.y) * -0.7 + 0.75, 0.0, 1.0);
                    vec3 col = mix(vec3(0.020, 0.028, 0.055), vec3(0.34, 0.42, 0.60), lit * lit) + Tint.rgb * 0.03;
                    col += mix(Tint.rgb, vec3(1.0), 0.45) * fl * (5.0 / (1.2 + dot(p - at, p - at)) + 3.0 / (1.6 + dot(p - at2, p - at2)));
                    float a = 1.0 - exp(-den * st * 1.9);
                    c = mix(c, c, 1.0);
                    c = clear > 0.0 ? c - c * a * clear + col * a * clear + (c * 0.0) : c;
                    clear *= 1.0 - a;
                }
            }
            t += st;
            if (clear < 0.02 || t > 70.0) break;
        }
    }
    float strike = smoothstep(0.35, 0.42, Age) * (1.0 - smoothstep(0.62, 0.95, Age));
    if (strike > 0.0) {                                             // the bolt that goes up
        for (int k = 0; k < 3; k++) {
            float f = float(k), z = 11.0, s = (z - o.z) / d.z;
            vec3 p = o + d * s;
            float y = p.y + 1.0, seg = y * 1.3, w = 0.0;
            for (int j = 0; j < 5; j++) w += (noise3(vec3(seg * pow(2.0, float(j)), f * 9.0 + floor(Clock * 9.0), Seed)) - 0.5) * 1.5 / pow(1.9, float(j));
            float x = p.x - 1.2 - w * (0.6 + 0.10 * y) - f * 0.55 * max(y - 2.0 * f, 0.0) * 0.32 * (mod(f, 2.0) * 2.0 - 1.0), on = smoothstep(-0.9, 1.6, y) * (k == 0 ? 1.0 : smoothstep(2.0 * f, 2.0 * f + 0.5, y) * 0.35);
            c += mix(Tint.rgb, vec3(1.0), 0.6) * strike * on * (0.0011 / (x * x + 0.0011) * 1.4 + 0.12 * exp(-abs(x) * 2.6));
        }
    }
    return vec4(c, 1.0);
}

// ---- 3: the lights over the ice
vec4 lights(vec3 o, vec3 d) {
    vec3 c = vec3(0.0), e = d;
    float ice = 0.0, far_ = 0.0;
    vec3 n = vec3(0.0, 1.0, 0.0);
    if (d.y < 0.0) {
        far_ = max(o.y, 0.2) / -d.y;
        vec3 p = o + d * far_;
        vec2 w = p.xz * 0.42, id = floor(w);                        // plates of ice: how near the next one's edge is
        float a1 = 9.0, a2 = 9.0;
        for (int k = 0; k < 9; k++) { vec2 g = id + vec2(mod(float(k), 3.0) - 1.0, floor(float(k) / 3.0) - 1.0), at = g + 0.5 + 0.42 * (hash33(vec3(g, 2.0)).xy * 2.0 - 1.0); float q = length(w - at); a2 = min(a2, max(q, a1)); a1 = min(a1, q); }
        float crack = exp(-(a2 - a1) * 46.0) + 0.25 * exp(-(a2 - a1) * 9.0);
        n = normalize(vec3((noise3(vec3(p.xz * 3.0, 1.0)) - 0.5) * 0.07, 1.0, (noise3(vec3(p.xz * 3.0, 7.0)) - 0.5) * 0.07));
        e = reflect(d, n);
        e.y = abs(e.y) + 0.004;
        ice = crack;
    }
    vec3 s = heaven(e) * 0.8, a = vec3(0.0);
    for (int i = 0; i < 46; i++) {
        float h = 5.0 + 0.30 * (float(i) + hash3(vec3(gl_FragCoord.xy, Clock))) * (1.0 + float(i) * 0.012);
        vec3 p = e * (h / max(e.y, 0.03));
        if (length(p.xz) > 95.0) continue;
        vec2 q = p.xz * 0.045;
        q += 0.55 * vec2(noise3(vec3(q * 1.3, Clock * 0.05)), noise3(vec3(q.yx * 1.3 + 7.0, Clock * 0.06)));
        float curtain = pow(1.0 - abs(noise3(vec3(q * 1.5, Clock * 0.03 + Seed)) * 2.0 - 1.0), 26.0) * 1.7 + 0.6 * pow(1.0 - abs(noise3(vec3(q * 2.6 + 5.0, Clock * 0.04)) * 2.0 - 1.0), 34.0);
        float fold = 0.55 + 0.75 * noise3(vec3(q * 26.0, Clock * 0.35)), up = float(i) / 46.0;
        vec3 col = mix(Tint.rgb, Other.rgb, smoothstep(0.12, 0.85, up)) + vec3(1.0) * exp(-up * 16.0) * 0.4;
        a += col * curtain * fold * exp(-up * 3.4) * exp(-length(p.xz) * 0.018) * 0.16;
    }
    c = s + a * (0.55 + 0.75 * smoothstep(0.0, 0.5, Age));
    float ridge = 0.05 + 0.11 * fbm3(vec3(atan(e.x, e.z) * 4.0, 1.0, Seed), 5) * (0.4 + 0.9 * abs(e.x));
    float mount = smoothstep(ridge, ridge - 0.004, e.y);
    c = mix(c, vec3(0.010, 0.016, 0.030) + a * 0.05 + mix(Tint.rgb, vec3(1.0), 0.4) * 0.05 * smoothstep(0.06, 0.0, ridge - e.y), mount);
    if (d.y < 0.0) {
        float f = 0.10 + 0.75 * pow(1.0 - max(-d.y, 0.0), 4.0);
        c = c * f + vec3(0.004, 0.012, 0.022) + mix(Tint.rgb, vec3(0.8, 0.95, 1.0), 0.5) * ice * 0.34 * exp(-far_ * 0.07);
    }
    return vec4(c, 1.0);
}

// ---- 4: a trunk of threads that wind upward, a crown of light, petals of it that fall
vec4 tree(vec3 o, vec3 d) {
    vec3 c = heaven(d) * 0.5 + mix(Tint.rgb, Other.rgb, 0.5) * 0.05 * exp(-abs(d.y) * 3.0);
    float t0 = -dot(o.xz, d.xz) / max(dot(d.xz, d.xz), 1.0e-4), t = max(t0 - 7.0, 0.05), st = 14.0 / 60.0;
    t += st * hash3(vec3(gl_FragCoord.xy, Clock));
    vec3 wood = mix(Tint.rgb, vec3(1.0, 0.92, 0.7), 0.45), leaf = mix(Other.rgb, Tint.rgb, 0.25);
    float grown = smoothstep(0.0, 0.7, Age) * 11.0;
    for (int i = 0; i < 60; i++) {
        vec3 p = o + d * t;
        float y = p.y, r = length(p.xz), flare = 0.34 + 0.9 * exp(-max(y, 0.0) * 1.1) + 0.05 * y * y * smoothstep(2.0, 6.0, y), a = atan(p.z, p.x), alive = smoothstep(grown, grown - 1.4, y);
        for (int k = 0; k < 3; k++) {
            float f = float(k), n = 5.0 + 2.0 * f, tw = a * n + (f - 1.0) * 2.2 * y + 3.0 * noise3(vec3(y * 0.6, f, Seed)) + Clock * (0.5 - 0.3 * f);
            float R = flare * (0.55 + 0.30 * f), w = length(vec2(r - R * (1.0 + 0.10 * sin(tw * 0.5)), (abs(fract(tw / 6.28319) - 0.5)) * 6.28319 * R / n));
            c += wood * alive * 0.0030 / (w * w + 0.0016) * st * smoothstep(-0.4, 0.2, y) * smoothstep(8.4, 5.0, y);
        }
        vec3 q = p - vec3(0.0, 6.6, 0.0);
        float crown = length(q * vec3(0.62, 1.22, 0.62)) - 3.1 + 1.8 * (fbm3(p * 0.75 + vec3(0.0, -Clock * 0.03, Seed), 4) - 0.5), open = smoothstep(0.42, 0.95, Age);
        float den = smoothstep(0.5, -0.9, crown) * open;
        c += leaf * den * pow(fbm3(p * 1.9 + 4.0, 5), 4.0) * 2.4 * st + mix(leaf, vec3(1.0), 0.4) * pow(noise3(p * 4.6 + vec3(0.0, Clock * 0.12, 0.0)), 13.0) * den * 9.0 * st;
        vec3 fp = p * 1.15 + vec3(0.35 * sin(Clock * 0.5 + p.y), Clock * 0.42, 0.0), id = floor(fp), h = hash33(id);
        if (h.x > 0.80 && y > -0.5 && y < 6.5 && r < 6.0) { float w = length((fract(fp) - 0.2 - 0.6 * h.yzx) * vec3(1.0, 1.7, 1.0)); c += mix(leaf, vec3(1.0), 0.4) * open * 0.0011 / (w * w + 0.0009) * st * 2.0; }
        t += st;
    }
    if (d.y < 0.0 && o.y > 0.0) {                                   // it stands on water: rings go out from its foot
        vec3 p = o + d * (-o.y / d.y);
        float r = length(p.xz);
        c += wood * (0.5 + 0.5 * sin(r * 5.5 - Clock * 2.4)) * exp(-r * 0.42) * 0.22 * smoothstep(0.0, 0.2, Age) + leaf * exp(-r * 0.22) * 0.05;
    }
    return vec4(c, 1.0);
}

// ---- 5: far down, looking up: the light comes in shafts, and gets less
vec4 deep(vec3 o, vec3 d) {
    float down = smoothstep(0.0, 1.0, Age), up = max(d.y, 0.0);
    vec3 water = mix(vec3(0.002, 0.012, 0.030), mix(Tint.rgb, vec3(0.05, 0.42, 0.62), 0.45) * 0.55, pow(0.5 + 0.5 * d.y, 4.6)) * mix(0.75, 0.25, down), c = water;
    if (d.y > 0.02) {
        vec2 p = o.xz + d.xz * (6.0 + 7.0 * down) / d.y;
        float w = 0.0;
        for (int i = 0; i < 3; i++) {
            float f = float(i);
            vec2 q = p * (0.45 + 0.38 * f) + vec2(Clock * 0.22, -Clock * 0.16) * (1.0 + f);
            vec2 id = floor(q);
            float a1 = 9.0, a2 = 9.0;
            for (int k = 0; k < 9; k++) { vec2 g = id + vec2(mod(float(k), 3.0) - 1.0, floor(float(k) / 3.0) - 1.0), at = g + 0.5 + 0.45 * sin(Clock * 0.7 + 6.28319 * hash33(vec3(g, f)).xy); float e = length(q - at); a2 = min(a2, max(e, a1)); a1 = min(a1, e); }
            w += (pow(a1, 3.0) * 0.9 + exp(-(a2 - a1) * 11.0) * 0.55) / (1.0 + f);
        }
        c += mix(Tint.rgb, vec3(0.85, 1.0, 1.0), 0.7) * w * 0.50 * exp(-length(p) * 0.17) * mix(1.0, 0.4, down) * smoothstep(0.02, 0.3, d.y);
        c += vec3(0.8, 1.0, 1.0) * exp(-length(p) * 0.42) * 1.0 * mix(1.0, 0.5, down);
    }
    float t = 0.3 * hash3(vec3(gl_FragCoord.xy, Clock)), sh = 0.0;
    for (int i = 0; i < 30; i++) {
        vec3 p = o + d * t;
        vec2 q = p.xz - vec2(0.18, 0.26) * p.y;
        sh += pow(noise3(vec3(q * 0.95, Clock * 0.10)), 5.0) * exp(-t * 0.11) * smoothstep(-6.0, 5.0, p.y);
        vec3 id = floor(p * 1.7 + vec3(0.0, -Clock * 0.25, 0.0)), h = hash33(id);
        if (h.x > 0.86) { float w = length(fract(p * 1.7 + vec3(0.0, -Clock * 0.25, 0.0)) - 0.2 - 0.6 * h); c += mix(Tint.rgb, vec3(1.0), 0.5) * 0.0005 / (w * w + 0.0008) * exp(-t * 0.18); }
        t += 0.34;
    }
    c += mix(Tint.rgb, vec3(0.8, 1.0, 1.0), 0.45) * sh * 0.34 * mix(1.0, 0.45, down);
    return vec4(c, 1.0);
}

// ---- 6: a room of mirrors that looks into itself: frames within frames, each turned a little on the last, and what is in them comes back changed
vec4 mirrors(vec3 o, vec3 d) {
    vec3 c = vec3(0.0);
    vec2 p = Lens.x < 0.0 ? (d.z > -0.45 ? d.xy / (d.z + 0.55) : normalize(d.xy + 1.0e-4) * 20.0) : vec2(dot(d, CamX), dot(d, CamY)) / max(dot(d, CamZ), 0.05) + o.xy * 0.03;
    float go = Clock * 0.10 + Age * 1.4, sides = 6.0 + 2.0 * floor(hash1(Seed) * 3.0);
    for (int i = 0; i < 15; i++) {
        float f = fract((float(i) + fract(go)) / 15.0), z = exp(-(1.0 - f) * 4.6) * 3.4, id = float(i) - floor(go);
        float turn = 0.42 * sin(go * 0.7 + (1.0 - f) * 3.2) + hash1(id) * 0.35 + (1.0 - f) * 1.1;
        vec2 q = rot(turn) * p / z;
        float a = atan(q.y, q.x), sec = 6.28319 / sides, b = abs(mod(a, sec) - sec * 0.5), r = length(q);
        vec2 k = vec2(cos(b), sin(b)) * r;                          // one leaf of it, and its mirror
        float edge = k.x - 0.92, line = exp(-abs(edge) * 70.0) + 0.6 * exp(-abs(edge + 0.055) * 120.0) + 0.5 * exp(-abs(k.y - (0.92 - k.x) * 0.9) * 90.0) * step(k.x, 0.92) * step(0.45, k.x);
        float lace = 0.0;
        vec2 g = k * 3.1 + vec2(0.0, hash1(id + 3.0) * 4.0);
        for (int j = 0; j < 4; j++) { g = abs(g) / clamp(dot(g, g), 0.18, 1.4) - vec2(0.78, 0.52 + 0.12 * sin(go + id)); lace += exp(-abs(g.x * g.y) * 26.0) * 0.5; }
        float in_ = smoothstep(0.02, -0.02, edge) * smoothstep(0.30, 0.62, k.x), near = smoothstep(0.0, 0.25, f) * smoothstep(1.0, 0.80, f);
        vec3 film = 0.5 + 0.5 * cos(6.28319 * (r * 0.9 + id * 0.17 + vec3(0.0, 0.10, 0.22)) + go * 2.0), col = mix(mix(Tint.rgb, Other.rgb, hash1(id * 1.7)), film, 0.30);
        c = mix(c, c * 0.55, in_ * 0.35 * near);
        c += col * near * (line * 1.25 + lace * in_ * 0.24 + in_ * 0.035);
        c += vec3(1.0) * near * exp(-abs(edge) * 240.0) * 0.5;
    }
    float r = length(p);
    c += mix(vec3(1.0), Tint.rgb, 0.35) * (0.0035 / (r * r + 0.0022) * (0.4 + Age) + exp(-r * 7.0) * 0.30);
    return vec4(c, 1.0);
}

// ---- 7: the road between one place and another
vec4 road(vec3 o, vec3 d) {
    float a = atan(d.y, d.x), r = length(d.xy) / max(d.z + (Lens.x < 0.0 ? 0.6 : 0.0), 0.05), z = 0.75 / max(r, 0.004), quick = mix(3.0, 15.0, smoothstep(0.0, 0.8, Age));
    vec3 c = vec3(0.0);
    a += 0.35 * sin(z * 0.18 + Clock * 0.4) + z * 0.045;
    for (int i = 0; i < 3; i++) {
        float f = float(i), n = 90.0 + 70.0 * f, cell = floor(a / 6.28319 * n), h = hash1(cell + f * 71.0), at = fract(z * (0.028 + 0.018 * f) + Clock * quick * 0.022 * (0.5 + h) + h * 9.0);
        float x = abs(fract(a / 6.28319 * n) - 0.5), s = smoothstep(0.5, 0.0, x) * smoothstep(0.0, 0.10, at) * pow(1.0 - at, 3.0) * step(0.45, h);
        c += mix(mix(Tint.rgb, Other.rgb, hash1(cell * 3.0)), vec3(1.0), 0.35 * s) * s * (1.9 - 0.4 * f) * smoothstep(0.03, 0.35, r);
    }
    vec2 w = vec2(a * 1.6, z * 0.30 + Clock * quick * 0.09);
    float wall = fbm3(vec3(cos(a) * 1.5, sin(a) * 1.5, w.y) + 0.8 * noise3(vec3(cos(a) * 2.0, sin(a) * 2.0, w.y * 1.7)), 5), vein = pow(1.0 - abs(fbm3(vec3(cos(a) * 2.4, sin(a) * 2.4, w.y * 1.5 + 6.0), 5) * 2.0 - 1.0), 12.0);
    c += mix(Other.rgb, Tint.rgb, wall) * pow(wall, 3.0) * 1.5 * smoothstep(0.0, 0.7, r) + mix(Tint.rgb, vec3(1.0), 0.5) * vein * 0.75 * smoothstep(0.05, 0.6, r);
    float heart = mix(0.03, 0.22, smoothstep(0.6, 1.0, Age));
    c += mix(vec3(1.0), Tint.rgb, 0.25) * (exp(-r / heart) * 3.2 + exp(-r * 3.0) * 0.35);
    return vec4(c, 1.0);
}

void main() {
    vec3 d = way(vUv);
    int k = int(Kind + 0.5);
    vec4 c = k == 0 ? hall(CamP, d) : k == 1 ? cradle(CamP, d) : k == 2 ? storm(CamP, d) : k == 3 ? lights(CamP, d) : k == 4 ? tree(CamP, d) : k == 5 ? deep(CamP, d) : k == 6 ? mirrors(CamP, d) : road(CamP, d);
    fragColor = seen(c.rgb, c.a);
}
