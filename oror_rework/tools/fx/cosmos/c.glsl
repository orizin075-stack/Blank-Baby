#version 150

// Films of their own (1): 0 炬珀, 1 理覇, 2 天輝, 3 カオス, 4 ベーリット, 5 エルセリア, 6 ヴァレリア, 7 皇玲華.
#moj_import <scene>

// ---- 0: the moon stands only in the water. Leaves come down; a line; one leaf is two, and after a breath the mountain moves
float peaks(vec2 p, float s, float at, float tall) { return cover(p.y - at - tall * pow(hill(p.x, s, 1.1), 1.7) - tall * 0.5 * exp(-p.x * p.x * 1.6) * (s < 2.0 ? 1.0 : 0.0), 0.006); }
vec3 s0(vec2 p, float u) {
    p *= mix(1.25, 0.92, win(0.0, 1.0, u));
    vec2 way = normalize(vec2(1.0, 0.20));
    float across = dot(p - vec2(0.0, 0.10), vec2(-way.y, way.x)), cut = win(0.50, 0.505, u), fade = cut * exp(-max(u - 0.505, 0.0) * 9.0), slide = 0.10 * win(0.70, 0.96, u);
    float sea = -0.22;
    vec2 q = p;
    bool wet = p.y < sea;
    if (wet) { q.y = 2.0 * sea - p.y; q.x += (n2(vec2(p.x * 5.0, p.y * 40.0 - Clock * 0.8)) - 0.5) * 0.05 * (0.3 + 3.0 * (sea - p.y)); }
    float over = dot(q - vec2(0.0, 0.10), vec2(-way.y, way.x));
    vec2 m = q;
    if (over > 0.0) m -= way * slide;
    vec3 c = mix(vec3(0.020, 0.030, 0.060), vec3(0.075, 0.105, 0.17), exp(-abs(q.y - 0.1) * 2.4)) + vec3(0.8, 0.9, 1.0) * sky(q * 0.9) * win(0.1, 0.9, q.y) * 0.5;
    c = mix(c, vec3(0.060, 0.085, 0.145) + vec3(0.05, 0.07, 0.10) * win(0.05, 0.55, m.y), peaks(m, 1.0, 0.06, 0.80));
    c = mix(c, vec3(0.022, 0.032, 0.056), peaks(m, 3.0, -0.10, 0.34));
    c += vec3(0.30, 0.40, 0.55) * exp(-abs(q.y - sea - 0.03) * 14.0) * (0.4 + 0.6 * fb(vec2(q.x * 1.6 + Clock * 0.03, 2.0))) * 0.45;
    c += C0 * ex(over - 0.004, 0.004) * slide * 5.0 * peaks(q, 1.0, 0.06, 0.80);
    if (wet) {
        c *= 0.62;
        vec2 w = vec2(p.x + (n2(vec2(p.x * 3.0, p.y * 34.0 - Clock)) - 0.5) * 0.10, (p.y + 0.62) * 1.12);     // the moon that is not above
        float r = length(w);
        c += vec3(0.92, 0.97, 1.0) * (cover(r - 0.17, 0.012) * (0.75 + 0.25 * fb(w * 9.0)) * 1.15 + 0.35 * exp(-max(r - 0.17, 0.0) * 5.0));
    }
    for (int i = 0; i < 54; i++) {                                  // the leaves
        float f = float(i), k = h1(f), z = 0.45 + 1.1 * h1(f + 9.0), stop_ = 1.0 - 0.94 * win(0.40, 0.50, u) * (1.0 - win(0.60, 0.9, u));
        float t = Clock * 0.10 * z * 1.0 + k * 7.0;
        vec2 at = vec2((h1(f + 3.0) * 2.0 - 1.0) * 2.0 + 0.16 * sin(t * 5.0 + f), 1.25 - fract(t * 0.55 + 0.05 * stop_) * 2.5);
        float turn = t * 4.0 + f, flat_ = 0.25 + 0.75 * abs(sin(t * 6.0 + f * 2.0));
        if (i == 0) { at = vec2(0.02, 0.105); z = 1.35; turn = 0.5 + 0.2 * u; flat_ = 0.85; }
        vec2 d = p - at;
        float side = 0.0;
        if (i == 0 && cut > 0.0) { side = sign(across); d -= vec2(0.05, 0.085) * side * win(0.505, 0.95, u) + vec2(0.0, -0.08) * win(0.6, 1.0, u); }
        d = rot(turn) * d / (0.040 * z);
        d.y /= flat_;
        float leaf = length(vec2(d.x * 0.55, d.y * (1.25 + 0.5 * d.x))) - 0.62;
        vec3 col = mix(vec3(0.62, 0.30, 0.10), vec3(0.85, 0.58, 0.22), h1(f + 5.0)) * (0.30 + 0.35 * h1(f + 2.0)) * (0.7 + 0.5 * step(0.0, d.y));
        if (i == 0) col = vec3(0.95, 0.52, 0.18) * (0.75 + 0.4 * step(0.0, d.y));
        c = mix(c, col, cover(leaf, 0.10) * (i == 0 ? 1.0 : 0.85));
    }
    c += mix(C0, vec3(1.0), 0.6) * fade * (gl(across, 0.0016) * 2.6 + ex(across, 0.05) * 0.30);
    return c;
}

