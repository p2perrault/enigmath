// Des rectangles, unis ou decoupes dans une planche de sprites (voir sprites.py).
// Jumeau de opengl/tiles, pour WebGPU.
//
// Une case de la planche est lue telle quelle, sans lissage : un pixel dessine reste un carre net.

#INSERT mobject_uniforms.wgsl
#INSERT frame_uniforms.wgsl
#INSERT read_data.wgsl
#INSERT project_point.wgsl
#INSERT clip_test.wgsl

// TEXTURES

struct Tile {
    @builtin(position) position: vec4f,
    @location(0) clip_distances: vec4f,
    @location(1) texel: vec2f,        // la place dans la planche ; negatif : un rectangle uni
    @location(2) rgb: vec3f,
    @location(3) opacity: f32,
}

@vertex
fn vs_main(@builtin(vertex_index) index: u32) -> Tile {
    var out: Tile;
    let projection = project_point(read_vec3(index, DATA_OFFSET_point));
    out.position = projection.position;
    out.clip_distances = projection.clip_distances;
    out.texel = read_vec2(index, DATA_OFFSET_texel);
    out.rgb = read_vec3(index, DATA_OFFSET_rgb);
    out.opacity = read_float(index, DATA_OFFSET_opacity);
    return out;
}

@fragment
fn fs_main(tile: Tile) -> @location(0) vec4f {
    clip_test(tile.clip_distances);
    let size = vec2i(textureDimensions(Atlas));
    let at = clamp(vec2i(floor(tile.texel)), vec2i(0), size - 1);
    let read = textureLoad(Atlas, at, 0);
    if (tile.opacity <= 0.0) { discard; }
    if (tile.texel.x < -0.5) { return vec4f(tile.rgb, tile.opacity); }
    if (read.a < 0.5) { discard; }
    return vec4f(read.rgb, tile.opacity);
}
