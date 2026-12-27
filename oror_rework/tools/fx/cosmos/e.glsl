#version 150

// Films of their own (3): 0 獄華, 1 メルリヌス, 2 淵煌, 3 クールマ, 4 テイア, 5 バハムート, 6 ヌン, 7 アルカナ.
#moj_import <scene>

// ---- 0: a flower of glass at a window. He may not touch the garden; where he does, red ones open, a thousand, and fall
float lily(vec2 q, float open, float n) {                           // a flower of thin petals that curl back
    float r = length(q), a = atan(q.x, q.y), d = 9.0;
    for (int i = 0; i < 9; i++) { float f = float(i), b = (f - 4.0) * 0.36 * open + 0.05 * sin(n + f * 3.0); vec2 w = vec2(sin(b), cos(b)); float x = dot(q, w), y = dot(q, vec2(w.y, -w.x)), cu = 0.42 * open * x * x * sign(f - 4.0 + 0.01) * 1.6; d = min(d, max(abs(y - cu) - 0.034 * sin(clamp(x / (0.30 + 0.20 * open), 0.0, 1.0) * PI), max(-x, x - 0.30 - 0.20 * open))); }
    return d;
}
vec3 s0(vec2 p, float u) {
    p = p * mix(1.02, 0.86, u) + vec2(0.0, 0.02);
    float ill = win(0.38, 0.95, u);
    vec2 g = p + 0.012 * vec2(fb3(p * 6.0) - 0.5, 0.0);             // the garden, behind the pane
    vec3 c = mix(vec3(0.95, 0.90, 0.74), vec3(0.62, 0.80, 0.92), win(-0.1, 0.9, g.y));
    c = mix(c, vec3(0.62, 0.74, 0.56), cover(g.y - 0.10 - 0.30 * hill(g.x, 2.0, 1.2), 0.10));
    c = mix(c, vec3(0.44, 0.62, 0.36), cover(g.y + 0.10 - 0.18 * hill(g.x, 5.0, 2.0), 0.06));
    for (int i = 0; i < 46; i++) { float f = float(i); vec2 d = g - vec2(h1(f) * 3.6 - 1.8, -0.08 - 0.62 * h1(f + 1.0)); c = mix(c, 0.72 + 0.28 * cos(vec3(0.0, 1.6, 3.4) + f * 1.9), ex(length(d), 0.035 + 0.030 * h1(f + 2.0)) * 0.85); }
    c *= 1.0 - 0.40 * ill;
    float vein = 0.0;                                               // the curse goes over the pane from where he has touched it
    vec2 t = p - vec2(0.06, 0.06);
    float r = length(t), an = atan(t.y, t.x), reach_ = ill * 2.1;
    for (int i = 0; i < 3; i++) { float f = float(i), k = 5.0 + 4.0 * f, w = abs(fract(an / 6.28318 * k + 0.35 * (fb(vec2(r * 3.0, f * 9.0 + floor(an / 6.28318 * k))) - 0.5) * 2.0) - 0.5) / k * 6.28318 * r; vein += gl(w, 0.0045) * win(reach_, reach_ - 0.35, r) * step(0.03, r); }
    c = mix(c, vec3(0.055, 0.012, 0.055), min(vein, 1.0) * 0.92);
    c = mix(c, vec3(0.16, 0.02, 0.07), win(reach_ - 0.1, reach_ - 1.1, r) * 0.52 * ill);
    for (int i = 0; i < 30; i++) {                                  // and red ones open along it
        float f = float(i), aa = h1(f) * 6.283, rr = 0.24 + 1.45 * sqrt(h1(f + 1.0)), op = win(0.0, 0.16, ill - rr * 0.46), go = win(0.80, 1.0, u);
        vec2 at = vec2(cos(aa), sin(aa)) * rr * vec2(1.0, 0.66), d = rot((h1(f + 3.0) - 0.5) * 1.6) * (p - at - vec2(0.0, -0.10 * go)) * (2.6 + 1.6 * h1(f + 4.0)) / max(op, 0.05);
        float l = lily(d + vec2(0.0, 0.12), op, f);
        c = mix(c, mix(vec3(0.62, 0.02, 0.09), C0 * 1.15, win(0.0, 0.5, d.y)) * (0.75 + 0.5 * h1(f + 6.0)), cover(l, 0.018) * step(0.02, op));
        c += C0 * ex(l, 0.05) * 0.14 * op;
    }
    float fr = min(abs(p.x), 9.0), bars = max(cover(abs(p.x) - 0.020, 0.004), cover(abs(p.y - 0.50) - 0.016, 0.004)), wood = max(bars, max(cover(1.40 - abs(p.x), 0.01), cover(0.88 - p.y, 0.01)));
    c = mix(c, vec3(0.17, 0.11, 0.09) * (0.7 + 0.5 * fb(p * vec2(30.0, 6.0))), wood);
    float sill = cover(p.y + 0.62, 0.005);
    c = mix(c, mix(vec3(0.20, 0.13, 0.10), vec3(0.42, 0.29, 0.22), ex(p.y + 0.63, 0.03)) * (0.75 + 0.4 * fb(vec2(p.x * 3.0, p.y * 40.0))), sill);
    vec2 v = p - vec2(0.30, -0.62);                                 // the one of glass, in its vase
    float vase = max(abs(v.x) - 0.045 - 0.035 * sin(clamp(v.y / 0.20, 0.0, 1.0) * PI) , max(-v.y, v.y - 0.21)), stem = max(abs(v.x - 0.03 * sin(v.y * 5.0)) - 0.005, max(0.05 - v.y, v.y - 0.50));
    vec2 q = (v - vec2(0.018, 0.50)) * 1.55;
    float fl = lily(q + vec2(0.0, 0.05), 0.72, 1.0), glz = min(vase, min(stem, fl));
    vec3 gls = mix(c * 0.85 + 0.10, mix(vec3(0.75, 0.92, 1.0), vec3(1.0, 0.62, 0.78), win(0.45, 0.8, v.y)), 0.42);
    c = mix(c, gls, cover(glz, 0.004));
    c += (ex(glz, 0.006) * 0.75 + ex(glz + 0.018, 0.007) * 0.35) * mix(vec3(0.85, 0.97, 1.0), vec3(1.0, 0.82, 0.90), win(0.45, 0.8, v.y));
    for (int i = 0; i < 26; i++) { float f = float(i), k = win(0.78, 1.0, u), y = fract(h1(f) + k * (0.5 + h1(f + 1.0))); vec2 d = rot(f + Clock * 1.4) * (p - vec2(h1(f + 2.0) * 3.4 - 1.7 + 0.1 * sin(Clock * 2.0 + f), 1.0 - 2.0 * y)); c = mix(c, C0 * 0.9, cover(length(d * vec2(1.0, 2.6)) - 0.034, 0.005) * step(0.01, k)); }
    return c;
}