// ---- 1: a dark street. With each word a pair of lanterns more, and at last the sky has its feast too
vec3 s1(vec2 p, float u) {
    p.y += 0.12;
    float n = u * 17.0, on = floor(n), go = 0.7 * u;
    vec3 c = mix(vec3(0.012, 0.010, 0.030), vec3(0.055, 0.030, 0.085), exp(-abs(p.y) * 2.2)) + vec3(0.9, 0.85, 1.0) * sky(p) * step(0.0, p.y) * 0.45;
    float up = win(0.52, 0.95, u);
    for (int i = 0; i < 44; i++) {                                  // the lights that go up
        float f = float(i), z = 0.3 + 0.9 * h1(f + 0.4), y = up * (0.2 + 1.5 * h1(f + 2.0)) - 0.08 + 0.02 * sin(Clock + f);
        vec2 d = p - vec2((h1(f + 7.0) * 2.0 - 1.0) * (0.25 + 1.5 * up) + 0.03 * sin(Clock * 0.7 + f * 3.0), y);
        c += mix(vec3(1.0, 0.55, 0.18), C0, h1(f)) * (cover(box(d, vec2(0.013, 0.018) * z * 1.3) - 0.006, 0.006) * 1.5 + 0.10 * ex(length(d), 0.07 * z)) * win(0.0, 0.15, up);
    }
    float wall = abs(p.x) * 0.62;
    float house = cover(p.y - wall - 0.05 * step(0.5, fract(3.2 / max(abs(p.x), 0.05) + go * 3.0)), 0.004) * step(-wall * 0.55, p.y);
    float depth = 1.0 / max(abs(p.x), 0.03), lit = win(0.0, 1.0, n - (depth - 0.5) * 2.2 + go * 3.0 - 3.0);
    vec3 row = mix(vec3(0.020, 0.014, 0.030), vec3(0.24, 0.10, 0.045) * (0.6 + 0.6 * n2(vec2(depth * 9.0, p.y * depth * 6.0))), lit) * (0.35 + 0.65 * exp(-abs(p.x) * 0.5));
    float door = step(0.35, fract(depth * 1.6 + go * 1.5)) * step(fract(p.y * depth * 1.4), 0.62);
    row += vec3(1.0, 0.55, 0.20) * door * lit * 0.34;
    c = mix(c, row, house);
    if (p.y < -wall * 0.55) c = mix(vec3(0.014, 0.011, 0.022), vec3(0.16, 0.075, 0.040) * (0.5 + 0.8 * n2(vec2(p.x / max(-p.y, 0.02) * 3.0, 1.2 / max(-p.y, 0.02)))), win(0.0, 6.0, n) * exp(-abs(p.x) * 0.5));
    for (int k = 15; k >= 0; k--) {                                 // two rows of lanterns down the street, on their strings
        float z = 0.42 + 0.42 * float(k) - go * 0.6;
        if (z < 0.16) continue;
        float a = win(0.0, 0.8, n - float(k) * 0.98), pop = 1.0 + 0.5 * exp(-max(n - float(k) * 0.98 - 0.3, 0.0) * 2.5) * step(float(k) * 0.98, n);
        for (int s = 0; s < 2; s++) {
            float g = float(s) * 2.0 - 1.0;
            vec2 at = vec2(g * 0.50, 0.21 + 0.012 * sin(Clock * 1.4 + float(k) * 2.0)) / z, d = p - at;
            float R = 0.062 / z, b = length(d * vec2(1.0, 0.82)) - R;
            vec3 hue = mix(vec3(1.0, 0.46, 0.14), k % 4 == 1 ? vec3(1.0, 0.30, 0.42) : k % 4 == 3 ? vec3(0.55, 0.95, 0.60) : C0, k % 2 == 1 ? 0.75 : 0.15);
            c = mix(c, mix(vec3(0.05, 0.03, 0.04), hue * (0.85 + 0.9 * exp(-dot(d, d) / (R * R) * 1.8)) * (0.86 + 0.14 * cos(d.y / R * 9.0)) * pop, a), cover(b, 0.005 / z));
            c += hue * a * pop * 0.16 * exp(-max(b, 0.0) * z * 7.0);
            c += hue * a * 0.05 * ex(p.x - at.x, 0.10 / z) * ex(p.y + 0.36 / z, 0.05 / z);
        }
        c += vec3(1.0, 0.7, 0.35) * a * 0.12 * ex(p.y - (0.30 - 0.09 * (1.0 - pow(p.x * z / 0.5, 2.0))) / z, 0.003 / z) * step(abs(p.x), 0.5 / z);
    }
    float word = fract(n);                                          // her word itself: a ring of voice
    c += mix(C0, vec3(1.0), 0.4) * ex(length(p - vec2(0.0, 0.03)) - word * 1.4, 0.02 + 0.05 * word) * (1.0 - word) * 0.30;
    return c;
}

