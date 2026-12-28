/* A great city (metro.py's raw form) built in bricks of 16 blocks, only those that hold something, and looked at. The builder here and MetroGenerator.java follow the same rules.
 * cityrender <raw> <mood> x0 z0 x1 z1 {out.ppm ex ey ez tx ty tz fov w h spp}... */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x, y, z; } V;
static inline V v(float x, float y, float z) { V r = {x, y, z}; return r; }
static inline V add(V a, V b) { return v(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V sub(V a, V b) { return v(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V mul(V a, float k) { return v(a.x * k, a.y * k, a.z * k); }
static inline V had(V a, V b) { return v(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) { return v(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline V norm(V a) { return mul(a, 1 / sqrtf(dot(a, a))); }
typedef struct { float top[3], side[3], light, alpha; int32_t kind, n, at; } P;
typedef struct { float b[6], c[3]; } B;
static P *pal; static B *box; static int n, lowY, highY, NP, NB, NC, NR, NT, NL, NS;
static int bx, by, bz, X0, Z0;                                          /* bricks each way; the corner of what is built */
static int32_t *brick;                                                  /* -1: nothing; -2 - s: all of one block; else its place in the pool */
static uint16_t *pool; static size_t used, room; static int32_t *lbrick; static uint8_t *lpool; static size_t lused, lroom;
#define BI(x, y, z) (((size_t)(y) * bz + (z)) * bx + (x))
static uint16_t *open_(size_t i) {
    int32_t q = brick[i];
    if (q >= 0) return pool + (size_t)q * 4096;
    if (used == room) { room = room ? room * 3 / 2 : 4096; pool = realloc(pool, room * 8192); }
    uint16_t *p = pool + used * 4096, s = q == -1 ? 0 : -2 - q; for (int k = 0; k < 4096; k++) p[k] = s; brick[i] = used++; return p;
}
static inline void put(int x, int y, int z, int s) {                    /* block coordinates from the corner */
    if (x < 0 || z < 0 || y < 0 || x >= bx * 16 || z >= bz * 16 || y >= by * 16) return;
    size_t i = BI(x >> 4, y >> 4, z >> 4); int32_t q = brick[i]; if (q == -2 - s || q == -1 && s == 0) return;
    open_(i)[(y & 15) << 8 | (z & 15) << 4 | (x & 15)] = s;
}
static inline int get(int x, int y, int z) {
    if (x < 0 || z < 0 || y < 0 || x >= bx * 16 || z >= bz * 16 || y >= by * 16) return 0;
    int32_t q = brick[BI(x >> 4, y >> 4, z >> 4)]; return q == -1 ? 0 : q < 0 ? -2 - q : pool[(size_t)q * 4096 + ((y & 15) << 8 | (z & 15) << 4 | (x & 15))];
}
static uint8_t *lit_(int x, int y, int z, int make) {
    if (x < 0 || z < 0 || y < 0 || x >= bx * 16 || z >= bz * 16 || y >= by * 16) return 0;
    size_t i = BI(x >> 4, y >> 4, z >> 4);
    if (lbrick[i] < 0) { if (!make) return 0; if (lused == lroom) { lroom = lroom ? lroom * 3 / 2 : 4096; lpool = realloc(lpool, lroom * 4096); } memset(lpool + lused * 4096, 0, 4096); lbrick[i] = lused++; }
    return lpool + (size_t)lbrick[i] * 4096 + ((y & 15) << 8 | (z & 15) << 4 | (x & 15));
}
static uint32_t hash(int x, int y, int z, int k) { uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + k * 1274126177u; h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }
static float rnd(uint32_t *s) { *s ^= *s << 13; *s ^= *s >> 17; *s ^= *s << 5; return (*s & 0xffffff) / 16777216.f; }
typedef struct { float t; V n; int p, x, y, z; } Hit;
static int hitbox(const float *b, V o, V d, float *t, V *nn) {
    float t0 = -1e30f, t1 = 1e30f; int ax = 0; const float *op = &o.x, *dp = &d.x;
    for (int i = 0; i < 3; i++) {
        if (fabsf(dp[i]) < 1e-9f) { if (op[i] < b[i] || op[i] > b[i + 3]) return 0; continue; }
        float a = (b[i] - op[i]) / dp[i], c = (b[i + 3] - op[i]) / dp[i]; if (a > c) { float q = a; a = c; c = q; } if (a > t0) { t0 = a; ax = i; } if (c < t1) t1 = c;
    }
    if (t0 > t1 || t0 < 1e-4f) return 0; *t = t0; *nn = v(0, 0, 0); (&nn->x)[ax] = dp[ax] > 0 ? -1 : 1; return 1;
}
static int trace(V o, V d, float max, int skip, Hit *h) {
    float t = 0, te = max; float *op = &o.x, *dp = &d.x; int m[3] = {bx * 16, by * 16, bz * 16}, ax = 1;
    for (int i = 0; i < 3; i++) {
        if (fabsf(dp[i]) < 1e-9f) { if (op[i] < 0 || op[i] >= m[i]) return 0; continue; }
        float a = -op[i] / dp[i], b = (m[i] - op[i]) / dp[i]; if (a > b) { float q = a; a = b; b = q; } if (a > t) { t = a; ax = i; } if (b < te) te = b;
    }
    if (t >= te) return 0;
    int c[3], st[3]; float nx[3], dl[3]; int first = t == 0, fresh = 1;
    for (int i = 0; i < 3; i++) { st[i] = dp[i] > 0 ? 1 : -1; dl[i] = fabsf(dp[i]) < 1e-9f ? 1e30f : fabsf(1 / dp[i]); }
    while (t < te) {
        if (fresh) { for (int i = 0; i < 3; i++) { float s = op[i] + dp[i] * (t + 1e-3f); c[i] = (int)floorf(s); if (c[i] < 0) c[i] = 0; if (c[i] >= m[i]) c[i] = m[i] - 1; nx[i] = fabsf(dp[i]) < 1e-9f ? 1e30f : ((dp[i] > 0 ? c[i] + 1 : c[i]) - op[i]) / dp[i]; } fresh = 0; }
        int32_t q = brick[BI(c[0] >> 4, c[1] >> 4, c[2] >> 4)];
        if (q == -1) {                                                  /* an empty brick: across it at once */
            float tx = 1e30f; int a = 0;
            for (int i = 0; i < 3; i++) if (fabsf(dp[i]) >= 1e-9f) { float e = ((dp[i] > 0 ? ((c[i] >> 4) + 1) * 16 : (c[i] >> 4) * 16) - op[i]) / dp[i]; if (e < tx) { tx = e; a = i; } }
            t = fmaxf(tx, t + 1e-3f); ax = a; first = 0; skip = 0; int out = dp[a] > 0 ? ((c[a] >> 4) + 1) * 16 >= m[a] : (c[a] >> 4) == 0; if (out) return 0; fresh = 1; continue;
        }
        int p = q < 0 ? -2 - q : pool[(size_t)q * 4096 + ((c[1] & 15) << 8 | (c[2] & 15) << 4 | (c[0] & 15))]; float bt = 1e30f; V bn = v(0, 1, 0);
        if (p && p != skip) {
            P *w = &pal[p];
            if (w->alpha > 0) {
                if (w->n == 0) { if (!first) { bt = t; bn = v(0, 0, 0); (&bn.x)[ax] = -st[ax]; } else if (max < 1e5f) bt = t; }
                else { V l = sub(o, v(c[0], c[1], c[2])); for (int i = 0; i < w->n; i++) { float tt; V nn; if (hitbox(box[w->at + i].b, l, d, &tt, &nn) && tt < bt) { bt = tt; bn = nn; } } }
            }
        }
        if (bt < te) { h->t = bt; h->n = bn; h->p = p; h->x = c[0]; h->y = c[1]; h->z = c[2]; return 1; }
        if (skip && p != skip) skip = 0;
        first = 0; ax = nx[0] < nx[1] ? (nx[0] < nx[2] ? 0 : 2) : (nx[1] < nx[2] ? 1 : 2); t = nx[ax]; c[ax] += st[ax]; nx[ax] += dl[ax]; if (c[ax] < 0 || c[ax] >= m[ax]) return 0;
    }
    return 0;
}
/* moods: day, hell, end, night */
static V sun, suncol, zen, hor, fogc, base; static float fog, blk, sunk, ambk; static int stars;
static V sky(V d) { float k = fmaxf(0, d.y); V c = add(mul(hor, 1 - sqrtf(k)), mul(zen, sqrtf(k))); if (stars) { int a = (int)floorf(d.x * 260), b = (int)floorf(d.y * 260), e = (int)floorf(d.z * 260); if ((hash(a, b, e, 9) & 1023) < 3) c = add(c, v(.55f, .55f, .62f)); } return c; }
static float shade(V o, V d) { float k = 1; int skip = 0; for (int i = 0; i < 5; i++) { Hit h; if (!trace(o, d, 700, skip, &h)) return k; P *q = &pal[h.p]; if (q->alpha >= .99f) return 0; k *= 1 - q->alpha; o = add(o, mul(d, h.t + 1e-3f)); skip = h.p; } return k; }
static V look(V o, V d, uint32_t *s) {
    V col = v(0, 0, 0); float through = 1, gone = 0; V tint = v(1, 1, 1); int skip = 0;
    for (int b = 0; b < 8; b++) {
        Hit h; if (!trace(o, d, 1e6f, skip, &h)) return add(col, mul(had(tint, sky(d)), through));
        V p = add(o, mul(d, h.t)), nn = h.n; P *q = &pal[h.p]; float *t = nn.y > .5f ? q->top : q->side; V c = v(t[0], t[1], t[2]); float light = q->light, alpha = q->alpha; gone += h.t;
        float near = fminf(1, 90 / (gone + 1)); int fx = (int)floorf(p.x * 8 - nn.x * .01f), fy = (int)floorf(p.y * 8 - nn.y * .01f), fz = (int)floorf(p.z * 8 - nn.z * .01f);
        float j = 1 + ((hash(h.x, h.y, h.z, 1) & 255) / 255.f - .5f) * .10f * fminf(1, near * 3) + ((hash(fx, fy, fz, 2) & 255) / 255.f - .5f) * .12f * near;
        float u = nn.x != 0 ? p.z : p.x, w = nn.y != 0 ? p.z : p.y; u -= floorf(u); w -= floorf(w); if (q->n == 0 && (u < .05f || w < .05f)) j *= 1 - .07f * near; c = mul(c, j);
        V q0 = add(p, mul(nn, 2e-3f)); float nl = sunk > 0 ? fmaxf(0, dot(nn, sun)) : 0; V sd = norm(add(sun, mul(v(rnd(s) - .5f, rnd(s) - .5f, rnd(s) - .5f), .03f))); float sh = nl > 0 && alpha > .3f ? shade(q0, sd) : 0; V amb = v(0, 0, 0);
        for (int i = 0; i < 2; i++) {
            float a = 6.2831853f * rnd(s), r = sqrtf(rnd(s)); V tx = fabsf(nn.y) > .5f ? v(1, 0, 0) : v(0, 1, 0), ty = cross(nn, tx); V r1 = norm(add(add(mul(tx, r * cosf(a)), mul(ty, r * sinf(a))), mul(nn, sqrtf(1 - r * r) + 1e-3f))); Hit g;
            if (!trace(q0, r1, 48, 0, &g)) amb = add(amb, add(mul(zen, .5f), mul(hor, .5f))); else { P *e = &pal[g.p]; amb = add(amb, mul(v(.5f, .48f, .45f), .30f * fminf(1, g.t / 12) * ambk)); if (e->light > .4f) amb = add(amb, mul(v(e->side[0], e->side[1], e->side[2]), 1.5f * e->light * blk)); }
        }
        amb = mul(amb, .5f); int lx = (int)floorf(p.x + nn.x * .5f), ly = (int)floorf(p.y + nn.y * .5f), lz = (int)floorf(p.z + nn.z * .5f); uint8_t *lp = lbrick ? lit_(lx, ly, lz, 0) : 0; float bl = lp ? *lp / 15.f : 0; bl = bl * bl * .85f + bl * .18f;
        float face = nn.y > .5f ? 1 : nn.y < -.5f ? .7f : fabsf(nn.x) > .5f ? .86f : .93f; V e = add(add(mul(suncol, nl * sh * sunk), mul(amb, .72f)), mul(v(1.0f, .76f, .48f), bl * blk)); e = add(e, base);
        V out = light > .4f ? mul(c, .55f + .62f * light) : add(mul(had(c, e), face), mul(c, light > 0 ? .5f * light : 0)); float f = 1 - expf(-gone * fog); out = add(mul(out, 1 - f), mul(fogc, f));
        col = add(col, mul(had(tint, out), through * alpha)); through *= 1 - alpha; if (alpha >= .99f || through < .03f) return col;
        tint = had(tint, add(mul(v(1, 1, 1), .5f), mul(c, .5f))); o = add(p, mul(d, 1e-3f)); skip = h.p;
    }
    return col;
}
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); int hd[10]; if (!f || fread(hd, 4, 10, f) != 10) return 1;
    n = hd[0]; lowY = hd[1]; highY = hd[2]; NP = hd[3]; NB = hd[4]; NC = hd[5]; NR = hd[6]; NT = hd[7]; NL = hd[8]; NS = hd[9]; size_t N = (size_t)n * n;
    pal = malloc(sizeof(P) * NP); box = malloc(sizeof(B) * (NB + 1)); uint16_t *ext = malloc(2 * 8 * NS); int rock; int16_t *Hm = malloc(N * 2), *Bm = malloc(N * 2); uint16_t *Cm = malloc(N * 2); int32_t *at = malloc(4 * (NC + 1)), *runs = malloc(12 * (NR + 1));
    if (fread(pal, sizeof(P), NP, f) != NP || fread(box, sizeof(B), NB, f) != NB || fread(ext, 2, 8 * NS, f) != 8 * NS || fread(&rock, 4, 1, f) != 1 || fread(Hm, 2, N, f) != N || fread(Bm, 2, N, f) != N || fread(Cm, 2, N, f) != N || fread(at, 4, NC + 1, f) != NC + 1 || fread(runs, 12, NR, f) != NR) return 2;
    int (*ts)[3] = malloc(12 * (NT + 1)); uint16_t **tc = malloc(sizeof(void *) * (NT + 1));
    for (int i = 0; i < NT; i++) { if (fread(ts[i], 4, 3, f) != 3) return 3; size_t k = (size_t)ts[i][0] * ts[i][1] * ts[i][2]; tc[i] = malloc(k * 2); if (fread(tc[i], 2, k, f) != k) return 3; }
    int (*pl)[5] = malloc(20 * (NL + 1)); if (fread(pl, 20, NL, f) != NL) return 4; fclose(f);
    int half = n / 2, x0 = atoi(argv[3]) + half, z0 = atoi(argv[4]) + half, x1 = atoi(argv[5]) + half, z1 = atoi(argv[6]) + half; if (x0 < 0) x0 = 0; if (z0 < 0) z0 = 0; if (x1 > n) x1 = n; if (z1 > n) z1 = n; X0 = x0; Z0 = z0;
    bx = (x1 - x0 + 15) / 16; bz = (z1 - z0 + 15) / 16; by = (highY - lowY + 15) / 16; size_t bn = (size_t)bx * by * bz; brick = malloc(bn * 4); for (size_t i = 0; i < bn; i++) brick[i] = -1;
    /* the rock in whole bricks first */
    for (int k = 0; k < bz; k++) for (int i = 0; i < bx; i++) { int lo = 32767, hi = -32768; for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) { int xx = x0 + i * 16 + x, zz = z0 + k * 16 + z; if (xx >= n || zz >= n) { lo = -32768; continue; } size_t q = (size_t)zz * n + xx; if (Hm[q] < lo) lo = Hm[q]; if (Bm[q] > hi) hi = Bm[q]; }
        int a = (hi - lowY + 15) >> 4, b = (lo - 24 - lowY) >> 4; if (a < 0) a = 0; for (int y = a; y < b && y < by; y++) brick[BI(i, y, k)] = -2 - rock; }
    for (int z = z0; z < z1; z++) for (int x = x0; x < x1; x++) { size_t q = (size_t)z * n + x; int h = Hm[q]; if (h == -32768) continue; int b = Bm[q], g = h - 26; if (g < b) g = b; if (b > lowY) g = b;
        for (int y = g; y <= h; y++) put(x - x0, y - lowY, z - z0, rock); int c = Cm[q]; for (int r = at[c]; r < at[c + 1]; r++) for (int y = runs[r * 3]; y <= runs[r * 3 + 1]; y++) put(x - x0, h + y - lowY, z - z0, runs[r * 3 + 2]); }
    for (int i = 0; i < NL; i++) { int *p = pl[i], t = p[4] & 3, m = p[4] >> 2, w = ts[p[0]][0], h = ts[p[0]][1], d = ts[p[0]][2]; int W = t & 1 ? d : w, D = t & 1 ? w : d; if (p[1] + half + W <= x0 || p[1] + half >= x1 || p[3] + half + D <= z0 || p[3] + half >= z1) continue; uint16_t *c = tc[p[0]], *e = ext + p[4] * NS;
        for (int y = 0; y < h; y++) for (int z = 0; z < d; z++) for (int x = 0; x < w; x++) { int s = c[((size_t)y * d + z) * w + x]; if (!s) continue; int a = m ? w - 1 - x : x, b = z, X, Z; if (t == 0) { X = a; Z = b; } else if (t == 1) { X = d - 1 - b; Z = a; } else if (t == 2) { X = w - 1 - a; Z = d - 1 - b; } else { X = b; Z = w - 1 - a; }
            put(p[1] + half + X - x0, p[2] + y - lowY, p[3] + half + Z - z0, e[s - 1]); } }
    const char *mood = argv[2]; ambk = 1; sunk = 1; blk = 1; stars = 0; fog = 0; fogc = v(.7f, .78f, .88f);
    if (!strncmp(mood, "hell", 4)) { sun = norm(v(-.4f, .9f, .5f)); suncol = v(1.0f, .62f, .42f); sunk = .42f; zen = v(.17f, .07f, .06f); hor = v(.62f, .20f, .09f); base = v(.17f, .12f, .11f); blk = 1.5f; fog = .00042f; fogc = v(.46f, .16f, .09f); }
    else if (!strncmp(mood, "end", 3)) { sun = norm(v(-.5f, .85f, .45f)); suncol = v(.86f, .80f, 1.0f); sunk = .55f; zen = v(.07f, .05f, .12f); hor = v(.24f, .16f, .36f); base = v(.17f, .16f, .21f); blk = 1.4f; fog = .00030f; fogc = v(.15f, .10f, .24f); stars = 1; }
    else if (!strncmp(mood, "night", 5)) { sun = norm(v(.5f, .8f, .4f)); suncol = v(.50f, .60f, .95f); sunk = .34f; zen = v(.03f, .04f, .10f); hor = v(.20f, .14f, .26f); base = v(.09f, .09f, .14f); blk = 1.9f; fog = .00026f; fogc = v(.13f, .10f, .20f); stars = 1; }
    else { sun = norm(v(-.55f, .95f, .42f)); suncol = v(1.12f, 1.03f, .88f); zen = v(.36f, .58f, .92f); hor = v(.80f, .88f, .97f); base = v(.10f, .10f, .12f); fog = .00016f; }
    if (strchr(mood, '-')) fog *= .35f;
    if (!strchr(mood, '-')) {                                           /* the blocks' own light, spread */
        lbrick = malloc(bn * 4); for (size_t i = 0; i < bn; i++) lbrick[i] = -1; size_t qn = 0, qr = 1 << 22; uint64_t *Q = malloc(qr * 8);
        #define PUSH(a, b, c) { if (qn == qr) { qr = qr * 2; Q = realloc(Q, qr * 8); } Q[qn++] = (uint64_t)(a) << 40 | (uint64_t)(b) << 20 | (c); }
        for (size_t i = 0; i < bn; i++) if (brick[i] >= 0) { int X = i % bx * 16, Y = i / ((size_t)bx * bz) * 16, Z = i / bx % bz * 16; for (int k = 0; k < 4096; k++) { int s = pool[(size_t)brick[i] * 4096 + k]; if (s && pal[s].light > 0) { int x = X + (k & 15), y = Y + (k >> 8), z = Z + (k >> 4 & 15), open = 0;
            static const int o[6][3] = {{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}}; for (int e = 0; e < 6; e++) { int q = get(x + o[e][0], y + o[e][1], z + o[e][2]); if (!q || pal[q].alpha < .9f || pal[q].n) open = 1; } if (open) { *lit_(x, y, z, 1) = (int)(pal[s].light * 15 + .5f); PUSH(x, y, z) } } } }
        for (size_t i = 0; i < qn; i++) { int x = Q[i] >> 40, y = Q[i] >> 20 & 0xfffff, z = Q[i] & 0xfffff; int l = *lit_(x, y, z, 1); if (l < 3) continue; static const int o[6][3] = {{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
            for (int e = 0; e < 6; e++) { int a = x + o[e][0], b = y + o[e][1], c = z + o[e][2]; int s = get(a, b, c); if (s && pal[s].kind == 0 && pal[s].n == 0 && pal[s].alpha > .9f && pal[s].light == 0) continue; uint8_t *p = lit_(a, b, c, 1); if (p && *p < l - 1) { *p = l - 1; PUSH(a, b, c) } } }
        free(Q);
    }
    fprintf(stderr, "bricks %zu of %zu, light %zu\n", used, bn, lused);
    for (int a = 7; a + 10 < argc; a += 11) {
        float g[7]; for (int i = 0; i < 7; i++) g[i] = atof(argv[a + 1 + i]); int w = atoi(argv[a + 8]), h = atoi(argv[a + 9]), spp = atoi(argv[a + 10]); V off = v(half - X0, -lowY, half - Z0), eye = add(v(g[0], g[1], g[2]), off), to = add(v(g[3], g[4], g[5]), off);
        V fw = norm(sub(to, eye)), rt = norm(cross(fw, fabsf(fw.y) > .999f ? v(0, 0, -1) : v(0, 1, 0))), up = cross(rt, fw); float fov = tanf(g[6] * .00872665f); uint8_t *im = malloc(w * h * 3);
        #pragma omp parallel for schedule(dynamic, 4)
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { uint32_t s = hash(x, y, 7, 3) | 1; V c = v(0, 0, 0);
            for (int i = 0; i < spp; i++) { float px = ((x + rnd(&s)) / w * 2 - 1) * w / h, py = 1 - (y + rnd(&s)) / h * 2; V r = look(eye, norm(add(fw, add(mul(rt, px * fov), mul(up, py * fov)))), &s); c = add(c, v(fminf(r.x, 2), fminf(r.y, 2), fminf(r.z, 2))); }
            c = mul(c, 1.f / spp); float *q = &c.x; for (int i = 0; i < 3; i++) { float k = q[i]; k = k * (1 + k * .12f) / (1 + k * .32f) * 1.12f; im[(y * w + x) * 3 + i] = (uint8_t)(255 * fminf(1, fmaxf(0, powf(k, .92f)))); } }
        FILE *o = fopen(argv[a], "wb"); fprintf(o, "P6\n%d %d\n255\n", w, h); fwrite(im, 3, w * h, o); fclose(o); free(im);
    }
    return 0;
}
