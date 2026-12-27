#version 150

// Films of their own (4): 0 エオマイア, 1 デミウルゴス, 2 覇極, 3 シンラ, 4 アインソフオウル, 5 アンラマンユ, 6 マグナ・マーテル, 7 ウロボロス.
#moj_import <scene>

// ---- 0: a snowstorm by night. Something very large lies down against the wind; in its lee the snow stops, there are footprints, and it is spring there
vec3 s0(vec2 p, float u) {
    float lie = win(0.12, 0.42, u), spring = win(0.50, 0.98, u);
    p = p * mix(1.0, 0.90, u);
    vec3 c = mix(mix(vec3(0.12, 0.15, 0.22), vec3(0.025, 0.035, 0.075), win(-0.1, 0.9, p.y)), mix(vec3(1.0, 0.86, 0.66), vec3(0.45, 0.66, 0.88), win(-0.1, 0.9, p.y)), spring * 0.85);
    float gy = -0.22 + 0.05 * sin(p.x * 1.7 + 0.5), x0 = mix(-2.6, -0.52, lie);
    // the one that lies there: a back, a neck laid down, a tail about the place; long hair in the wind
    float hair = 0.035 * (fb(vec2(p.x * 26.0 + p.y * 8.0, p.y * 5.0 - Clock * 0.7)) - 0.5) * 2.0, b = p.x - x0;
    float back = -0.25 + 0.80 * exp(-pow(b / 0.62, 2.0)) + 0.36 * exp(-pow((b + 0.95) / 0.45, 2.0)) + 0.13 * exp(-pow((b - 0.95) / 0.42, 2.0)), body = p.y - back - hair;
    vec3 fur = mix(mix(vec3(0.040, 0.046, 0.070), mix(C0, vec3(0.9, 0.62, 0.32), 0.4) * 0.34, spring), mix(C0, C1, 0.25) * 0.66, win(-0.55, 0.0, body + 0.12 * (fb(vec2(p.x * 40.0 + p.y * 14.0, p.y * 6.0)) - 0.5)) * (0.35 + 0.65 * spring));
    fur += mix(C1, vec3(1.0, 0.85, 0.5), 0.5) * ex(body, 0.030) * (0.25 + 0.6 * spring);
    c = mix(c, fur, cover(body, 0.012) * step(gy - 0.25, p.y));
    vec2 lee = p - vec2(0.50, -0.46);
    float calm = length(lee * vec2(0.62, 1.15)), R = mix(0.0, 0.46, lie) + 1.9 * spring, in_ = win(R, R - 0.22, calm + 0.10 * (fb(p * 5.0) - 0.5));
    if (p.y < gy + 0.012) {
        float z = 0.42 / max(gy + 0.06 - p.y, 0.03);
        vec2 w = vec2(p.x * z, z * 1.5);
        vec3 snow = mix(vec3(0.20, 0.25, 0.37), vec3(0.62, 0.68, 0.80), fb(w * 1.6)) * (0.75 + 0.5 * spring);
        vec3 turf = mix(vec3(0.16, 0.34, 0.11), vec3(0.55, 0.72, 0.26), fb(w * 5.0)) * (0.8 + 0.4 * n2(w * vec2(40.0, 9.0)));
        float green = win(0.05, 0.30, in_ * spring * 1.6 + 0.25 * (fb(w * 3.0) - 0.5));
        vec3 g = mix(snow, turf, green);
        vec2 fw = w * 5.0, id = floor(fw); vec2 fd = fract(fw) - 0.25 - 0.5 * h22(id); float fr = length(fd), an = atan(fd.y, fd.x);
        g = mix(g, mix(vec3(1.0, 0.92, 0.95), mix(vec3(1.0, 0.60, 0.30), vec3(0.75, 0.62, 1.0), h2(id + 3.0)), step(0.4, h2(id + 1.0))), cover(fr - 0.15 * (0.7 + 0.3 * cos(an * 5.0)), 0.05) * step(0.45, h2(id + 7.0)) * win(0.55, 0.9, green * win(0.6, 0.95, u)) * win(7.0, 2.0, z));
        c = mix(c, g, cover(p.y - gy, 0.008));
        for (int i = 0; i < 26; i++) {                              // footprints: small ones, and there are more and more of them
            float f = float(i), k = win(0.30 + 0.018 * f, 0.33 + 0.018 * f, u); if (k <= 0.0) continue;
            float br = mod(f, 3.0), t = f * 0.055; vec2 at = vec2(0.95 - t * 1.0 + 0.05 * br, -0.72 + 0.25 * t + 0.07 * br + 0.014 * (mod(floor(f / 3.0), 2.0) * 2.0 - 1.0)), d = (p - at) * vec2(1.0, 1.9);
            float ft = length(d) - 0.014; for (int j = 0; j < 4; j++) ft = min(ft, length(d - vec2(-0.017 + 0.003 * abs(float(j) - 1.5), 0.012 * (float(j) - 1.5))) - 0.0055);
            c = mix(c, c * vec3(0.52, 0.58, 0.72), cover(ft, 0.004) * k * 0.85 * (1.0 - green * 0.6));
        }
    }
    for (int i = 0; i < 3; i++) { float f = float(i); vec2 at = vec2(0.42 + 0.13 * f, -0.40 - 0.03 * mod(f, 2.0)), d = (p - at) / 0.75; float k = win(0.62 + 0.06 * f, 0.70 + 0.06 * f, u), pup = min(length((d - vec2(0.0, 0.022)) * vec2(0.66, 1.0)) - 0.024, length(d - vec2(-0.036, 0.050)) - 0.0165); pup = min(pup, max(abs(d.x + 0.041 + 0.012 * sign(d.x + 0.036) * 0.0) * 1.9 + d.y - 0.084, 0.055 - d.y)); pup = min(pup, seg(d, vec2(0.034, 0.030), vec2(0.060, 0.052 + 0.006 * sin(Clock * 9.0 + f))) - 0.006); pup = min(pup, min(seg(d, vec2(-0.018, 0.010), vec2(-0.018, -0.006)), seg(d, vec2(0.018, 0.010), vec2(0.018, -0.006))) - 0.005); c = mix(c, vec3(0.12, 0.12, 0.15) + 0.10 * f, cover(pup, 0.003) * k); }
    float fl = 0.0;                                                 // the storm: it goes round him
    for (int i = 0; i < 4; i++) { float f = float(i), s = 7.0 + 6.0 * f; vec2 q = rot(-0.22) * p * s + vec2(Clock * (5.0 + 2.0 * f) * -1.0, Clock * 1.4) + f * 7.0, id = floor(q), h = h22(id); fl += step(0.55, h2(id + 9.0)) * cover(length((fract(q) - 0.2 - 0.6 * h) * vec2(0.42, 1.0)) - 0.085, 0.05) * (0.9 - 0.15 * f); }
    c = mix(c, vec3(0.86, 0.91, 1.0), min(fl, 1.0) * 0.72 * (1.0 - in_) * (1.0 - spring) * (1.0 - 0.75 * lie * step(p.x, x0 + 1.5) * step(x0 - 0.2, p.x) * step(p.y, back)));
    c = mix(c, vec3(0.55, 0.62, 0.75), 0.30 * (1.0 - in_) * (1.0 - spring) * fb(vec2(p.x * 1.5 - Clock * 1.6, p.y * 3.0)));
    for (int i = 0; i < 24; i++) { float f = float(i), t = fract(h1(f) + Clock * 0.05); vec2 d = p - vec2(-0.6 + 1.8 * h1(f + 1.0) + 0.1 * sin(Clock * 0.7 + f), -0.7 + 1.3 * t); c += mix(C1, vec3(1.0, 0.9, 0.55), 0.5) * gl(length(d), 0.0055) * sin(t * PI) * spring * 0.9; }
    return c;
}

