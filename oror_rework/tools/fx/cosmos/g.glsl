#version 150

// Films of their own (5): 0 イグドラシル, 1 御世姫命, 2 無垢なる全能, 3 凄惨たる暴虐, 4 邪沌の呪詛, 5 戒進の研究.
#moj_import <scene>

// ---- 0: up along one trunk. The floor of a sea; roots; a wood; snow; clouds; stars: nine worlds, and it is the same tree in all of them
vec3 world9(float y, vec2 p, out vec3 lf) {                         // the air of the world that is at that height
    float k = clamp(y, 0.0, 7.999), i = floor(k), f = win(0.72, 1.0, fract(k)); vec3 a = vec3(0.0), b = vec3(0.0), la = vec3(0.0), lb = vec3(0.0);
    for (int j = 0; j < 2; j++) { float n = min(i + float(j), 8.0); vec3 c = n < 0.5 ? vec3(0.010, 0.075, 0.14) : n < 1.5 ? vec3(0.030, 0.22, 0.27) : n < 2.5 ? vec3(0.13, 0.080, 0.055) : n < 3.5 ? vec3(0.14, 0.30, 0.13) : n < 4.5 ? vec3(0.62, 0.36, 0.17) : n < 5.5 ? vec3(0.60, 0.69, 0.80) : n < 6.5 ? vec3(0.95, 0.76, 0.52) : n < 7.5 ? vec3(0.16, 0.18, 0.42) : vec3(0.012, 0.014, 0.05);
        vec3 l = n < 1.5 ? vec3(0.25, 0.85, 0.75) : n < 2.5 ? vec3(0.85, 0.62, 0.30) : n < 3.5 ? vec3(0.50, 0.85, 0.30) : n < 4.5 ? vec3(1.0, 0.52, 0.20) : n < 5.5 ? vec3(0.92, 0.97, 1.0) : n < 6.5 ? vec3(1.0, 0.85, 0.40) : vec3(0.70, 0.82, 1.0); if (j == 0) { a = c; la = l; } else { b = c; lb = l; } }
    lf = mix(la, lb, f); return mix(a, b, f);
}
vec3 s0(vec2 p, float u) {
    float climb = (u * u * (3.0 - 2.0 * u)) * 8.3 - 0.1, y = climb + (p.y + 0.6) * 0.62; vec3 lf, c = world9(y, p, lf);
    c *= 0.80 + 0.45 * fb(vec2(p.x * 1.6, y * 2.2)) + 0.35 * exp(-abs(p.x) * 1.8);
    float sea = win(2.0, 1.5, y), snow = win(4.6, 5.1, y) * win(6.0, 5.6, y), cloud = win(5.8, 6.2, y) * win(7.3, 6.7, y), night = win(6.9, 7.8, y), wood = win(2.8, 3.2, y) * win(5.0, 4.5, y);
    c += vec3(0.5, 0.95, 1.0) * sea * pow(n2(vec2((p.x - p.y * 0.3) * 5.0, Clock * 0.3)), 4.0) * 0.55; c += vec3(1.0) * sky(vec2(p.x, y * 1.4)) * night * 1.8;
    c = mix(c, vec3(1.0, 0.94, 0.84), cloud * win(0.42, 0.72, fb(vec2(p.x * 1.4 + Clock * 0.04, y * 5.0))) * 0.85);
    for (int l = 0; l < 2; l++) { float f = float(l), w = 0.42 - 0.12 * f, id = floor(p.x / w + 0.37 * f), x = (fract(p.x / w + 0.37 * f) - 0.5) * w, k = h1(id + f * 9.0); float tr = abs(x + 0.04 * (k - 0.5)) - 0.020 * (0.6 + k); c = mix(c, c * (0.62 - 0.16 * f), cover(tr, 0.01) * max(wood, snow * 0.6) * step(0.25, k)); }
    float tw = 0.215 + 0.030 * sin(y * 3.0) + 0.05 * (fb(vec2(y * 2.0, 3.0)) - 0.5) + 0.35 * exp(-max(y - 1.1, 0.0) * 1.4) * win(3.0, 1.6, y) * 0.8, x = p.x / tw, bark = 0.0;      // the trunk: strands that wind about one another
    if (abs(x) < 1.0) {
        float an = asin(clamp(x, -1.0, 1.0)), z = cos(an); for (int i = 0; i < 4; i++) { float f = float(i); bark += pow(0.5 + 0.5 * sin(an * (3.0 + f * 2.0) + y * (2.2 + 1.1 * f) * (mod(f, 2.0) < 0.5 ? 1.0 : -1.0) + 5.0 * fb3(vec2(an + f, y * 1.4))), 3.0) / (1.0 + f * 0.6); }
        vec3 wd = mix(vec3(0.17, 0.12, 0.085), mix(vec3(0.72, 0.56, 0.36), lf, 0.35), clamp(bark * 0.42, 0.0, 1.0)) * (0.30 + 0.85 * z) ; wd = mix(wd, vec3(0.88, 0.93, 1.0), snow * win(0.5, 0.8, fb(vec2(an * 3.0, y * 6.0))) * 0.8);
        wd += mix(C0, C1, 0.5) * pow(0.5 + 0.5 * sin(an * 5.0 + y * 4.0 - Clock * 2.0), 14.0) * (0.55 + 0.7 * night); c = wd * mix(1.0, 0.62, night);
    }
    c += mix(C1, lf, 0.4) * ex(abs(p.x) - tw, 0.030) * 0.22;
    for (int i = 0; i < 9; i++) {                                   // its boughs, that go by; each world has its leaves
        float g = float(i) + floor(climb * 1.55) - 3.0, by = g / 1.55, sd = mod(g, 2.0) * 2.0 - 1.0; vec2 q = vec2(p.x * sd - tw * 0.8, (y - by) / 0.62 - (0.18 + 0.20 * h1(g)) * p.x * sd); if (by < 1.9) continue;
        float L = 1.0 + 0.7 * h1(g + 2.0), bw = 0.040 * (1.0 - q.x / L), b = max(abs(q.y - 0.03 * sin(q.x * 7.0 + g)) - bw, max(-q.x, q.x - L)); c = mix(c, mix(vec3(0.15, 0.10, 0.075), lf * 0.4, 0.25), cover(b, 0.006));
        float clump = length((q - vec2(L * 0.62, 0.05)) * vec2(0.62, 1.35)) - 0.24 - 0.16 * (fb(vec2(p.x, y) * 6.0 + g) - 0.5); vec2 lg = vec2(p.x * 26.0, y * 42.0), id = floor(lg), h = h22(id + g); float leaf = length((fract(lg) - 0.25 - 0.5 * h) * vec2(1.0, 1.6)) - 0.30;
        c = mix(c, lf * (0.40 + 0.75 * h.x) * mix(1.0, 0.75, night), cover(leaf, 0.10) * win(0.03, -0.10, clump) * 0.95); c += lf * cover(leaf, 0.10) * win(0.03, -0.10, clump) * night * step(0.8, h.y) * 0.8;
    }
    for (int i = 0; i < 34; i++) { float g = float(i), t = fract(h1(g) - u * 1.2 * (0.5 + h1(g + 1.0)) - Clock * 0.03); vec2 d = rot(g + Clock * 1.5) * (p - vec2(h1(g + 2.0) * 3.6 - 1.8 + 0.06 * sin(Clock + g), t * 2.3 - 1.15)); float s = 0.018 + 0.016 * h1(g + 3.0); c = mix(c, lf * 1.1, cover(length(d * vec2(1.0, 2.1)) - s, 0.005) * (sea > 0.5 ? 0.35 : 0.9)); }
    return c;
}

