shader_type canvas_item;
// Black fire before it comes (bargain.gd: Sea): the whole place is red, from him outwards in the same checker as every other strike, and what is still to come in dots. Only the long shadows that he throws are free of it, and
// their edge is solid. They are as wide here as Bargain.shades has them.
const float FLAT = 0.62;                               // the ground lies so flat
const float FROM = 4.0;                                // px over the ground: there a shadow of him begins,
const float WIDE = 10.0;                               // so far to either side,
const float OPENS = 0.22;                              // and with each px so much further

uniform vec2 him = vec2(0.0);
uniform vec2 ways[3];                                  // over the ground: the way each of them lies
uniform int n = 0;
uniform float red = 0.0;                               // px over the ground: so far from him it is red by now
uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);

varying vec2 at;

void vertex() {
	at = VERTEX;
}

bool spared(vec2 px) {
	vec2 q = (px - him) / vec2(1.0, FLAT);
	for (int i = 0; i < n; i++) {
		float along = dot(q, ways[i]);
		if (along >= FROM && abs(q.x * ways[i].y - q.y * ways[i].x) <= WIDE + OPENS * along) {
			return true;
		}
	}
	return false;
}

void fragment() {
	vec2 px = floor(at);
	if (spared(px)) {
		discard;
	}
	if (!spared(px + vec2(2.0, 0.0)) && !spared(px - vec2(2.0, 0.0)) && !spared(px + vec2(0.0, 1.0)) && !spared(px - vec2(0.0, 1.0))) {
		bool hot = length((px - him) / vec2(1.0, FLAT)) < red;
		bool dots = mod(px.y, 3.0) < 0.5 && mod(px.x + (mod(px.y, 6.0) < 0.5 ? 0.0 : 3.0), 6.0) < 0.5;
		if (hot ? mod(px.x + px.y, 2.0) > 0.5 : !dots) {
			discard;
		}
	}
	COLOR = colour;
}
