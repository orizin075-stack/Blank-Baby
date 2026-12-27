#version 150

// The heavenly bodies: 0 what light cannot leave; 1 a world that is cut in two; 2 the sun put out; 3 the great wheel of stars; 4 the face of a star; 5 a red moon over black water.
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


vec3 fire(float x) { return clamp(vec3(x * 2.6, x * x * 1.55, x * x * x * 1.05), 0.0, 6.0); }

// ---- 0: the light bends round it, so that the disc behind it stands over it like an arch
vec4 hole(vec3 o, vec3 d) {
    vec3 p = o, v = d, h = cross(p, v), c = vec3(0.0);
    float h2 = dot(h, h), clear = 1.0, nearest = 99.0;
    bool in_ = false;
    for (int i = 0; i < 110; i++) {
        float r = length(p);
        nearest = min(nearest, r);
        if (r < 1.0) { in_ = true; break; }
        if (r > 34.0 && dot(p, v) > 0.0) break;
        float st = clamp(r * 0.12, 0.05, 1.6);
        vec3 q = p + v * st;
        if (p.y * q.y < 0.0) {                          // it has gone through the disc
            vec3 m = mix(p, q, p.y / (p.y - q.y));
            float a = length(m.xz);
            if (a > 2.35 && a < 10.5) {
                float w = 3.1 / pow(a, 1.5), turn = atan(m.z, m.x) + Clock * w * 1.6;
                float grain = fbm3(vec3(cos(turn) * a * 0.55, sin(turn) * a * 0.55, a * 2.6), 5), thread = noise3(vec3(a * 14.0, turn * 1.3, 4.0));
                float heat = pow(2.35 / a, 0.85) * (0.35 + 1.15 * grain) * (0.75 + 0.5 * thread);
                float dop = 1.0 + 0.62 * dot(normalize(vec3(-m.z, 0.0, m.x)), -v) / sqrt(a * 0.42);
                float den = smoothstep(2.35, 2.9, a) * smoothstep(10.5, 5.0, a) * clamp(0.25 + 1.4 * grain, 0.0, 1.0);
                vec3 glow = mix(fire(heat * dop), Tint.rgb * heat * dop * 2.2, 0.55) * pow(dop, 2.2);
                c += clear * den * glow * 1.5;
                clear *= 1.0 - 0.72 * den;
            }
        }
        v += -1.5 * h2 * p / pow(r, 5.0) * st;
        p = q;
    }
    if (!in_) c += pow(clear, 7.0) * mix(vec3(1.0), Tint.rgb, 0.4) * exp(-pow((nearest - 1.54) * 16.0, 2.0)) * 0.9;
    if (!in_) c += clear * heaven(normalize(v)) * 0.9;
    return vec4(c, 1.0);
}

// ---- 1: seas, land, cloud, its air at the rim, the lamps on its dark side; from Age .45 on a line of light goes over it and the halves part
vec3 land(vec3 n, vec3 sun, out float lamp) {
    float hgt = fbm3(n * 2.1 + Seed * 3.0, 6), wet = smoothstep(0.50, 0.485, hgt), lat = abs(n.y);
    vec3 dry = mix(vec3(0.10, 0.17, 0.06), vec3(0.42, 0.33, 0.20), smoothstep(0.5, 0.64, hgt + 0.1 * noise3(n * 9.0)));
    dry = mix(dry, vec3(0.85, 0.89, 0.95), smoothstep(0.70, 0.84, lat + 0.18 * (hgt - 0.5)));
    vec3 sea = mix(vec3(0.010, 0.040, 0.11), vec3(0.03, 0.16, 0.25), smoothstep(0.40, 0.5, hgt));
    float day = dot(n, sun), cl = smoothstep(0.50, 0.74, fbm3(n * 3.2 + vec3(Clock * 0.006, 0.0, fbm3(n * 2.0, 3) * 1.4), 6));
    vec3 c = mix(dry, sea, wet);
    lamp = (1.0 - wet) * (1.0 - cl) * smoothstep(0.05, -0.18, day) * smoothstep(0.62, 0.85, noise3(n * 38.0)) * smoothstep(0.45, 0.7, noise3(n * 7.0 + 4.0));
    c = mix(c, vec3(0.92), cl * 0.92);
    return c * (0.012 + 1.35 * smoothstep(-0.08, 0.75, day));
}

