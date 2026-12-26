shader_type canvas_item;
// The dithered screen transition (camera-and-screen): 2 x 2 game-pixel blocks go black when progress passes
// their 8 x 8 Bayer threshold. Only black and the art's own colours ever show.
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform vec2 view = vec2(640.0, 360.0);                 // game pixels on the screen

void fragment() {
	int b[64] = int[](0, 32, 8, 40, 2, 34, 10, 42, 48, 16, 56, 24, 50, 18, 58, 26, 12, 44, 4, 36, 14, 46, 6, 38,
		60, 28, 52, 20, 62, 30, 54, 22, 3, 35, 11, 43, 1, 33, 9, 41, 51, 19, 59, 27, 49, 17, 57, 25,
		15, 47, 7, 39, 13, 45, 5, 37, 63, 31, 55, 23, 61, 29, 53, 21);
	vec2 size = 1.0 / SCREEN_PIXEL_SIZE;
	ivec2 g = ivec2(floor(FRAGCOORD.xy / (size / view) / 2.0));
	float th = (float(b[(g.y % 8) * 8 + (g.x % 8)]) + 0.5) / 64.0;
	COLOR = vec4(0.0, 0.0, 0.0, progress > th ? 1.0 : 0.0);
}
