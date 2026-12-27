#version 150

// Films of their own (2): 0 フェルディナント, 1 メルス, 2 ヘファイストス, 3 ノルティア, 4 ルシファーラ, 5 辿迦, 6 メアリー・スー, 7 セイヴァー.
#moj_import <scene>

// ---- 0: mountains at night, and a line that is laid through them; where it comes the lamps are lit, and from it the lights go on over the land
float track(float x) { return 0.30 * sin(x * 1.35 + 0.4) + 0.10 * sin(x * 3.3 + 1.0) - 0.05; }
vec3 s0(vec2 p, float u) {
    float z = mix(0.95, 1.55, win(0.35, 1.0, u)), front = mix(-1.9, 3.2, win(0.0, 0.72, u));
    p *= z;
    float e = 0.02, h0 = fb(p * 2.1 + 9.0), hx = fb((p + vec2(e, 0.0)) * 2.1 + 9.0) - h0, hy = fb((p + vec2(0.0, e)) * 2.1 + 9.0) - h0;
    float near = abs(p.y - track(p.x)), flat_ = win(0.02, 0.32, near);
    vec3 n = normalize(vec3(-hx * 7.0 * flat_, -hy * 7.0 * flat_, e * 1.2));
    float moon = max(dot(n, normalize(vec3(-0.6, 0.6, 0.45))), 0.0), snow = win(0.52, 0.70, h0 * (0.6 + 0.4 * flat_));
    vec3 c = mix(vec3(0.014, 0.022, 0.040), vec3(0.070, 0.10, 0.16), moon) + vec3(0.24, 0.29, 0.42) * snow * pow(moon, 1.3);
    float far_ = win(0.0, 0.25, front - p.x), web = win(0.42, 0.95, u) * 2.6;
    float dy = (p.y - track(p.x)) / sqrt(1.0 + pow(0.41 * cos(p.x * 1.35 + 0.4) + 0.33 * cos(p.x * 3.3 + 1.0), 2.0));
    vec2 g = p * 3.4, id = floor(g), a1 = vec2(0.0), a2 = vec2(0.0);
    float d1 = 9.0, d2 = 9.0;
    for (int k = 0; k < 9; k++) { vec2 m = id + vec2(mod(float(k), 3.0) - 1.0, floor(float(k) / 3.0) - 1.0), at = m + 0.15 + 0.7 * h22(m); float d = length(g - at); if (d < d1) { d2 = d1; a2 = a1; d1 = d; a1 = at; } else if (d < d2) { d2 = d; a2 = at; } }
    float off = abs(a1.y / 3.4 - track(a1.x / 3.4)), on = win(0.0, 0.3, web - off * 1.7) * win(0.0, 0.3, front - a1.x / 3.4);
    float city = 0.0;                                               // a town: its windows
    for (int k = 0; k < 10; k++) { vec2 q = (h22(a1 + float(k) * 3.7) - 0.5) * 0.62; q *= abs(q); city += gl(length(g - a1 - q * 2.6), 0.016) * (0.5 + 0.5 * h1(float(k) + a1.x)); }
    c += mix(vec3(1.0, 0.62, 0.26), C1, 0.3) * (city * 1.1 + 0.16 * ex(d1, 0.34)) * on;
    float road = seg(g, a1, a2), beads = 0.35 + 0.65 * pow(0.5 + 0.5 * sin(dot(g, normalize(a2 - a1 + 1.0e-3)) * 46.0), 4.0);
    c += vec3(1.0, 0.58, 0.22) * gl(road, 0.012) * beads * on * 0.50;
    float lamp = pow(0.5 + 0.5 * cos(p.x * 62.0), 8.0);
    c += vec3(1.0, 0.66, 0.30) * far_ * (gl(dy, 0.0035) * (0.30 + 1.6 * lamp) + 0.10 * ex(dy, 0.05));
    vec2 t = p - vec2(front, track(front));                         // the engine, its cars, its steam
    float cars = step(-0.42, t.x) * step(t.x, 0.0) * ex(dy, 0.011) * step(0.22, fract(t.x * 14.0));
    c = mix(c, vec3(1.0, 0.80, 0.48) * 1.5, cars);
    c += vec3(1.0, 0.92, 0.75) * (gl(length(t), 0.020) * 1.6 + step(0.0, t.x) * ex(dy, 0.02 + 0.22 * t.x) * exp(-t.x * 4.5) * 0.9);
    float smoke = win(0.0, 0.08, -t.x) * exp(t.x * 1.6) * step(t.x, 0.0) * ex(p.y - track(p.x) - 0.035 - 0.10 * sqrt(max(-t.x, 0.0)), 0.03 + 0.09 * sqrt(max(-t.x, 0.0)));
    c += vec3(0.30, 0.30, 0.36) * smoke * win(0.35, 0.75, fb(vec2(p.x * 7.0 - Clock * 0.6, p.y * 9.0))) * 0.9;
    return c;
}

