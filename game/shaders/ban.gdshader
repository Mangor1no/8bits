shader_type canvas_item;
// All of the field is struck but one place (burden.gd, Ban): red, in dots, it closes in on it from the edges; the place itself has a red line round it. The sky and the gate stay as they are.
uniform vec2 at = vec2(120.0, 190.0);
uniform float lean = 0.62;                              // the ground is this flat
uniform float hole = 15.0;                              // px over the ground: there one is safe
uniform float fill = 0.0;                               // 0 to 1, in hard steps
uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);
const vec4 GATE = vec4(69.0, 0.0, 173.0, 93.0);         // black stone

varying vec2 spot;

void vertex() {
	spot = VERTEX;
}

void fragment() {
	vec2 px = floor(spot);
	float far = length((px - at) / vec2(1.0, lean));
	bool stone = px.x >= GATE.x && px.x <= GATE.z && px.y <= GATE.w;
	bool line = far >= hole && far < hole + 2.6;
	float in_ = hole + (1.0 - fill) * 240.0;           // so far it has come by now: its front is thicker than what lies behind it
	bool full = far >= hole + 2.6 && far > in_ && mod(px.x + px.y, 2.0) < 0.5 && (far < in_ + 9.0 || mod(px.y, 2.0) < 0.5);
	if (stone || !(line || full)) {
		discard;
	}
	COLOR = colour;
}
