#version 150

// (r117) An opening through which another place is seen (its picture was drawn with the same eye, so it is looked up where the dot stands on the screen); two places may be turned into one another, dot by dot from the rim.
uniform sampler2D Sampler0, Sampler1;
uniform vec2 Size;
uniform float Life, Mix;
uniform vec4 Edge;

in vec2 texCoord0;
in vec4 vertexColor;
out vec4 fragColor;

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void main() {
    vec2 at = gl_FragCoord.xy / Size, d = floor(gl_FragCoord.xy / Size.y * 90.0);
    float turn = Mix * 1.25 - (1.0 - texCoord0.x) * 0.15 - h2(d) * 0.10;
    vec3 a = texture(Sampler0, at).rgb, b = texture(Sampler1, at).rgb, c = turn > 0.5 ? b : a;
    c += Edge.rgb * (step(abs(turn - 0.5), 0.05) * step(0.01, Mix) * step(Mix, 0.99) * 0.9 + step(0.965, texCoord0.x) * 0.8);
    fragColor = vec4(c, 1.0);
}