// ---- 1: a small clear ball, and in it the world upside down. All the strokes of all the masters go through it; they are one
vec3 dawn(vec2 q) {
    vec3 c = mix(vec3(0.95, 0.72, 0.56), vec3(0.30, 0.42, 0.62), win(-0.1, 0.9, q.y));
    c = mix(c, vec3(0.42, 0.42, 0.52), cover(q.y - 0.02 - 0.26 * hill(q.x, 4.0, 0.9), 0.01) * 0.8);
    c = mix(c, vec3(0.24, 0.26, 0.33), cover(q.y + 0.10 - 0.18 * hill(q.x, 6.0, 1.6), 0.008));
    if (q.y < -0.22) c = mix(vec3(0.34, 0.25, 0.20), vec3(0.60, 0.44, 0.34), step(0.06, fract(q.x / (0.25 - q.y * 1.3) * 1.6)) * (0.6 + 0.4 * fb(vec2(q.x / (0.25 - q.y) * 5.0, 3.0)))) * exp((q.y + 0.22) * 0.6);
    return c + vec3(1.0, 0.86, 0.62) * exp(-length(q - vec2(0.4, 0.16)) * 3.6) * 0.8;
}
vec3 s1(vec2 p, float u) {
    float R = mix(0.20, 0.62, win(0.0, 0.62, u)), one = win(0.62, 0.74, u), hit = win(0.76, 0.785, u), out_ = max(u - 0.77, 0.0);
    vec2 at = vec2(0.0, mix(-0.10, 0.0, win(0.0, 0.5, u)) + 0.02 * sin(Clock * 1.6));
    vec2 q = p - at;
    float r = length(q) / R;
    vec3 c = dawn(p) * mix(0.92, 0.55, win(0.2, 0.7, u));
    c *= 1.0 - 0.45 * ex((p.y - at.y + R + 0.06) * 3.0, 0.16) * ex(p.x, R * 0.9);
    if (r < 1.0) {
        float z = sqrt(1.0 - r * r), bend = mix(1.0, 0.45, pow(r, 3.0));
        vec3 in_ = dawn(-q / R * 0.85 / max(bend, 0.1) * 0.9 + vec2(0.0, 0.06)) * 0.62;
        in_ = mix(in_, vec3(0.035, 0.045, 0.075), win(0.12, 0.55, u) * 0.86);
        vec2 s = q / R;
        float str = 0.0;
        vec3 hue = vec3(0.0);
        for (int i = 0; i < 18; i++) {                              // each a stroke: a piece of a ring, on its way
            float f = float(i), a0 = h1(f) * 6.28 + Clock * (0.9 + 1.4 * h1(f + 2.0)) * (h1(f + 4.0) > 0.5 ? 1.0 : -1.0), rr = 0.25 + 0.62 * h1(f + 6.0), sq = 0.25 + 0.75 * h1(f + 8.0);
            vec2 d = rot(h1(f + 9.0) * 6.28) * s; d.y /= sq;
            float a = mod(atan(d.y, d.x) - a0, 6.28318), len = 1.5 + 1.6 * h1(f + 11.0), w = ex(length(d) - rr, 0.010 + 0.018 * (1.0 - a / len)) * step(a, len) * pow(1.0 - a / len, 1.5);
            float g = w * win(0.12 + 0.022 * f, 0.18 + 0.022 * f, u) * (1.0 - one);
            str += g;
            hue += g * mix(C0, mix(C1, vec3(0.6, 0.8, 1.0), h1(f + 13.0)), h1(f + 15.0));
        }
        in_ += hue * 1.7 + vec3(1.0) * pow(min(str, 1.0), 3.0) * 0.5;
        in_ += mix(vec3(1.0), C0, 0.3) * one * (1.0 - hit) * (gl(s.y * (1.0 + 3.0 * abs(s.x)), 0.012) * exp(-abs(s.x) * mix(1.0, 9.0, win(0.66, 0.76, u))) * 2.2 + gl(length(s), 0.05) * 1.8);
        in_ += vec3(0.75, 0.88, 1.0) * pow(1.0 - z, 3.0) * 0.9 + vec3(1.0) * (ex(length(s - vec2(-0.36, 0.46)), 0.10) * 0.9 + ex(length(s - vec2(-0.20, 0.62)), 0.03) * 0.7);
        c = mix(c, in_, cover(r - 1.0, 0.008));
    }
    float w = length(p - at);                                       // and it has struck
    c += mix(vec3(1.0), C1, 0.25) * hit * (ex(w - out_ * 9.0, 0.03 + out_ * 0.7) * 1.6 * exp(-out_ * 5.0) + pow(n2(vec2(atan(p.y - at.y, p.x - at.x) * 24.0, 2.0)), 5.0) * win(0.05, 0.6, w) * exp(-out_ * 9.0) * 3.0 + gl(w, 0.10) * exp(-out_ * 7.0) * 2.4);
    return c;
}

