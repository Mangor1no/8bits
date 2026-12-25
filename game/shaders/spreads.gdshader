shader_type canvas_item;
// A picture of the ground with another of it below on the same sheet: from the gate on, so far, one sees that one (wattle.gd, Ground). Its edge is a checker.
uniform float wide = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float far = length((px - vec2(120.0, 88.0)) / vec2(1.0, 0.8));
	bool anew = far < wide - 14.0 || far < wide && mod(px.x + px.y, 2.0) < 0.5;
	COLOR = texture(TEXTURE, UV + (anew ? vec2(0.0, 0.5) : vec2(0.0)));
}
