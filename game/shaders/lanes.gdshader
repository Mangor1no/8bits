shader_type canvas_item;
// The ways of all who run at once, as one red area (bargain.gd: Lanes), in the same checker as every other strike: where two of them cross it is no redder, and there is no line. Each goes red from its start on.
// As wide here as Lanes.holds has them.
const float FLAT = 0.62;                               // the ground lies so flat

uniform vec4 ways[6];                                  // from where, and which way, over the ground
uniform float reach[6];                                // px over the ground
uniform int n = 0;
uniform float broad = 27.0;                            // px to either side
uniform float fill = 0.0;
uniform float top = -10000.0;                          // the floor ends there
uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float deep = -1.0;                                  // so far inside the edge of all of them
	bool hot = false;
	for (int i = 0; i < n; i++) {
		vec2 q = (px - ways[i].xy) / vec2(1.0, FLAT);
		float along = dot(q, ways[i].zw);
		float in_ = min(broad - abs(q.x * ways[i].w - q.y * ways[i].z), min(along, reach[i] - along));
		deep = max(deep, in_);
		hot = hot || in_ >= 0.0 && along <= reach[i] * fill;
	}
	if (px.y < top || deep < 0.0 || deep > 2.4 && (!hot || mod(px.x + px.y, 2.0) > 0.5)) {
		discard;
	}
	COLOR = colour;
}