// ---- 2: black steel to the edge of sight. From one ball the paths run out, one furnace after another is lit, and then the metal comes down the channels
vec3 s2(vec2 p, float u) {
    float hor = 0.20 + 0.03 * u, fly = u * 1.6;
    vec3 c = mix(vec3(0.030, 0.012, 0.010), vec3(0.008, 0.010, 0.020), win(0.2, 0.9, p.y)) + vec3(1.0, 0.38, 0.12) * exp(-abs(p.y - hor) * 4.5) * 0.35 * win(0.35, 0.9, u);
    for (int l = 2; l >= 0; l--) {                                  // the works along the edge: they are being built while one looks
        float f = float(l), w = 0.12 + 0.05 * (2.0 - f), id = floor(p.x / w + f * 5.0), x = fract(p.x / w + f * 5.0), up = win(0.0, 0.25, u * 1.25 - 0.18 - 0.45 * h1(id + f * 9.0)), tall = (0.06 + 0.34 * h1(id * 3.0 + f)) * up * (1.0 - 0.15 * f);
        float b = step(0.10, x) * step(x, 0.90) * cover(p.y - hor - tall, 0.003) * step(hor - 0.02, p.y), ch = cover(abs(x - 0.7) - 0.07, 0.01) * cover(p.y - hor - tall - 0.10 * up, 0.003) * step(hor, p.y);
        c = mix(c, vec3(0.012, 0.013, 0.018) * (1.0 + f) + vec3(0.10, 0.03, 0.01) * f * 0.3, max(b, ch));
        vec2 g = vec2(x * 4.0, (p.y - hor) * 26.0);
        c += mix(vec3(1.0, 0.45, 0.14), C1, step(0.8, h2(floor(g) + id))) * b * step(0.60, h2(floor(g) + id * 7.0)) * step(0.3, fract(g.x)) * step(0.35, fract(g.y)) * (0.8 - 0.2 * f);
        c += vec3(1.0, 0.5, 0.2) * ch * 0.0 + vec3(0.9, 0.40, 0.18) * up * ex(x - 0.7, 0.10) * ex(p.y - hor - tall - 0.14, 0.05) * 0.35;
    }
    if (p.y < hor) {
        float z = 0.55 / (hor + 0.02 - p.y);
        vec2 w = vec2(p.x * z, z + fly) * 1.5, id = floor(w), f = fract(w) - 0.5;
        float dist_ = length(vec2(p.x * z, (z - 1.05) * 1.0)), wave = win(0.05, 0.62, u) * 11.0, on = win(0.0, 1.0, wave - dist_), melt = win(0.0, 1.0, win(0.52, 0.95, u) * 13.0 - dist_);
        float t = h2(id), tr = 9.0;                                 // paths in the plate: straight, or round a corner
        if (t < 0.34) tr = abs(f.x); else if (t < 0.62) tr = abs(f.y); else { vec2 q = t < 0.81 ? f : vec2(-f.x, f.y); tr = min(abs(length(q - vec2(0.5, 0.5)) - 0.5), abs(length(q + vec2(0.5, 0.5)) - 0.5)); }
        float node = step(0.90, h2(id + 19.0)), nd = length(f), fade = exp(-z * 0.16);
        c = mix(vec3(0.020, 0.022, 0.028), vec3(0.050, 0.054, 0.064), 0.5 * n2(w * 9.0) + 0.5 * step(0.47, max(abs(f.x), abs(f.y)))) * (0.7 + 0.3 * fade);
        float run = pow(0.5 + 0.5 * sin(dot(w, vec2(3.0, 5.0)) - Clock * 7.0), 6.0), aa = 0.02 + 0.010 * z;
        c += mix(vec3(0.45, 0.78, 1.0), C1, 0.35) * on * (1.0 - melt) * ex(tr, 0.022 + aa * 0.4) * (0.45 + 1.6 * run) * fade * 1.5;
        c = mix(c, vec3(1.0, 0.50, 0.12) * (1.5 + 0.8 * n2(w * 7.0 - vec2(0.0, Clock * 2.0))), cover(tr - 0.095, aa) * melt * (0.35 + 0.65 * fade));
        c += vec3(1.0, 0.34, 0.08) * melt * ex(tr, 0.24) * 0.40 * fade;
        c = mix(c, mix(vec3(0.03), vec3(1.0, 0.72, 0.34) * 2.2, win(0.6, 1.4, wave - dist_)), node * cover(nd - 0.25, aa));
        c += vec3(1.0, 0.50, 0.18) * node * win(0.6, 1.4, wave - dist_) * ex(nd, 0.42) * 0.8;
    }
    vec2 b = p - vec2(0.0, mix(-0.32, -0.10, win(0.3, 1.0, u)));    // the ball it all came from
    float r = length(b) / 0.105;
    if (r < 1.0) {
        vec3 n = vec3(b / 0.105, sqrt(1.0 - r * r));
        float ln = max(ex(fract(n.y * 3.0 + 0.5) - 0.5, 0.06), ex(fract(atan(n.x, n.z) * 2.0 + Clock * 0.3) - 0.5, 0.05));
        c = mix(vec3(0.07, 0.075, 0.09) + 0.6 * pow(max(dot(n, normalize(vec3(-0.5, 0.7, 0.6))), 0.0), 8.0), mix(vec3(0.5, 0.85, 1.0), vec3(1.0, 0.6, 0.25), win(0.6, 0.9, u)) * 1.8, ln);
    }
    c += mix(vec3(0.5, 0.85, 1.0), vec3(1.0, 0.55, 0.2), win(0.6, 0.9, u)) * exp(-max(r - 1.0, 0.0) * 2.2) * 0.35;
    return c;
}