// ---- 1: "that up is up is dull." The sea goes up, and the stones; there are stars inside a cloud; a shadow walks off without him it belongs to
vec3 s1(vec2 p, float u) {
    float up = win(0.16, 0.80, u), fl = win(0.05, 0.16, u);
    vec3 c = mix(mix(vec3(1.0, 0.80, 0.84), C0, 0.25), vec3(0.50, 0.70, 0.96), win(-0.15, 0.95, p.y)); c += vec3(1.0, 0.95, 0.85) * exp(-length(p - vec2(-0.95, 0.42)) * 2.2) * 0.45;
    for (int i = 0; i < 4; i++) {                                   // clouds, and within them it is night
        float f = float(i); vec2 at = vec2(-1.25 + 0.86 * f + 0.05 * sin(Clock * 0.3 + f), 0.52 + 0.16 * sin(f * 2.3)), q = p - at; float d = length(q * vec2(0.72, 1.25)) - 0.23 - 0.05 * h1(f) - 0.13 * (fb(q * 4.5 + f * 5.0) - 0.45); vec3 in_ = mix(vec3(0.14, 0.09, 0.32), vec3(0.03, 0.03, 0.14), win(-0.2, 0.2, q.y)) + vec3(1.0, 0.95, 0.8) * sky(q * 2.3 + f) * 2.0 + C0 * pow(fb(q * 6.0), 3.0) * 0.5;
        float open = win(0.18 + 0.10 * f, 0.44 + 0.10 * f, u); c = mix(c, mix(vec3(1.0, 0.97, 0.98) * (0.88 + 0.16 * win(-0.15, 0.15, q.y)), in_, open * win(0.0, -0.10, d)), cover(d, 0.018)); c += vec3(1.0, 0.95, 0.9) * ex(d, 0.018) * 0.4;
    }
    float hor = -0.22 - 0.42 * up * 0.5, wv = 0.012 * sin(p.x * 17.0 + Clock * 2.0) + 0.02 * up * sin(p.x * 7.0 - Clock * 3.0);
    vec3 sea = mix(vec3(0.10, 0.46, 0.60), vec3(0.46, 0.84, 0.86), win(-1.0, hor, p.y)) * (0.86 + 0.24 * n2(vec2(p.x * 7.0, p.y * 46.0 + Clock * 1.4))) + vec3(1.0) * pow(n2(vec2(p.x * 12.0, p.y * 70.0 + Clock * 2.0)), 9.0) * 0.8;
    c = mix(c, sea, cover(p.y - hor - wv, 0.005));
    for (int i = 0; i < 7; i++) {                                   // columns of water, thin in the middle, that end in drops
        float f = float(i), x = -1.55 + 0.52 * f + 0.10 * sin(f * 3.0), k = win(0.18 + 0.05 * h1(f), 0.70 + 0.10 * h1(f), u), top = hor + k * (1.1 + 0.5 * h1(f + 1.0)), v = clamp((p.y - hor) / max(top - hor, 0.01), 0.0, 1.0), w = 0.030 + 0.12 * exp(-v * 7.0) + 0.045 * exp(-pow((v - 1.0) * 5.0, 2.0)) + 0.012 * sin(p.y * 26.0 - Clock * 7.0 + f), xx = p.x - x - 0.05 * sin(p.y * 5.0 - Clock * 1.5 + f) * v;
        float d = max(abs(xx) - w * k, p.y - top - sqrt(max(w * w - xx * xx, 0.0))); if (p.y < hor - 0.05) d = 9.0; vec3 wt = mix(vec3(0.26, 0.66, 0.76), vec3(0.90, 1.0, 1.0), 0.35 + 0.65 * pow(abs(xx) / max(w, 0.01), 2.0)) + vec3(1.0) * ex(xx + w * 0.4, 0.007) * 0.5; c = mix(c, wt, cover(d, 0.005) * 0.90);
    }
    for (int i = 0; i < 40; i++) { float f = float(i), k = win(0.20 + 0.30 * h1(f), 0.95, u); vec2 d = p - vec2(h1(f + 1.0) * 3.6 - 1.8, mix(hor - 0.02, 0.15 + 0.95 * h1(f + 2.0), k) + 0.012 * sin(Clock * 1.7 + f)); float r = 0.008 + 0.020 * h1(f + 3.0); float e = length(d * vec2(1.0 + 0.2 * sin(Clock * 5.0 + f), 1.0)) - r; if (k > 0.0) { if (i % 4 == 0) c = mix(c, vec3(0.52, 0.46, 0.50) * (0.75 + 0.5 * win(-r, r, d.y)), cover(box(rot(f + Clock * 0.4) * d, vec2(r * 1.2, r)) - r * 0.3, 0.003)); else { c = mix(c, vec3(0.62, 0.90, 0.95), cover(e, 0.003) * 0.85); c += vec3(1.0) * gl(length(d - vec2(-r * 0.35, r * 0.4)), 0.003) * 0.8; } } }
    vec3 sand = mix(vec3(0.98, 0.88, 0.76), vec3(0.88, 0.72, 0.62), fb(p * 14.0)); float shore = p.y + 0.60 + 0.05 * sin(p.x * 2.2) ; c = mix(c, sand, cover(shore, 0.006));
    vec2 b = p - vec2(0.30, -0.70);                                 // the little one: a halo to sit on; and the shadow
    float go = win(0.42, 0.98, u), st = go * 5.0; vec2 s = p - vec2(0.36 + 0.95 * go, -0.735 + 0.010 * abs(sin(st * 6.0))); s = vec2(s.x + s.y * 0.35, s.y * 1.0); float leg = 0.030 * sin(st * 6.0) * step(0.001, go);
    float sh = min(length((s - vec2(0.0, 0.130)) * vec2(1.0, 0.95)) - 0.030, max(abs(s.x) - 0.016 - 0.24 * (0.105 - s.y), max(0.030 - s.y, s.y - 0.105))); sh = min(sh, min(seg(s, vec2(-0.010, 0.035), vec2(-0.012 - leg, 0.0)) - 0.007, seg(s, vec2(0.010, 0.035), vec2(0.012 + leg, 0.0)) - 0.007)); c = mix(c, vec3(0.26, 0.17, 0.30), cover(sh, 0.004) * 0.88);
    b.y -= 0.02 + 0.012 * sin(Clock * 1.5); float hl = abs(length(b * vec2(1.0, 3.2) - vec2(0.0, 0.115)) - 0.120) - 0.010, bd = max(abs(b.x) - 0.016 - 0.30 * (0.125 - b.y), max(0.040 - b.y, b.y - 0.125)), hd = length(b - vec2(0.0, 0.152)) - 0.034, hr = min(length((b - vec2(0.0, 0.160)) * vec2(0.95, 1.0)) - 0.041, max(abs(b.x) - 0.040 + 0.02 * sin(b.y * 40.0), max(0.045 - b.y, b.y - 0.16)));
    c = mix(c, vec3(1.0, 0.93, 0.80), cover(hr, 0.003)); c = mix(c, vec3(1.0, 0.98, 0.98), cover(bd, 0.003)); c = mix(c, vec3(1.0, 0.86, 0.78), cover(max(hd, b.y - 0.160), 0.003)); c = mix(c, mix(C0, vec3(1.0, 0.85, 0.5), 0.5) * 1.15, cover(hl, 0.003)); c += vec3(1.0, 0.85, 0.6) * ex(hl, 0.020) * 0.4;
    c = mix(c, vec3(1.0, 0.86, 0.78), cover(min(seg(b, vec2(-0.012, 0.045), vec2(-0.016 + 0.012 * sin(Clock * 4.0), -0.005)), seg(b, vec2(0.012, 0.045), vec2(0.016 - 0.012 * sin(Clock * 4.0), -0.005))) - 0.006, 0.002)); c += C0 * fl * exp(-abs(u - 0.16) * 30.0) * ex(length(b) - (u - 0.05) * 5.0, 0.05) * 0.6;
    return c;
}

