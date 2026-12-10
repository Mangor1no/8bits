shader_type canvas_item;
// Iris transition (camera-and-screen skill): black outside a circle round the hero, no new colours.
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform vec2 center = vec2(0.5);

void fragment() {
	vec2 size = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 p = floor(FRAGCOORD.xy / (size / vec2(360.0, 640.0)));     // game pixels
	vec2 c = center * vec2(360.0, 640.0);
	float far = 0.0;
	far = max(far, distance(c, vec2(0.0)));
	far = max(far, distance(c, vec2(360.0, 0.0)));
	far = max(far, distance(c, vec2(0.0, 640.0)));
	far = max(far, distance(c, vec2(360.0, 640.0)));
	float r = (1.0 - progress) * far;
	COLOR = vec4(0.0, 0.0, 0.0, distance(p + 0.5, c) > r ? 1.0 : 0.0);
}