// ---- 3: the whole world is a board. A die is thrown over it; whatever it shows, the pips fly off as stars. (Rule the first: there are no rules)
vec3 s3(vec2 p, float u) {
    float hor = 0.18, sway = 0.10 * sin(Clock * 0.8);
    vec2 q = rot(sway * 0.4) * p;
    vec3 c = mix(vec3(1.0, 0.72, 0.80), vec3(0.42, 0.56, 0.98), win(hor, 1.0, q.y));
    for (int i = 0; i < 5; i++) { float f = float(i); vec2 d = q - vec2(fract(h1(f) + Clock * 0.012) * 4.4 - 2.2, 0.42 + 0.40 * h1(f + 3.0)); d.y *= 1.9; c = mix(c, vec3(1.0, 0.97, 0.98), win(0.55, 0.30, length(d) + 0.35 * (fb3(d * 5.0 + f) - 0.5)) * 0.85); }
    for (int i = 0; i < 40; i++) { float f = float(i), t = fract(h1(f + 1.0) + Clock * (0.05 + 0.06 * h1(f + 2.0))); vec2 d = rot(Clock * (1.0 + 2.0 * h1(f)) + f) * (q - vec2(h1(f + 5.0) * 4.0 - 2.0 + 0.1 * sin(t * 20.0 + f), 1.1 - 2.2 * t)); c = mix(c, 0.55 + 0.45 * cos(vec3(0.0, 2.1, 4.2) + f), cover(box(d, vec2(0.014, 0.007)), 0.003)); }
    if (q.y < hor) {
        float z = 0.50 / (hor + 0.015 - q.y);
        vec2 w = vec2(q.x * z, z + Clock * 0.35 + u * 2.0) * 1.35, id = floor(w), f = fract(w) - 0.5;
        float ch = mod(id.x + id.y, 2.0), hop = 0.5 + 0.5 * sin(Clock * 3.0 + h2(id) * 6.28);
        vec3 t = mix(vec3(0.99, 0.95, 0.90), mix(C0, C1, step(0.5, h2(id + 5.0))), ch) * (0.82 + 0.18 * hop);
        t *= 0.72 + 0.28 * win(0.50, 0.42, max(abs(f.x), abs(f.y)));
        c = mix(t, mix(vec3(1.0, 0.72, 0.80), C0, 0.2), 1.0 - exp(-z * 0.13));
        for (int i = 0; i < 7; i++) {                               // the pieces that stand on it
            float g = float(i); vec2 cell = floor(vec2(h1(g) * 8.0 - 4.0, 2.0 + h1(g + 4.0) * 6.0 + Clock * 0.35 + u * 2.0));
        }
    }
    for (int i = 0; i < 9; i++) {
        float g = float(i), z = 1.0 + 0.55 * mod(g * 2.0 - Clock * 0.25 - u, 9.0), x = (h1(g + floor((g * 2.0 - Clock * 0.25 - u) / 9.0)) * 2.0 - 1.0) * 1.6, jump = abs(sin(Clock * 2.4 + g * 1.3)) * 0.18;
        x += sign(x) * 0.35;
        vec2 at = vec2(x, -0.55 + jump) / z + vec2(0.0, hor), d = (q - at) * z;
        float s = min(length(d - vec2(0.0, 0.24)) - 0.075, max(abs(d.x) - 0.05 - 0.09 * win(0.22, -0.02, d.y), abs(d.y - 0.09) - 0.12) - 0.01);
        c = mix(c, mix(C1, vec3(0.40, 0.75, 1.0), h1(g + 2.0)) * (0.75 + 0.5 * win(0.1, -0.1, d.x + 0.4 * d.y)), cover(s, 0.01) * win(9.5, 7.0, z) * win(0.9, 1.3, z));
    }
    // the die: a ray to a turning box
    float roll = u * 9.0, still = win(0.60, 0.72, u), arc = abs(sin(u * 8.0)) * 0.42 * (1.0 - still);
    vec3 o = vec3((mix(1.5, 0.0, win(0.0, 0.62, u))) * -1.0, -0.12 - arc + 0.0, 0.0) * -1.0; o = vec3(mix(-1.7, 0.0, win(0.0, 0.62, u)), -0.16 + arc, 0.0);
    float rad = mix(0.17, 0.31, win(0.45, 0.8, u));
    vec3 rd = normalize(vec3((q - o.xy), -1.6)), ro = vec3(0.0, 0.0, 1.6);
    ro = vec3(q - o.xy, 2.0); rd = vec3(0.0, 0.0, -1.0);
    mat2 A = rot(roll * 1.0 + 0.62), B = rot(roll * 0.73 + 0.55);
    ro.yz = A * ro.yz; rd.yz = A * rd.yz; ro.xz = B * ro.xz; rd.xz = B * rd.xz;
    vec3 m = 1.0 / rd, n = m * ro, k = abs(m) * rad, t1 = -n - k, t2 = -n + k;
    float tN = max(max(t1.x, t1.y), t1.z), tF = min(min(t2.x, t2.y), t2.z);
    float burst = win(0.74, 0.95, u);
    if (tN < tF) {
        vec3 h = (ro + rd * tN) / rad, nn = step(vec3(tN), t1) * -sign(rd);
        vec2 f = abs(nn.x) > 0.5 ? h.yz : abs(nn.y) > 0.5 ? h.xz : h.xy;
        float face = abs(nn.x) > 0.5 ? (nn.x > 0.0 ? 1.0 : 6.0) : abs(nn.y) > 0.5 ? (nn.y > 0.0 ? 2.0 : 5.0) : (nn.z > 0.0 ? 3.0 : 4.0), pip = 9.0;
        if (mod(face, 2.0) > 0.5) pip = min(pip, length(f));
        if (face > 1.5) pip = min(pip, min(length(f - 0.5), length(f + 0.5)));
        if (face > 3.5) pip = min(pip, min(length(f - vec2(0.5, -0.5)), length(f - vec2(-0.5, 0.5))));
        if (face > 5.5) pip = min(pip, min(length(f - vec2(0.5, 0.0)), length(f + vec2(0.5, 0.0))));
        vec3 l = vec3(-0.4, 0.8, 0.6); l.yz = A * l.yz; l.xz = B * l.xz;
        vec3 d = vec3(1.0, 0.98, 0.95) * (0.62 + 0.42 * max(dot(nn, normalize(l)), 0.0)) * (0.86 + 0.14 * win(1.0, 0.86, max(abs(f.x), abs(f.y))));
        d = mix(d, mix(face < 1.5 ? vec3(0.95, 0.20, 0.32) : vec3(0.25, 0.22, 0.40), vec3(1.0, 0.95, 0.6) * 1.6, burst), cover(pip - 0.20, 0.03));
        c = mix(c, d, 1.0);
    }
    for (int i = 0; i < 21; i++) {
        float g = float(i), a = h1(g) * 6.283, v = 0.5 + 1.7 * h1(g + 2.0), t = burst;
        vec2 d = rot(Clock * 2.0 + g) * (q - o.xy - vec2(cos(a), sin(a)) * v * t);
        float an = atan(d.y, d.x), rr = length(d), star = rr - 0.052 * (1.0 + 0.6 * t) * (0.62 + 0.38 * cos(an * 5.0));
        vec3 hue = 0.62 + 0.38 * cos(vec3(0.0, 2.1, 4.2) + g * 1.3);
        c = mix(c, mix(hue, vec3(1.0, 0.95, 0.6), 0.4) * 1.25, cover(star, 0.006) * step(0.01, t));
        c += hue * 0.10 * ex(rr, 0.12) * step(0.01, t);
    }
    return c;
}

