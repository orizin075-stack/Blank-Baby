#version 150

// (r117) What is done to the whole picture. Op: 0 drawn into one point; 1 large dots; 2 light; 3 dark; 4 ink and paper; 5 rush; 6 one colour; 7 turned about; 8 as it is.
uniform sampler2D Sampler0;
uniform float Op, Amount, Clock;
uniform vec4 Tint, Eye;

in vec2 texCoord0;
in vec4 vertexColor;
out vec4 fragColor;

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec3 tex(vec2 p) { return texture(Sampler0, clamp(p, 0.001, 0.999)).rgb; }

void main() {
    vec2 p = texCoord0, q = (p - Eye.xy) * vec2(Eye.z, 1.0);
    vec3 c;
    if (Op < 0.5) {
        vec2 g = floor(q * 110.0 + 0.5) / 110.0; float r = length(g), k = Amount * Amount, R = 1.7 * (1.0 - k) + 0.0001, a = k * 5.0 * exp(-r * 2.2); g = mat2(cos(a), sin(a), -sin(a), cos(a)) * g * (1.0 / R) * mix(1.0, 1.7, clamp(1.0 - k * 1.2, 0.0, 1.0)); vec2 s = g / vec2(Eye.z, 1.0) + Eye.xy;
        vec2 e = abs(s - 0.5); float in_ = step(max(e.x, e.y), 0.5); c = Amount < 0.004 ? tex(p) : tex(s) * in_ * (1.0 + 2.5 * k * exp(-r * 5.0)); c += Tint.rgb * k * 0.9 * step(abs(max(e.x, e.y) - 0.5), 0.02 + 0.05 * k) * step(0.02, Amount);
    } else if (Op < 1.5) {
        float n = mix(Eye.w, 14.0, sqrt(clamp(Amount, 0.0, 1.0))); vec2 g = Amount < 0.01 ? p : (floor(vec2(p.x * Eye.z, p.y) * n) + 0.5) / n / vec2(Eye.z, 1.0); c = tex(g);
    } else if (Op < 2.5) {
        c = mix(tex(p), Tint.rgb, clamp(Amount, 0.0, 1.0));
    } else if (Op < 3.5) {
        c = tex(p) * (1.0 - clamp(Amount, 0.0, 1.0));
    } else if (Op < 4.5) {
        vec3 t = tex(p); float l = dot(t, vec3(0.3, 0.59, 0.11)); vec2 d = floor(gl_FragCoord.xy / Eye.w * 180.0); l += (h2(d) - 0.5) * 0.06; c = mix(t, Amount > 1.0 ? Tint.rgb * step(l, 0.42) : Tint.rgb * step(0.42, l), clamp(Amount > 1.0 ? Amount - 1.0 : Amount, 0.0, 1.0));
    } else if (Op < 5.5) {
        c = vec3(0.0); float w = 0.0; for (int i = 0; i < 12; i++) { float f = float(i) / 11.0; c += tex(Eye.xy + (p - Eye.xy) * (1.0 - Amount * f)) * (1.0 - f * 0.6); w += 1.0 - f * 0.6; } c /= w;
    } else if (Op < 6.5) {
        vec3 t = tex(p); float l = dot(t, vec3(0.3, 0.59, 0.11)); c = mix(t, l * Tint.rgb * 1.5, clamp(Amount, 0.0, 1.0));
    } else {
        vec3 t = tex(p); c = mix(t, 1.0 - t, clamp(Amount, 0.0, 1.0));
    }
    if (Op > 7.5) { fragColor = vec4(tex(p) * vertexColor.rgb, vertexColor.a); return; }
    fragColor = vec4(c, 1.0);
}