// ---- 1: there is nothing. A brush: earth; a brush: sea; a brush: sky, and stars in it. Then he does not like it, and wipes the sky away
float stroke(vec2 p, float y, float w, float t, float n) { float head = -2.1 + 4.4 * t, dir = mod(n, 2.0) < 0.5 ? 1.0 : -1.0, x = p.x * dir, br = fb(vec2(x * 1.6, p.y * 46.0 + n * 9.0)), e = abs(p.y - y - 0.03 * sin(x * 2.0 + n)) - w - 0.05 * (fb(vec2(x * 3.0, n * 5.0 + sign(p.y - y))) - 0.5); return win(0.010, -0.010, e) * win(0.05, -0.10, x - head + 0.45 * (br - 0.5)) * (win(0.24, 0.34, br + 0.35 * win(0.0, 0.8, head - x))); }
vec3 s1(vec2 p, float u) {
    vec3 paper = vec3(0.95, 0.94, 0.92) * (0.95 + 0.07 * fb(p * 24.0)), c = paper;
    float t0 = win(0.02, 0.14, u), t1 = win(0.09, 0.21, u), t2 = win(0.17, 0.30, u), t3 = win(0.25, 0.38, u), t4 = win(0.32, 0.45, u), t5 = win(0.39, 0.52, u);
    float ly = p.y + 0.03 * sin(p.x * 2.4) + 0.03 * fb(p * 5.0);
    vec3 soil = mix(mix(vec3(0.24, 0.13, 0.08), vec3(0.62, 0.42, 0.25), 0.5 + 0.5 * sin(ly * 70.0)), vec3(0.85, 0.66, 0.35), step(0.80, n2(vec2(p.x * 9.0, ly * 40.0))) * 0.6) + vec3(1.0, 0.75, 0.2) * pow(n2(p * 34.0), 14.0) * 1.6;
    vec3 sea = mix(vec3(0.03, 0.17, 0.36), vec3(0.18, 0.55, 0.62), win(-0.42, 0.0, p.y)) * (0.8 + 0.4 * n2(vec2(p.x * 7.0, p.y * 50.0 - Clock)));
    vec3 grn = mix(vec3(0.13, 0.34, 0.17), vec3(0.52, 0.68, 0.32), fb(p * 8.0));
    float isle = -0.02 + 0.32 * exp(-pow((p.x - 0.55) / 0.42, 2.0)) * (0.7 + 0.6 * hill(p.x, 3.0, 3.0)) + 0.17 * exp(-pow((p.x + 0.75) / 0.30, 2.0));
    vec3 day = mix(vec3(0.98, 0.72, 0.52), vec3(0.30, 0.26, 0.62), win(0.0, 0.55, p.y)), ngt = mix(vec3(0.32, 0.24, 0.60), vec3(0.03, 0.03, 0.12), win(0.2, 1.0, p.y)) + vec3(1.0, 0.95, 0.85) * sky(p * 0.9) * 1.6 + mix(C0, C1, 0.5) * pow(fb(p * 2.6 + 4.0), 4.0) * 1.1;
    c = mix(c, soil, stroke(p, -0.82, 0.17, t0, 0.0)); c = mix(c, soil * 0.92, stroke(p, -0.58, 0.13, t1, 1.0));
    c = mix(c, sea, stroke(p, -0.32, 0.16, t2, 2.0)); c = mix(c, sea * 1.05, stroke(p, -0.10, 0.10, t2 * 0.9, 3.0));
    float wipe = win(0.68, 0.94, u), wx = -2.2 + 4.6 * wipe, path = p.y - 0.50 - 0.22 * sin((p.x) * 3.2 + 0.6), gone = win(0.05, -0.12, p.x - wx + 0.5 * (fb(vec2(p.x * 2.0, p.y * 38.0)) - 0.5)) * win(0.02, -0.04, abs(path) - 0.44 - 0.06 * fb(p * 6.0)) * step(0.001, wipe);
    c = mix(c, day, stroke(p, 0.18, 0.19, t3, 4.0)); c = mix(c, ngt, max(stroke(p, 0.50, 0.19, t4, 5.0), stroke(p, 0.84, 0.20, t5, 6.0)));
    vec3 none = mix(vec3(0.010, 0.008, 0.026), C0 * 0.16, ex(p.y - 0.4, 0.7));      // what is behind a sky: lines, and nothing
    vec2 g = (p - vec2(0.0, 0.5)) * 7.0; g.y /= 1.0 + 0.10 * g.x * 0.0; none += C0 * (gl(fract(g.x + 0.5) - 0.5, 0.018) + gl(fract(g.y + 0.5) - 0.5, 0.018)) * 0.42 + mix(C1, vec3(1.0), 0.3) * gl(length(fract(g + 0.5) - 0.5), 0.05) * 0.8;
    c = mix(c, none, gone);
    c += mix(C0, vec3(1.0), 0.6) * ex(p.x - wx + 0.10, 0.05) * win(0.44, 0.30, abs(path)) * step(0.001, wipe) * step(wipe, 0.999) * 0.6;
    c = mix(c, grn * (0.75 + 0.5 * win(isle - 0.2, isle, p.y)), cover(p.y - isle, 0.006) * step(-0.06, p.y) * win(0.42, 0.55, u + 0.1 * fb(p * 4.0) - 0.05));
    float on = 0.0; vec2 tip = vec2(0.0); float ang = 0.0;          // the brush itself
    float tt = u < 0.14 ? t0 : u < 0.21 ? t1 : u < 0.30 ? t2 : u < 0.38 ? t3 : u < 0.45 ? t4 : u < 0.52 ? t5 : 0.0, yy = u < 0.14 ? -0.82 : u < 0.21 ? -0.58 : u < 0.30 ? -0.32 : u < 0.38 ? 0.18 : u < 0.45 ? 0.50 : 0.84, dr = (u < 0.14 || (u >= 0.21 && u < 0.38) || (u >= 0.45 && u < 0.52)) ? 1.0 : -1.0;
    if (u < 0.52) { on = 1.0; tip = vec2((-2.1 + 4.4 * tt) * dr, yy); } else if (wipe > 0.0 && wipe < 1.0) { on = 1.0; tip = vec2(wx - 0.05, 0.50 + 0.22 * sin(wx * 3.2 + 0.6)); }
    vec2 d = rot(-0.75) * (p - tip); float hr = max(abs(d.x) - 0.055 * sin(clamp((d.y + 0.02) / 0.26, 0.0, 1.0) * 2.2), max(-d.y, d.y - 0.22)), hd = max(abs(d.x) - 0.020 - 0.012 * ex(d.y - 0.42, 0.12), max(0.21 - d.y, d.y - 1.6));
    c = mix(c, vec3(0.22, 0.14, 0.10) * (0.7 + 0.5 * n2(vec2(d.x * 160.0, 1.0))), cover(hr, 0.005) * on); c = mix(c, mix(vec3(0.10, 0.09, 0.13), C0 * 0.8, 0.3 + 0.5 * ex(d.x + 0.008, 0.008)), cover(hd, 0.004) * on);
    return c;
}