// ---- 1: down a round library without a floor. It is he who looks; at the bottom there is a mirror of water, and in it, somebody bends over the edge
vec3 s1(vec2 p, float u) {
    p = rot(0.55 * u) * (p - vec2(0.03 * sin(Clock * 0.6), 0.02));
    float r = length(p), a = atan(p.y, p.x), z0 = mix(3.4, 0.62, win(0.0, 0.92, u)), R = 0.60 / z0 * 0.30, z = 0.60 / max(r, 0.01), down = u * 5.0;
    float n = 20.0, s = a / 6.28318 * n, id = floor(s), x = fract(s), lv = (z + down) * 2.1, fl = floor(lv), y = fract(lv), far_ = exp(-z * 0.42);
    float bk = x * 11.0, b = floor(bk), h = h2(vec2(b + id * 13.0, fl)), tall = 0.58 + 0.26 * h, in_ = step(0.06, x) * step(x, 0.94) * step(0.10, y) * step(y, 0.10 + tall) * step(0.10, fract(bk));
    vec3 hue = mix(mix(vec3(0.34, 0.10, 0.12), vec3(0.10, 0.17, 0.32), h2(vec2(b, fl + id * 3.0))), vec3(0.32, 0.22, 0.10), step(0.66, h2(vec2(b * 3.0, fl + id))));
    vec3 c = vec3(0.045, 0.026, 0.022) * (0.6 + 0.7 * n2(vec2(s * 30.0, z * 4.0)));
    c = mix(c, hue * (0.55 + 0.6 * sin(fract(bk) * PI)) + vec3(0.75, 0.55, 0.25) * step(0.8, h) * (ex(y - 0.3, 0.02) + ex(y - 0.5, 0.02)) * 0.5, in_);
    c = mix(c, vec3(0.20, 0.12, 0.07) * (0.7 + 0.6 * x), max(step(x, 0.06), max(step(0.94, x), step(y, 0.10))));
    float lamp = step(0.72, h2(vec2(id, fl + 40.0))), ld = length(vec2((x - 0.02) * 0.9, (y - 0.55)));
    c *= 0.35 + 1.0 * n2(vec2(id * 0.7, fl * 0.7)) ;
    c += mix(vec3(1.0, 0.62, 0.25), C0, step(0.5, h2(vec2(id, fl)))) * lamp * (gl(ld, 0.045) * 1.6 + ex(ld, 0.45) * 0.45);
    c *= far_ * 1.35 * win(0.0, 0.02, r);
    for (int i = 0; i < 9; i++) { float f = float(i), t = fract(h1(f) + u * 0.8 + Clock * 0.02), rr = R + (1.6 - R) * t * t; vec2 d = rot(h1(f + 3.0) * 6.283 + Clock * 0.4) * (p - vec2(cos(h1(f + 1.0) * 6.283 + t), sin(h1(f + 1.0) * 6.283 + t)) * rr) / (0.03 + 0.14 * t * t); float pg = box(d, vec2(0.62, 0.85)); c = mix(c, vec3(0.80, 0.74, 0.62) * (0.45 + 0.35 * step(0.35, fract(d.y * 5.0)) ) * (0.4 + t), cover(pg, 0.05) * win(0.02, 0.2, t) * 0.92); }
    if (r < R * 1.02) {                                             // the water, and what is in it
        vec2 q = p / R;
        float wv = 0.020 * sin(length(q) * 26.0 - Clock * 5.0) * (1.0 - 0.7 * win(0.6, 0.9, u)), clear = win(0.42, 0.80, u);
        q += normalize(q + 1.0e-3) * wv; q = rot(-0.55 * u) * q;
        vec3 w = mix(mix(C0, vec3(0.55, 0.65, 1.0), 0.5) * 0.55, vec3(0.03, 0.02, 0.07), win(0.0, 1.0, length(q - vec2(0.0, 0.25))));
        w += vec3(1.0, 0.95, 0.9) * sky(q * 0.7) * 0.4;
        float hat = max(abs(q.x) - 0.34 * win(0.72, 0.02, q.y + 0.02) + 0.02 * sin(q.y * 14.0), max(-q.y - 0.02, q.y - 0.74)), brim = length((q - vec2(0.0, 0.03)) * vec2(1.0, 3.6)) - 0.56, head = length((q - vec2(0.0, -0.16)) * vec2(1.0, 0.86)) - 0.215, hair = max(length((q - vec2(0.0, -0.26)) * vec2(1.0, 0.72)) - 0.33, q.y - 0.05), sh = length((q - vec2(0.0, -0.98)) * vec2(0.80, 1.15)) - 0.60;
        vec3 v = w;
        v = mix(v, vec3(0.075, 0.035, 0.12), cover(sh, 0.02)); v = mix(v, vec3(0.62, 0.55, 0.78) * 0.5, cover(hair, 0.02)); v = mix(v, vec3(0.30, 0.22, 0.30), cover(head, 0.015)); v = mix(v, vec3(0.10, 0.045, 0.17), cover(min(hat, brim), 0.015));
        for (int e = -1; e <= 1; e += 2) { vec2 d = q - vec2(0.088 * float(e), -0.150); float bl = win(0.80, 0.83, u) * win(0.88, 0.85, u); v += mix(C0, vec3(1.0), 0.45) * (gl(length(d * vec2(1.7, 1.0 + 9.0 * bl)), 0.034) * 1.7) * win(0.55, 0.72, u); }
        v += C0 * ex(min(min(hat, brim), min(sh, hair)), 0.03) * 0.35;
        c = mix(c, mix(w, v, clear), cover(r - R, 0.006));
    }
    c += mix(C0, vec3(1.0), 0.4) * (ex(r - R, 0.010) * 0.9 + exp(-abs(r - R) * 7.0) * 0.18);
    return c;
}

