shader_type canvas_item;
// The mud that turns round the Bog Wyrm's mouth (mire.gd, Maw): only so much of its picture is there as the hole in the floor is wide yet, its edge
// uneven, in whole pixels.
const float LEAN = 0.62;                                // the ground is this flat

uniform float radius = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 p = floor(at) / vec2(1.0, LEAN);
	float a = atan(p.y, p.x);
	if (length(p) > radius * (1.0 + 0.06 * sin(a * 5.0) + 0.04 * sin(a * 8.0 + 1.0))) {
		discard;
	}
}