// ---- 2: signs drift in the violet. A crystal; it is broken; what comes together again has more faces, and is not broken by the same thing twice
vec3 face(int i, float n) { float f = float(i), y = 1.0 - (f + 0.5) * 2.0 / n, r = sqrt(max(1.0 - y * y, 0.0)), a = f * 2.399963; return vec3(cos(a) * r, y, sin(a) * r); }
vec3 s2(vec2 p, float u) {
    float st = u * 3.0, id = min(floor(st), 2.0), f = st - id, n = id < 0.5 ? 7.0 : id < 1.5 ? 16.0 : 34.0;
    float hit = id < 1.5 ? win(0.72, 0.74, f) : 0.0, apart = id < 1.5 ? win(0.73, 1.0, f) : 0.0, join = id > 0.5 ? 1.0 - win(0.0, 0.32, f) : 0.0, off = apart * 0.55 + join * join * 0.55;
    vec3 c = mix(vec3(0.030, 0.016, 0.070), vec3(0.008, 0.008, 0.026), length(p) * 0.7) + vec3(0.20, 0.12, 0.40) * pow(fb(p * 1.6 + Clock * 0.03), 3.0) * 0.6;
    for (int k = 0; k < 3; k++) { float z = 5.0 + 3.5 * float(k); vec2 q = p * z + vec2(Clock * 0.10 * (1.0 + float(k)), 0.35 * u * z), i2 = floor(q); float s = step(0.62, h2(i2 + float(k) * 13.0)); c += mix(vec3(0.48, 0.38, 1.0), C0, step(0.75, h2(i2 + 3.0))) * s * rune((fract(q) - 0.5) * 1.5, floor(h2(i2) * 90.0) + floor(Clock * 1.5 + h2(i2 + 5.0) * 7.0)) * (0.42 - 0.10 * float(k)) * (0.6 + 0.4 * sin(Clock * 2.0 + h2(i2) * 6.0)); }
    vec3 o = vec3(p, 3.0), d = vec3(0.0, 0.0, -1.0);
    mat2 A = rot(Clock * 0.35 + u * 2.6), B = rot(0.45 + 0.2 * sin(Clock * 0.4));
    float R = mix(0.42, 0.56, u), tn = -9.0, tf = 9.0; vec3 nn = vec3(0.0), nf = vec3(0.0); float idn = 0.0;
    for (int i = 0; i < 34; i++) {                                  // a body cut by so many planes
        if (float(i) >= n) break;
        vec3 w = face(i, n); w.yz = B * w.yz; w.xz = A * w.xz;
        float dn = dot(d, w), dist_ = R * (1.0 + 0.05 * sin(float(i) * 5.0)) + off * (0.4 + 0.6 * h1(float(i))) * 0.4 - dot(o, w), t = dist_ / (abs(dn) < 1.0e-4 ? 1.0e-4 : dn);
        if (dn < 0.0) { if (t > tn) { tn = t; nn = w; idn = float(i); } } else if (t < tf) { tf = t; nf = w; }
    }
    vec3 l = normalize(vec3(-0.5, 0.75, 0.6));
    if (tn < tf) {
        vec3 h = o + d * tn, rf = reflect(d, nn);
        float df = max(dot(nn, l), 0.0), fr = pow(1.0 - max(dot(nn, -d), 0.0), 2.0), edge = 9.0;
        for (int i = 0; i < 34; i++) { if (float(i) >= n) break; vec3 w = face(i, n); w.yz = B * w.yz; w.xz = A * w.xz; if (float(i) != idn) { float q = R * (1.0 + 0.05 * sin(float(i) * 5.0)) + off * (0.4 + 0.6 * h1(float(i))) * 0.4 - dot(h, w), sn = length(cross(nn, w)); edge = min(edge, q / max(sn, 0.05)); } }
        vec3 pl = mix(vec3(0.075, 0.060, 0.15), vec3(0.62, 0.62, 0.78), df * 0.65 + 0.10 * h1(idn)) + vec3(0.55, 0.45, 1.0) * fr * 0.5;
        pl += vec3(0.75, 0.70, 1.0) * pow(max(dot(rf, l), 0.0), 20.0) * 1.2 + vec3(0.35, 0.25, 0.8) * pow(max(dot(nf, -l), 0.0), 3.0) * 0.35;
        vec3 tx = normalize(cross(nn, vec3(0.13, 0.9, 0.2))), ty = cross(nn, tx); vec2 q = vec2(dot(h, tx), dot(h, ty));
        float trc = max(ex(fract(q.x * 7.0 + 0.5) - 0.5, 0.035) * step(0.4, h2(floor(q * 7.0))), ex(fract(q.y * 7.0 + 0.5) - 0.5, 0.035) * step(0.5, h2(floor(q * 7.0) + 5.0)));
        pl += C0 * trc * (0.15 + 0.55 * id * 0.5) * (0.5 + 0.5 * sin(Clock * 4.0 + q.x * 20.0)) + C0 * rune(q / (0.34 * R), idn + 3.0) * 0.6 * step(0.35, h1(idn));
        pl = mix(pl, mix(C0, vec3(1.0), 0.4) * 1.5, ex(edge, 0.010));
        c = mix(c, pl, 1.0);
    }
    float r = length(p);                                            // the blow; and the pieces
    vec2 from = id < 0.5 ? vec2(-1.0, 0.5) : vec2(1.0, -0.6), way = normalize(-from); float al = dot(p - from * 2.0, way), ac = abs(dot(p, vec2(-way.y, way.x)));
    float strike = win(0.60, 0.73, f) * (1.0 - apart) * (id < 1.5 ? 1.0 : 0.0);
    c += vec3(1.0, 0.88, 0.75) * gl(ac, 0.010) * step(al, 2.2 * length(from) * win(0.60, 0.73, f) + 0.05) * strike * 1.8 + vec3(1.0, 0.95, 0.9) * hit * exp(-apart * 9.0) * (gl(r, 0.16) * 2.0);
    float pc = max(apart, join);
    for (int i = 0; i < 30; i++) { float g = float(i), a = h1(g) * 6.283, v = (0.35 + 1.5 * h1(g + 1.0)) * (apart > 0.0 ? apart : join * join); vec2 e = rot(g + v * 6.0) * (p - vec2(cos(a), sin(a)) * (0.25 + v)); float t = max(abs(e.x) * 1.6 + e.y - 0.045, -e.y - 0.020); c = mix(c, mix(vec3(0.30, 0.28, 0.48), vec3(0.9, 0.9, 1.0), h1(g + 2.0)), cover(t, 0.004) * step(0.02, pc)); c += C0 * ex(t, 0.008) * 0.5 * step(0.02, pc); }
    c += mix(vec3(0.5, 0.4, 1.0), C0, 0.4) * exp(-r * 2.4) * 0.22 * (1.0 + id);
    return c;
}