// ---- 2: where no light comes. One lamp; another; a row of them; and they go on, and on: it is the edge of one living thing
vec3 s2(vec2 p, float u) {
    float z = mix(0.50, 2.25, win(0.05, 0.92, u));
    vec2 q = p * z + vec2(mix(0.52, 0.0, win(0.0, 0.8, u)), mix(-0.16, 0.0, win(0.0, 0.8, u)));
    vec3 c = mix(vec3(0.001, 0.004, 0.010), vec3(0.004, 0.024, 0.036), win(-1.4, 1.6, q.y)) * (0.6 + 0.8 * fb(q * 1.2 + Clock * 0.02));
    float breathe = 0.02 * sin(Clock * 0.7 + q.x * 1.5), body = 9.0;
    for (int k = 0; k < 7; k++) {                                   // seven long lines of lamps along it
        float f = float(k) - 3.0, x = q.x, env = sqrt(max(1.0 - pow((x + 0.15) / 2.5, 2.0), 0.0)), y = f / 3.0 * (0.62 * env * (0.55 + 0.45 * win(2.4, -0.6, x)) ) + 0.30 * sin(x * 0.85 + 0.5) + breathe - 0.05;
        float n = 15.0, id = floor(x * n + f * 0.5), lx = (id + 0.5 - f * 0.5) / n, e2 = sqrt(max(1.0 - pow((lx + 0.15) / 2.5, 2.0), 0.0)), ly = f / 3.0 * (0.62 * e2 * (0.55 + 0.45 * win(2.4, -0.6, lx))) + 0.30 * sin(lx * 0.85 + 0.5) + 0.02 * sin(Clock * 0.7 + lx * 1.5) - 0.05;
        float dist_ = length(vec2(lx - 0.52, (ly + 0.16) * 1.6)), first = (abs(id - 7.0) < 0.6 && k == 2) ? 1.0 : 0.0, on = max(first * win(0.01, 0.08, u), win(0.0, 0.25, win(0.20, 0.78, u) * 4.4 - dist_ - 0.12)) * step(abs(lx + 0.15), 2.46);
        float d = length(q - vec2(lx, ly)), pulse = 0.65 + 0.35 * sin(Clock * 2.2 - lx * 3.0 + f), big = 0.7 + 0.7 * h1(id + f * 31.0) + (abs(f) > 2.5 ? 0.6 : 0.0);
        vec3 hue = mix(C0, mix(vec3(0.30, 0.55, 1.0), C1, step(0.86, h1(id * 3.0 + f))), h1(id + f * 7.0) * 0.7);
        c += hue * on * pulse * big * (gl(d, 0.0085) * 1.5 + ex(d, 0.075) * 0.13);
        body = min(body, abs(f) > 2.5 ? abs(q.y - y) : 9.0);
    }
    float shown = win(0.62, 0.95, u);
    c += C0 * ex(body, 0.05) * 0.07 * shown;
    vec2 e = q - vec2(-1.62, 0.30 * sin(-1.62 * 0.85 + 0.5) + 0.02);  // and then it has noticed the one who carries the light
    float lid = win(0.80, 0.93, u), er = length(e * vec2(1.0, 1.0 / max(lid, 0.05)));
    c += (mix(C1, vec3(1.0, 0.9, 0.7), 0.35) * cover(er - 0.15, 0.02) * (0.45 + 0.75 * n2(vec2(atan(e.y, e.x) * 9.0, 1.0))) * (1.0 - cover(length(e * vec2(1.0, 0.45)) - 0.045, 0.015)) * 1.5 + C1 * ex(er - 0.15, 0.10) * 0.25) * step(0.02, lid);
    vec2 s = p - vec2(mix(-0.08, 0.55, u), 0.05 + 0.02 * sin(Clock)) / 1.0;   // the diver's bell, small and smaller
    float bell = length(s) - 0.028 / z * 0.5;
    vec2 ray = rot(0.25) * s;
    c += vec3(1.0, 0.95, 0.8) * (gl(length(s), 0.010 / z) * 1.2 + step(ray.x, 0.0) * ex(ray.y, 0.010 - ray.x * 0.22) * exp(ray.x * 2.2 * z) * 0.22);
    for (int i = 0; i < 40; i++) { float f = float(i), t = fract(h1(f) + Clock * 0.03 * (0.5 + h1(f + 1.0))); vec2 d = p - vec2(h1(f + 2.0) * 3.8 - 1.9 + 0.02 * sin(Clock + f), -1.0 + 2.0 * t); c += vec3(0.35, 0.60, 0.70) * gl(length(d), 0.0035) * 0.30; }
    return c;
}

