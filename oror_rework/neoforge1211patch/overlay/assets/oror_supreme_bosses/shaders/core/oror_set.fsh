#version 150
uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform float Cut;
in float far;
in vec4 vertexColor;
in vec2 texCoord0;
out vec4 fragColor;
void main() {
    vec4 c = texture(Sampler0, texCoord0) * vertexColor * ColorModulator;
    if (c.a < Cut) discard;
    float k = far <= FogStart ? 0.0 : far < FogEnd ? smoothstep(FogStart, FogEnd, far) : 1.0;
    fragColor = vec4(mix(c.rgb, FogColor.rgb, k * FogColor.a), c.a);
}