vec4 world(vec3 o, vec3 d) {
    vec3 sun = normalize(vec3(0.72, 0.35, -0.55)), n = normalize(vec3(0.42, 0.86, 0.28)), c = vec3(0.0);
    float part = smoothstep(0.50, 1.0, Age), gap = part * part * 0.42, line = smoothstep(0.38, 0.47, Age), best = 1.0e5, solid = 0.0;
    vec3 col = heaven(d) + vec3(1.0, 0.93, 0.82) * (pow(max(dot(d, sun), 0.0), 900.0) * 9.0 + pow(max(dot(d, sun), 0.0), 18.0) * 0.16);
    float rim = 0.0;
    for (int s = 0; s < 2; s++) {
        float g = s == 0 ? 1.0 : -1.0;
        vec3 at = n * g * gap;
        vec2 t = ball(o, d, at, 1.0);
        if (t.y > 0.0) {
            vec3 p = o + d * t.x - at;
            if (dot(p, n) * g >= 0.0 && t.x > 0.0 && t.x < best) {
                best = t.x;
                float lamp, e = dot(p, n) * g;
                col = land(p, sun, lamp) + vec3(1.0, 0.72, 0.38) * lamp * 1.6;
                float f = pow(1.0 - max(dot(p, -d), 0.0), 3.0);
                col += vec3(0.25, 0.50, 1.0) * f * (0.05 + 0.9 * smoothstep(-0.25, 0.5, dot(p, sun)));
                float crack = pow(1.0 - abs(noise3(p * 5.0 + 1.6 * noise3(p * 11.0) + 9.0) * 2.0 - 1.0), 22.0) * smoothstep(0.17 * line, 0.0, e);
                col += mix(Tint.rgb, vec3(1.0), 0.35) * (exp(-e * 60.0) * 5.0 * line + crack * 3.0 * line + exp(-e * 9.0) * 0.35 * line);
            }
            float w = dot(d, n);                                    // the cut itself: crust, mantle, a heart that still burns
            float q = -dot(o - at, n) / w;
            vec3 m = o + d * q - at;
            float r = length(m);
            if (abs(w) > 1.0e-4 && q > 0.0 && q < best && r < 1.0 && w * g > 0.0) {
                best = q;
                float x = fbm3(m * 5.0 + 2.0, 4), core = smoothstep(0.62, 0.0, r + 0.12 * (x - 0.5));
                col = mix(vec3(0.95, 0.24, 0.05) * (0.35 + 1.1 * x), vec3(1.0, 0.80, 0.42) * 2.6, core) * smoothstep(1.0, 0.90, r) + vec3(0.09, 0.05, 0.04);
                col += Tint.rgb * 0.5 * core;
            }
        }
        vec3 q0 = o - at;
        float b = dot(q0, d), near = sqrt(max(dot(q0, q0) - b * b, 0.0)), up = dot(q0 - d * b, n) * g;
        if (best > 9.0e4 && b < 0.0 && up > -0.02) rim += exp(-(near - 1.0) * 26.0) * smoothstep(-0.5, 0.5, dot(normalize(q0 - d * b), sun));
    }
    if (best > 9.0e4) {
        col += vec3(0.28, 0.55, 1.0) * rim * 0.8;
        float w = dot(o, n) / -dot(d, n);                           // between the halves: a sheet of light, and pieces of the world in it
        vec3 m = o + d * w;
        if (w > 0.0) col += mix(Tint.rgb, vec3(1.0), 0.25) * line * (exp(-max(length(m) - 1.0, 0.0) * mix(26.0, 3.4, part)) * (length(m) > 1.0 ? 1.0 : 0.25)) * exp(-abs(dot(d, n)) * 2.0) * (0.5 + noise3(m * 7.0)) * (3.0 - 1.6 * part);
    }
    if (gap > 0.0) {
        for (int i = 0; i < 26; i++) {
            vec3 h = hash33(vec3(float(i), 7.0, Seed)) - 0.5, side = normalize(cross(n, h + 0.01));
            vec3 at = side * (0.25 + 0.95 * h.x + 0.5) * (0.9 + part * 0.35) + n * h.y * gap * 1.8;
            vec2 t = ball(o, d, at, 0.012 + 0.03 * pow(h.z + 0.5, 3.0));
            if (t.x > 0.0 && t.x < best) { vec3 p = normalize(o + d * t.x - at); col = vec3(0.20, 0.15, 0.12) * (0.08 + max(dot(p, sun), 0.0)) + Tint.rgb * 0.5 * pow(1.0 - max(dot(p, -d), 0.0), 2.0); best = t.x; }
        }
    }
    return vec4(col, 1.0);
}

