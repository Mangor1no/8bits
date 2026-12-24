shader_type canvas_item;
// A note that she holds, as the water shows it (sung.gd, Figure): rings round her and ways between them, as sand lies on a plate that sings
// (Chladni). Where it is loud, red, the water will leap: outlined, and filled in a checker from the loudest place outward. Foam lies where it is still.
const float LOUD = 0.15;                               // (as in Figure.loud)
const vec3 FOAM = vec3(0.780, 0.950, 0.900);

uniform vec4 colour : source_color;
uniform vec2 middle = vec2(120.0, 100.0);
uniform float wave = 70.0;                             // px from one ring to the next
uniform float first = 0.0;                             // where the first one is
uniform float ways = 0.0;                              // so many times it goes loud and still again on the way round,
uniform float turn = 0.0;                              // turned by so much
uniform float hole = 0.0;                              // or: loud everywhere but so near to her
uniform float fill = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float loud(vec2 px) {
	vec2 p = (px - middle) / vec2(1.0, 0.62);
	float r = length(p);
	if (hole > 0.0) {
		return (r - hole) / 180.0;
	}
	float v = cos(6.2831853 * (r - first) / wave);
	return (ways > 0.0 ? v * cos(ways * atan(p.y, p.x) + turn) : v) - LOUD;
}

void fragment() {
	vec2 px = floor(at);
	float v = loud(px);
	if (v < 0.0) {
		float still = fract(sin(dot(floor(px / vec2(2.0, 1.0)), vec2(12.9898, 78.233))) * 43758.5453);
		if (hole > 0.0 || v > -0.72 || still > 0.10) {
			discard;
		}
		COLOR = vec4(FOAM, 1.0);
	} else {
		float edge = min(min(loud(px + vec2(1.0, 0.0)), loud(px - vec2(1.0, 0.0))), min(loud(px + vec2(0.0, 1.0)), loud(px - vec2(0.0, 1.0))));
		bool full = hole > 0.0 ? v > 1.0 - fill * 1.02 : v > 0.85 - fill * 0.86;
		if (edge >= 0.0 && !(full && mod(px.x + px.y, 2.0) < 0.5)) {
			discard;
		}
		COLOR = colour;
	}
}
