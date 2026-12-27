#version 150
// (r117) The films' blocks and the gods' signs. The game's own block shader reckons the haze from a block's place in its chunk; these lie anywhere, turned and of any size: from the eye, then.
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out float far;
out vec4 vertexColor;
out vec2 texCoord0;
void main() {
    vec4 q = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * q;
    far = length(q.xyz);
    vertexColor = Color;
    texCoord0 = UV0;
}