// ---- 4: down through the light of a holy place, and down; the gold goes red, the red goes black
vec3 s4(vec2 p, float u) {
    p = rot(0.7 * u + 0.1 * sin(Clock * 0.5)) * (p - vec2(0.05 * sin(Clock * 0.7), 0.04));
    float r = length(p), a = atan(p.y, p.x), fall = u * u * 11.0 + u * 5.0, z = 0.62 / max(r, 0.02) + fall, lv = floor(z), f = fract(z), deep = win(0.0, 1.0, u * 1.25 - 0.12 + 0.030 * (0.62 / max(r, 0.05)));
    vec3 light = mix(vec3(1.0, 0.86, 0.56), mix(C0, vec3(0.55, 0.02, 0.06), 0.4), win(0.25, 0.75, deep)), wall = mix(vec3(0.80, 0.72, 0.60), vec3(0.055, 0.020, 0.030), win(0.05, 0.75, deep));
    float n = 12.0, s = a / 6.28318 * n, id = floor(s), x = (fract(s) - 0.5), lit = win(0.16, 0.5, u) < h2(vec2(id, lv)) ? 1.0 : 0.25 + 0.5 * h2(vec2(id, lv + 3.0));
    // each storey: twelve pointed windows, a band of lace over them
    float y = f, top = 0.72 - 1.15 * pow(abs(x) * 1.9, 1.6), w = max(abs(x) - 0.36, max(y - top, 0.10 - y)), mull = min(abs(x), abs(abs(x) - 0.18)), rose = abs(length(vec2(x * 2.2, (y - 0.56) * 1.3)) - 0.16);
    float gls = cover(w, 0.02) * (1.0 - ex(mull, 0.022)) * (1.0 - ex(rose, 0.03)), aa = 1.0;
    vec3 pane = light * (0.55 + 0.9 * h2(floor(vec2(s * 6.0, z * 9.0)))) * 1.5;
    vec3 c = wall * (0.18 + 0.55 * win(0.40, 0.50, abs(x)) + 0.35 * ex(y - 0.86, 0.03) + 0.35 * ex(y - 0.95, 0.02) + 0.22 * ex(fract(s * 4.0) - 0.5, 0.2) * step(0.86, y) * step(y, 0.95));
    c = mix(c, pane * lit, gls);
    c += light * ex(w, 0.08) * 0.35 * lit;
    c *= win(0.0, 0.34, r) * (0.55 + 0.75 * win(0.1, 1.1, r));
    c += mix(vec3(1.0, 0.92, 0.75), vec3(0.45, 0.01, 0.03), win(0.35, 0.8, u)) * exp(-r * mix(3.0, 7.0, u)) * mix(1.5, 0.55, win(0.3, 0.8, u));
    c = mix(c, vec3(0.012, 0.004, 0.008), win(0.72, 1.0, u) * win(0.75, 0.10, r));
    for (int i = 0; i < 34; i++) {                                  // the feathers that fall with him: white above, black below
        float g = float(i), t = fract(h1(g) + u * (0.9 + 0.8 * h1(g + 1.0)) + Clock * 0.03), an = h1(g + 2.0) * 6.283 + t * 0.7, rr = 0.06 + 1.7 * t * t, sz = 0.03 + 0.17 * t * t;
        vec2 d = rot(h1(g + 5.0) * 6.283 + Clock * (0.5 + h1(g + 6.0))) * (p - vec2(cos(an), sin(an)) * rr) / sz;
        d.y += 0.30 * d.x * d.x;
        float bl = max(abs(d.y) - 0.24 * sqrt(max(1.0 - d.x * d.x, 0.0)) * (0.55 + 0.45 * win(-1.0, 0.2, d.x)), abs(d.x) - 1.0), barb = 0.75 + 0.25 * sin((d.x * 1.0 + abs(d.y) * 1.8) * 26.0);
        vec3 col = mix(vec3(1.0, 0.97, 0.92), vec3(0.030, 0.012, 0.020), win(0.22, 0.62, u + 0.3 * (h1(g + 8.0) - 0.5))) * barb;
        c = mix(c, col + light * ex(d.y, 0.05) * 0.30, cover(bl, 0.05) * win(0.0, 0.12, t));
        c += C0 * ex(bl, 0.12) * 0.22 * win(0.4, 0.8, u) * win(0.0, 0.2, t);
    }
    return c;
}

