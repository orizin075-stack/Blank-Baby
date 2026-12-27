#version 150

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;

out vec4 vTint;
out vec2 vUv;
out vec4 vLife;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    vTint = Color;
    vUv = UV0;
    // UV1: how far through its life it is (of 1000), its seed; UV2: which shape it is, its strength (of 100)
    vLife = vec4(float(UV1.x) / 1000.0, float(UV1.y), float(UV2.x), float(UV2.y) / 100.0);
}
