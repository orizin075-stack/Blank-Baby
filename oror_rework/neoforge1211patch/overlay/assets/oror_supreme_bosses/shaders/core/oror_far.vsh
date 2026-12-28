#version 150

// (r118) A city from afar: the depth is reckoned here, for the game's own lens ends long before the city does.
in vec3 Position;
in vec4 Color;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec4 Haze;
uniform float Clock;

out vec3 shade;

void main() {
    vec4 p = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * p;
    gl_Position.z = gl_Position.w - 8.0;
    float q = fract(sin(float((gl_VertexID / 4) % 4093) * 12.9898) * 43758.5453);
    float lit = smoothstep(0.25, 0.8, Color.a);
    float blink = 1.0 + lit * (0.14 * sin(Clock * (0.6 + 2.4 * q) + q * 40.0) + (q > 0.965 ? 0.45 * sign(sin(Clock * 3.0 + q * 900.0)) : 0.0));
    float far = 1.0 - exp(-max(0.0, length(p.xyz) - 150.0) * Haze.a);
    shade = mix(Color.rgb * blink, Haze.rgb, far * (1.0 - 0.5 * lit));
}
