shader_type canvas_item;
render_mode blend_mul;
// The shadows of all that stands on a huge map, baked as one picture in three tones: a multiply (sprite-shadows), so strong. The closer to `shade`, the darker: most
// right at the foot of things, less further out, least under what is thin (the picture lets light through there).
uniform vec4 shade : source_color = vec4(0.549, 0.525, 0.682, 1.0);
uniform float strength = 1.0;
void fragment() {
	float a = texture(TEXTURE, UV).a * strength;
	COLOR = vec4(mix(vec3(1.0), shade.rgb, a), 1.0);
}
