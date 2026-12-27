shader_type canvas_item;
// Many red rings on the ground as one red area (rampart.gd, Reds), in the same checker as every other strike: where two of them meet it is no redder, and there is no line. Each goes red from its edge inward, in four steps.
// As wide here as Reds.holds has it.
const float FLAT = 0.62;                                // the ground lies so flat
uniform vec4 spots[32];                                 // two rings in each
uniform int n = 0;
uniform float r = 26.0;                                 // px over the ground
uniform float fill = 0.0;
uniform float top = -10000.0;                           // the floor ends there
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
		vec4 two = spots[i / 2];
		float in_ = r - length((px - (i % 2 == 0 ? two.xy : two.zw)) / vec2(1.0, FLAT));
		deep = max(deep, in_);
		hot = hot || in_ >= 0.0 && in_ <= r * fill;
	}
	if (px.y < top || deep < 0.0 || deep > 2.4 && (!hot || mod(px.x + px.y, 2.0) > 0.5)) {
		discard;
	}
	COLOR = colour;
}