// ---- 3: a village in the morning mist. The smoke of its hearths goes up; and the mountain it stands on gets up
vec3 s3(vec2 p, float u) {
    float up = win(0.34, 0.95, u), lift = up * up * 0.62, shake = win(0.34, 0.42, u) * win(1.0, 0.7, u);
    p += vec2(0.008 * sin(Clock * 31.0), 0.010 * sin(Clock * 37.0)) * shake;
    vec3 c = mix(vec3(0.98, 0.80, 0.62), vec3(0.50, 0.64, 0.76), win(-0.25, 0.85, p.y));
    c += vec3(1.0, 0.82, 0.52) * exp(-length(p - vec2(-0.85, 0.28)) * 2.4) * 0.5;
    c = mix(c, vec3(0.62, 0.68, 0.74), cover(p.y - 0.10 - 0.42 * hill(p.x, 21.0, 0.8), 0.01) * 0.85);
    c = mix(c, vec3(0.50, 0.60, 0.64), cover(p.y + 0.02 - 0.34 * hill(p.x, 23.0, 1.1), 0.01) * 0.85);
    vec2 q = p - vec2(0.0, lift);                                   // the one that gets up
    float back = -0.30 + 0.44 * exp(-pow((q.x - 0.12) / 0.95, 2.0)) + 0.055 * (fb(vec2(q.x * 6.0, 4.0)) - 0.5), top = q.y - back, base = q.y + 0.52 + 0.06 * sin(q.x * 5.0), under = 0.0;
    float m = max(top, -base - 0.55 * exp(-pow((q.x - 0.12) / 1.15, 2.0)) * 0.0);
    vec3 grass = mix(vec3(0.17, 0.30, 0.15), vec3(0.42, 0.56, 0.24), fb(q * 9.0)) * (0.75 + 0.6 * exp(top * 9.0)), rock = mix(vec3(0.17, 0.13, 0.11), vec3(0.42, 0.34, 0.27), fb(vec2(q.x * 7.0, q.y * 15.0 + 3.0 * fb(q * 3.0))));
    vec3 hillc = mix(rock, grass, win(-0.22, -0.10, top + 0.10 * (fb(q * 7.0) - 0.5)));
    float cr = pow(1.0 - abs(fb(vec2(q.x * 3.2, q.y * 4.6) + 2.0) * 2.0 - 1.0), 16.0) * win(-0.08, -0.22, top) * win(0.38, 0.75, u);
    hillc += vec3(1.0, 0.56, 0.14) * cr * 2.2;
    for (int k = 0; k < 4; k++) { float f = float(k), yy = back - 0.055 - 0.052 * f; hillc = mix(hillc, mix(vec3(0.62, 0.66, 0.28), vec3(0.72, 0.58, 0.24), mod(f, 2.0)), ex(q.y - yy, 0.014) * step(abs(q.x + 0.42), 0.22) * 0.75); }
    c = mix(c, hillc, cover(top, 0.005));
    for (int i = 0; i < 26; i++) { float f = float(i), x = -0.85 + 1.9 * h1(f + 1.0), y = -0.30 + 0.44 * exp(-pow((x - 0.12) / 0.95, 2.0)) + 0.055 * (fb(vec2(x * 6.0, 4.0)) - 0.5) - 0.005; if (abs(x - 0.10) < 0.24) continue; vec2 d = q - vec2(x, y); float t = max(abs(d.x) * 2.6 + d.y - 0.085 - 0.03 * h1(f), -d.y); c = mix(c, mix(vec3(0.07, 0.17, 0.12), vec3(0.17, 0.32, 0.18), h1(f + 5.0)), cover(t, 0.004)); }
    for (int i = 0; i < 6; i++) {                                   // the houses, and the smoke that leans as the ground goes up under it
        float f = float(i), x = -0.09 + 0.076 * f, y = -0.30 + 0.44 * exp(-pow((x - 0.12) / 0.95, 2.0)) + 0.055 * (fb(vec2(x * 6.0, 4.0)) - 0.5) - 0.012;
        vec2 d = q - vec2(x, y); float w = 0.024 + 0.006 * h1(f), bd = box(d - vec2(0.0, 0.018), vec2(w, 0.020)), rf = max(abs(d.x) * 0.62 + (d.y - 0.036) - 0.028, 0.034 - d.y);
        c = mix(c, vec3(0.76, 0.66, 0.52), cover(bd, 0.003)); c = mix(c, vec3(0.36, 0.20, 0.14), cover(rf, 0.003)); c += vec3(1.0, 0.66, 0.28) * cover(box(d - vec2(0.006, 0.017), vec2(0.006, 0.007)), 0.002) * 0.9;
        float sy = d.y - 0.06, sx = d.x - 0.010 - 0.05 * sy * sin(Clock * 0.5 + f) - (0.10 + 0.5 * up) * sy * sy * 1.3;
        c = mix(c, vec3(0.93, 0.90, 0.88), step(0.0, sy) * ex(sx, 0.006 + 0.050 * sy) * exp(-sy * 4.2) * 0.75 * (0.6 + 0.6 * n2(vec2(sx * 40.0, sy * 16.0 - Clock))));
    }
    float gap = p.y - (-0.52 - 0.05 * sin(p.x * 4.0) + 0.03 * fb3(p * 9.0)), fl = cover(gap - 0.10 * hill(p.x, 31.0, 2.0), 0.006);
    float roof = -0.40 + 0.10 * (fb(vec2(q.x * 5.0, 9.0)) - 0.5) + 0.05 * cos(q.x * 6.0), in2 = step(q.y, roof) * step(p.y, back + lift) * win(0.40, 0.50, u), leg = max(ex(q.x + 0.62, 0.16), max(ex(q.x - 0.02, 0.13), ex(q.x - 0.74, 0.17)));      // under it: its legs, and the light it has slept on
    vec3 den_ = mix(vec3(0.16, 0.05, 0.02), vec3(1.0, 0.50, 0.12) * 1.1, exp((p.y + 0.62) * -3.2) * 0.9 + 0.25 * exp((q.y - roof) * 9.0)) * (0.75 + 0.5 * fb(p * 6.0 - vec2(0.0, Clock * 0.4)));
    den_ = mix(den_, rock * (0.55 + 0.6 * win(0.0, 1.0, leg)) + vec3(1.0, 0.5, 0.12) * pow(1.0 - abs(fb(vec2(q.x * 6.0, q.y * 4.0)) * 2.0 - 1.0), 12.0), win(0.42, 0.62, leg + 0.25 * (fb(q * 8.0) - 0.5)));
    c = mix(c, den_, in2);
    c = mix(c, mix(vec3(0.10, 0.16, 0.12), vec3(0.23, 0.33, 0.18), fb(p * 8.0)), fl);
    for (int i = 0; i < 34; i++) { float f = float(i), t = fract(h1(f) + u * 1.3 + Clock * 0.10), x = -1.0 + 2.2 * h1(f + 1.0); vec2 d = p - vec2(x + 0.05 * (h1(f + 4.0) - 0.5) * t, -0.36 + lift * 1.0 - 0.75 * t * t); float s = 0.006 + 0.018 * h1(f + 2.0); c = mix(c, rock * 0.8, cover(box(rot(f + t * 5.0) * d, vec2(s)), 0.003) * win(0.40, 0.55, u) * win(1.0, 0.8, t)); }
    float mist = fb(vec2(p.x * 1.1 - Clock * 0.05, p.y * 3.4)) ;
    c = mix(c, vec3(1.0, 0.93, 0.85), win(0.35, 0.85, mist) * exp(-pow((p.y + 0.44 - 0.1 * up) * 3.0, 2.0)) * 0.80);
    return c;
}