// ---- 5: before dawn, over the clouds, a rock and one man on it. One blow, and the sea of clouds stands open to the sun
vec3 s5(vec2 p, float u) {
    p = p * mix(1.0, 0.90, u) + vec2(0.0, 0.0);
    float hor = 0.02, blow = win(0.52, 0.535, u), t = max(u - 0.525, 0.0), day = win(0.54, 0.86, u);
    vec3 c = mix(mix(vec3(0.20, 0.17, 0.30), vec3(1.0, 0.56, 0.24), day), mix(vec3(0.020, 0.030, 0.085), vec3(0.16, 0.24, 0.46), day), win(hor, 0.85, p.y)) + vec3(1.0) * sky(p) * win(0.1, 0.6, p.y) * (1.0 - day) * 0.8;
    vec2 sun = vec2(0.0, hor + 0.015 + 0.10 * day);
    c += vec3(1.0, 0.74, 0.38) * day * (exp(-length(p - sun) * 2.2) * 1.0 + cover(length(p - sun) - 0.095, 0.01) * 2.6);
    c = mix(c, mix(vec3(0.07, 0.07, 0.15), vec3(0.45, 0.24, 0.22), day), cover(p.y - hor - 0.15 * hill(p.x, 8.0, 1.0) + 0.02, 0.006) * (1.0 - day * 0.55 * ex(p.x, 0.25)));
    if (p.y < hor + 0.05) {
        float z = 0.42 / max(hor + 0.075 - p.y, 0.02), gap = blow * (0.02 + 1.35 * (1.0 - exp(-t * 7.0))) * (0.35 + 0.25 * z) / z * 1.35;
        float side = abs(p.x) - gap * 0.62, push = exp(-max(side, 0.0) * 5.0) * blow * exp(-t * 2.0);
        vec2 w = vec2(p.x * z * 0.9 - sign(p.x) * gap * z * 0.5, z * 1.1 + Clock * 0.06);
        float n = fb(w * 1.5 + 0.4 * fb(w * 3.0)), m = fb(w * 1.5 + vec2(-0.10, 0.10) + 0.4 * fb(w * 3.0)), lit = clamp((n - m) * 6.0 + 0.45, 0.0, 1.0);
        vec3 cl = mix(mix(vec3(0.085, 0.095, 0.19), vec3(0.30, 0.31, 0.46), lit), mix(vec3(0.40, 0.23, 0.27), vec3(1.0, 0.76, 0.54), lit), day * (0.45 + 0.55 * exp(-abs(p.x) * 0.9))) * (0.55 + 0.75 * n);
        cl += vec3(1.0, 0.85, 0.6) * push * 0.8;
        vec3 land_ = mix(vec3(0.05, 0.08, 0.08), vec3(0.42, 0.40, 0.22), fb(vec2(p.x * z, z * 1.4) * 2.0)) * (0.3 + 0.9 * day) + vec3(1.0, 0.72, 0.36) * pow(max(1.0 - abs(p.x - 0.05 * sin(z * 2.0)) * z * 5.0, 0.0), 1.0) * day * 0.9;
        float open = win(0.02, -0.04, side + 0.12 * (n - 0.5) / z) * blow;
        c = mix(c, mix(cl, land_, open), win(hor + 0.05, hor - 0.03, p.y + 0.05 * (n - 0.5)));
        c += vec3(1.0, 0.80, 0.50) * ex(side + 0.10 * (n - 0.5) / z, 0.025) * blow * (0.4 + 1.2 * exp(-t * 6.0)) * win(hor + 0.05, hor - 0.05, p.y);
    }
    float up = -0.20 + 0.03 * n2(vec2(p.x * 30.0, 1.0)) - 0.5 * pow(max(abs(p.x) - 0.09, 0.0) * 5.0, 1.2), rock = cover(p.y - up, 0.005) * step(abs(p.x), 0.30 + 0.08 * (-0.2 - p.y));
    c = mix(c, mix(vec3(0.020, 0.022, 0.040), vec3(0.10, 0.055, 0.045), day) * (0.6 + 0.8 * fb(p * vec2(26.0, 7.0))), rock);
    vec2 b = p - vec2(0.0, -0.195);                                 // he stands; he strikes; he stands
    float reach_ = win(0.50, 0.53, u) * (1.0 - 0.5 * win(0.62, 0.8, u)), body = min(length(b - vec2(0.0, 0.158)) - 0.0165, box(b - vec2(0.0, 0.100), vec2(0.019, 0.036)) - 0.006);
    body = min(body, min(seg(b, vec2(-0.008, 0.066), vec2(-0.034, 0.0)) - 0.010, seg(b, vec2(0.008, 0.066), vec2(0.036, 0.0)) - 0.010));
    body = min(body, min(seg(b, vec2(0.018, 0.128), vec2(0.036, mix(0.080, 0.165, reach_))) - 0.0075, seg(b, vec2(-0.018, 0.128), vec2(-0.040, 0.092)) - 0.0075));
    body = min(body, seg(b, vec2(-0.012, 0.085), vec2(-0.075, 0.060 + 0.012 * sin(Clock * 3.0 + b.x * 40.0))) - 0.0035);
    c = mix(c, vec3(0.012, 0.010, 0.016), cover(body, 0.003));
    c += vec3(1.0, 0.85, 0.6) * ex(body, 0.004) * day * 0.7 * step(0.0, b.y);
    vec2 fist = vec2(0.036, -0.030);
    float w = length((p - fist) * vec2(1.0, 1.5));
    c += vec3(1.0, 0.92, 0.80) * blow * (ex(w - t * 6.5, 0.02 + t * 0.4) * exp(-t * 6.0) * 1.3 + gl(w, 0.03) * exp(-t * 26.0) * 3.0);
    return c;
}

