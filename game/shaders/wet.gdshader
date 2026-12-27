shader_type canvas_item;
// Wet ink, in the steps of whoever has gone there (bargain.gd: Wet): many round spots as one, with light along its edge. As wide here as Wet.holds has it.
const float FLAT = 0.62;                               // the ground lies so flat

uniform vec4 spots[32];                                // two of them in each
uniform int n = 0;
uniform float r = 17.0;                                // px over the ground
uniform float top = -10000.0;                          // the floor ends there

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float deep = -1.0;
	for (int i = 0; i < n; i++) {
		vec4 two = spots[i / 2];
		deep = max(deep, r - length((px - (i % 2 == 0 ? two.xy : two.zw)) / vec2(1.0, FLAT)));
	}
	if (px.y < top || deep < 0.0) {
		discard;
	}
	COLOR = vec4(deep < 1.6 ? vec3(0.416, 0.247, 0.753) : vec3(0.051, 0.035, 0.094), 1.0);
}