// ---- 2: the sun put out: a black disc slides before it, its crown of light stands out, and the last bead breaks through
vec4 eclipse(vec3 o, vec3 d) {
    vec2 p = d.z > 0.05 ? d.xy / d.z : normalize(d.xy + 1.0e-4) * 20.0;
    float s = 0.30, slide = mix(0.62, 0.0, smoothstep(0.0, 0.55, Age)), full = smoothstep(0.42, 0.60, Age);
    vec2 m = vec2(slide, slide * 0.32);
    float r = length(p), rm = length(p - m), a = atan(p.y, p.x);
    vec3 c = heaven(d) * (0.35 + 0.65 * full);
    float crown = 0.0;
    for (int i = 0; i < 4; i++) {
        float f = float(i);
        float ray = noise3(vec3(cos(a) * (2.2 + f * 2.7), sin(a) * (2.2 + f * 2.7), f * 7.0 + Clock * 0.05 + Seed)), long_ = 0.035 + 0.42 * pow(ray, 3.2);
        crown += exp(-max(r - s, 0.0) / long_) * (0.55 - 0.1 * f) * (0.6 + 0.8 * noise3(vec3(a * (9.0 + f * 9.0), r * 2.0 - Clock * 0.10, f)));
    }
    vec3 light = mix(vec3(1.0, 0.96, 0.90), Tint.rgb, 0.35);
    c += light * crown * (0.08 + 0.80 * full) + Tint.rgb * exp(-max(r - s, 0.0) * 5.0) * 0.30 * full;
    float disc = smoothstep(s + 0.004, s - 0.004, r);
    c = mix(c, vec3(1.0, 0.92, 0.74) * 7.0, disc);
    c += vec3(1.0, 0.85, 0.6) * exp(-max(r - s, 0.0) * 6.0) * 1.6 * (1.0 - full);
    float moon = smoothstep(s * 1.03 + 0.003, s * 1.03 - 0.003, rm);
    float e = s * 1.03 - rm, pro = pow(noise3(vec3(cos(a) * 6.0, sin(a) * 6.0, Clock * 0.12)), 5.0) * 2.4;
    c = mix(c, vec3(0.004, 0.004, 0.008) + Tint.rgb * 0.05 * smoothstep(0.10, 0.0, e), moon);
    c += vec3(1.0, 0.30, 0.34) * pro * exp(-abs(r - s * 1.035) * 60.0) * full * (1.0 - moon);
    float bead = smoothstep(0.80, 0.93, Age);                        // the bead
    vec2 bp = vec2(cos(2.45), sin(2.45)) * s * 1.02;
    float q = length(p - bp);
    c += light * bead * (0.020 / (q * q + 0.004) * (0.35 + bead) + exp(-abs((p - bp).y) * 90.0) * exp(-abs((p - bp).x) * 2.4) * 2.2 + exp(-abs((p - bp).x) * 120.0) * exp(-abs((p - bp).y) * 5.0));
    return vec4(c, 1.0);
}