// ---- 6: a diary. What she writes stands up as a picture; then an earlier line is written anew, and the picture has always been another
float hand(vec2 q, float n, float to) { float x = q.x, y = 0.0; y = 0.30 * sin(x * 23.0 + n) + 0.22 * sin(x * 37.0 + n * 2.0) + 0.16 * sin(x * 61.0 + n * 5.0); return ex(q.y - y * 0.020, 0.0042) * step(0.0, x) * step(x, to) * step(0.10, fract(x * 5.3 + h1(n))) ; }
vec3 s6(vec2 p, float u) {
    p = rot(-0.05 + 0.04 * u) * p * mix(1.02, 0.90, u);
    vec3 desk = mix(vec3(0.10, 0.055, 0.035), vec3(0.20, 0.11, 0.065), fb(vec2(p.x * 2.0, p.y * 26.0))) * 0.7;
    float pg = box(p, vec2(1.42, 0.84)) - 0.01;
    vec3 paper = vec3(0.96, 0.92, 0.82) * (0.93 + 0.10 * fb(p * 7.0)) - 0.10 * ex(p.x, 0.10) - 0.05 * win(0.6, 1.4, abs(p.x));
    vec3 c = mix(desk * (1.0 - 0.6 * exp(-max(pg, 0.0) * 12.0)), paper, cover(pg, 0.004));
    float ch = win(0.60, 0.72, u), ink = 0.0, gold = 0.0;
    for (int i = 0; i < 9; i++) {                                   // the left page: her lines
        float f = float(i); vec2 q = p - vec2(-1.28, 0.62 - 0.145 * f);
        c -= 0.045 * ex(q.y + 0.035, 0.002) * step(0.0, q.x) * step(q.x, 1.12) * step(pg, 0.0);
        float to = 1.08 * win(0.02 + 0.055 * f, 0.08 + 0.055 * f, u) * (0.72 + 0.28 * h1(f + 3.0));
        if (i == 2) { ink += hand(q, f, to) * (1.0 - ch); float back = 1.06 * win(0.58, 0.72, u); gold += hand(q, f + 40.0, back); gold += gl(length(q - vec2(back, 0.0)), 0.012) * step(0.001, back) * step(back, 1.05); }
        else ink += hand(q, f, to);
    }
    c = mix(c, vec3(0.10, 0.11, 0.22), min(ink, 1.0) * 0.85);
    c = mix(c, vec3(0.80, 0.52, 0.10), min(gold, 1.0));
    c += vec3(1.0, 0.75, 0.35) * gold * 0.35;
    vec2 q = p - vec2(0.72, 0.0);                                   // the right page: a picture in water-colour
    float in_ = box(q, vec2(0.60, 0.66)), rag = in_ + 0.05 * (fb(p * 6.0) - 0.5), wet = fb(p * 5.0 + 2.0), grow = win(0.10, 0.52, u);
    vec3 a = mix(vec3(0.98, 0.80, 0.62), vec3(0.52, 0.72, 0.92), win(-0.2, 0.6, q.y)), b = mix(vec3(0.42, 0.36, 0.66), vec3(0.10, 0.12, 0.34), win(-0.2, 0.6, q.y));
    b += vec3(1.0, 0.95, 0.75) * sky(q * 1.3 + 1.0) * 1.3;
    float hl = cover(q.y + 0.18 - 0.20 * hill(q.x, 3.0, 2.2), 0.02), hl2 = cover(q.y + 0.34 - 0.16 * hill(q.x, 7.0, 2.6), 0.02);
    a = mix(mix(a, vec3(0.48, 0.70, 0.55), hl * 0.9), vec3(0.36, 0.60, 0.34), hl2); b = mix(mix(b, vec3(0.20, 0.22, 0.42), hl), vec3(0.11, 0.14, 0.27), hl2);
    float cot = min(box(q - vec2(-0.05, -0.14), vec2(0.085, 0.060)), max(abs(q.x + 0.05) * 0.8 + (q.y + 0.02) - 0.035, -0.09 - q.y));
    a = mix(a, vec3(0.85, 0.50, 0.38), cover(cot, 0.006));
    float cas = 9.0;
    for (int i = 0; i < 5; i++) { float f = float(i) - 2.0, tl = 0.40 - 0.075 * abs(f) + 0.04 * h1(f + 9.0); vec2 d = q - vec2(f * 0.115, -0.20); cas = min(cas, box(d - vec2(0.0, tl * 0.5), vec2(0.040, tl * 0.5))); cas = min(cas, max(abs(d.x) * 2.3 + (d.y - tl - 0.13), tl - d.y)); }
    cas = min(cas, box(q - vec2(0.0, -0.12), vec2(0.26, 0.11)));
    b = mix(b, vec3(0.86, 0.84, 0.95), cover(cas, 0.006));
    b = mix(b, vec3(1.0, 0.80, 0.35), cover(cas + 0.02, 0.004) * step(0.80, h2(floor(q * vec2(38.0, 26.0)))));
    float sweep = win(-0.06, 0.06, ch * 1.6 - length(q - vec2(-0.5, 0.35)) + 0.14 * (wet - 0.5));
    vec3 pic = mix(a, b, sweep) * (0.86 + 0.28 * wet);
    pic = mix(pic, vec3(1.0, 0.85, 0.45), ex(ch * 1.6 - length(q - vec2(-0.5, 0.35)) + 0.14 * (wet - 0.5), 0.03) * step(0.01, ch) * step(ch, 0.99));
    c = mix(c, pic, win(0.02, -0.03, rag) * win(-0.02, 0.10, grow * 1.35 - 0.40 - 0.6 * length(q) + 0.3 * wet) * 0.95);
    for (int i = 0; i < 16; i++) { float f = float(i), t = win(0.66, 1.0, u); vec2 d = rot(f + u * 3.0) * (p - vec2(0.72, -0.05) - vec2(h1(f) * 2.0 - 1.0, 0.2 + 0.7 * h1(f + 1.0)) * t * 0.9 * vec2(1.0, 0.9)); float an = atan(d.y, d.x), fl = i % 2 == 0 ? length(d) - 0.026 * (0.60 + 0.40 * cos(an * 5.0)) : length(d) - 0.024 * (0.72 + 0.28 * abs(cos(an * 2.5))); c = mix(c, i % 2 == 0 ? vec3(1.0, 0.82, 0.32) : mix(C1, vec3(1.0, 0.72, 0.85), h1(f)), cover(fl, 0.004) * step(0.01, t)); }
    vec2 nib = p - (u < 0.58 ? vec2(-1.28 + 1.08 * fract(u / 0.055) * 0.9, 0.62 - 0.145 * min(floor(max(u - 0.02, 0.0) / 0.055), 8.0)) : vec2(-1.28 + 1.06 * win(0.58, 0.72, u), 0.33));
    float pen = max(abs(dot(nib, normalize(vec2(1.0, -0.62)))) - 0.010 - 0.02 * win(0.05, 0.4, dot(nib, normalize(vec2(0.62, 1.0)))), max(-dot(nib, normalize(vec2(0.62, 1.0))), dot(nib, normalize(vec2(0.62, 1.0))) - 0.55));
    c = mix(c, mix(vec3(0.98, 0.97, 0.95), vec3(0.45, 0.58, 0.90), win(0.02, 0.10, abs(dot(nib, normalize(vec2(1.0, -0.62)))) * 6.0)) * (0.8 + 0.2 * sin(dot(nib, vec2(0.62, 1.0)) * 160.0)), cover(pen, 0.004) * step(u, 0.74));
    return c;
}