// ---- 2: a child's drawing. A house, a sun, a friend. Then colours that have no name; and what was drawn is so
float wax(vec2 p, float d, float w) { float g = fb(p * 60.0) * 0.6 + n2(p * 170.0) * 0.5; return cover(d + 0.010 * (fb(p * 16.0) - 0.5), w) * win(0.22, 0.46, g + 0.10); }
float scrib(vec2 p, float d, float a, float k) { vec2 q = rot(a) * p; return wax(p, max(d, abs(abs(fract(q.x * k + 0.35 * sin(q.y * 6.0)) - 0.5) - 0.25) * 0.10 - 0.016), 0.004); }
vec3 s2(vec2 p, float u) {
    float real = win(0.60, 0.86, u), odd = win(0.42, 0.60, u); vec3 paper = vec3(0.985, 0.975, 0.95) * (0.95 + 0.06 * fb(p * 30.0)), c = paper; p = p * mix(1.0, 0.94, u);
    vec3 A = vec3(0.95, 0.30, 0.22), B = vec3(1.0, 0.72, 0.10), G = vec3(0.30, 0.70, 0.28), L = vec3(0.24, 0.52, 0.92), V = vec3(0.55, 0.32, 0.20), Bk = vec3(0.22, 0.20, 0.24);
    float t = Clock * 1.3; A = mix(A, 0.55 + 0.45 * cos(vec3(0.0, 2.1, 4.2) + t), odd); B = mix(B, 0.60 + 0.40 * cos(vec3(1.0, 3.3, 5.0) + t * 1.1), odd * 0.8); G = mix(G, 0.55 + 0.45 * cos(vec3(4.0, 1.0, 2.6) - t), odd); L = mix(L, 0.55 + 0.45 * cos(vec3(3.0, 5.2, 0.4) + t * 0.9), odd); V = mix(V, 0.55 + 0.45 * cos(vec3(2.0, 0.2, 5.4) - t * 1.2), odd);
    if (real > 0.0) { vec3 s = mix(mix(vec3(1.0, 0.86, 0.80), L, 0.35), mix(vec3(0.42, 0.52, 0.92), V, 0.35), win(-0.4, 1.0, p.y)); s = mix(s, G * (0.55 + 0.5 * fb(p * 12.0)), cover(p.y + 0.46 + 0.03 * sin(p.x * 4.0), 0.01)); c = mix(c, s, real * win(-0.1, 0.1, real * 2.4 - length(p - vec2(0.85, 0.52)) + 0.2 * fb(p * 5.0))); }
    float d1 = win(0.03, 0.12, u), d2 = win(0.10, 0.24, u), d3 = win(0.22, 0.36, u), d4 = win(0.30, 0.44, u); vec2 q = p - vec2(0.85, 0.52); float r = length(q), a = atan(q.y, q.x);      // the sun
    c = mix(c, B, scrib(p, r - 0.17 * d1, 0.6, 20.0) * (1.0 - real)); c = mix(c, B, wax(p, abs(r - 0.18) - 0.011, 0.004) * step(a, -PI + 2.0 * PI * d1)); float ray = max(abs(fract(a / (2.0 * PI) * 11.0) - 0.5) / 11.0 * 2.0 * PI * r - 0.012, max(0.23 - r, r - 0.33 - 0.03 * sin(a * 5.0))); c = mix(c, B, wax(p, ray, 0.004) * step(fract(a / (2.0 * PI) + 1.0), d1 * 1.01) * (1.0 - real));
    c += mix(B, vec3(1.0, 0.95, 0.8), 0.5) * real * (cover(r - 0.18, 0.01) * 1.0 + exp(-r * 2.4) * 0.55 + pow(abs(sin(a * 5.5 + Clock * 0.3)), 9.0) * exp(-max(r - 0.2, 0.0) * 2.6) * 0.5); vec2 fc = q; float sm = min(min(length(fc - vec2(-0.055, 0.035)), length(fc - vec2(0.055, 0.035))) - 0.014, max(abs(length(fc - vec2(0.0, 0.0)) - 0.085) - 0.009, fc.y + 0.030)); c = mix(c, V * 0.6, wax(p, sm, 0.004) * step(0.9, d1));
    vec2 h = p - vec2(-0.62, -0.42); float w = box(h - vec2(0.0, 0.19), vec2(0.25, 0.19)), rf = max(abs(h.x) * 0.86 + (h.y - 0.38) - 0.285, 0.38 - h.y), dr = box(h - vec2(-0.09, 0.09), vec2(0.055, 0.09)), wn = box(h - vec2(0.11, 0.21), vec2(0.060, 0.055)); float dn = h.x + 0.30 - 0.65 * d2;      // the house
    if (real > 0.0) { c = mix(c, mix(paper, A, 0.25) * (0.75 + 0.3 * win(0.25, -0.25, h.x)), cover(w, 0.004) * real); c = mix(c, A * (0.62 + 0.4 * step(0.5, fract(h.y * 24.0))), cover(rf, 0.004) * real); c = mix(c, vec3(1.0, 0.86, 0.48) * 1.1, cover(wn, 0.004) * real); }
    c = mix(c, A, scrib(p, rf, 0.9, 17.0) * step(dn, 0.0) * (1.0 - real)); c = mix(c, Bk, max(wax(p, abs(w) - 0.007, 0.004), max(wax(p, abs(rf) - 0.007, 0.004), max(wax(p, abs(dr) - 0.006, 0.004), max(wax(p, abs(wn) - 0.006, 0.004), wax(p, max(min(abs(h.x - 0.11), abs(h.y - 0.21)) - 0.004, wn), 0.004))))) * step(dn, 0.0)); c = mix(c, V, scrib(p, dr, 0.0, 20.0) * step(0.85, d2));
    for (int i = 0; i < 5; i++) { float f = float(i), k = win(0.22 + 0.028 * f, 0.26 + 0.028 * f, u); vec2 e = p - vec2(-0.22 + 0.21 * f + 0.02 * sin(f * 3.0), -0.36 - 0.05 * mod(f, 2.0)); float rr = length(e), an = atan(e.y, e.x) + 0.3 * sin(Clock * 1.5 + f) * real, pt = rr - 0.060 * (0.62 + 0.38 * abs(cos(an * 2.5))), sm2 = max(abs(e.x + 0.01 * sin(e.y * 30.0)) - 0.007, max(e.y, -0.17 - e.y)); vec3 fcol = i % 3 == 0 ? A : i % 3 == 1 ? L : B; c = mix(c, G, mix(wax(p, sm2, 0.004), cover(sm2, 0.004), real) * k); c = mix(c, fcol, mix(wax(p, pt, 0.004), cover(pt, 0.005), real) * k); c = mix(c, B, cover(rr - 0.020, 0.004) * k); }
    vec2 m = p - vec2(0.62, -0.46); m.y -= 0.03 * abs(sin(Clock * 4.0)) * real; float man = abs(length(m - vec2(0.0, 0.32)) - 0.075) - 0.008, wave_ = 0.06 * sin(Clock * 7.0) * real;      // the friend; it waves
    man = min(man, min(seg(m, vec2(0.0, 0.24), vec2(0.0, 0.10)), min(seg(m, vec2(0.0, 0.10), vec2(-0.06, 0.0)), seg(m, vec2(0.0, 0.10), vec2(0.06, 0.0)))) - 0.008); man = min(man, min(seg(m, vec2(0.0, 0.20), vec2(-0.085, 0.13)), seg(m, vec2(0.0, 0.20), vec2(0.085, 0.27 + wave_))) - 0.008); man = min(man, min(length(m - vec2(-0.025, 0.335)), length(m - vec2(0.025, 0.335))) - 0.010); man = min(man, max(abs(length(m - vec2(0.0, 0.318)) - 0.036) - 0.006, m.y - 0.308)); c = mix(c, mix(Bk, L, real * 0.7), mix(wax(p, man, 0.004), cover(man, 0.004), real) * step(-m.y + 0.42, d3 * 0.44)); c += mix(L, vec3(1.0), 0.4) * ex(man, 0.02) * real * 0.35;
    float gl2 = abs(p.y + 0.46 + 0.03 * sin(p.x * 4.0) + 0.018 * abs(sin(p.x * 60.0))) - 0.009; c = mix(c, G, wax(p, gl2, 0.004) * step(p.x, -1.9 + 3.9 * d4) * (1.0 - real));
    for (int i = 0; i < 2; i++) { float f = float(i); vec2 e = p - vec2(-0.35 + 0.62 * f + 0.05 * sin(Clock * 0.5) * real, 0.60 - 0.10 * f); float cl = min(length(e) - 0.085, min(length(e - vec2(0.10, -0.018)) - 0.065, length(e + vec2(0.10, 0.018)) - 0.062)); c = mix(c, vec3(1.0), cover(cl, 0.01) * real); c = mix(c, L, wax(p, abs(cl) - 0.007, 0.004) * win(0.34, 0.42, u) * (1.0 - real)); }
    vec2 cr = p - (u < 0.12 ? vec2(0.85, 0.52) + 0.18 * vec2(cos(d1 * 6.28), sin(d1 * 6.28)) : u < 0.24 ? vec2(-0.92 + 0.65 * d2, 0.0 + 0.08 * sin(u * 300.0)) : u < 0.36 ? vec2(0.62 + 0.06 * sin(u * 200.0), -0.04 - 0.44 * d3) : vec2(-1.9 + 3.9 * d4, -0.44)); vec2 cd = rot(-0.7) * cr; float cy = max(abs(cd.x) - min(0.030, 0.010 + max(cd.y, 0.0) * 0.45), max(-cd.y, cd.y - 0.42)); vec3 cc = u < 0.12 ? B : u < 0.24 ? A : u < 0.36 ? Bk : G; c = mix(c, cc * (0.8 + 0.3 * win(0.02, -0.02, cd.x)), cover(cy, 0.004) * step(u, 0.44)); c = mix(c, paper * 0.9, cover(max(cy + 0.002, abs(cd.y - 0.24) - 0.10), 0.003) * step(u, 0.44));
    return c;
}