// ---- 3: an afternoon in a garden, a book, a cat. It grows dark, and lights come out in the wood, very many; and all at once they are out. The flower in its pot is watered
vec3 s3(vec2 p, float u) {
    p = p * mix(1.0, 0.92, u);
    float dusk = win(0.22, 0.52, u), out_ = win(0.700, 0.706, u), calm = win(0.76, 0.98, u), dark = dusk * (1.0 - 0.62 * calm);
    vec3 c = mix(mix(vec3(1.0, 0.94, 0.80), vec3(0.58, 0.80, 0.92), win(-0.1, 0.9, p.y)), mix(vec3(0.045, 0.075, 0.11), vec3(0.010, 0.014, 0.035), win(-0.1, 0.9, p.y)), dark);
    for (int l = 0; l < 4; l++) {                                   // the wood
        float f = float(l), w = 0.22 - 0.03 * f; vec2 q = p * vec2(1.0, 1.0); float id = floor(q.x / w + f * 3.7), x = (fract(q.x / w + f * 3.7) - 0.5) * w, t = h1(id + f * 17.0);
        float cr = length(vec2((x + 0.03 * (t - 0.5)) * 1.0, (p.y - 0.36 - 0.18 * t + 0.10 * f) * 0.62)) - 0.145 - 0.05 * fb(p * 10.0 + f), tr = max(abs(x) - 0.013, p.y - 0.4);
        vec3 lf = mix(mix(vec3(0.42, 0.62, 0.34), vec3(0.16, 0.36, 0.17), f / 3.0) * (0.75 + 0.6 * fb(p * 14.0 + f * 3.0)), vec3(0.006, 0.014, 0.018) * (1.6 - 0.3 * f), dark);
        c = mix(c, lf, cover(min(cr, tr), 0.012) * step(-0.2, p.y));
    }
    for (int l = 0; l < 3; l++) { float f = float(l);
        for (int i = 0; i < 15; i++) { float g = float(i) + f * 40.0; vec2 at = vec2(h1(g) * 3.8 - 1.9, -0.12 + 0.62 * h1(g + 1.0) - 0.05 * f), e = p - at; float on = win(0.40 + 0.20 * h1(g + 2.0), 0.44 + 0.20 * h1(g + 2.0), u) * (1.0 - out_); float two = min(length(e - vec2(0.012, 0.0)), length(e + vec2(0.012, 0.0))); c += mix(vec3(1.0, 0.80, 0.25), C1, step(0.5, h1(g + 3.0))) * on * (gl(two, 0.0048) * 1.7 + ex(two, 0.03) * 0.25) * (abs(sin(Clock * 0.9 + g)) < 0.06 ? 0.0 : 1.0); }
    }
    float lawn = -0.16 + 0.02 * sin(p.x * 3.0);
    vec3 gr = mix(vec3(0.30, 0.52, 0.22), vec3(0.62, 0.76, 0.36), fb(vec2(p.x * 14.0, p.y * 30.0))); c = mix(c, mix(gr, gr * vec3(0.06, 0.10, 0.12), dark), cover(p.y - lawn, 0.006));
    for (int i = 0; i < 44; i++) { float f = float(i), y = -0.24 - 0.60 * h1(f + 1.0), s = 0.6 + 1.1 * (-y); vec2 d = (p - vec2(h1(f) * 3.7 - 1.85 + 0.010 * sin(Clock * 1.5 + f), y)) / s; float r = length(d), a = atan(d.y, d.x), pt = r - 0.030 * (0.68 + 0.32 * abs(cos(a * 2.5 + f))); if (abs(d.x * s + (h1(f) * 3.7 - 1.85) - 0.52) < 0.30 && y > -0.6 && y < -0.2) continue; vec3 h = 0.74 + 0.26 * cos(vec3(0.0, 1.7, 3.5) + f * 2.3); c = mix(c, mix(h, h * vec3(0.10, 0.12, 0.18), dark), cover(pt, 0.005)); c = mix(c, mix(vec3(1.0, 0.82, 0.30), vec3(0.08), dark), cover(r - 0.009, 0.003)); }
    vec2 h = p - vec2(-0.72, -0.18);                                // her house: white walls, wooden window; a light in it
    float wl = box(h - vec2(0.0, 0.17), vec2(0.36, 0.17)), rf = max(abs(h.x) * 0.50 + (h.y - 0.34) - 0.21, 0.335 - h.y), wn = box(h - vec2(0.13, 0.17), vec2(0.085, 0.080)), dr = box(h - vec2(-0.16, 0.11), vec2(0.055, 0.11));
    float sh = mix(1.0, 0.14, dark); c = mix(c, vec3(0.94, 0.92, 0.87) * sh, cover(wl, 0.004)); c = mix(c, mix(vec3(0.42, 0.27, 0.20), vec3(0.58, 0.38, 0.27), step(0.5, fract(h.y * 26.0))) * sh, cover(rf, 0.004)); c = mix(c, vec3(0.40, 0.25, 0.17) * sh, cover(min(wn - 0.014, dr), 0.003));
    c = mix(c, mix(vec3(0.55, 0.72, 0.80), vec3(1.0, 0.74, 0.36) * 1.2, dusk) * (1.0 - 0.8 * max(ex(h.x - 0.13, 0.005), ex(h.y - 0.17, 0.005))), cover(wn, 0.003)); c += vec3(1.0, 0.65, 0.28) * ex(max(wn, 0.0), 0.16) * dark * 0.30;
    vec2 q = p - vec2(0.52, -0.50);                                 // the table, the pot, the flower, the cat
    float lit = mix(1.0, 0.30, dark) + 0.0; float tb = min(box(q - vec2(0.0, 0.0), vec2(0.30, 0.012)), min(box(q - vec2(-0.24, -0.20), vec2(0.010, 0.20)), box(q - vec2(0.24, -0.20), vec2(0.010, 0.20))));
    c = mix(c, vec3(0.52, 0.35, 0.23) * lit, cover(tb, 0.003));
    float pot = max(abs(q.x - 0.12) - 0.048 - 0.10 * (q.y - 0.05), max(0.012 - q.y, q.y - 0.105)); c = mix(c, vec3(0.78, 0.44, 0.30) * lit * (0.8 + 0.4 * win(0.15, 0.08, q.x)), cover(pot, 0.003));
    float stm = max(abs(q.x - 0.12 - 0.012 * sin(q.y * 20.0)) - 0.004, max(0.10 - q.y, q.y - 0.235)); c = mix(c, vec3(0.25, 0.48, 0.22) * lit, cover(stm, 0.003));
    vec2 fd = q - vec2(0.13, 0.250); float fr = length(fd), fa = atan(fd.y, fd.x), op = 0.75 + 0.35 * calm, fw = fr - 0.058 * op * (0.70 + 0.30 * abs(cos(fa * 2.5))); vec3 fc = mix(vec3(1.0, 0.96, 0.90), C1, 0.18 + 0.5 * win(0.0, 0.05, fr));
    c = mix(c, fc * max(lit, 0.55), cover(fw, 0.004)); c = mix(c, vec3(1.0, 0.78, 0.28), cover(fr - 0.014, 0.003)); c += mix(vec3(1.0, 0.9, 0.7), C0, 0.3) * exp(-fr * 6.0) * (0.55 * dark + 0.30 * calm);
    vec2 k = q - vec2(-0.12, 0.012); float cat = min(length((k - vec2(0.0, 0.040)) * vec2(0.62, 1.0)) - 0.046, length(k - vec2(-0.066, 0.070)) - 0.030); cat = min(cat, max(abs(abs(k.x + 0.066) - 0.017) * 1.8 + k.y - 0.116, 0.08 - k.y)); cat = min(cat, abs(length((k - vec2(0.075, 0.030)) * vec2(1.0, 1.3)) - 0.035 - 0.004 * sin(Clock * 2.0)) - 0.007 + step(k.x, 0.07)); c = mix(c, vec3(0.90, 0.62, 0.32) * lit * (0.82 + 0.25 * step(0.55, fract(k.x * 30.0))), cover(cat, 0.003));
    vec2 dp = q - vec2(0.125, 0.52 - 0.24 * fract(u * 26.0)); c += vec3(0.7, 0.9, 1.0) * gl(length(dp * vec2(1.0, 0.6)), 0.005) * calm * 1.2;
    c *= 1.0 - 0.65 * out_ * exp(-(u - 0.703) * 34.0);
    return c;
}

