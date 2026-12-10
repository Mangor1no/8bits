shader_type canvas_item;
// Hit flash (combat-hit-feel): mix toward a flat colour, keeping alpha. Pure white on a hit;
// the hero's i-frames tint red but keep the outline (luminance <= 60/255) dark.
// COLOR already holds texture x modulate here: don't sample and multiply again.
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 tint = vec3(1.0);
uniform bool keep_outline = false;

void fragment() {
	float lum = dot(COLOR.rgb, vec3(0.3, 0.59, 0.11));
	float k = (keep_outline && lum <= 60.0 / 255.0) ? 0.0 : amount;
	COLOR.rgb = mix(COLOR.rgb, tint, k);
}