// ---- 7: a city breaks; and the pieces stand still in the air; and go home
float holy(vec2 q) {
    float d = 9.0;
    for (int i = 0; i < 13; i++) { float f = float(i) - 6.0, w = 0.075 + 0.05 * h1(f + 2.0), tl = 0.26 + 0.52 * h1(f * 1.7 + 4.0) * exp(-abs(f) * 0.10) + (i == 6 ? 0.34 : 0.0); vec2 e = q - vec2(f * 0.245 + 0.04 * h1(f), -0.62); d = min(d, box(e - vec2(0.0, tl * 0.5), vec2(w, tl * 0.5))); d = min(d, max(abs(e.x) * 1.9 + (e.y - tl) - w * 1.9, tl - e.y - 0.001)); }
    return min(d, q.y + 0.60);
}
vec3 s7(vec2 p, float u) {
    p = p * mix(0.94, 1.06, u);
    float loose = win(0.02, 0.26, u) * (1.0 - win(0.50, 0.84, u)), still = win(0.26, 0.34, u), light = win(0.40, 0.85, u);
    vec2 crown = vec2(0.0, 0.52);
    vec3 c = mix(mix(vec3(0.34, 0.20, 0.17), vec3(0.09, 0.08, 0.11), win(-0.6, 0.8, p.y)), mix(vec3(1.0, 0.88, 0.62), vec3(0.62, 0.74, 0.92), win(-0.5, 1.0, p.y)), light);
    float smoke = fb(vec2(p.x * 1.4 + Clock * 0.05 * (1.0 - still), p.y * 1.7 - Clock * 0.10 * (1.0 - still)));
    c = mix(c, vec3(0.055, 0.045, 0.055), win(0.45, 0.8, smoke) * (1.0 - light) * 0.75);
    float rr = length(p - crown), an = atan(p.x - crown.x, p.y - crown.y);
    c += mix(C0, vec3(1.0), 0.5) * light * (exp(-rr * 2.4) * 0.8 + ex(rr - 0.135, 0.008) * 1.8 + ex(rr - 0.165, 0.004) * 0.8);
    float wing = abs(p.x) * 1.0, ft = 0.0;                          // two wings of light, feather by feather
    for (int i = 0; i < 9; i++) { float f = float(i), a = mix(1.05, 2.45, f / 8.0) , len = light * (1.65 - 0.10 * f); vec2 d = vec2(abs(p.x), p.y - crown.y + 0.05), w = vec2(sin(a - 0.35 * (1.0 - light)), cos(a - 0.35 * (1.0 - light))); float x = dot(d, w), y = dot(d, vec2(w.y, -w.x)) + 0.10 * x * x; ft += ex(y, 0.020 + 0.055 * x) * step(0.05, x) * win(len, len * 0.55, x) * (0.35 + 0.65 * win(0.0, 0.25, x)); }
    c += mix(vec3(1.0, 0.97, 0.88), C0, 0.25) * min(ft, 1.6) * 0.42 * light;
    float N = 11.0, best = 0.0, sh = 0.0;
    vec3 stone = vec3(0.0);
    vec2 g = floor(p * N);
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {   // the city in pieces, each looked for near where it hangs
        vec2 id = g + vec2(float(i), float(j)), h = h22(id + 3.0), home = (id + 0.5) / N;
        vec2 off = (h - vec2(0.5, 0.35)) * vec2(0.22, 0.24) * loose * (0.5 + 0.9 * win(-0.6, 0.4, home.y)) + vec2(0.0, 0.010 * sin(Clock * 0.7 + h.x * 9.0) * loose);
        vec2 q = rot((h.x - 0.5) * 2.2 * loose) * (p - home - off) + home;
        if (max(abs(q.x - home.x), abs(q.y - home.y)) < 0.5 / N && holy(q) < 0.0) { best = 1.0; sh = holy(q); vec2 b = fract(q * vec2(15.0, 22.0) + vec2(0.5 * mod(floor(q.y * 22.0), 2.0), 0.0)); float jn = win(0.0, 0.08, b.x) * win(0.0, 0.12, b.y); stone = mix(vec3(0.17, 0.14, 0.15), vec3(0.95, 0.89, 0.78), 0.12 + 0.80 * light) * (0.70 + 0.30 * jn) * (0.75 + 0.35 * h.y); float pane = step(0.80, h2(floor(q * vec2(20.0, 11.0)))) * step(0.25, fract(q.x * 20.0)) * step(0.2, fract(q.y * 11.0)); stone = mix(stone, mix(vec3(0.9, 0.35, 0.12), vec3(1.0, 0.82, 0.42), light), pane * (0.35 + 0.65 * light)); }
    }
    c = mix(c, stone * mix(1.0, 0.78 + 0.35 * exp(-rr * 1.0), light), best);
    c += mix(C0, vec3(1.0), 0.3) * ex(holy(p), 0.012) * win(0.55, 0.90, u) * 0.9;
    for (int i = 0; i < 30; i++) { float f = float(i), t = fract(h1(f) + Clock * 0.06); vec2 d = p - vec2(h1(f + 3.0) * 3.6 - 1.8 + 0.05 * sin(Clock + f), -0.9 + 1.9 * t); c += mix(C0, vec3(1.0), 0.5) * gl(length(d), 0.006) * light * sin(t * PI); }
    return c;
}

void main() {
    vec2 p = (vUv * 2.0 - 1.0) * vec2(Lens.y, 1.0);
    float u = clamp(Age, 0.0, 1.0);
    int k = int(Kind + 0.5);
    fragColor = done(k == 0 ? s0(p, u) : k == 1 ? s1(p, u) : k == 2 ? s2(p, u) : k == 3 ? s3(p, u) : k == 4 ? s4(p, u) : k == 5 ? s5(p, u) : k == 6 ? s6(p, u) : s7(p, u));
}
