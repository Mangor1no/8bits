shader_type canvas_item;
// The way of the black lantern on its long chain (throne.gd: Spiral): round and round him, a chain's length further out with each turn, or further in. Red is where it comes to next, and nothing more; what it has passed burns by itself.
// As wide here as Spiral.when has it.
const float FLAT = 0.62;                                // the ground lies so flat
const float TAU_ = 6.2831853;
const float EDGE = 1.7;                                 // px

uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);
uniform float from = 15.0;                              // px: so far from him it begins,
uniform float grows = 70.0;                             // and so much further out it is after each turn
uniform float half_ = 22.0;                             // px to either side
uniform float turns = 4.2;
uniform float turn = 893.0;                             // ms, once round
uniform float start = 0.0;                              // radians
uniform float dir = 1.0;
uniform bool back = false;                              // from outside in
uniform float ms = 0.0;
uniform float shows = 760.0;                            // ms: so long before it comes one sees it
uniform float top = -10000.0;                           // the floor ends there

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	vec2 p = px / vec2(1.0, FLAT);
	float r = length(p);
	float part = fract((atan(p.y, p.x) - start) * dir / TAU_);
	float n = max(0.0, floor((r - from) / grows - part + 0.5)) + part;
	float off = abs(r - from - grows * n);
	float left = (back ? turns - n : n) * turn - ms;    // ms, till it is there
	if (px.y < top || n > turns || off > half_ || left <= 0.0 || left >= shows) {
		discard;
	}
	if (off <= half_ - EDGE && (mod(px.x + px.y, 2.0) > 0.5 || left > shows - 170.0 && mod(px.x, 2.0) > 0.5)) {
		discard;
	}
	COLOR = colour;
}