// ---- 4: glass balls to the edge of sight, and in each the same world gone another way. They go out, rank by rank; one is left
vec3 inside(vec2 q, float n) {
    vec3 a = 0.55 + 0.45 * cos(vec3(0.0, 1.9, 4.1) + n * 2.4), b = 0.45 + 0.40 * cos(vec3(2.2, 4.0, 0.4) + n * 3.1);
    float k = h1(n + 0.5); vec3 c = mix(a, b * 0.45, win(-0.2, 0.9, q.y)) * 0.9; c += vec3(1.0, 0.9, 0.7) * gl(length(q - vec2(h1(n) - 0.5, 0.40)), 0.10);
    if (k > 0.6) c = mix(c, vec3(0.02, 0.02, 0.07), 0.7) + vec3(1.0) * sky(q * 2.2 + n) * 1.2;
    float m = q.y + 0.10 - 0.55 * hill(q.x + n * 3.0, n, 1.8) * (k < 0.3 ? 0.6 : 1.0); c = mix(c, a * 0.24 + 0.03, cover(m, 0.02));
    float w = 0.13, id = floor(q.x / w), tl = (h1(id + n * 7.0)) * (k > 0.35 ? 0.42 : 0.10); float bd = max(abs(fract(q.x / w) - 0.5) - 0.40, 0.0) * w + max(q.y + 0.34 - tl, 0.0); c = mix(c, vec3(0.05, 0.04, 0.07) + b * 0.10, cover(bd - 0.002, 0.008) * step(-0.36, q.y)); c += vec3(1.0, 0.75, 0.38) * step(0.55, h2(floor(q * vec2(38.0, 30.0)) + n)) * step(q.y + 0.34, tl - 0.02) * step(-0.33, q.y) * step(abs(fract(q.x / w) - 0.5), 0.34) * 0.8;
    c = mix(c, (k < 0.45 ? vec3(0.10, 0.30, 0.45) : a * 0.35) * (0.7 + 0.5 * n2(vec2(q.x * 8.0, q.y * 50.0 - Clock))), cover(q.y + 0.34, 0.01));
    return c;
}
vec3 s4(vec2 p, float u) {
    float hor = 0.30, off = win(0.40, 0.82, u), z0 = 0.0, near = win(0.80, 1.0, u);
    vec3 c = mix(vec3(0.98, 0.95, 0.88), vec3(0.72, 0.70, 0.86), win(hor - 0.1, 1.0, p.y)) * mix(1.0, 0.16, off) + mix(C0, vec3(1.0), 0.4) * exp(-abs(p.y - hor) * 6.0) * 0.35 * (1.0 - off * 0.6);
    if (p.y < hor) c = mix(vec3(0.80, 0.78, 0.86), c, exp((p.y - hor) * 2.2)) * mix(1.0, 0.18, off);
    for (int k = 11; k >= 0; k--) {                                 // rank after rank
        float z = 0.52 + 0.46 * (float(k) + 1.0 - fract(u * 2.0)) , rk = float(k) + floor(u * 2.0), w = 0.66 / z, R = 0.27 / z, y = hor - 0.34 / z, sh = mod(rk, 2.0) * 0.5, id = floor(p.x / w + sh + 0.5), n = rk * 17.0 + id * 3.0 + 1.0;
        if (z < 0.55) continue;
        bool me = k == 1 && abs(id) < 0.5 && mod(rk, 2.0) < 0.5 || false;
        vec2 at = vec2((id - sh) * w, y + 0.012 * sin(Clock * 0.8 + n) / z), q = (p - at) / R; float r = length(q), on = 1.0 - win(0.0, 0.05, off * 1.12 - h1(n) * 0.75 - 0.25 * (1.0 - float(k) / 11.0) );
        float fog = exp(-(z - 0.6) * 0.22);
        c = mix(c, c * 0.62, ex(length((p - at + vec2(0.0, R * 1.12)) * vec2(1.0, 4.5)), R * 0.9) * 0.55);
        if (r < 1.0) {
            float nz = sqrt(1.0 - r * r); vec3 in_ = inside(q * (0.62 + 0.38 * r * r) * 1.05, n) * (0.55 + 0.55 * nz);
            in_ = mix(vec3(0.030, 0.030, 0.045), in_, on); in_ += vec3(0.85, 0.92, 1.0) * pow(1.0 - nz, 3.0) * mix(0.28, 0.75, on) + vec3(1.0) * (ex(length(q - vec2(-0.38, 0.46)), 0.10) + 0.5 * ex(length(q - vec2(0.30, -0.62)), 0.14)) * 0.75;
            c = mix(c, mix(c, in_, fog), cover(r - 1.0, 0.012 / R * 0.3));
        }
    }
    float z1 = mix(1.0, 3.6, pow(near, 2.0)), R = 0.245 * z1 * mix(0.8, 1.0, win(0.5, 0.8, u));       // the one that is left
    vec2 at = vec2(0.0, mix(-0.10, 0.0, near)), q = (p - at) / R; float r = length(q), up = win(0.44, 0.62, u);
    c += mix(C0, vec3(1.0), 0.4) * exp(-max(r - 1.0, 0.0) * 2.6) * 0.45 * up;
    if (r < 1.0) { float nz = sqrt(1.0 - r * r); vec3 in_ = inside(q * (0.62 + 0.38 * r * r) * 1.05, 5.0) * (0.75 + 0.45 * nz) + mix(C0, vec3(1.0), 0.5) * pow(1.0 - nz, 3.0) * 0.9 + vec3(1.0) * ex(length(q - vec2(-0.38, 0.46)), 0.09) * 0.8; c = mix(c, in_, cover(r - 1.0, 0.012) * up); }
    c += mix(C0, vec3(1.0), 0.5) * ex(r - 1.0, 0.025) * up * 0.8;
    return c;
}