// ---- 2: he does not wait for the sun: it is the sky that turns, till the sun stands where his crown is
vec3 s2(vec2 p, float u) {
    float k = win(0.05, 0.86, u), a = mix(2.05, 0.0, k);
    vec2 foot = vec2(0.0, -0.40), head = foot + vec2(0.0, 0.235);
    p = p * mix(1.12, 0.78, win(0.0, 1.0, u)) + vec2(0.0, -0.06 * k);
    vec2 sun = head + vec2(sin(a), cos(a)) * vec2(1.55, 0.95) * mix(1.0, 0.0, win(0.0, 1.0, k)) + vec2(0.0, 0.015);
    float dune = -0.40 + 0.13 * exp(-p.x * p.x * 3.0) * 0.0 + 0.10 * (hill(p.x, 2.0, 0.55) - 0.5) - 0.10 * p.x * p.x, day = win(-0.25, 0.4, sun.y);
    vec2 q = rot(-a * 1.4) * (p - head);
    vec3 low = mix(vec3(0.62, 0.22, 0.10), vec3(1.0, 0.74, 0.34), day), high = mix(vec3(0.035, 0.030, 0.090), vec3(0.30, 0.32, 0.46), day * 0.8);
    vec3 c = mix(low, high, win(-0.35, 0.95, p.y));
    float ang = atan(q.y, q.x), rr = length(q);                     // the stars are drawn into rings: the sky is being turned
    float ring = pow(n2(vec2(rr * 42.0, abs(ang) * 1.3)), 9.0) * 3.4 * (1.0 - win(0.45, 0.8, u)) * win(0.02, 0.2, u);
    c += vec3(1.0, 0.92, 0.80) * ring * win(-0.1, 0.5, p.y) * 0.7;
    float d = length(p - sun);
    c += vec3(1.0, 0.80, 0.44) * (exp(-max(d - 0.085, 0.0) * 4.2) * 0.8 + exp(-d * 1.4) * 0.35);
    c = mix(c, vec3(1.0, 0.95, 0.80) * 3.4, cover(d - 0.085, 0.006));
    float sit = win(0.80, 0.97, u), an = atan(p.x - sun.x, p.y - sun.y), spike = pow(abs(cos(an * 6.0)), 18.0) * (0.55 + 0.45 * pow(abs(cos(an * 3.0)), 4.0));
    c += C0 * sit * (spike * exp(-max(d - 0.09, 0.0) * mix(16.0, 3.2, sit)) * 2.4 + ex(d - 0.125, 0.004) * 2.0 + ex(d - 0.15, 0.002) * 1.2);
    if (p.y < dune) {
        float rip = 0.5 + 0.5 * sin((p.y * 46.0 / (0.35 + abs(p.y + 0.35) * 3.0) + p.x * 5.0 + 3.0 * n2(p * 4.0)));
        vec2 l = normalize(sun - foot + 1.0e-3);
        c = mix(vec3(0.16, 0.055, 0.035), vec3(0.95, 0.60, 0.26), 0.20 + 0.50 * day + 0.12 * rip) * (0.75 + 0.35 * exp(-(dune - p.y) * 6.0));
        vec2 s = p - foot;                                          // his shadow goes round him, and is gone when the sun is his
        float along = dot(s, -vec2(l.x, max(l.y, 0.1) * 0.55)), off = abs(dot(s, vec2(max(l.y, 0.1) * 0.55, -l.x)));
        c *= 1.0 - 0.72 * cover(off - 0.018 - 0.02 * along, 0.012) * step(0.0, along) * exp(-along * mix(0.8, 4.0, k)) * (1.0 - sit);
    }
    vec2 b = p - foot;                                              // he: he has not moved
    float body = min(length((b - vec2(0.0, 0.205)) * vec2(1.0, 0.92)) - 0.021, box(b - vec2(0.0, 0.085), vec2(0.022 + 0.020 * win(0.16, 0.0, b.y), 0.092)) - 0.006);
    body = min(body, seg(b, vec2(0.024, 0.155), vec2(0.050, 0.055)) - 0.010); body = min(body, seg(b, vec2(-0.024, 0.155), vec2(-0.050, 0.055)) - 0.010);
    body = min(body, box(b - vec2(0.028 + 0.012 * sin(Clock + b.y * 20.0), 0.045), vec2(0.026, 0.050)) - 0.004);
    c = mix(c, vec3(0.030, 0.018, 0.022) + C0 * 0.5 * ex(body, 0.004) * day, cover(body, 0.004));
    return c;
}