// ---- 3: a wall. Once: there is a wall behind it. Again: there is the earth behind that. Again: there is a sky; and it is a wall too
vec3 s3(vec2 p, float u) {
    float t0 = 0.22, t1 = 0.47, t2 = 0.74, n = u < t0 ? 0.0 : u < t1 ? 1.0 : u < t2 ? 2.0 : 3.0, last = n < 0.5 ? 0.0 : n < 1.5 ? t0 : n < 2.5 ? t1 : t2, since = max(u - last, 0.0), q0 = exp(-since * 22.0) * step(0.5, n);
    vec2 at = vec2(0.05, 0.0); p += 0.07 * q0 * vec2(sin(Clock * 71.0), cos(Clock * 83.0)); p *= mix(1.10, 0.90, u); vec3 c = vec3(0.0); float dist_ = length(p - at), a = atan(p.y - at.y, p.x - at.x);
    for (int k = 3; k >= 0; k--) {
        float f = float(k), done_ = f < 0.5 ? t0 : f < 1.5 ? t1 : f < 2.5 ? t2 : 9.0, age = max(u - done_, 0.0); if (f < n - 1.5) continue; vec3 m; vec2 q = p;
        if (k == 0) { vec2 g = q * vec2(3.2, 6.2) + vec2(0.5 * mod(floor(q.y * 6.2), 2.0), 0.0), i = floor(g), e = fract(g); float j = min(min(e.x, 1.0 - e.x) * 1.9, min(e.y, 1.0 - e.y)); m = mix(vec3(0.17, 0.15, 0.14), vec3(0.44, 0.40, 0.36), 0.45 * h2(i) + 0.55 * fb(q * 9.0)) * (0.35 + 0.65 * win(0.02, 0.09, j)) * (0.7 + 0.5 * e.y); }
        else if (k == 1) { float y = q.y + 0.10 * fb(q * 2.0) + 0.04 * sin(q.x * 3.0); m = mix(mix(vec3(0.28, 0.13, 0.075), vec3(0.62, 0.38, 0.22), n2(vec2(floor(y * 13.0), 2.0))), vec3(0.16, 0.10, 0.085), 0.5 * fb(vec2(q.x * 6.0, y * 40.0))) * (0.6 + 0.5 * fb(q * 13.0)) + vec3(1.0, 0.36, 0.08) * pow(1.0 - abs(fb(vec2(q.x * 3.0, y * 7.0)) * 2.0 - 1.0), 20.0) * 1.2; }
        else if (k == 2) { m = mix(vec3(0.86, 0.34, 0.20), vec3(0.14, 0.05, 0.12), win(-0.6, 0.9, q.y)); m = mix(m, vec3(0.045, 0.012, 0.025), win(0.42, 0.74, fb(vec2(q.x * 1.7, q.y * 4.0) + 2.0)) * 0.85) + vec3(1.0, 0.75, 0.55) * exp(-length(q - vec2(0.7, -0.35)) * 4.0) * 0.7; }
        else m = vec3(0.90, 0.86, 0.84) * (0.25 + 1.1 * exp(-length(q) * 1.4)) + C0 * 0.25;
        if (age <= 0.0) { float w = 0.0; if (f < n + 0.5 && k > 0) w = q0; c = m * (1.0 + 0.8 * w); if (abs(f - n) < 0.5 && k > 0) c *= 0.80 + 0.35 * exp(-dist_ * 1.3); continue; }
        float R = 0.34 + age * 7.5 + 0.10 * (n2(vec2(a * 4.0 + f * 3.0, 1.0)) - 0.5);                              // it has been struck: cracks go out, and then the pieces
        vec2 cg = (p - at) * (3.6 - 0.4 * f), id = floor(cg), b1 = vec2(0.0); float d1 = 9.0, d2 = 9.0; for (int j = 0; j < 9; j++) { vec2 mm = id + vec2(mod(float(j), 3.0) - 1.0, floor(float(j) / 3.0) - 1.0), pt = mm + 0.5 + 0.42 * (h22(mm + f * 7.0) * 2.0 - 1.0); float d = length(cg - pt); if (d < d1) { d2 = d1; d1 = d; b1 = pt; } else d2 = min(d2, d); }
        float far_ = length(b1) / 3.4, go = win(0.0, 0.085, age * 1.0 - far_ * 0.055 + 0.012), fall = clamp((age - far_ * 0.055) * 9.0, 0.0, 1.0), crack = ex(d2 - d1, 0.045) * win(0.0, 0.02, age); float keep = step(fall, 0.02 + 0.98 * step(d2 - d1, -1.0));
        vec3 pc = m * (1.0 - 0.5 * fall) + vec3(1.0, 0.55, 0.30) * crack * 1.3 * exp(-age * 5.0); float hold = 1.0 - win(0.03, 0.55, fall + 0.45 * (1.0 - win(0.0, 0.4 * (1.0 - fall), d2 - d1))); c = mix(c, pc, hold);
        c += vec3(1.0, 0.85, 0.7) * exp(-age * 30.0) * (gl(dist_, 0.18) * 1.6 + pow(n2(vec2(a * 22.0, f)), 4.0) * exp(-dist_ * 1.3) * 1.6); c += vec3(0.42, 0.36, 0.33) * win(0.45, 0.8, fb(vec2(a * 3.0, dist_ * 3.0 - age * 9.0))) * ex(dist_ - age * 5.0, 0.35) * exp(-age * 8.0) * 0.8;
    }
    float nx = n < 0.5 ? t0 : n < 1.5 ? t1 : n < 2.5 ? t2 : 9.0, cm = win(nx - 0.045, nx, u);      // the fist, just before
    vec2 h = (p - at - vec2(0.0, -0.04)) / mix(2.6, 0.62, cm); float fist = box(h, vec2(0.30, 0.22)) - 0.09; for (int i = 0; i < 4; i++) fist = min(fist, length((h - vec2(-0.255 + 0.17 * float(i), 0.17)) * vec2(1.0, 0.9)) - 0.115); fist = min(fist, box(rot(0.35) * (h - vec2(0.05, -0.17)), vec2(0.24, 0.055)) - 0.045);
    float ln = 0.0; for (int i = 0; i < 3; i++) ln = max(ln, ex(h.x + 0.170 - 0.17 * float(i), 0.012) * step(-0.05, h.y) * step(h.y, 0.24)); vec3 sk = vec3(0.17, 0.085, 0.060) * (0.75 + 1.0 * win(-0.2, 0.32, h.y)) * (1.0 - 0.6 * ln) + vec3(0.45, 0.20, 0.13) * ex(fist, 0.03) * 0.5; float scar = max(ex(seg(h, vec2(-0.26, 0.02), vec2(0.02, 0.13)), 0.010), ex(seg(h, vec2(0.12, -0.08), vec2(0.30, 0.08)), 0.008)); sk += vec3(0.30, 0.14, 0.11) * scar; c = mix(c, sk, cover(fist, 0.012) * win(0.04, 0.4, cm) * step(u, 0.75)); c += C0 * 0.16 * exp(-dist_ * 1.2) * (1.0 - win(0.8, 1.0, u));
    return c;
}