// ---- 4: he is faster than light. The stars stand; the light he has passed comes after him, late; and at the edge of the world he touches the pane, and behind it is one more sky
vec3 s4(vec2 p, float u) {
    float go = win(0.10, 0.60, u), touch = win(0.66, 0.675, u), t = max(u - 0.67, 0.0);
    vec2 at = vec2(mix(-2.2, 0.86, 1.0 - pow(1.0 - win(0.06, 0.66, u), 2.0)), 0.02 + 0.02 * sin(Clock * 2.0) * (1.0 - touch));
    float wall = 0.90 + 0.04 * p.y;
    vec3 c = mix(vec3(0.006, 0.008, 0.024), vec3(0.018, 0.026, 0.070), fb(p * 1.3)) + vec3(1.0) * sky(p + vec2(0.0, 0.0));
    for (int i = 0; i < 46; i++) {                                  // the light behind him: it is on its way still
        float f = float(i), y = (h1(f) * 2.0 - 1.0) * 1.05, off = y - at.y, late = 0.16 + 0.85 * h1(f + 2.0) + abs(off) * 0.5, head = at.x - late * (0.5 + go) - 0.05, len = (0.35 + 1.5 * h1(f + 3.0)) * go;
        float x = p.x - head, w = 0.0022 + 0.0045 * h1(f + 4.0), bend = y - off * 0.50 * exp(-max(at.x - p.x, 0.0) * 1.6) * step(p.x, at.x);
        vec3 hue = 0.60 + 0.40 * cos(vec3(0.0, 2.0, 4.0) + 4.6 * h1(f + 5.0) + p.x * 0.8);
        c += mix(hue, vec3(1.0), 0.25) * gl(p.y - bend, w) * step(x, 0.0) * win(-len, 0.0, x) * go * 1.25 * step(p.x, wall);
    }
    float cone = abs(p.y - at.y) - (at.x - p.x) * 0.34;
    c += mix(C0, vec3(1.0), 0.4) * step(p.x, at.x) * (ex(cone, 0.012 + 0.05 * (at.x - p.x)) * exp(-(at.x - p.x) * 1.0) * 0.55 + ex(p.y - at.y, 0.010 + 0.03 * (at.x - p.x)) * exp(-(at.x - p.x) * 1.4) * 1.3) * step(0.02, go);
    c += mix(C0, vec3(1.0), 0.6) * (gl(length((p - at) * vec2(0.55, 1.0)), 0.026) * 2.6) * step(0.02, u);
    if (p.x > wall) {                                               // beyond: nothing, till it is touched
        float r = length((p - vec2(wall, at.y)) * vec2(1.0, 1.0)), op = win(t * 9.0, t * 9.0 - 0.35, r + 0.10 * fb3(p * 5.0)) * touch;
        vec3 dawn = mix(mix(C1, vec3(1.0, 0.62, 0.50), 0.45), mix(vec3(0.30, 0.55, 0.95), C0, 0.4), win(-0.7, 0.8, p.y)) * 0.95;
        dawn = mix(dawn, vec3(1.0, 0.98, 0.94), win(0.48, 0.80, fb(p * vec2(1.7, 4.2) + 3.0)) * 0.7) + vec3(1.0, 0.9, 0.7) * exp(-length(p - vec2(1.55, -0.18)) * 3.0) * 1.2;
        c = mix(vec3(0.0), dawn, op) + mix(C1, vec3(1.0), 0.5) * ex(r - t * 9.0, 0.03) * touch * exp(-t * 3.0) * 1.2;
    } else {
        float r = length(p - vec2(wall, at.y)), sp = exp(-r * 1.7) * win(0.68, 0.95, u);
        c += mix(C1, vec3(1.0, 0.7, 0.5), 0.4) * sp * 0.9;
    }
    float pane = ex(p.x - wall, 0.0045), rings = 0.0;
    float rr = abs(p.y - at.y);
    for (int k = 0; k < 4; k++) { float f = float(k); rings += ex(length((p - vec2(wall, at.y)) * vec2(3.4, 1.0)) - max(t - 0.018 * f, 0.0) * 4.2, 0.010) * exp(-t * 6.0) * step(0.018 * f, t); }
    c += vec3(0.75, 0.90, 1.0) * (pane * (0.20 + 1.2 * touch * exp(-t * 2.0) * exp(-rr * 1.2)) + rings * 1.1);
    return c;
}