// ---- 3: the town and its picture in the sea; the picture is the truer one, and above and below change places
vec3 town(vec2 q, float alive, vec3 airl, vec3 airh) {
    vec3 c = mix(airl, airh, win(0.0, 1.0, q.y)) + vec3(1.0, 0.9, 1.0) * sky(q * 0.8 + 2.0) * win(0.2, 0.9, q.y) * 0.6;
    for (int l = 2; l >= 0; l--) {
        float f = float(l), w = 0.13 + 0.05 * f, id = floor(q.x / w + f * 7.3), x = fract(q.x / w + f * 7.3), t = h1(id + f * 31.0), tall = 0.10 + 0.40 * t * (1.0 - 0.18 * f) + 0.12 * f;
        tall *= 1.0 + alive * 0.7 * sin(Clock * 0.7 + id * 1.7) * 0.5;
        float bend = alive * 0.10 * sin(q.y * 7.0 + Clock + id) * q.y, h = q.y - tall - 0.07 * (t > 0.55 ? 1.0 - abs(x - 0.5) * 2.0 : 0.0);
        float in_ = cover(h, 0.004) * step(0.07, x + bend) * step(x + bend, 0.93);
        vec2 g = vec2((x + bend) * 5.0, q.y * 30.0);
        float pane = step(0.62, h2(floor(g) + id * 3.0)) * step(0.25, fract(g.x)) * step(0.3, fract(g.y)) * step(0.5, g.x) * step(g.x, 4.5);
        c = mix(c, mix(vec3(0.030, 0.022, 0.050), airl, 0.13 * f) + mix(vec3(1.0, 0.70, 0.32), C1, alive * h2(floor(g))) * pane * (0.55 + 0.5 * alive) * (1.0 - 0.25 * f), in_);
    }
    return c;
}
vec3 s3(vec2 p, float u) {
    float turn = win(0.40, 0.72, u), wob = 0.03 + 0.10 * sin(turn * PI);
    p *= mix(1.0, 0.86, u);
    p += wob * vec2(fb3(p * 1.7 + Clock * 0.15) - 0.5, fb3(p.yx * 1.9 - Clock * 0.12 + 4.0) - 0.5) * (1.0 + 2.5 * sin(turn * PI));
    float ang = turn * PI + 0.0;
    vec2 q = p;
    float fold = mix(1.0, -1.0, turn);                              // the horizon itself turns over, not the picture
    q.y = p.y * cos(ang) + p.x * sin(ang) * 0.35;
    bool under = q.y < 0.0;
    vec3 c;
    if (!under) c = town(vec2(p.x, q.y), 0.0, vec3(0.42, 0.24, 0.30), vec3(0.05, 0.05, 0.14));
    else {
        vec2 w = vec2(p.x + (n2(vec2(p.x * 7.0, q.y * 30.0 + Clock)) - 0.5) * 0.05 * (1.0 - turn), -q.y);
        c = town(w, 0.25 + 0.75 * win(0.1, 0.7, u), mix(C0, vec3(0.6, 0.2, 0.5), 0.5) * 0.55, vec3(0.06, 0.015, 0.10));
        c = mix(c * vec3(0.55, 0.62, 0.85), c * 1.25, turn);
        c += C0 * 0.20 * pow(n2(vec2(p.x * 9.0, q.y * 60.0 - Clock * 2.0)), 6.0) * (1.0 - turn);
    }
    c += mix(C1, vec3(1.0), 0.5) * ex(q.y, 0.006) * 0.9;
    for (int i = 0; i < 9; i++) {                                   // what swam in the sea goes by in the sky
        float f = float(i), t = Clock * (0.05 + 0.05 * h1(f)) + h1(f + 3.0) * 6.0;
        vec2 at = vec2(fract(t * 0.3) * 4.4 - 2.2, (0.25 + 0.6 * h1(f + 5.0)) * -1.0), d = vec2(p.x, q.y) - at;
        d.y += 0.03 * sin(d.x * 16.0 - Clock * 4.0 + f);
        c += mix(C0, C1, h1(f)) * ex(d.y, 0.012 + 0.010 * h1(f + 1.0)) * win(0.16, 0.0, abs(d.x)) * win(0.25, 0.6, u) * 1.3;
    }
    return c;
}