// ---- 3: the wheel of stars, flown through
vec4 wheel(vec3 o, vec3 d) {
    vec3 c = heaven(d) * 0.55;
    float clear = 1.0, t0 = (0.55 - o.y) / d.y, t1 = (-0.55 - o.y) / d.y, a = max(min(t0, t1), 0.0), b = min(max(t0, t1), 60.0);
    if (b > a) {
        float st = (b - a) / 44.0, t = a + st * hash3(vec3(gl_FragCoord.xy, Clock));
        for (int i = 0; i < 44; i++) {
            vec3 p = o + d * t;
            float r = length(p.xz);
            if (r < 13.0) {
                float ang = atan(p.z, p.x), arm = cos(2.0 * (ang - 2.35 * log(r + 0.35) + Clock * 0.05)), body = exp(-r * 0.27);
                float thick = exp(-abs(p.y) * (4.0 + r * 0.3)), dust = fbm3(vec3(p.x * 0.9, p.y * 3.0, p.z * 0.9) + 3.0, 4);
                float den = (pow(0.5 + 0.5 * arm, 2.0) * 2.1 + 0.34) * body * thick * smoothstep(0.24, 0.72, dust + 0.12) * smoothstep(13.0, 9.0, r);
                float knot = pow(noise3(p * vec3(5.2, 8.0, 5.2) + 8.0), 14.0) * pow(0.5 + 0.5 * arm, 3.0) * thick * body * 60.0 + pow(noise3(p * 23.0), 12.0) * den * 9.0;
                vec3 col = mix(mix(Tint.rgb, vec3(0.62, 0.74, 1.0), 0.5), vec3(1.0, 0.80, 0.55), exp(-r * 0.55));
                c += clear * (col * den * 1.5 + mix(Other.rgb, vec3(1.0, 0.45, 0.62), 0.5) * knot) * st;
                c += clear * vec3(1.0, 0.82, 0.58) * (exp(-dot(p * vec3(1.0, 1.9, 1.0), p) * 2.6) * 3.0 + exp(-length(p) * 1.1) * 0.16 * exp(-abs(p.y) * 2.0)) * st;
                clear *= exp(-den * st * 0.55 - smoothstep(0.62, 0.8, dust) * thick * body * st * 1.3);
            }
            t += st;
        }
    }
    return vec4(c, 1.0);
}

// ---- 4: the face of a star: it boils, throws arches of itself out into the dark, and swells toward the end
vec4 star(vec3 o, vec3 d) {
    vec3 c = heaven(d) * 0.4;
    float big = 1.0 + 0.10 * smoothstep(0.55, 1.0, Age);
    vec2 t = ball(o, d, vec3(0.0), big);
    float b = dot(o, d), near = sqrt(max(dot(o, o) - b * b, 0.0));
    vec3 hot = mix(vec3(1.0, 0.42, 0.10), Tint.rgb, 0.35);
    if (t.x > 0.0) {
        vec3 p = (o + d * t.x) / big, q = p * 3.4 + vec3(0.0, Clock * 0.04, 0.0);
        q += 0.7 * vec3(fbm3(q + Clock * 0.06, 4), fbm3(q.zxy - Clock * 0.05, 4), fbm3(q.yzx + 5.0, 4));
        float cell = fbm3(q * 1.7, 6), vein = pow(1.0 - abs(fbm3(p * 8.0 + q * 0.9, 6) * 2.0 - 1.0), 9.0) * smoothstep(0.42, 0.62, cell), spot = smoothstep(0.40, 0.29, fbm3(p * 1.9 + Seed, 4)), mu = max(dot(p, -d), 0.0);
        c = fire(0.10 + 0.78 * cell + 0.30 * vein + 0.22 * (noise3(p * 34.0 + Clock * 0.2) - 0.5)) * mix(vec3(1.0), Tint.rgb * 1.6, 0.35) * (0.30 + 0.80 * pow(mu, 0.6)) * (1.0 - 0.9 * spot) + hot * pow(1.0 - mu, 2.6) * 1.2;
        c += vec3(1.0, 0.85, 0.6) * pow(vein, 3.0) * 0.9;
    } else {
        vec3 q = normalize(o - d * b);
        float h = near / big - 1.0, x = fbm3(q * 4.0 + vec3(0.0, 0.0, Clock * 0.07), 5);
        c += hot * (exp(-h * 9.0) * 1.2 + exp(-h * 2.2) * 0.28) * (0.5 + x);
        for (int i = 0; i < 9; i++) {                               // the arches
            vec3 u = normalize(hash33(vec3(float(i), Seed, 3.0)) - 0.5), w = normalize(cross(u, hash33(vec3(float(i), 9.0, Seed)) - 0.5));
            float R = 0.10 + 0.24 * pow(hash1(float(i) + Seed), 1.6), s = -dot(o - u * big * 0.97, cross(u, w)) / dot(d, cross(u, w));
            vec3 m = o + d * s - u * big * 0.97;
            float r = length(m), g = noise3(vec3(atan(dot(m, w), dot(m, u)) * 5.0 - Clock * 0.5, r * 9.0, float(i)));
            float up = max(dot(m, u), 0.0), wide = 0.5 + 0.5 * up / R;
            if (s > 0.0) c += fire(0.70) * 1.7 * smoothstep(0.0, 0.03, up) * (exp(-abs(r - R * (0.92 + 0.22 * g)) * 70.0) * 1.1 + exp(-max(R - r, 0.0) * 13.0) * step(r, R * 1.05) * 0.22 + exp(-abs(r - R * (0.70 + 0.3 * g)) * 60.0) * 0.5) * (0.25 + 1.3 * g) * wide;
        }
    }
    return vec4(c, 1.0);
}

