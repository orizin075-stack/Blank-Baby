/* (r113) Pictures of the structures the test server built (ci/WorldShot): a small ray tracer over the blocks.
 * gcc -O3 -march=native -fopenmp render.c -o render -lm ; render scene.raw out.ppm W H ex ey ez tx ty tz fov ortho spp */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float x, y, z; } V;
static V v(float x, float y, float z) { V r = {x, y, z}; return r; }
static V add(V a, V b) { return v(a.x + b.x, a.y + b.y, a.z + b.z); }
static V sub(V a, V b) { return v(a.x - b.x, a.y - b.y, a.z - b.z); }
static V mul(V a, float k) { return v(a.x * k, a.y * k, a.z * k); }
static V had(V a, V b) { return v(a.x * b.x, a.y * b.y, a.z * b.z); }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return v(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static V norm(V a) { return mul(a, 1 / sqrtf(dot(a, a))); }
typedef struct { float top[3], side[3], light, alpha; int32_t kind, n, at; } P;
typedef struct { float b[6], c[3]; } B;            /* boxes: shapes (0..1), then people (world) */
static int W, H, D, NP, NB, NE;
static P *pal; static B *box, *ent; static uint16_t *cell, *who; static uint8_t *lit;
#define AT(x, y, z) (((size_t)(y) * D + (z)) * W + (x))
static uint32_t hash(int x, int y, int z, int k) {
    uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + k * 1274126177u;
    h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16);
}
static float rnd(uint32_t *s) { *s ^= *s << 13; *s ^= *s >> 17; *s ^= *s << 5; return (*s & 0xffffff) / 16777216.f; }
typedef struct { float t; V n; int p, x, y, z, e; } Hit;
static int hitbox(const float *b, V o, V d, float *t, V *n) {
    float t0 = -1e30f, t1 = 1e30f; int ax = 0; const float *op = &o.x, *dp = &d.x;
    for (int i = 0; i < 3; i++) {
        if (fabsf(dp[i]) < 1e-9f) { if (op[i] < b[i] || op[i] > b[i + 3]) return 0; continue; }
        float a = (b[i] - op[i]) / dp[i], c = (b[i + 3] - op[i]) / dp[i];
        if (a > c) { float q = a; a = c; c = q; }
        if (a > t0) { t0 = a; ax = i; }
        if (c < t1) t1 = c;
    }
    if (t0 > t1 || t0 < 1e-4f) return 0;
    *t = t0; *n = v(0, 0, 0); (&n->x)[ax] = dp[ax] > 0 ? -1 : 1; return 1;
}
/* next hit; skip = palette index whose inside we are in (water, glass) */
static int trace(V o, V d, float max, int skip, Hit *h) {
    float lo[3] = {0, 0, 0}, hi[3] = {W, H, D}, t = 0, te = max; float *op = &o.x, *dp = &d.x; int ax = 1;
    for (int i = 0; i < 3; i++) {
        if (fabsf(dp[i]) < 1e-9f) { if (op[i] < lo[i] || op[i] >= hi[i]) return 0; continue; }
        float a = (lo[i] - op[i]) / dp[i], b = (hi[i] - op[i]) / dp[i]; if (a > b) { float q = a; a = b; b = q; }
        if (a > t) { t = a; ax = i; } if (b < te) te = b;
    }
    if (t >= te) return 0;
    V s = add(o, mul(d, t + 1e-4f)); int c[3] = {(int)floorf(s.x), (int)floorf(s.y), (int)floorf(s.z)}, st[3]; float nx[3], dl[3];
    int m[3] = {W, H, D};
    for (int i = 0; i < 3; i++) {
        if (c[i] < 0) c[i] = 0; if (c[i] >= m[i]) c[i] = m[i] - 1;
        st[i] = dp[i] > 0 ? 1 : -1; dl[i] = fabsf(dp[i]) < 1e-9f ? 1e30f : fabsf(1 / dp[i]);
        nx[i] = fabsf(dp[i]) < 1e-9f ? 1e30f : ((dp[i] > 0 ? c[i] + 1 : c[i]) - op[i]) / dp[i];
    }
    int first = t == 0;
    while (t < te) {
        size_t k = AT(c[0], c[1], c[2]); int p = cell[k]; float bt = 1e30f; V bn = v(0, 1, 0); int be = -1;
        if (p && p != skip) {
            P *q = &pal[p];
            if (q->kind == 2) {
                V l = sub(o, v(c[0], c[1], c[2]));
                if (q->n && box[q->at].b[4] < 0.2f) { float tt; V nn; if (hitbox(box[q->at].b, l, d, &tt, &nn)) { bt = tt; bn = nn; } }
                else if (q->light > 0 && q->n) { for (int i = 0; i < q->n; i++) { float tt; V nn; if (hitbox(box[q->at + i].b, l, d, &tt, &nn) && tt < bt) { bt = tt; bn = nn; } } }
                else for (int s2 = 0; s2 < 2; s2++) {
                    V pn = s2 ? v(.7071f, 0, .7071f) : v(.7071f, 0, -.7071f); float dn = dot(pn, d); if (fabsf(dn) < 1e-5f) continue;
                    float tt = ((s2 ? .7071f : 0) - dot(pn, l)) / dn; if (tt < 1e-3f || tt >= bt) continue;
                    V a = add(l, mul(d, tt)); if (a.x < 0 || a.x > 1 || a.y < 0 || a.y > .95f || a.z < 0 || a.z > 1) continue;
                    if ((hash((int)(a.x * 16), (int)(a.y * 5), p, s2) & 255) > 120 - (int)(a.y * 40)) continue;
                    bt = tt; bn = v(0, 1, 0);
                }
            } else if (q->n == 0) {
                if (!first) { bt = t; (&bn.x)[0] = 0; bn = v(0, 0, 0); (&bn.x)[ax] = -st[ax]; }
                else if (max > 1e5f) { bt = 1e30f; }
                else bt = t;
            } else {
                V l = sub(o, v(c[0], c[1], c[2]));
                for (int i = 0; i < q->n; i++) { float tt; V nn; if (hitbox(box[q->at + i].b, l, d, &tt, &nn) && tt < bt) { bt = tt; bn = nn; } }
            }
        }
        for (int e = who[k]; e; e = 0)
            for (int i = 0; i < 3; i++) { float tt; V nn; if (hitbox(ent[(e - 1) * 3 + i].b, o, d, &tt, &nn) && tt < bt) { bt = tt; bn = nn; be = (e - 1) * 3 + i; } }
        if (bt < te) { h->t = bt; h->n = bn; h->p = p; h->x = c[0]; h->y = c[1]; h->z = c[2]; h->e = be; return 1; }
        if (skip && p != skip) skip = 0;
        first = 0;
        ax = nx[0] < nx[1] ? (nx[0] < nx[2] ? 0 : 2) : (nx[1] < nx[2] ? 1 : 2);
        t = nx[ax]; c[ax] += st[ax]; nx[ax] += dl[ax];
        if (c[ax] < 0 || c[ax] >= m[ax]) return 0;
    }
    return 0;
}
static V sun; static V skyup;
static V sky(V d) { float k = fmaxf(0, d.y); return add(mul(v(.80f, .88f, .97f), 1 - sqrtf(k)), mul(v(.36f, .58f, .92f), sqrtf(k))); }
static float shade(V o, V d) { float k = 1; int skip = 0; for (int i = 0; i < 6; i++) { Hit h; if (!trace(o, d, 400, skip, &h)) return k; if (h.e >= 0) return 0; P *q = &pal[h.p];
        if (q->alpha >= .99f) return 0; k *= 1 - q->alpha; o = add(o, mul(d, h.t + 1e-3f)); skip = h.p; } return k; }