// ---- 4: into a stone from the roadside, and in again, and in again; there the grains lie in order, and one after the other they turn over and are gold
vec3 s4(vec2 p, float u) {
    float into = 1.0 - pow(1.0 - u, 1.6), z = exp(into * 3.6), deep = win(0.22, 0.46, u);
    vec2 q = rot(0.5 * into) * p;
    float edge = length(p * vec2(0.86, 1.0) + 0.06 * (vec2(fb3(p * 2.0), fb3(p * 2.0 + 5.0)) - 0.5)) * 1.0 - 0.62 * z * 0.75;
    vec3 way_ = mix(vec3(0.22, 0.19, 0.15), vec3(0.34, 0.29, 0.22), fb(p * 5.0 / z)) * (0.6 + 0.4 * fb(p * 23.0 / z));
    vec2 s = q / z * 1.0;
    float grit = fb(s * 13.0 + 3.0), speck = pow(n2(s * 70.0), 5.0);
    vec3 stone = mix(vec3(0.20, 0.21, 0.23), vec3(0.50, 0.50, 0.50), grit) * (0.75 + 0.45 * dot(normalize(vec3(p / z * 1.2, 1.0)), normalize(vec3(-0.5, 0.7, 0.6)))) + speck * 0.35;
    vec3 c = mix(way_ * (1.0 - 0.5 * exp(-max(edge, 0.0) * 5.0)), stone, cover(edge, 0.01));
    if (deep > 0.0) {                                               // the grains
        float zz = mix(17.0, 5.2, win(0.3, 1.0, u));
        vec2 g = q * zz, r = vec2(1.0, 1.7320508), h = r * 0.5, a = mod(g, r) - h, b = mod(g - h, r) - h, f = dot(a, a) < dot(b, b) ? a : b, id = g - f;
        float far_ = length(id) / zz, wave = win(0.0, 0.30, (win(0.50, 0.94, u) * 1.9 - far_ - 0.10 * h2(id))), flip = cos(wave * PI), hx = max(dot(abs(f), normalize(r)), abs(f.x)), side = abs(flip) + 0.02;
        vec2 ff = f / vec2(1.0, side);
        float hy = max(dot(abs(ff), normalize(r)), abs(ff.x)), tile = cover(hy - 0.455, 0.02);
        vec3 lead = mix(vec3(0.13, 0.16, 0.20), vec3(0.28, 0.33, 0.38), 0.5 + 0.5 * h2(id + 2.0)), gold = mix(vec3(0.80, 0.46, 0.10), vec3(1.0, 0.82, 0.40), 0.5 + 0.5 * h2(id + 2.0));
        vec3 t = flip > 0.0 ? lead : gold;
        float bev = win(0.455, 0.33, hy), shine = pow(max(dot(normalize(vec3(ff * 1.4, 0.9)), normalize(vec3(-0.4, 0.7, 0.7))), 0.0), 14.0);
        t = t * (0.45 + 0.75 * bev + 0.25 * ff.y) + mix(vec3(0.5, 0.6, 0.7), vec3(1.0, 0.95, 0.75), step(flip, 0.0)) * shine * 0.8;
        t += C1 * (1.0 - abs(flip)) * 1.6;
        vec3 net = mix(vec3(0.010, 0.014, 0.018), vec3(0.18, 0.09, 0.02), wave) + C1 * gl(hx - 0.5, 0.012) * (0.10 + 0.9 * wave * (1.0 - wave) * 4.0) + mix(C1, vec3(1.0, 0.8, 0.4), wave) * gl(hx - 0.5, 0.01) * 0.22;
        c = mix(c, mix(net, t, tile), deep);
    }
    return c * mix(1.0, 1.15, u);
}

