#version 150

// (r117) Light in dots: everything is reckoned at the middle of a dot as large as a block's own pixels, in four steps of one colour, the steps laced together as a pixel artist would. Kind: see movie/client/stage/Film.KINDS.
uniform vec4 ColorModulator;
uniform float Kind, Life, Clock, Seed;
uniform vec2 Dots;
uniform vec4 Other;

in vec2 texCoord0;
in vec4 vertexColor;
out vec4 fragColor;

const float PI = 3.14159265;
float h1(float n) { return fract(sin(n * 127.1 + Seed * 3.7) * 43758.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7)) + Seed) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + 1.0), f.x), f.y); }
float win(float a, float b, float x) { float t = clamp((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
float bayer(vec2 d) { ivec2 q = ivec2(mod(d, 4.0)); int m = q.x + q.y * 4; float v = m == 0 ? 0.0 : m == 1 ? 8.0 : m == 2 ? 2.0 : m == 3 ? 10.0 : m == 4 ? 12.0 : m == 5 ? 4.0 : m == 6 ? 14.0 : m == 7 ? 6.0 : m == 8 ? 3.0 : m == 9 ? 11.0 : m == 10 ? 1.0 : m == 11 ? 9.0 : m == 12 ? 15.0 : m == 13 ? 7.0 : m == 14 ? 13.0 : 5.0; return (v + 0.5) / 16.0; }

// a small sign of three by five dots or so
float sign_(vec2 q, float n) { q = floor(q * vec2(5.0, 7.0)); if (q.x < 0.0 || q.y < 0.0 || q.x > 4.0 || q.y > 6.0) return 0.0; float s = q.x > 2.0 ? 4.0 - q.x : q.x; return step(0.42, h2(vec2(s + n * 7.0, q.y + n * 3.0))); }

void main() {
    vec2 cell = floor(texCoord0 * Dots), uv = (cell + 0.5) / Dots, p = uv * 2.0 - 1.0;
    float u = clamp(Life, 0.0, 1.0), v = 0.0, r = length(p), a = atan(p.y, p.x), k = Kind + 0.5;
    if (k < 1.0) {                                      // the mark a blade leaves: thick in the middle, thin at both ends; its head runs before, its tail follows
        float s = (a + 0.5 * PI) / PI, head = min(1.0, u * 3.2), tail = win(0.30, 1.0, u), in_ = step(0.0, s) * step(s, head) * step(tail, s + 0.02), w = 0.20 * sin(clamp(s, 0.0, 1.0) * PI) * (1.0 - 0.5 * tail);
        float d = (0.94 - r) / max(w, 0.001); v = in_ * step(0.0, d) * step(d, 1.0) * (1.25 - d * 0.95) * (0.70 + 0.5 * n2(vec2(s * 5.0, r * 34.0))) * (1.0 - tail * 0.6); v += in_ * step(abs(r - 0.94), 0.022) * 0.7;
    } else if (k < 2.0) {                               // a wave along the ground
        float R = 0.06 + 0.90 * (1.0 - pow(1.0 - u, 2.4)), w = 0.20 * (1.0 - u) + 0.03, e = (R - r) / w, j = 0.35 * (h1(floor(a * 13.0)) - 0.5); e += j; v = step(0.0, e) * step(e, 1.0) * pow(1.0 - clamp(e, 0.0, 1.0), 1.3) * (1.35 - u * 1.25); v += step(abs(e), 0.10) * (1.0 - u) * 0.6;
    } else if (k < 3.0) {                               // a pillar of light
        float x = abs(p.x), f = 0.75 + 0.35 * n2(vec2(cell.x * 0.7, uv.y * 5.0 - Clock * 6.0)), o = win(0.0, 0.10, u) * win(1.0, 0.72, u); v = (step(x, 0.16 * o + 0.02) * 1.3 + step(x, 0.42 * o) * 0.55 * f + step(x, 0.95 * o) * 0.26 * f) * o;
    } else if (k < 4.0) {                               // a star with four points
        vec2 q = abs(p); float s = sin(u * PI); v = step(q.x * q.y * 90.0 + max(q.x, q.y) * 0.9, 0.92 * s) * 0.8 + step(q.x + q.y, 0.18 * s) + step(min(q.x, q.y), 1.0 / Dots.x + 0.001) * step(max(q.x, q.y), 0.98 * s) * 0.9;
    } else if (k < 5.0) {                               // a circle with signs on it
        float op = win(0.0, 0.35, u), g = 0.0, R = 0.93; g = max(g, step(abs(r - R), 0.020)); g = max(g, step(abs(r - 0.70), 0.013)); g = max(g, step(abs(r - 0.36), 0.013)); g *= step(fract(a / (2.0 * PI) + 0.25), op);
        float n = 20.0, t = a / (2.0 * PI) * n + Clock * 0.35, id = floor(t); g = max(g, sign_(vec2(fract(t) * 1.25 - 0.12, (r - 0.745) / 0.135), id) * step(h1(id), op * 1.05)); for (int i = 0; i < 2; i++) { float b = float(i) * PI * 0.25 + Clock * 0.12; vec2 q = abs(mat2(cos(b), sin(b), -sin(b), cos(b)) * p); g = max(g, step(abs(max(q.x, q.y) - 0.49), 0.013) * step(0.3, op)); } v = g * (0.75 + 0.35 * n2(p * 6.0 + Clock)) * win(1.0, 0.85, u);
    } else if (k < 6.0) {                               // a glow in square steps, as a lantern's
        float s = max(abs(p.x), abs(p.y)); s = mix(s, r, 0.45); v = pow(max(0.0, 1.0 - s), 1.7) * 1.25;
    } else if (k < 7.0) {                               // rays out of the middle
        float n = floor((a / (2.0 * PI) + 0.5) * 46.0), l = h1(n), o = win(0.0, 0.2, u); v = step(0.45, l) * step(r, o * (0.5 + 0.5 * h1(n + 9.0))) * step(0.08, r) * (1.0 - r) * (0.6 + 0.9 * h1(n + 4.0 + floor(Clock * 9.0))) * win(1.0, 0.6, u) * 1.2;
    } else if (k < 8.0) {                               // a crack that runs
        float y = 0.0; for (int i = 0; i < 3; i++) y += (n2(vec2(uv.x * 6.0 * pow(2.0, float(i)), float(i) * 5.0)) - 0.5) * 0.9 / pow(2.0, float(i)); float d = abs(p.y - y), h = win(0.0, 0.35, u); v = step(uv.x, h) * (step(d, 0.055) * 1.35 + step(d, 0.16) * 0.55 + step(d, 0.34) * 0.22) * win(1.0, 0.7, u);
    } else if (k < 9.0) {                               // what a gate is filled with
        float t = n2(p * 3.0 + vec2(sin(a * 2.0 + r * 5.0 - Clock * 1.3), Clock * 0.5)); v = step(r, 0.99) * (0.30 + 0.95 * t * t + 0.5 * step(0.90, r));
    } else if (k < 10.0) {                              // one line, all at once
        float h = win(0.0, 0.10, u), o = win(1.0, 0.35, u); v = step(uv.x, h) * (step(abs(p.y), 0.16 * o + 0.5 / Dots.y) * 1.5 + step(abs(p.y), 0.75 * o) * 0.42);
    } else if (k < 11.0) {                              // dust that rolls away
        float R = 0.25 + 0.72 * (1.0 - pow(1.0 - u, 2.0)), e = n2(vec2(a * 3.0, r * 5.0 - u * 6.0)); v = step(abs(r - R) + e * 0.45, 0.36) * (1.0 - u) * 0.9;
    } else {                                            // a leaf, a feather, a petal
        vec2 q = vec2(p.x + p.y, p.x - p.y) * 0.707; v = step(length(q * vec2(0.92, 2.1)), 0.88) * (0.75 + 0.4 * step(q.y, 0.0) - 0.35 * step(abs(q.y), 0.05));
    }
    float b = (bayer(cell) - 0.5) * 0.22, s = floor(clamp(v + b * step(0.04, v), 0.0, 1.4) * 4.0) / 4.0;
    if (s <= 0.0) discard;
    vec3 t = vertexColor.rgb, c = s < 0.30 ? t * 0.62 : s < 0.55 ? t : s < 0.80 ? mix(t, Other.rgb, 0.5) : Other.rgb;
    fragColor = vec4(c, clamp(0.35 + s * 0.8, 0.0, 1.0) * Other.a * vertexColor.a) * ColorModulator;
}
