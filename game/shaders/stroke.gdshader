shader_type canvas_item;
// Where a stroke of the last fight goes (throne.gd: Stroke), as one red area in the same checker as every other strike: as far as his blade reaches, a fan (or all round, when his sword spins), and from there on up to three lanes, the ways
// of what flies off it, to the very edge of the hall. It goes red from him outward. As wide here as Stroke.holds has it.
const float FLAT = 0.62;                                // the ground lies so flat
const float FEET = 9.0;                                 // px: at his very feet nobody is safe
const float EDGE = 2.2;                                 // px

uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);
uniform vec2 ahead = vec2(1.0, 0.0);                    // over the ground
uniform float r = 84.0;
uniform float wide = 1.4;                               // radians, to either side; more than 3: all round
uniform vec2 lanes[3];                                  // over the ground: which way each goes
uniform int n = 0;
uniform float broad = 38.0;                             // px, to either side
uniform float reach = 9999.0;                           // px: and so far
uniform float hot = 0.0;                                // px: so far from him it is red by now
uniform float top = -10000.0;                           // the floor ends there
uniform float odd = 0.0;                                // the checker is the ground's, not its own (marker.gdshader)

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	vec2 p = px / vec2(1.0, FLAT);
	float d = length(p);
	float deep = r - d;                                 // px: so far inside the edge of all of it
	if (wide < 3.0) {
		float off = wide - abs(atan(ahead.x * p.y - ahead.y * p.x, dot(ahead, p)));
		deep = max(min(deep, off < 1.57 ? d * sin(off) : deep), FEET - d);
	}
	for (int i = 0; i < n; i++) {
		float along = dot(p, lanes[i]);
		deep = max(deep, min(broad - abs(p.x * lanes[i].y - p.y * lanes[i].x), min(along, reach - along)));
	}
	if (px.y < top || deep < 0.0 || deep > EDGE && (d > hot || mod(px.x + px.y + odd, 2.0) > 0.5)) {
		discard;
	}
	COLOR = colour;
}