// ---- 5: a forest by night from above. What shines is not the sky: it is the veins of the land, and they run to a dry spring, till it holds the stars
vec3 s5(vec2 p, float u) {
    float z = mix(1.9, 0.92, win(0.0, 1.0, u));
    p = rot(0.55 * u - 0.2) * p * z;
    float r = length(p), full = win(0.46, 0.92, u), R = 0.10 + 0.34 * full + 0.012 * sin(atan(p.y, p.x) * 5.0 + 1.0) + 0.02 * fb3(p * 5.0);
    vec2 g = p * 15.0, i = floor(g);
    float top = 0.0, sh = 0.0;
    for (int k = 0; k < 9; k++) { vec2 n = i + vec2(mod(float(k), 3.0) - 1.0, floor(float(k) / 3.0) - 1.0), at = n + 0.2 + 0.6 * h22(n); float d = length(g - at), s = 0.55 + 0.35 * h2(n + 3.0), h = max(1.0 - d / s, 0.0); top = max(top, h * (0.6 + 0.4 * h2(n))); sh = max(sh, h * (0.5 + 0.5 * dot(normalize(g - at + 1.0e-3), vec2(-0.6, 0.8)))); }
    vec3 c = mix(vec3(0.006, 0.020, 0.024), vec3(0.035, 0.14, 0.12), top) * (0.5 + 1.3 * sh) + vec3(0.035, 0.08, 0.13) * sh * 0.7;
    c = mix(c, vec3(0.006, 0.014, 0.012), cover(r - R - 0.10, 0.05));
    float flow = 0.0;                                               // the veins: rays toward the spring that branch as they go out
    for (int k = 0; k < 11; k++) {
        float f = float(k), a = f * 0.5712 + h1(f) * 0.35;
        vec2 d = vec2(cos(a), sin(a)), n = vec2(-d.y, d.x);
        float x = dot(p, d), y = dot(p, n) - 0.13 * (fb3(vec2(x * 2.3, f * 5.0)) - 0.5) * win(0.05, 0.8, x) * 2.4, y2 = y - (x - 0.55 - 0.25 * h1(f + 2.0)) * (h1(f + 4.0) - 0.5) * 1.6;
        float w = 0.007 + 0.010 * exp(-x * 1.4), open = win(0.0, 0.25, u * 2.3 - (2.1 - x) * 0.62), puls = 0.45 + 0.55 * pow(0.5 + 0.5 * sin(x * 13.0 + Clock * 5.0 + f * 2.0), 3.0);
        flow += step(R * 0.9, x) * open * puls * (gl(y, w) + step(0.55 + 0.25 * h1(f + 2.0), x) * gl(y2, w * 0.7) * 0.8);
    }
    c += mix(C0, vec3(1.0), 0.25) * flow * (0.62 + 0.4 * top) * step(R, r);
    if (r < R) {
        vec2 q = rot(-0.25 * Clock * 0.1) * p * 1.7;
        float rip = sin(r * 60.0 - Clock * 3.0) * 0.004 * exp(-full * 1.5);
        vec3 w = mix(vec3(0.010, 0.020, 0.030), vec3(0.012, 0.020, 0.075), full) + (vec3(0.95, 0.97, 1.0) * sky(q * 1.2 + rip) * 1.5 + mix(C0, vec3(0.7, 0.5, 1.0), 0.4) * pow(fb(q * 2.2 + 3.0), 3.0) * 1.1 * exp(-pow(dot(q, vec2(0.5, 0.85)) * 3.0, 2.0))) * full;
        float con = 0.0;                                            // and the stars are joined
        vec2 last = vec2(0.0);
        for (int k = 0; k < 8; k++) { float f = float(k); vec2 at = (h22(vec2(f, 4.0)) - 0.5) * vec2(0.62, 0.56); if (k > 0) con += gl(seg(p, last, at), 0.0011) * win(0.72 + 0.03 * f, 0.76 + 0.03 * f, u) * 0.45; con += gl(length(p - at), 0.0042) * 1.5 * full; last = at; }
        c = w + mix(C0, vec3(1.0), 0.6) * con + C0 * ex(r - R, 0.02) * 0.7;
    }
    c += mix(C0, vec3(1.0), 0.4) * ex(r - R, 0.012) * (0.3 + 0.8 * full);
    return c;
}