// ---- 5: a red moon, too near, over black water that lies still until it is struck
vec3 above(vec3 d) {
    vec3 at = normalize(vec3(0.0, 0.27, 1.0)), x = vec3(1.0, 0.0, 0.0), y = cross(at, x);
    vec2 p = vec2(dot(d, x), dot(d, y)) / 0.245;
    float r = length(p);
    vec3 c = heaven(d) * 0.55 + Tint.rgb * (0.10 * exp(-max(d.y, 0.0) * 7.0) + 0.22 * exp(-max(r - 1.0, 0.0) * 1.5));
    if (r < 1.0) {
        vec3 n = vec3(p, sqrt(1.0 - r * r));
        float sea = smoothstep(0.42, 0.62, fbm3(n * 1.7 + Seed, 5)), pit = fbm3(n * 9.0, 4);
        c = Tint.rgb * (0.85 + 0.55 * pit) * mix(1.15, 0.30, sea) * (0.30 + 0.85 * pow(n.z, 0.55)) * 1.10;
        float split = smoothstep(0.55, 0.95, Age), w = abs(p.x * 0.8 + p.y * 0.35 + 0.12 * (noise3(vec3(p * 5.0, 2.0)) - 0.5));
        c = mix(c, vec3(1.0, 0.86, 0.80) * 5.0, split * exp(-w * mix(90.0, 26.0, split)));
    }
    float cl = fbm3(vec3(d.x * 3.0 + Clock * 0.01, d.y * 16.0, 2.0), 5);
    c *= 1.0 - 0.75 * smoothstep(0.48, 0.72, cl) * exp(-pow((d.y - 0.16) * 9.0, 2.0));
    return c;
}

vec4 moon(vec3 o, vec3 d) {
    if (d.y > 0.0) return vec4(above(d), 1.0);
    float t = max(o.y, 0.2) / -d.y;
    vec3 p = o + d * t;
    float wave = Age * 26.0, r = length(p.xz - vec2(0.0, 7.0)), ring = sin(r * 5.0 - Clock * 7.0) * exp(-abs(r - wave) * 0.5) * smoothstep(0.02, 0.1, Age);
    vec3 n = normalize(vec3((noise3(vec3(p.xz * vec2(1.4, 5.0), Clock * 0.5)) - 0.5) * 0.10 + ring * 0.05, 1.0, (noise3(vec3(p.xz * vec2(1.6, 4.0) + 9.0, Clock * 0.45)) - 0.5) * 0.16 + ring * 0.05) * vec3(1.0, 1.0, 1.0));
    vec3 v = reflect(d, n);
    v.y = abs(v.y);
    float f = 0.10 + 0.90 * pow(1.0 - max(dot(-d, n), 0.0), 4.0);
    return vec4(mix(above(normalize(v)) * f + vec3(0.002, 0.002, 0.004), Tint.rgb * 0.10, 1.0 - exp(-t * 0.012)), 1.0);
}

void main() {
    vec3 d = way(vUv);
    int k = int(Kind + 0.5);
    vec4 c = k == 0 ? hole(CamP, d) : k == 1 ? world(CamP, d) : k == 2 ? eclipse(CamP, d) : k == 3 ? wheel(CamP, d) : k == 4 ? star(CamP, d) : moon(CamP, d);
    fragColor = seen(c.rgb, c.a);
}