static V look(V o, V d, uint32_t *s) {
    V col = v(0, 0, 0); float through = 1; V tint = v(1, 1, 1); int skip = 0;
    for (int b = 0; b < 10; b++) {
        Hit h;
        if (!trace(o, d, 1e6f, skip, &h)) return add(col, mul(had(tint, sky(d)), through));
        V p = add(o, mul(d, h.t)), n = h.n; P *q = &pal[h.p]; V c; float light = 0, alpha = 1;
        if (h.e >= 0) c = v(ent[h.e].c[0], ent[h.e].c[1], ent[h.e].c[2]);
        else {
            float *t = n.y > .5f ? q->top : q->side; c = v(t[0], t[1], t[2]); light = q->light; alpha = q->alpha;
            int fx = (int)floorf(p.x * 8 - n.x * .01f), fy = (int)floorf(p.y * 8 - n.y * .01f), fz = (int)floorf(p.z * 8 - n.z * .01f);
            float j = 1 + ((hash(h.x, h.y, h.z, 1) & 255) / 255.f - .5f) * .10f + ((hash(fx, fy, fz, 2) & 255) / 255.f - .5f) * .12f;
            /* the block's edge, faintly */
            float u = n.x != 0 ? p.z : p.x, w = n.y != 0 ? p.z : p.y; u -= floorf(u); w -= floorf(w);
            if (q->kind == 0 && (u < .05f || w < .05f)) j *= .93f;
            c = mul(c, j);
        }
        V q0 = add(p, mul(n, 2e-3f));
        float nl = fmaxf(0, dot(n, sun)); V sd = norm(add(sun, mul(v(rnd(s) - .5f, rnd(s) - .5f, rnd(s) - .5f), .03f)));
        float sh = nl > 0 && alpha > .3f ? shade(q0, sd) : 0;
        /* the sky's light: three rays over the half sphere */
        V amb = v(0, 0, 0);
        for (int i = 0; i < 3; i++) {
            float a = 6.2831853f * rnd(s), r = sqrtf(rnd(s)); V tx = fabsf(n.y) > .5f ? v(1, 0, 0) : v(0, 1, 0), ty = cross(n, tx);
            V r1 = norm(add(add(mul(tx, r * cosf(a)), mul(ty, r * sinf(a))), mul(n, sqrtf(1 - r * r) + 1e-3f))); Hit g;
            if (!trace(q0, r1, 40, 0, &g)) amb = add(amb, sky(v(r1.x, fabsf(r1.y) + .15f, r1.z)));
            else amb = add(amb, mul(v(.5f, .48f, .45f), .30f * fminf(1, g.t / 12)));
        }
        amb = mul(amb, 1 / 3.f);
        int lx = (int)floorf(p.x + n.x * .5f), ly = (int)floorf(p.y + n.y * .5f), lz = (int)floorf(p.z + n.z * .5f); float bl = 0;
        if (lx >= 0 && ly >= 0 && lz >= 0 && lx < W && ly < H && lz < D) bl = lit[AT(lx, ly, lz)] / 15.f;
        bl = bl * bl * .85f + bl * .18f;
        float face = n.y > .5f ? 1 : n.y < -.5f ? .7f : fabsf(n.x) > .5f ? .86f : .93f;
        V e = add(add(mul(v(1.12f, 1.03f, .88f), nl * sh), mul(amb, .72f)), mul(v(1.0f, .78f, .50f), bl));
        e = add(e, v(.10f, .10f, .12f));
        V out = add(mul(had(c, e), face), mul(c, light > 0 ? .35f + .75f * light : 0));
        col = add(col, mul(had(tint, out), through * alpha)); through *= 1 - alpha;
        if (alpha >= .99f || through < .03f) return col;
        tint = had(tint, add(mul(v(1, 1, 1), .5f), mul(c, .5f)));
        o = add(p, mul(d, 1e-3f)); skip = h.p;
    }
    return col;
}
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); int hd[6]; if (!f || fread(hd, 4, 6, f) != 6) return 1;
    W = hd[0]; H = hd[1]; D = hd[2]; NP = hd[3]; NB = hd[4]; NE = hd[5]; size_t N = (size_t)W * H * D;
    pal = malloc(sizeof(P) * NP); box = malloc(sizeof(B) * (NB + 1)); ent = malloc(sizeof(B) * (NE * 3 + 1)); cell = malloc(N * 2); who = calloc(N, 2); lit = calloc(N, 1);
    if (fread(pal, sizeof(P), NP, f) != NP || fread(box, sizeof(B), NB, f) != NB || fread(ent, sizeof(B), NE * 3, f) != NE * 3 || fread(cell, 2, N, f) != N) return 2;
    fclose(f);
    for (int e = 0; e < NE; e++) for (int i = 0; i < 3; i++) { float *b = ent[e * 3 + i].b;
        for (int y = fmaxf(0, b[1]); y <= b[4] && y < H; y++) for (int z = fmaxf(0, b[2]); z <= b[5] && z < D; z++) for (int x = fmaxf(0, b[0]); x <= b[3] && x < W; x++) if (!who[AT(x, y, z)]) who[AT(x, y, z)] = e + 1; }
    /* the blocks' own light, spread */
    for (size_t i = 0; i < N; i++) lit[i] = (uint8_t)(pal[cell[i]].light * 15 + .5f);
    for (int l = 15; l > 1; l--) for (int y = 0; y < H; y++) for (int z = 0; z < D; z++) for (int x = 0; x < W; x++) { if (lit[AT(x, y, z)] != l) continue;
        int o[6][3] = {{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}}; for (int k = 0; k < 6; k++) { int a = x + o[k][0], b = y + o[k][1], c = z + o[k][2];
            if (a < 0 || b < 0 || c < 0 || a >= W || b >= H || c >= D) continue; P *q = &pal[cell[AT(a, b, c)]]; if (cell[AT(a, b, c)] && q->kind == 0 && q->n == 0 && q->alpha > .9f && q->light == 0) continue;
            if (lit[AT(a, b, c)] < l - 1) lit[AT(a, b, c)] = l - 1; } }
    int w = atoi(argv[3]), h = atoi(argv[4]); float a[8]; for (int i = 0; i < 8; i++) a[i] = atof(argv[5 + i]); int spp = atoi(argv[13]);
    V eye = v(a[0], a[1], a[2]), fw = norm(sub(v(a[3], a[4], a[5]), eye)), rt = norm(cross(fw, fabsf(fw.y) > .999f ? v(0, 0, -1) : v(0, 1, 0))), up = cross(rt, fw);
    float fov = tanf(a[6] * .00872665f), ort = a[7]; sun = norm(v(-.55f, .95f, .42f)); uint8_t *im = malloc(w * h * 3);
    #pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { uint32_t s = hash(x, y, 7, 3) | 1; V c = v(0, 0, 0);
        for (int i = 0; i < spp; i++) { float px = ((x + rnd(&s)) / w * 2 - 1) * w / h, py = 1 - (y + rnd(&s)) / h * 2; V o = eye, d;
            if (ort > 0) { o = add(eye, add(mul(rt, px * ort), mul(up, py * ort))); d = fw; } else d = norm(add(fw, add(mul(rt, px * fov), mul(up, py * fov))));
            V r = look(o, d, &s); c = add(c, v(fminf(r.x, 2), fminf(r.y, 2), fminf(r.z, 2))); }
        c = mul(c, 1.f / spp); float *q = &c.x; for (int i = 0; i < 3; i++) { float k = q[i]; k = k * (1 + k * .12f) / (1 + k * .32f) * 1.12f; im[(y * w + x) * 3 + i] = (uint8_t)(255 * fminf(1, fmaxf(0, powf(k, .92f)))); } }
    f = fopen(argv[2], "wb"); fprintf(f, "P6\n%d %d\n255\n", w, h); fwrite(im, 3, w * h, f); fclose(f); return 0;
}
