#version 330
// Des rectangles, unis ou decoupes dans une planche de sprites (voir sprites.py).
//
// Une case de la planche est lue telle quelle, sans lissage : un pixel dessine reste un carre net.

uniform sampler2D Atlas;

in vec2 v_uv;                // la place dans l'objet : lue pour que manimgl la trouve dans le programme
in vec2 v_texel;             // la place dans la planche ; negatif : un rectangle uni
in vec3 v_rgb;
in float v_opacity;

out vec4 frag_color;

void main(){
    if (v_opacity <= 0.0 || v_uv.x > 1e9) discard;
    if (v_texel.x < -0.5){
        frag_color = vec4(v_rgb, v_opacity);
        return;
    }
    ivec2 size = textureSize(Atlas, 0);
    vec4 read = texelFetch(Atlas, clamp(ivec2(floor(v_texel)), ivec2(0), size - 1), 0);
    if (read.a < 0.5) discard;
    frag_color = vec4(read.rgb, v_opacity);
}
