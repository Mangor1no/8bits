shader_type canvas_item;
// Iris transition (camera-and-screen skill): black outside a circle round the hero, no new colours.
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform vec2 center = vec2(0.5);
uniform vec2 view = vec2(640.0, 360.0);                 // game pixels on the screen

void fragment() {
	vec2 size = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 p = floor(FRAGCOORD.xy / (size / view));
	vec2 c = center * view;
	float far = 0.0;
	far = max(far, distance(c, vec2(0.0)));
	far = max(far, distance(c, vec2(view.x, 0.0)));
	far = max(far, distance(c, vec2(0.0, view.y)));
	far = max(far, distance(c, view));
	float r = (1.0 - progress) * far;
	COLOR = vec4(0.0, 0.0, 0.0, distance(p + 0.5, c) > r ? 1.0 : 0.0);
}