// ---- 6: a sheet of drawing paper; a bridge is drawn on it, and then it gets up
vec3 s6(vec2 p, float u) {
    float rise = win(0.46, 0.86, u), draw = win(0.03, 0.50, u);
    vec3 paper = mix(vec3(0.030, 0.095, 0.21), vec3(0.055, 0.15, 0.30), fb(p * 3.0) * 0.6 + 0.3);
    vec2 g = p * 10.0;
    float ln = max(ex(fract(g.x + 0.5) - 0.5, 0.030), ex(fract(g.y + 0.5) - 0.5, 0.030)) * 0.16 + max(ex(fract(g.x * 0.2 + 0.5) - 0.5, 0.008), ex(fract(g.y * 0.2 + 0.5) - 0.5, 0.008)) * 0.22;
    vec3 c = paper + vec3(0.45, 0.65, 0.95) * ln * (1.0 - rise);
    vec3 night = mix(vec3(0.42, 0.19, 0.10), vec3(0.035, 0.045, 0.11), win(-0.35, 0.75, p.y)) + vec3(1.0, 0.9, 0.8) * sky(p) * 0.35 * win(0.0, 0.7, p.y);
    float shore = cover(p.y + 0.42 - 0.20 * hill(p.x, 5.0, 1.3) * win(0.45, 1.3, abs(p.x)), 0.005);
    night = mix(night, vec3(0.030, 0.022, 0.035), shore);
    if (p.y < -0.40) night = mix(vec3(0.050, 0.035, 0.055), vec3(0.50, 0.24, 0.11), 0.35 * n2(vec2(p.x * 4.0, p.y * 60.0 - Clock * 1.5)) * exp((p.y + 0.4) * 2.0));
    c = mix(c, night, rise);
    vec2 q = p * mix(1.0, 0.92, u);
    for (int k = 3; k >= 0; k--) {                                  // four ribs of it: on the paper they lie on one another
        float f = float(k), sh = rise * (f - 1.0) * 0.105;
        vec2 a = (q - vec2(sh * 1.15, sh * 0.55)) / (1.0 - rise * 0.075 * f);
        a.y += 0.10;
        float x = clamp(a.x, -1.18, 1.18), arch = 0.50 - 0.52 * x * x, dy = abs(a.y - arch) / sqrt(1.0 + pow(1.04 * x, 2.0)), dy2 = abs(a.y - arch + 0.075) / sqrt(1.0 + pow(1.04 * x, 2.0)), deck = abs(a.y + 0.02), front = -1.25 + 2.5 * min(draw * 1.6, 1.0), late = -1.25 + 2.5 * win(0.35, 1.0, draw);
        float bar = a.x * 9.0, hx = abs(fract(bar) - 0.5) / 9.0, hang = max(hx, max(a.y - arch, -0.02 - a.y));
        float tri = abs(fract(a.x * 9.0 + 0.5) - 0.5) * 2.0, lace = abs((a.y - arch + 0.075) / 0.075 - tri) * 0.055 + step(arch, a.y) + step(a.y, arch - 0.075);
        float w = mix(0.0032, 0.0085, rise), on = step(a.x, front) * step(abs(a.x), 1.18), on2 = step(a.x, late) * step(abs(a.x), 1.05);
        float line = max(max(ex(dy, w), ex(dy2, w)) * on, max(max(ex(deck, w * 1.3) * step(abs(a.x), 1.4), ex(max(hang, 0.0), w * 0.7) * step(hang, 0.004)), ex(lace, w * 0.9)) * on2);
        vec3 ink = mix(vec3(0.86, 0.94, 1.0) * 0.95, mix(vec3(0.10, 0.075, 0.085), C0 * 0.62, 0.30 + 0.35 * win(-0.1, 0.5, a.y) - 0.07 * f), rise);
        c = mix(c, ink * (1.0 - 0.14 * f * rise), line * mix(0.9 - 0.2 * f, 1.0, rise));
        if (k == 0) {
            vec2 tip = vec2(front, 0.50 - 0.52 * front * front);
            c += C0 * (gl(length(a - tip), 0.010) * 2.4) * step(draw, 0.64) * step(front, 1.2);
            for (int j = 0; j < 10; j++) { float t = fract(Clock * 1.3 + float(j) * 0.1), s = h1(float(j) + floor(Clock * 1.3 + float(j) * 0.1)); vec2 d = a - vec2(mix(-1.0, 1.0, h1(float(j) * 3.0 + 1.0)), 0.0) - vec2((s - 0.5) * 0.3 * t, 0.16 * t - 0.42 * t * t) - vec2(0.0, -0.02); c += vec3(1.0, 0.72, 0.35) * gl(length(d), 0.004) * (1.0 - t) * rise * 1.5; }
            c += vec3(1.0, 0.70, 0.35) * rise * win(0.86, 0.98, u) * ex(a.y + 0.005, 0.012) * step(abs(a.x), 1.35) * (gl(fract(a.x * 4.5) - 0.5, 0.05) * 1.6);
        }
    }
    return c;
}