// ---- 4: a village in the evening, and in it they love one another: from house to house there is a thread. They are drawn a little closer; and closer
vec2 hut(float f) { return vec2(-1.35 + 0.46 * mod(f, 7.0) + 0.16 * sin(f * 2.7), 0.02 - 0.27 * floor(f / 7.0) + 0.05 * sin(f * 5.1)); }
vec3 s4(vec2 p, float u) {
    float love = win(0.08, 0.42, u), tight = win(0.44, 0.82, u), red = win(0.58, 0.96, u); p *= mix(1.02, 0.92, u);
    vec3 c = mix(mix(vec3(1.0, 0.62, 0.40), vec3(0.62, 0.10, 0.20), red), mix(vec3(0.20, 0.17, 0.42), vec3(0.045, 0.008, 0.035), red), win(0.0, 0.95, p.y)) + vec3(1.0, 0.9, 0.9) * sky(p) * win(0.35, 0.8, p.y) * 0.8; c = mix(c, mix(vec3(0.26, 0.17, 0.30), vec3(0.12, 0.015, 0.05), red), cover(p.y - 0.20 - 0.22 * hill(p.x, 4.0, 1.1), 0.008));
    vec3 gd = mix(vec3(0.16, 0.17, 0.14), vec3(0.34, 0.29, 0.20), fb(p * 7.0)); c = mix(c, mix(gd, gd * vec3(0.75, 0.22, 0.30), red), cover(p.y - 0.10 - 0.03 * sin(p.x * 3.0), 0.008)); float path = ex(p.x - 0.35 * sin(p.y * 4.0 + 0.8), 0.05 + 0.08 * max(-p.y, 0.0)) * step(p.y, 0.08); c = mix(c, mix(vec3(0.62, 0.48, 0.34), vec3(0.42, 0.10, 0.14), red), path * 0.55);
    for (int i = 0; i < 21; i++) {
        float f = float(i); vec2 at = hut(f), d = p - at; float s = 0.72 + 0.24 * floor(f / 7.0) + 0.10 * h1(f); d = rot(0.10 * tight * sin(f * 3.0)) * d / s; float bd = box(d - vec2(0.0, 0.045), vec2(0.075, 0.048)), rf = max(abs(d.x) * 0.62 + (d.y - 0.092) - 0.062, 0.088 - d.y), wn = min(box(d - vec2(-0.032, 0.046), vec2(0.016, 0.018)), box(d - vec2(0.034, 0.046), vec2(0.016, 0.018))), on = win(0.0, 0.05, red * 1.1 - 0.9 * h1(f + 3.0));
        c = mix(c, mix(vec3(0.36, 0.27, 0.23), vec3(0.16, 0.035, 0.055), red), cover(bd, 0.005)); c = mix(c, mix(vec3(0.30, 0.15, 0.13), vec3(0.09, 0.012, 0.030), red), cover(rf, 0.005)); vec3 lt = mix(vec3(1.0, 0.72, 0.32), vec3(1.0, 0.06, 0.12), on); c = mix(c, lt * 1.25, cover(wn, 0.004)); c += lt * exp(-length(d - vec2(0.0, 0.05)) * 12.0) * 0.28;
        float sy = d.y - 0.15; c = mix(c, mix(vec3(0.85, 0.72, 0.70), vec3(0.40, 0.05, 0.10), red), step(0.0, sy) * ex(d.x - 0.04 - 0.05 * sy * sin(Clock + f), 0.007 + 0.06 * sy) * exp(-sy * 6.0) * 0.55);
    }
    float th = 0.0, hot = 0.0, kn = 9.0;                            // the threads
    for (int i = 0; i < 30; i++) {
        float f = float(i), a = mod(f * 5.0, 21.0), b = mod(a + 1.0 + floor(h1(f) * 9.0), 21.0), on = win(0.08 + 0.011 * f, 0.13 + 0.011 * f, u); if (on <= 0.0) continue; vec2 A = hut(a) + vec2(0.0, 0.07), B = hut(b) + vec2(0.0, 0.07), ab = B - A; float x = clamp(dot(p - A, ab) / dot(ab, ab), 0.0, 1.0); if (x > on) continue;
        float sag = 0.16 * (1.0 - tight) * 4.0 * x * (1.0 - x) * (0.5 + 0.5 * h1(f + 1.0)) + 0.006 * sin(x * 40.0 + Clock * 30.0) * tight * (1.0 - tight) * 4.0; vec2 pt = A + ab * x - vec2(0.0, sag); float d = length(p - pt); th = max(th, ex(d, 0.0030 + 0.0012 * tight)); hot += ex(d, 0.018) * 0.22; vec2 bow = p - (A + ab * 0.5 - vec2(0.0, 0.16 * (1.0 - tight) * (0.5 + 0.5 * h1(f + 1.0)))); kn = min(kn, i % 4 == 0 ? min(length((bow - vec2(0.012, 0.004)) * vec2(1.0, 1.6)), length((bow + vec2(0.012, -0.004)) * vec2(1.0, 1.6))) - 0.010 : 9.0);
    }
    vec3 tc = mix(vec3(1.0, 0.42, 0.55), vec3(0.95, 0.02, 0.12), tight); c = mix(c, tc, th); c += tc * hot * (0.35 + 0.8 * red); c = mix(c, vec3(1.0, 0.35, 0.50), cover(kn, 0.003) * love);
    for (int i = 0; i < 26; i++) { float f = float(i), t = fract(h1(f) + Clock * 0.055 + u * 0.4); vec2 d = rot(Clock * 1.2 + f * 2.0) * (p - vec2(h1(f + 1.0) * 3.6 - 1.8 + 0.12 * sin(t * 9.0 + f), 1.05 - 2.1 * t)); c = mix(c, mix(vec3(1.0, 0.78, 0.86), C0, red), cover(length(d * vec2(1.0, 1.9)) - 0.016, 0.004) * 0.9); }
    c += C0 * red * exp(-length(p - vec2(0.0, 0.1)) * 1.4) * 0.20; return c;
}

