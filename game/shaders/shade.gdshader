shader_type canvas_item;
render_mode blend_mul;
// The shadows of all that stands on a huge map, baked as one shape: a multiply (sprite-shadows), so strong.
uniform vec4 shade : source_color = vec4(0.565, 0.533, 0.690, 1.0);
uniform float strength = 1.0;
void fragment() {
	float a = step(0.5, texture(TEXTURE, UV).a) * strength;
	COLOR = vec4(mix(vec3(1.0), shade.rgb, a), 1.0);
}
