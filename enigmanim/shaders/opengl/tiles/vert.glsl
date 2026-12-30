#version 330

in vec3 point;
in vec2 uv;
in vec2 texel;
in vec3 rgb;
in float opacity;

out vec2 v_uv;
out vec2 v_texel;
out vec3 v_rgb;
out float v_opacity;

#INSERT emit_gl_Position.glsl

void main(){
    v_uv = uv;
    v_texel = texel;
    v_rgb = rgb;
    v_opacity = opacity;
    emit_gl_Position(point);
}
