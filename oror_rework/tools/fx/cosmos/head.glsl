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
