shader_type canvas_item;
// What lies on the floor of the library, pages and all; and from the pedestal on, so far, it has been washed off, and one sees the stones again (unwritten.gd, Floor). Its edge is a checker.
uniform sampler2D stones : filter_nearest;              // (three pictures, one below the other: the first)
uniform float wide = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float far = length((px - vec2(120.0, 100.0)) / vec2(1.0, 0.8));
	if (far < wide - 14.0 || far < wide && mod(px.x + px.y, 2.0) < 0.5) {
		COLOR = texture(stones, (px + 0.5) / vec2(240.0, 912.0));
	}
}