// ---- 5: flowers with a light in them, set on the sea at night. From far below he sings, and they gather along his song
float song(vec2 q, float n) { float a = cos(q.x * (3.0 + n)) * cos(q.y * (5.0 + n)) - cos(q.x * (5.0 + n)) * cos(q.y * (3.0 + n)), r = length(q); return a * 0.75 + 0.30 * cos(r * (7.0 + n * 2.0)); }
vec3 s5(vec2 p, float u) {
    float tilt = mix(0.62, 1.0, win(0.15, 0.75, u)), z = mix(1.0, 1.35, u), on = win(0.30, 0.80, u);
    vec2 q = vec2(p.x, p.y / tilt) * z;
    q *= 1.0 - 0.10 * (1.0 - tilt) * p.y;
    float n = 1.0 + 0.0 * u, f0 = song(q * 1.15, n), e = 0.01, wv = fb(q * vec2(5.0, 9.0) + Clock * 0.25) + 0.5 * fb3(q * 14.0 - Clock * 0.4);
    vec2 gr = vec2(song((q + vec2(e, 0.0)) * 1.15, n) - f0, song((q + vec2(0.0, e)) * 1.15, n) - f0) / e;
    vec3 c = mix(vec3(0.004, 0.014, 0.036), vec3(0.018, 0.060, 0.105), wv * 0.7) + vec3(0.10, 0.20, 0.32) * pow(max(wv - 0.62, 0.0) * 2.2, 2.0);
    float line = abs(f0) / max(length(gr), 0.8);
    c += mix(C0, vec3(0.5, 0.9, 1.0), 0.4) * on * (ex(line, 0.020) * 0.24 + pow(0.5 + 0.5 * cos(f0 * 16.0 - Clock * 5.0), 6.0) * 0.05);
    float deep = length(q);                                         // the ring of the voice itself
    for (int k = 0; k < 3; k++) { float r = fract(Clock * 0.16 + float(k) / 3.0) * 2.6; c += C0 * ex(deep - r, 0.06) * exp(-r * 0.9) * 0.22 * win(0.18, 0.4, u); }
    float N = 7.5;
    vec2 id = floor(q * N);
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
        vec2 m = id + vec2(float(i), float(j)), h = h22(m + 5.0);
        if (h2(m + 11.0) < 0.20) continue;
        vec2 at = (m + 0.1 + 0.8 * h) / N;
        float v = song(at * 1.15, n); vec2 g = vec2(song((at + vec2(e, 0.0)) * 1.15, n) - v, song((at + vec2(0.0, e)) * 1.15, n) - v) / e;
        vec2 mv = -g * v / max(dot(g, g), 1.2);                     // to the nearest place where the water is still
        float ml = length(mv); if (ml > 0.17) mv *= 0.17 / ml;
        at += mv * on + 0.006 * vec2(sin(Clock * 1.3 + h.x * 9.0), cos(Clock * 1.1 + h.y * 9.0));
        vec2 d = (q - at) * 27.0; float r = length(d), an = atan(d.y, d.x) + h.x * 6.0;
        vec3 hue = mix(vec3(1.0, 0.62, 0.28), mix(vec3(1.0, 0.45, 0.60), C1, step(0.6, h.y)), step(0.45, h.x));
        float petal = r - 0.62 * (0.72 + 0.28 * abs(cos(an * 3.0)));
        c = mix(c, hue * (0.55 + 0.9 * exp(-r * 2.0)), cover(petal, 0.12) * 0.95);
        c += vec3(1.0, 0.85, 0.55) * gl(r, 0.13) * 1.3 + hue * ex(r, 2.6) * 0.085;
    }
    return c;
}