// ---- 5: golden wheat, as far as one sees, and nobody will be hungry. Under it something beats. All of it is in rows; all of it is in glass
vec3 s5(vec2 p, float u) {
    float down = win(0.26, 0.56, u), order = win(0.60, 0.92, u), z = mix(1.0, 0.86, u), top = mix(-0.08, 0.60, down), beat = pow(0.5 + 0.5 * sin(Clock * 5.2), 6.0);
    p *= z; vec3 c = mix(vec3(1.0, 0.86, 0.62), vec3(0.42, 0.66, 0.90), win(top - 0.05, top + 0.9, p.y)); c = mix(c, vec3(1.0, 0.98, 0.95), win(0.52, 0.80, fb(vec2(p.x * 1.4 + Clock * 0.03, (p.y - top) * 3.5))) * 0.75 * win(top + 0.1, top + 0.4, p.y)); c += vec3(1.0, 0.85, 0.5) * exp(-length(p - vec2(0.8, top + 0.35)) * 2.8) * 0.5; c = mix(c, vec3(0.52, 0.62, 0.62), cover(p.y - top - 0.09 - 0.12 * hill(p.x, 6.0, 0.9), 0.01) * 0.8);
    c = mix(c, mix(vec3(0.82, 0.58, 0.22), vec3(0.96, 0.80, 0.42), fb(vec2(p.x * 9.0 + 0.6 * sin(Clock + p.x * 2.0), p.y * 26.0))), cover(p.y - top - 0.035, 0.006));
    for (int l = 0; l < 4; l++) {                                   // the wheat, row before row; and the glasses it stands in, in the end
        float f = float(l), w = 0.052 + 0.016 * f, base = top - 0.10 - 0.055 * f, id = floor(p.x / w + 0.37 * f), x0 = (id + 0.5 - 0.37 * f) * w + (h1(id + f * 31.0) - 0.5) * w * 0.7 * (1.0 - order), tall = mix(0.20 + 0.06 * h1(id * 3.0 + f), 0.225, order) + 0.02 * f, k = clamp((p.y - base) / tall, 0.0, 1.2), sway = (0.050 * sin(Clock * 1.4 + p.x * 2.2 + f) + 0.02 * sin(Clock * 3.1 + id)) * k * k * (1.0 - order); vec2 d = vec2(p.x - x0 - sway, p.y - base);
        vec3 gold = mix(vec3(0.70, 0.44, 0.13), vec3(1.0, 0.82, 0.40), 0.25 * f + 0.3 * h1(id + f)); gold = mix(gold, mix(C1, vec3(0.55, 0.95, 0.75), 0.5), order * 0.55); float st = max(abs(d.x) - 0.0032, max(-d.y, d.y - tall)), er = 9.0; for (int i = 0; i < 5; i++) { float g = float(i); er = min(er, length((vec2(abs(d.x) - 0.0065, d.y - tall + 0.012 * g - 0.03)) * vec2(1.6, 0.9)) - 0.0068); } c = mix(c, gold, cover(min(st, er), 0.003) * step(-0.02, d.y)); float aw = max(abs(abs(d.x) - 0.30 * (d.y - tall - 0.02)) - 0.0012, max(tall + 0.02 - d.y, d.y - tall - 0.075)); c = mix(c, gold * 1.1, cover(aw, 0.002) * 0.7);
        float tb = max(abs(p.x - (id + 0.5 - 0.37 * f) * w) - w * 0.33, max(-d.y - 0.01, d.y - tall - 0.09)), eg = ex(tb, 0.0035); c += vec3(0.70, 0.95, 1.0) * order * (eg * 0.55 + cover(tb, 0.003) * 0.05 + ex(p.x - (id + 0.5 - 0.37 * f) * w + w * 0.18, 0.003) * step(tb, 0.0) * 0.4); c = mix(c, vec3(0.92, 0.95, 0.96), cover(max(abs(p.x - (id + 0.5 - 0.37 * f) * w) - w * 0.20, abs(d.y + 0.012) - 0.010), 0.002) * order);
    }
    float g = p.y - (top - 0.30);                                   // what is under it
    if (g < 0.0) {
        vec3 soil = mix(vec3(0.14, 0.075, 0.050), vec3(0.34, 0.20, 0.13), fb(p * 7.0)) * (0.75 + 0.5 * n2(p * 60.0)) * exp(g * 0.35); float ves = 0.0, fine = 0.0;
        for (int i = 0; i < 3; i++) { float f = float(i), s = 2.2 + 1.7 * f; vec2 q = p * vec2(s, s * 0.75) + f * 5.0; q += (1.0 - order) * 0.9 * vec2(fb3(q * 0.8) - 0.5, fb3(q * 0.8 + 7.0) - 0.5) * 2.0; vec2 e = abs(fract(q) - 0.5); float o = min(0.5 - e.x, 0.5 - e.y), wl = 1.0 - abs(fb(q * 0.75) * 2.0 - 1.0), v = mix(gl(1.0 - wl, 0.030 + 0.03 * beat), ex(o, 0.030 + 0.018 * beat), order); ves = max(ves, v * (1.0 - 0.25 * f)); }
        float wave = pow(0.5 + 0.5 * sin(p.y * 7.0 + Clock * 5.2 + length(p) * 2.0), 3.0); vec3 vc = mix(vec3(0.72, 0.10, 0.13), mix(C1, vec3(0.45, 1.0, 0.72), 0.5), order); soil = mix(soil, mix(vec3(0.055, 0.085, 0.095), vec3(0.10, 0.15, 0.16), n2(p * 90.0)), order); soil += vc * ves * (0.35 + 0.95 * wave) * win(0.24, 0.42, u);
        vec2 cp = p - vec2(0.0, top - 0.86); float r = length(cp * vec2(1.0, 1.05)) - 0.20 - 0.022 * beat - 0.02 * sin(atan(cp.y, cp.x) * 3.0 + 0.5) * (1.0 - order); soil = mix(soil, mix(vec3(0.46, 0.06, 0.09), vec3(0.12, 0.30, 0.30), order) * (0.6 + 0.8 * fb(cp * 9.0)) + vc * 0.35 * beat, cover(r, 0.012) * win(0.34, 0.50, u)); soil += vc * (ex(r, 0.018) * 0.9 + exp(-max(r, 0.0) * 5.0) * (0.12 + 0.35 * beat)) * win(0.34, 0.50, u);
        for (int i = 0; i < 9; i++) { float f = float(i), x = -1.6 + 0.4 * f; float rt = p.x - x - 0.05 * sin(p.y * 19.0 + f) * (1.0 - order); soil = mix(soil, vec3(0.80, 0.68, 0.48), ex(rt, 0.0045) * exp(g * 6.0) * 0.7); }
        c = mix(c, soil, cover(g + 0.012 * (fb(vec2(p.x * 20.0, 1.0)) - 0.5) * (1.0 - order), 0.006)); c = mix(c, vec3(0.93, 0.96, 0.97), ex(g, 0.006) * order);
    }
    c = mix(c, c * vec3(0.86, 1.02, 1.04) + vec3(0.0, 0.012, 0.018), order); float cor = max(ex(abs(p.x) - 1.42 * z, 0.004) * step(0.62, abs(p.y)), ex(abs(p.y) - 0.80 * z, 0.004) * step(1.25, abs(p.x))) * step(abs(p.x), 1.43 * z) * step(abs(p.y), 0.805 * z); c += mix(C1, vec3(1.0), 0.4) * cor * order * 0.9;      // it is being looked at
    return c;
}

void main() {
    vec2 p = (vUv * 2.0 - 1.0) * vec2(Lens.y, 1.0);
    float u = clamp(Age, 0.0, 1.0);
    int k = int(Kind + 0.5);
    fragColor = done(k == 0 ? s0(p, u) : k == 1 ? s1(p, u) : k == 2 ? s2(p, u) : k == 3 ? s3(p, u) : k == 4 ? s4(p, u) : s5(p, u));
}