// ---- 5: a white square at noon, people in it, seen from above. Their shadows grow; they turn; and all of them run together to one place
vec3 s5(vec2 p, float u) {
    p = rot(0.25 - 0.35 * u) * p * mix(0.86, 1.08, u);
    float grow = win(0.10, 0.46, u), to = win(0.40, 0.62, u), run = win(0.56, 0.95, u);
    vec2 g = p * 4.2, i = floor(g); float jn = max(ex(fract(g.x) - 0.5, 0.012), ex(fract(g.y) - 0.5, 0.012));
    vec3 c = mix(vec3(0.93, 0.91, 0.87), vec3(0.80, 0.78, 0.75), 0.35 * h2(i + 0.5) + 0.35 * fb(p * 9.0)) * (1.0 - 0.18 * jn);
    float ring = min(abs(length(p) - 0.50), abs(length(p) - 0.94)); c *= 1.0 - 0.10 * ex(ring, 0.012);
    c *= mix(1.0, 0.72, run);
    vec2 hole = vec2(0.0); float r = length(p - hole), a = atan(p.y, p.x), shade = 0.0, folk = 9.0, hot = 0.0; vec3 cl = vec3(0.0);
    for (int k = 0; k < 44; k++) {
        float f = float(k), aa = h1(f) * 6.283, rr = 0.20 + 1.35 * sqrt(h1(f + 1.0)); vec2 at = vec2(cos(aa), sin(aa)) * rr + 0.05 * vec2(sin(Clock * 0.5 + f), cos(Clock * 0.4 + f * 2.0)) * (1.0 - to), d = p - at;
        vec2 sun = normalize(vec2(-0.72, -0.62)), in_ = normalize(hole - at), w = normalize(mix(sun, in_, to) + 1.0e-3); float L = mix(0.055, 0.30 + 0.25 * h1(f + 2.0), grow); L = mix(L, max(length(at - hole), 0.05), run);
        float x = dot(d, w), y = dot(d, vec2(-w.y, w.x)), k = clamp(x / max(L, 0.02), 0.0, 1.0), wob = 0.010 * sin(x * 13.0 - Clock * 3.0 + f) * run, wd = (0.013 + 0.017 * win(0.30, 0.62, k) * (1.0 - win(0.80, 0.86, k))) * (1.0 + 0.7 * grow);      // legs, body, shoulders
        float s = max(abs(y - wob) - wd * (1.0 - 0.25 * run), max(-x, x - L)); s = max(s, 0.006 * (1.0 - grow) - abs(y) * step(k, 0.42) * 0.0 - 1.0); s = max(s, (0.0045 + 0.004 * grow - abs(y - wob)) * step(k, 0.40) + -9.0 * step(0.40, k)); s = min(s, length((d - w * L * 0.965 - vec2(-w.y, w.x) * wob) ) - 0.016 * (1.0 + grow * 0.7)); s = min(s, max(abs(abs(y - wob) - 0.030 * (1.0 + 0.7 * grow)) - 0.0055 * (1.0 + 0.7 * grow), max(L * 0.46 - x, x - L * 0.82))); shade = max(shade, cover(s, 0.006));
        for (int j = -1; j <= 1; j += 2) if (grow > 0.6) { vec2 e = d - w * L * 0.985 - vec2(-w.y, w.x) * 0.009 * float(j); hot = max(hot, gl(length(e), 0.0035) * win(0.6, 1.0, grow) * (1.0 - run) * 1.6); }
        float b = min(length(d * vec2(1.0, 1.0)) - 0.017, 9.0); if (b < folk) { folk = b; cl = 0.45 + 0.35 * cos(vec3(0.0, 2.0, 4.0) + f * 1.9); }
    }
    c = mix(c, vec3(0.030, 0.018, 0.030), shade * mix(0.62, 0.95, grow));
    float R = 0.05 + 0.42 * run * run, blot = r - R - 0.05 * run * (fb(vec2(a * 2.0 + 9.0, Clock * 0.6)) - 0.5) * 2.0 - 0.05 * run * pow(abs(sin(a * 7.0 + 1.5 * sin(Clock))), 6.0);
    c = mix(c, vec3(0.010, 0.005, 0.010), cover(blot, 0.010) * step(0.02, run));
    c += mix(C0, vec3(1.0, 0.3, 0.3), 0.3) * (hot * 0.85 + ex(blot, 0.016) * run * 1.3 + exp(-max(blot, 0.0) * 9.0) * run * 0.22);
    float hl = abs(r - 0.20) - 0.012, br = step(0.10, n2(vec2(a * 5.0, 3.0))) * (1.0 - ex(sin(a * 3.0 + 0.7), 0.05)); c = mix(c, vec3(0.085, 0.060, 0.080), cover(hl, 0.004) * br * win(0.82, 0.92, u)); c += C0 * ex(hl, 0.012) * win(0.82, 0.92, u) * br * 0.8;      // a halo, black, cracked
    c = mix(c, mix(cl, vec3(0.92), 0.25) * mix(1.0, 0.45, run), cover(folk, 0.004)); c = mix(c, vec3(0.16, 0.11, 0.09), cover(folk + 0.009, 0.003));
    return c;
}