// ---- 6: black water with star-dust in it. It would be birds; fish; a branch; a stone; and each time it sinks again
float flock(vec2 q) { float d = 9.0; for (int i = 0; i < 7; i++) { float f = float(i); vec2 e = q - vec2((f - 3.0) * 0.20, 0.10 - 0.055 * abs(f - 3.0) + 0.02 * sin(f * 3.0)); float fl = 0.9 + 0.5 * sin(Clock * 6.0 + f); e.y -= 0.55 * fl * abs(e.x) * (1.0 - 5.5 * abs(e.x)); d = min(d, max(abs(e.y) - 0.020 * (1.0 - abs(e.x) * 9.0) - 0.002, abs(e.x) - 0.095)); d = min(d, length(e * vec2(1.0, 0.55)) - 0.011); } return d; }
float shoal(vec2 q) { float d = 9.0; for (int i = 0; i < 6; i++) { float f = float(i); vec2 e = q - vec2((mod(f, 3.0) - 1.0) * 0.33 + 0.10 * step(2.5, f), 0.12 * (f > 2.5 ? -1.0 : 1.0) + 0.03 * sin(f * 5.0)); e.y += 0.014 * sin(e.x * 22.0 - Clock * 5.0 + f); float b = length(e * vec2(0.42, 1.0) * 1.0 + vec2(0.0, 0.0)) - 0.046, tl = max(abs(e.y) - (e.x - 0.085) * 0.95, max(0.080 - e.x, e.x - 0.150)); d = min(d, min(b, tl)); } return d; }
float bough(vec2 q) { q.y += 0.34; float d = max(abs(q.x + 0.03 * sin(q.y * 9.0)) - 0.024 * (1.1 - q.y), max(-q.y, q.y - 0.34)), s = 1.0; q.y -= 0.30; for (int i = 0; i < 5; i++) { q.x = abs(q.x); q = rot(0.62) * q; d = min(d, max(abs(q.x) - 0.014 * s, max(-q.y, q.y - 0.21 * s)) ); d = min(d, i > 2 ? length(q - vec2(0.02, 0.17 * s)) - 0.026 : 9.0); q.y -= 0.17 * s; s *= 0.76; } return d; }
float stone(vec2 q) { float a = atan(q.y, q.x), r = length(q * vec2(0.78, 1.15)); return r - 0.30 - 0.030 * cos(a * 3.0 + 1.0) - 0.020 * cos(a * 7.0); }
vec3 s6(vec2 p, float u) {
    p.y -= 0.02;
    float sea = -0.30, t = u * 4.0 + 0.02, id = min(floor(t), 3.0), f = t - id, rise = win(0.0, 0.40, f) * (id > 2.5 ? 1.0 : win(1.0, 0.62, f)), y0 = mix(-0.78, 0.10, rise);
    vec2 q = (p - vec2(0.0, y0)) / 1.15;
    float drip = 0.07 * fb3(vec2(p.x * 9.0, p.y * 3.0 + Clock * 1.2)) * (1.3 - rise) ;
    float d = id < 0.5 ? flock(q) : id < 1.5 ? shoal(q) : id < 2.5 ? bough(q) : stone(q);
    float neck = max(abs(p.x - 0.03 * sin(p.y * 11.0 + Clock)) - (0.030 + 0.16 * exp((sea - p.y) * 9.0)) * (1.4 - rise), max(p.y - y0 - 0.02, sea - p.y));
    float k = 0.11 * (1.25 - rise), a = d - drip * 0.5, h = clamp(0.5 + 0.5 * (neck - a) / k, 0.0, 1.0), b = mix(neck, a, h) - k * h * (1.0 - h);
    vec3 c = mix(vec3(0.62, 0.72, 0.80), vec3(0.20, 0.28, 0.40), win(-0.3, 1.0, p.y)) * (0.75 + 0.25 * fb(p * 1.6 + Clock * 0.03)) ;
    c += vec3(1.0, 0.95, 0.85) * exp(-length(p - vec2(0.45, 0.35)) * 2.0) * 0.35;
    float wv = 0.0;
    if (p.y < sea) { float z = 0.35 / (sea + 0.03 - p.y); wv = sin(length(vec2(p.x * z, z - 1.2)) * 13.0 - Clock * 4.0) * exp(-abs(p.x) * 1.3) * (0.4 + 1.0 * (1.0 - rise)); }
    float in_ = max(cover(b, 0.006), cover(p.y - sea - 0.006 * wv, 0.006));
    vec2 n = vec2(fb3(p * 7.0 + Clock * 0.2) - 0.5, fb3(p.yx * 7.0 - Clock * 0.2) - 0.5);
    float rim = ex(b, 0.020), shine = pow(max(0.5 + 0.5 * sin((b * 34.0 + n.x * 5.0 + p.y * 6.0)), 0.0), 12.0);
    vec3 bl = vec3(0.006, 0.008, 0.016) + mix(C0, vec3(1.0), 0.5) * sky(p * 1.4 + n * 0.25 + vec2(0.0, -Clock * 0.03)) * 1.25 + mix(C0, vec3(0.55, 0.45, 1.0), 0.5) * pow(fb(p * 2.6 + n), 3.0) * 0.50;
    bl += vec3(0.75, 0.88, 1.0) * (rim * 0.55 + shine * 0.13 * step(b, 0.0));
    if (p.y < sea) bl += vec3(0.62, 0.76, 0.90) * pow(0.5 + 0.5 * wv, 5.0) * 0.30 * exp((p.y - sea) * 2.2) + vec3(0.6, 0.72, 0.84) * exp((p.y - sea) * 26.0) * 0.45;
    c = mix(c, bl, in_);
    for (int i = 0; i < 12; i++) { float g = float(i), s = fract(h1(g) + Clock * 0.55); vec2 e = p - vec2((h1(g + 1.0) - 0.5) * 0.9, mix(y0 - 0.05, sea, s * s)); c = mix(c, vec3(0.01, 0.012, 0.022), cover(length(e * vec2(1.0, 0.62)) - 0.009, 0.004) * step(0.2, rise)); }
    return c;
}

