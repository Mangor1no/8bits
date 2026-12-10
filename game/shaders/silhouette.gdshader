shader_type canvas_item;
render_mode blend_mul;
// A character's shadow as its own silhouette, multiplied onto the ground (sprite-shadows): the shade where the
// frame is opaque, white (no change under multiply) elsewhere. One flat colour, so shearing it adds none.
uniform vec4 shade : source_color = vec4(0.565, 0.533, 0.690, 1.0);

void fragment() {
	COLOR = texture(TEXTURE, UV).a > 0.5 ? shade : vec4(1.0);
}
