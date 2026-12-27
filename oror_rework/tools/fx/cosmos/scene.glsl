// (r117, the user: "ムービーはオリジナルで") What the films' own scenes have in common. Each is one movement without a cut; u: how far it is (0..1), p: the picture's plane, y from -1 to 1. Nothing is a picture, all is reckoned.
uniform float Kind;
uniform float Clock;
uniform float Age;
uniform float Seed;
uniform vec4 Tint;
uniform vec4 Other;
uniform vec2 Lens;       // x is not used here; the picture's width to its height

in vec2 vUv;

out vec4 fragColor;

#define C0 Tint.rgb
#define C1 Other.rgb
const float PI = 3.14159265;

float h1(float n) { return fract(sin(n * 127.1 + 1.7) * 43758.5453); }
float h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 h22(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
const mat2 TW = mat2(0.80, 0.60, -0.60, 0.80);
float fb(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 6; i++) { s += a * n2(p); p = TW * p * 2.03 + 3.1; a *= 0.5; } return s * 1.016; }
float fb3(vec2 p) { return (0.5 * n2(p) + 0.25 * n2(TW * p * 2.03 + 3.1) + 0.125 * n2(p * 4.1 + 9.0)) * 1.143; }
mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
float win(float a, float b, float x) { return smoothstep(a, b, x); }
float gl(float d, float w) { return w * w / (d * d + w * w); }
float ex(float d, float w) { return exp(-d * d / (w * w)); }
float seg(vec2 p, vec2 a, vec2 b) { vec2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0.0, 1.0)); }
float box(vec2 p, vec2 b) { vec2 q = abs(p) - b; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0); }
float cover(float d, float w) { return smoothstep(w, -w, d); }
// small stars in the plane
float dots(vec2 p, float s, float rare) { vec2 q = p * s, i = floor(q), h = h22(i + s); float r = length(fract(q) - 0.2 - 0.6 * h); return step(rare, h2(i + 7.0)) * (ex(r, 0.07) + 0.15 * ex(r, 0.25)) * (0.35 + 0.9 * h.x) * (0.7 + 0.3 * sin(Clock * (1.0 + 2.0 * h.y) + h.x * 40.0)); }
float sky(vec2 p) { return dots(p, 9.0, 0.75) + 0.7 * dots(p + 3.0, 19.0, 0.72) + 0.45 * dots(p + 7.0, 37.0, 0.70); }
// a range of hills: how high it stands at x
float hill(float x, float s, float rough) { return fb(vec2(x * rough + s * 17.0, s)); }
// a letter nobody can read
float rune(vec2 p, float n) {
    vec2 g = abs(p);
    if (g.x > 0.5 || g.y > 0.5) return 0.0;
    float l = 9.0;
    vec2 a = vec2(-0.26, -0.36), b = vec2(0.26, -0.36), c = vec2(-0.26, 0.0), d = vec2(0.26, 0.0), e = vec2(-0.26, 0.36), f = vec2(0.26, 0.36);
    if (h2(vec2(n, 1.0)) > 0.4) l = min(l, seg(p, a, c));
    if (h2(vec2(n, 2.0)) > 0.5) l = min(l, seg(p, b, d));
    if (h2(vec2(n, 3.0)) > 0.4) l = min(l, seg(p, c, f));
    if (h2(vec2(n, 4.0)) > 0.5) l = min(l, seg(p, e, d));
    if (h2(vec2(n, 5.0)) > 0.4) l = min(l, seg(p, vec2(0.0, -0.36), vec2(0.0, 0.36)));
    if (h2(vec2(n, 6.0)) > 0.6) l = min(l, seg(p, a, b));
    return ex(l, 0.06);
}
vec4 done(vec3 c) {
    c *= Tint.a * 1.32;
    c = c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14);
    c = max(mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, 1.22), 0.0);
    c += (h2(gl_FragCoord.xy + fract(Clock) * 61.0) - 0.5) / 160.0;
    return vec4(max(c, 0.0), 1.0);
}