// ---- 7: a landscape in ink. A drop falls into a cup, its ring is the sea; a golden bolt, and day is night
float wash(vec2 p, float s, float at, float tall) { float h = at + tall * pow(hill(p.x, s, 1.5), 2.0) * 1.8; return cover(p.y - h, 0.006) * (0.22 + 0.78 * exp(-(h - p.y) * mix(9.0, 5.0, h1(s)))) * (0.75 + 0.5 * fb(p * vec2(9.0, 5.0) + s)); }
vec3 s7(vec2 p, float u) {
    float grow = win(0.12, 0.66, u), hit = win(0.68, 0.685, u), night = win(0.68, 0.80, u);
    float grain = fb(p * 26.0) * 0.06 + fb(p * vec2(3.0, 80.0)) * 0.03;
    vec3 paper = vec3(0.90, 0.84, 0.70) - grain, c = paper;
    float ink = 0.0;
    ink = max(ink, wash(p, 11.0, 0.06, 0.70) * 0.34 * win(0.20, 0.50, u));
    ink = max(ink, wash(p, 13.0, -0.06, 0.55) * 0.55 * win(0.30, 0.60, u));
    ink = max(ink, wash(p + vec2(0.3, 0.0), 17.0, -0.24, 0.42) * 0.85 * win(0.40, 0.68, u));
    float mist = fb(vec2(p.x * 1.2 + Clock * 0.03, p.y * 5.0));
    ink *= 1.0 - 0.75 * win(0.45, 0.75, mist) * exp(-pow((p.y + 0.02) * 5.0, 2.0));
    c = mix(paper, vec3(0.045, 0.045, 0.060), ink);
    if (p.y < -0.18) {                                              // the cup's face, that becomes the sea
        vec2 q = vec2(p.x, (p.y + 0.52) * 2.6);
        float r = length(q), R = mix(0.40, 3.0, grow * grow), wv = sin(r * 34.0 - Clock * 6.0 - u * 20.0) * exp(-abs(r - grow * 2.2) * 1.6) + 0.5 * sin(r * 21.0 - Clock * 4.0) * exp(-r * 1.4);
        vec3 wine = mix(vec3(0.86, 0.62, 0.26), vec3(0.98, 0.86, 0.56), 0.5 + 0.5 * wv) * (0.92 + 0.2 * n2(vec2(p.x * 8.0, p.y * 70.0)));
        c = mix(c, wine, cover(r - R, 0.02) * win(-0.18, -0.24, p.y));
        c = mix(c, vec3(0.16, 0.05, 0.04), ex(r - R, 0.022) * (1.0 - grow));
    }
    vec2 dp = p - vec2(0.0, mix(0.9, -0.50, min(pow(u / 0.12, 2.0), 1.0)));
    c = mix(c, vec3(0.80, 0.50, 0.14), cover(length(dp * vec2(1.0, 0.7)) - 0.018, 0.005) * step(u, 0.12));
    vec3 dark = mix(vec3(0.020, 0.022, 0.050), vec3(0.060, 0.050, 0.090), win(0.6, -0.5, p.y)) + C0 * 0.55 * pow(ink, 1.3) * 0.30 + C0 * ink * (1.0 - ink) * 0.75;
    if (p.y < -0.18) dark += C0 * 0.30 * pow(n2(vec2(p.x * 7.0, p.y * 60.0 - Clock * 2.0)), 4.0) * exp(-abs(p.x - 0.18) * 1.6);
    c = mix(c, dark, night);
    float w = 0.0;
    for (int j = 0; j < 6; j++) w += (n2(vec2(p.y * 3.1 * pow(2.0, float(j)) + 5.0, float(j) * 7.0 + 2.0)) - 0.5) * 0.55 / pow(1.85, float(j));
    float x = p.x - 0.18 - w * win(-0.42, 0.5, p.y), b = step(-0.42, p.y), live = hit * (0.35 + 0.65 * exp(-(u - 0.685) * 16.0)) * (0.8 + 0.2 * sin(Clock * 40.0));
    c += mix(C0, vec3(1.0, 0.95, 0.8), 0.5) * b * live * (gl(x, 0.006) * 3.2 + ex(x, 0.09) * 0.55);
    float x2 = p.x - 0.18 - w * 0.4 - 0.52 * (0.35 - p.y) * step(p.y, 0.35) - 0.10 * (n2(vec2(p.y * 14.0, 3.0)) - 0.5);
    c += C0 * step(-0.15, p.y) * step(p.y, 0.35) * live * gl(x2, 0.0035) * 1.8;
    c += C0 * live * ex(length((p - vec2(0.18, -0.42)) * vec2(0.5, 2.2)), 0.22) * 1.4;
    vec2 q = p - vec2(1.28, -0.62);                                 // her seal
    float seal = cover(box(q, vec2(0.075)) - 0.006, 0.006) * win(0.52, 0.56, u);
    c = mix(c, vec3(0.70, 0.10, 0.07) * (0.8 + 0.4 * fb(p * 40.0)), seal);
    c = mix(c, vec3(0.95, 0.86, 0.72), seal * max(rune(q / 0.125, 5.0), ex(box(q, vec2(0.066)), 0.004)));
    return c;
}

void main() {
    vec2 p = (vUv * 2.0 - 1.0) * vec2(Lens.y, 1.0);
    float u = clamp(Age, 0.0, 1.0);
    int k = int(Kind + 0.5);
    fragColor = done(k == 0 ? s0(p, u) : k == 1 ? s1(p, u) : k == 2 ? s2(p, u) : k == 3 ? s3(p, u) : k == 4 ? s4(p, u) : k == 5 ? s5(p, u) : k == 6 ? s6(p, u) : s7(p, u));
}
