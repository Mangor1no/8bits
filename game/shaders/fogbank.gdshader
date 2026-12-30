shader_type canvas_item;
// Banks of fog that drift over a huge map in two layers: one picture without a seam, in its own three steps.
uniform sampler2D banks : repeat_enable, filter_nearest;
uniform vec4 colour : source_color = vec4(0.82, 0.86, 0.94, 1.0);
uniform vec2 corner = vec2(0.0);
uniform vec2 view = vec2(640.0, 360.0);
uniform float amount = 0.0;
void fragment() {
	vec2 at = floor(UV * view);
	float a = texture(banks, floor(at + corner * 0.9 + vec2(floor(TIME * 11.0), 0.0)) / 512.0).a * 0.8;
	float b = texture(banks, floor(at + corner * 1.15 + vec2(200.0 - floor(TIME * 7.0), 130.0)) / 512.0).a * 0.7;
	COLOR = vec4(colour.rgb, (1.0 - (1.0 - a) * (1.0 - b)) * amount);
}