// ---- 6: within a seed. One is two, two are four, four are eight; and then it is a green thing that goes up into the light
vec3 s6(vec2 p, float u) {
    float n = win(0.06, 0.18, u) + win(0.20, 0.32, u) + win(0.34, 0.46, u) + win(0.47, 0.57, u), out_ = win(0.60, 0.98, u), pul = 0.012 * sin(Clock * 3.0);
    vec2 q = p * mix(0.95, 1.55, out_) + vec2(0.0, 0.50 * out_);
    float shell = length(q * vec2(1.0, 0.82 + 0.05 * q.y)) - 0.80 - pul;
    vec3 c = mix(vec3(0.16, 0.035, 0.035), vec3(0.80, 0.34, 0.20), exp(-length(q) * 1.4)) * (0.75 + 0.4 * fb(q * 3.0 + Clock * 0.05));
    vec3 sun = mix(vec3(1.0, 0.90, 0.62), vec3(0.36, 0.62, 0.66), win(-0.1, 1.2, length(p - vec2(0.0, 0.7)))), soil = mix(vec3(0.13, 0.075, 0.050), vec3(0.32, 0.20, 0.13), fb(q * 8.0));
    c = mix(c, mix(soil, sun, win(0.16, 0.24, q.y - 0.30 + 0.03 * sin(q.x * 6.0))), out_ * cover(-shell, 0.02));
    float cut = (0.16 + 0.10 * out_) * out_ * win(0.1, 0.7, q.y);   // the shell parts above
    float wall = abs(shell) - 0.030 + 0.5 * step(abs(q.x + 0.03 * sin(q.y * 20.0)), cut);
    float f = 9.0, nu = 9.0, idc = 0.0; float cnt = 16.0;           // the cells: each finds its place out from its mother
    for (int i = 0; i < 16; i++) {
        float g = float(i); vec2 at = vec2(0.0);
        for (int b = 0; b < 4; b++) { float bit = mod(floor(g / pow(2.0, float(b))), 2.0) * 2.0 - 1.0, k = clamp(n - float(b), 0.0, 1.0), an = 0.35 + float(b) * 1.72; at += vec2(cos(an), sin(an)) * bit * k * (0.250 - 0.028 * float(b)); }
        at *= 1.0 - 0.12 * n * 0.25; at += 0.010 * vec2(sin(Clock * 1.3 + g), cos(Clock * 1.1 + g * 2.0));
        float R = 0.40 * pow(0.80, n), d = length(q - at) - R; f = -log(exp(-f * 26.0) + exp(-d * 26.0)) / 26.0; float m = length(q - at) - R * 0.36; if (m < nu) { nu = m; idc = g; }
    }
    float alive = 1.0 - win(0.62, 0.86, u); vec3 cell = mix(vec3(0.95, 0.52, 0.38), vec3(1.0, 0.76, 0.56), win(0.0, -0.22, f)) * 0.80;
    c = mix(c, cell, cover(f, 0.008) * 0.72 * alive * step(shell, 0.0)); c += vec3(1.0, 0.72, 0.52) * ex(f, 0.014) * 0.65 * alive * step(shell, 0.0);
    c = mix(c, vec3(0.62, 0.13, 0.17), cover(nu, 0.010) * 0.80 * alive); 
    for (int i = 0; i < 2; i++) { vec2 e = rot(0.6) * q; float x = e.x + 0.050 * sin(e.y * 34.0 + Clock * 2.5 + PI * float(i)); c += mix(vec3(1.0, 0.95, 0.7), C1, float(i)) * gl(x, 0.0055) * step(abs(e.y), 0.13 * (1.0 + 0.0 * n)) * alive * 0.9 * step(n, 3.6); }
    float gy = win(0.62, 0.96, u) * 1.55 - 0.35, sx = q.x - 0.06 * sin(q.y * 4.0 + 0.4) * win(-0.3, 0.8, q.y), stem = max(abs(sx) - 0.030 + 0.010 * q.y, max(-0.38 - q.y, q.y - gy));
    vec3 grn = mix(vec3(0.10, 0.34, 0.08), vec3(0.45, 0.72, 0.16), win(-0.03, 0.03, -sx)); c = mix(c, grn, cover(stem, 0.005) * step(0.62, u));
    for (int s = -1; s <= 1; s += 2) { float op = win(0.80, 0.99, u); vec2 e = rot(float(s) * (0.25 + 0.75 * op)) * (q - vec2(0.06 * sin(gy * 4.0 + 0.4), gy)); float lf = max(abs(e.x) - 0.115 * op * sin(clamp(e.y / (0.40 * op + 0.01), 0.0, 1.0) * PI) , max(-e.y, e.y - 0.40 * op)); c = mix(c, mix(vec3(0.16, 0.44, 0.09), vec3(0.56, 0.80, 0.20), 0.5 + 0.5 * ex(e.x, 0.05)) * (1.0 - 0.3 * ex(e.x, 0.004)), cover(lf, 0.005) * step(0.80, u)); c += vec3(1.0, 1.0, 0.7) * ex(lf, 0.010) * op * 0.25; }
    c = mix(c, mix(vec3(0.42, 0.25, 0.14), vec3(0.85, 0.62, 0.38), ex(shell + 0.012, 0.014)) * (0.75 + 0.45 * fb(vec2(atan(q.y, q.x) * 9.0, 2.0))), cover(wall, 0.008));
    c += vec3(1.0, 0.95, 0.72) * out_ * exp(-length(p - vec2(0.0, 1.05)) * 2.2) * 0.55;
    for (int i = 0; i < 20; i++) { float g = float(i), t = fract(h1(g) + Clock * 0.07); vec2 d = q - vec2(cos(h1(g + 1.0) * 6.28), sin(h1(g + 1.0) * 6.28)) * 0.66 * t; c += vec3(1.0, 0.90, 0.65) * gl(length(d), 0.007) * sin(t * PI) * alive * 0.6; }
    return c;
}

