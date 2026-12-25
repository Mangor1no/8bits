shader_type canvas_item;
// Where the page that is being turned will come down (unwritten.gd, Turned): the whole floor but for the holes in it, in the same red checker as every other strike. It fills from the right,
// where the page is bound. As wide here as Turned.holds has it.
uniform vec3 holes[8];                                  // where one is, and how wide over the ground
uniform int n = 0;
uniform float fill = 0.0;
uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float edge = 100.0;                                // px over the ground from the nearest hole
	for (int i = 0; i < n; i++) {
		edge = min(edge, length((px + 0.5 - holes[i].xy) / vec2(1.0, 0.5)) - holes[i].z);
	}
	bool lit = edge > 0.0 && (edge < 2.6 || px.x > 240.0 * (1.0 - fill) && mod(px.x + px.y, 2.0) < 0.5);
	if (!lit) {
		discard;
	}
	COLOR = colour;
}
