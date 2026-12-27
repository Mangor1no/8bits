shader_type canvas_item;
// A sound as it runs over the floor (rampart.gd, Sound), pixel by pixel: three lines, one behind the other, the first the brightest. It goes round him, or only so far to either side of `way`, and there it may have a hole;
// and it breaks at whoever fights beside Lio: behind him it is quiet. Before it ends it comes apart. What ours blow is gold.
const float FLAT = 0.62;                                // the ground lies so flat
const float TURN = 6.28318;

uniform float radius = 0.0;
uniform float most = 74.0;
uniform vec2 way = vec2(1.0, 0.0);                      // over the ground
uniform float wide = 3.2;
uniform float gap = 0.0;                                // from `way` on
uniform float half_gap = 0.0;
uniform vec4 quiet[8];                                  // there it has broken: which way, and so far to either side
uniform int n = 0;
uniform bool ours = false;
uniform float beat = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float turned(float a) {
	return abs(mod(a + 0.5 * TURN, TURN) - 0.5 * TURN);
}

void fragment() {
	vec2 px = floor(at) + 0.5;
	vec2 p = px / vec2(1.0, FLAT);
	float r = length(p);
	float a = atan(p.y, p.x);
	float mid = atan(way.y, way.x);
	float to = 9.0;                                     // the angle from there to where nothing sounds
	if (wide < 3.14) {
		to = wide - turned(a - mid);
	}
	if (half_gap > 0.0) {
		to = min(to, turned(a - mid - gap) - half_gap);
	}
	for (int i = 0; i < n; i++) {
		to = min(to, turned(a - quiet[i].x) - quiet[i].y);
	}
	if (to < 0.0) {
		discard;
	}
	float rim = to * r;                                 // px
	float left = 1.0 - radius / most;                   // it dies away
	float wave = r + 1.2 * sin(a * 11.0 + beat) * sin(a * 5.0 - beat * 2.0 + 1.0);              // it trembles
	vec3 c;
	if (abs(wave - radius) < 1.7 || rim < 2.0 && r < radius && r > radius - 9.0) {
		c = ours ? vec3(1.0, 0.93, 0.68) : vec3(0.98, 0.95, 0.88);
	} else if (abs(wave - radius + 5.0) < 1.2 && left > 0.12) {
		c = ours ? vec3(0.96, 0.72, 0.32) : vec3(0.86, 0.72, 0.62);
	} else if (abs(wave - radius + 9.5) < 1.0 && left > 0.3) {
		c = ours ? vec3(0.78, 0.46, 0.24) : vec3(0.55, 0.36, 0.5);
	} else {
		discard;
	}
	if (left < 0.22 && mod(px.x - 0.5 + px.y - 0.5, 2.0) < 0.5) {
		discard;
	}
	COLOR = vec4(c, 1.0);
}