// ---- 7: a town by the sea that is a ring. It is evening, night, morning; one has gone all the way round, and it is the same morning
vec3 s7(vec2 p, float u) {
    float turn = (u * 1.0 + 0.0) * 2.0 * PI, z = mix(0.86, 1.10, sin(u * PI));
    p = p * z + vec2(0.0, mix(0.62, 0.02, sin(u * PI)) * -1.0 + 0.0);
    p.y += 0.0; vec2 q = rot(turn) * p; float r = length(q), a = atan(q.x, q.y), R = 0.50;      // a: where in the day one is; 0 the top of the ring: the morning
    float day = 0.5 + 0.5 * cos(a), dusk = pow(max(sin(a), 0.0), 2.0) * win(-0.5, 0.6, cos(a) + 0.4), dawn = pow(max(sin(-a), 0.0), 2.0) * win(-0.5, 0.6, cos(a) + 0.4), h = r - R;
    vec3 hi = mix(vec3(0.015, 0.018, 0.060), vec3(0.32, 0.58, 0.86), win(0.25, 0.85, day)), lo = mix(vec3(0.050, 0.055, 0.14), vec3(0.96, 0.90, 0.78), win(0.25, 0.85, day)); lo = mix(lo, vec3(1.0, 0.45, 0.22), dusk * 0.9); lo = mix(lo, vec3(1.0, 0.66, 0.62), dawn * 0.8); hi = mix(hi, vec3(0.42, 0.22, 0.46), max(dusk, dawn) * 0.55);
    vec3 c = mix(lo, hi, win(0.0, 0.62, h)); c += vec3(1.0) * sky(q * 1.05) * win(0.55, 0.15, day) * win(0.05, 0.2, h) * 1.3;
    vec2 sp = vec2(sin(0.35), cos(0.35)) * (R + 0.42), mp = vec2(sin(PI + 0.25), cos(PI + 0.25)) * (R + 0.36); c += vec3(1.0, 0.92, 0.70) * (cover(length(q - sp) - 0.050, 0.008) * 1.3 + exp(-length(q - sp) * 5.0) * 0.45); c = mix(c, vec3(0.92, 0.94, 1.0), cover(length(q - mp) - 0.036, 0.005) * (1.0 - cover(length(q - mp - vec2(0.016, 0.010)) - 0.033, 0.005)));
    float cl = win(0.55, 0.78, fb(vec2(a * 3.2 + 9.0, h * 5.0 + 0.02 * Clock))) * win(0.16, 0.34, h) * win(0.75, 0.5, h); c = mix(c, mix(lo, vec3(1.0), 0.35), cl * 0.65);
    float n = 58.0, s = a / (2.0 * PI) * n, id = floor(s), x = fract(s) - 0.5, t = h1(mod(id + n, n)), sea = win(0.10, 0.16, abs(mod(a / (2.0 * PI) + 1.0, 1.0) - 0.62)) , tall = (0.050 + 0.105 * t * t + (t > 0.93 ? 0.085 : 0.0)) * sea, w = 0.40 + 0.08 * h1(id + 3.0);
    float lit = win(0.52, 0.30, day), b = max((abs(x) - w) * r * 2.0 * PI / n, h - tall), rf = max(abs(x) * r * 2.0 * PI / n * 1.25 + (h - tall) - 0.030, tall - h); vec3 wall = mix(vec3(0.055, 0.045, 0.085), 0.70 + 0.22 * cos(vec3(0.0, 0.7, 1.7) + t * 7.0), 0.22 + 0.78 * win(0.2, 0.8, day)) * mix(vec3(1.0), vec3(1.1, 0.68, 0.52), max(dusk, dawn) * 0.8);
    if (h > -0.01) { c = mix(c, wall, cover(b, 0.003) * step(0.02, sea)); c = mix(c, mix(vec3(0.62, 0.26, 0.18), vec3(0.28, 0.32, 0.42), step(0.6, h1(id + 9.0))) * (0.30 + 0.75 * day), cover(rf, 0.003) * step(0.5, sea)); vec2 g = vec2((x + 0.5) * 4.0, h * 38.0); c += vec3(1.0, 0.76, 0.38) * step(0.30, fract(g.x)) * step(0.35, fract(g.y)) * step(0.42, h2(floor(g) + id)) * cover(b + 0.004, 0.002) * (0.10 + 1.0 * lit) * sea; }
    if (h < 0.0) {                                                  // the water within the ring: the year goes round in it
        float wv = n2(vec2(a * 30.0, h * 60.0 + Clock * 1.2)); vec3 wt = mix(lo * 0.55, vec3(0.02, 0.07, 0.16), win(0.0, -0.26, h)) * (0.72 + 0.5 * wv) + vec3(1.0, 0.76, 0.38) * lit * pow(wv, 5.0) * exp(h * 14.0) * 1.2; c = wt; float qy = -h; c = mix(c, vec3(0.62, 0.55, 0.45) * (0.25 + 0.8 * day), ex(h + 0.004, 0.007));
        float rr = r / R, ln = max(ex(rr - 0.44, 0.006), ex(rr - 0.40, 0.003)); c += mix(C0, vec3(1.0), 0.3) * ln * 0.8; float k = a / (2.0 * PI) * 12.0; vec2 e = vec2((fract(k) - 0.5) * 0.12, rr * R - 0.30 * R * 0.0 - 0.21) ; c += mix(C0, C1, 0.5 + 0.5 * sin(a)) * pow(n2(vec2(a * 6.0 + Clock * 0.6, rr * 9.0)), 6.0) * 0.8 * win(0.40, 0.1, rr);
    }
    float bird = 9.0; for (int i = 0; i < 5; i++) { float f = float(i), aa = -turn * 0.0 + 0.10 * f + Clock * 0.10, rr = R + 0.24 + 0.03 * sin(f * 3.0); vec2 e = rot(aa) * q - vec2(0.0, rr); e.y -= 0.45 * abs(e.x) * (1.0 - 9.0 * abs(e.x)) * (0.7 + 0.6 * sin(Clock * 7.0 + f)); bird = min(bird, max(abs(e.y) - 0.0035, abs(e.x) - 0.024)); } c = mix(c, vec3(0.98) * (0.25 + 0.75 * day), cover(bird, 0.002));
    c += mix(C0, vec3(1.0), 0.4) * win(0.90, 1.0, u) * ex(h - 0.005, 0.03) * 1.2;
    return c;
}

void main() {
    vec2 p = (vUv * 2.0 - 1.0) * vec2(Lens.y, 1.0);
    float u = clamp(Age, 0.0, 1.0);
    int k = int(Kind + 0.5);
    fragColor = done(k == 0 ? s0(p, u) : k == 1 ? s1(p, u) : k == 2 ? s2(p, u) : k == 3 ? s3(p, u) : k == 4 ? s4(p, u) : k == 5 ? s5(p, u) : k == 6 ? s6(p, u) : s7(p, u));
}
