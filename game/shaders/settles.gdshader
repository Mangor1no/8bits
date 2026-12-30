shader_type canvas_item;
// What the weather lays over the ground (the snow, the puddles): it comes pixel by pixel in a 4 x 4 Bayer pattern, and goes the same way.
uniform float amount = 0.0;
uniform bool puddle = false;
uniform vec4 rim : source_color = vec4(0.235, 0.290, 0.471, 1.0);
uniform vec4 sky : source_color = vec4(0.498, 0.612, 0.800, 1.0);
varying vec2 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	ivec2 p = ivec2(floor(world));
	int b[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	vec4 t = texture(TEXTURE, UV);
	if (t.a < 0.5 || (float(b[(p.y & 3) * 4 + (p.x & 3)]) + 0.5) / 16.0 > amount) discard;
	COLOR = puddle ? vec4(t.r * 255.0 < 24.0 ? rim.rgb : sky.rgb, 0.62) : vec4(t.rgb, 1.0);
}
