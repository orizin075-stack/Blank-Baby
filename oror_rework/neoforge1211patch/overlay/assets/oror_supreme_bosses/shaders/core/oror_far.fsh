#version 150

in vec3 shade;

out vec4 fragColor;

void main() {
    fragColor = vec4(shade, 1.0);
}
