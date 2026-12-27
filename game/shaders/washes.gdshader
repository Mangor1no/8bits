shader_type canvas_item;
// What lies on the floor of the library, pages and all; and from the pedestal on, so far, it has been washed off, and one sees the stones again (unwritten.gd, Floor). Its edge is a checker.
uniform sampler2D stones : filter_nearest;              // (800 x 400, its corner at -280, -48; below it on the sheet lie the pages)
uniform float wide = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float far = length((px - vec2(120.0, 100.0)) / vec2(1.0, 0.8));
	if (far < wide - 14.0 || far < wide && mod(px.x + px.y, 2.0) < 0.5) {
		COLOR = texture(stones, (px + vec2(280.0, 48.0) + 0.5) / vec2(800.0, 1264.0));
	}
}