// ---- 7: a cloth of golden threads. One of them is drawn; and from there on it has been another picture
float cloth0(vec2 q) { float r = length(q), a = atan(q.y, q.x); return win(0.02, -0.02, abs(r - 0.42 - 0.06 * cos(a * 8.0)) - 0.05) + win(0.02, -0.02, r - 0.16 - 0.05 * cos(a * 4.0)) + win(0.02, -0.02, abs(abs(q.y) - 0.80) - 0.025) + win(0.02, -0.02, abs(length(vec2(fract(q.x * 2.0) - 0.5, (abs(q.y) - 0.68) * 2.0)) - 0.16) - 0.05) * step(0.58, abs(q.y)); }
float cloth1(vec2 q) { float w = 0.0; for (int i = 0; i < 5; i++) { float f = float(i); w += win(0.02, -0.02, abs(q.y + 0.52 - 0.21 * f - 0.09 * sin(q.x * 4.0 + f * 1.7)) - 0.022); } float s = length(q - vec2(0.62, 0.42)); w += win(0.02, -0.02, s - 0.15) + win(0.02, -0.02, abs(s - 0.23) - 0.014) + step(0.24, s) * step(s, 0.36) * win(0.3, 0.6, cos(atan(q.y - 0.42, q.x - 0.62) * 14.0)); vec2 b = q - vec2(-0.55, 0.36); w += win(0.012, -0.012, max(abs(b.y - 0.35 * abs(b.x) * (1.0 - 1.9 * abs(b.x))) - 0.022, abs(b.x) - 0.30)); return w; }
vec3 s7(vec2 p, float u) {
    float z = mix(0.62, 1.12, win(0.0, 1.0, u)), k = win(0.38, 0.92, u) * 4.6 - 2.3;
    vec2 q = rot(0.10 - 0.14 * u) * p * z;
    q += 0.020 * vec2(sin(q.y * 5.0 + Clock * 0.8), sin(q.x * 4.0 + Clock * 0.9));
    float y0 = 0.045, pull = win(0.20, 0.38, u), near = ex(q.y - y0, 0.10), wv = ex(q.x - k, 0.16);
    q.y += 0.05 * near * wv * sin((q.x - k) * 22.0);
    q.x += 0.05 * ex(q.y - y0, 0.022) * pull * sin(q.x * 3.0);
    float was = cloth0(q), is_ = cloth1(q), pat = min(mix(was, is_, win(0.07, -0.07, q.x - k + 0.10 * (n2(vec2(q.y * 70.0, 3.0)) - 0.5))), 1.0);
    float N = 64.0;
    vec2 g = q * N, id = floor(g), f = fract(g) - 0.5;
    float over = mod(id.x + id.y, 2.0) > 0.5 ? 1.0 : 0.0; over = pat > 0.5 ? (mod(id.x + id.y * 2.0, 5.0) < 0.5 ? 0.0 : 1.0) : (mod(id.x + id.y * 2.0, 5.0) < 0.5 ? 1.0 : 0.0);
    float weft = sqrt(max(1.0 - pow(f.y * 2.1, 2.0), 0.0)), warp = sqrt(max(1.0 - pow(f.x * 2.1, 2.0), 0.0)), sh = over > 0.5 ? weft * (0.72 + 0.28 * cos(f.x * PI)) : warp * (0.72 + 0.28 * cos(f.y * PI));
    vec3 gold = mix(vec3(0.85, 0.55, 0.16), vec3(1.0, 0.86, 0.50), h2(vec2(id.y, 1.0))), night = mix(vec3(0.060, 0.045, 0.16), vec3(0.13, 0.09, 0.30), h2(vec2(id.x, 2.0)));
    if (is_ > 0.5 && q.x < k) gold = mix(gold, C1 * 1.1, 0.35 * step(0.5, h2(vec2(id.y, 9.0))));
    float sweep = pow(0.5 + 0.5 * sin(dot(q, vec2(2.6, 1.7)) - Clock * 1.1), 4.0);
    vec3 c = mix(night, gold, over) * (0.16 + 0.88 * sh) + mix(C0, vec3(1.0), 0.4) * over * pow(sh, 9.0) * (0.10 + 0.75 * sweep);
    c *= 0.72 + 0.45 * n2(q * 2.0 + 3.0);
    float dy = q.y - y0;                                            // the one that is drawn
    c += mix(C0, vec3(1.0), 0.35) * pull * (gl(dy, 0.0042) * 1.7 + ex(dy, 0.030) * 0.30) * (0.55 + 0.45 * sin(q.x * 40.0 - Clock * 16.0));
    c += mix(C0, vec3(1.0), 0.5) * step(0.38, u) * step(u, 0.93) * (ex(q.x - k, 0.020) * 0.8 + ex(q.x - k, 0.13) * 0.30);
    for (int i = 0; i < 18; i++) { float fi = float(i), y = h1(fi) * 2.4 - 1.2, x = k + 0.03 + 0.20 * h1(fi + 1.0); vec2 e = q - vec2(x, y); e.y += 0.05 * sin(e.x * 30.0 + fi); c += C0 * ex(e.y, 0.003) * win(0.16, 0.0, abs(e.x)) * step(0.38, u) * step(u, 0.93) * 1.1; }
    return c;
}

void main() {
    vec2 p = (vUv * 2.0 - 1.0) * vec2(Lens.y, 1.0);
    float u = clamp(Age, 0.0, 1.0);
    int k = int(Kind + 0.5);
    fragColor = done(k == 0 ? s0(p, u) : k == 1 ? s1(p, u) : k == 2 ? s2(p, u) : k == 3 ? s3(p, u) : k == 4 ? s4(p, u) : k == 5 ? s5(p, u) : k == 6 ? s6(p, u) : s7(p, u));
}
