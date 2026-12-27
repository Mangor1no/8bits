shader_type canvas_item;
// One red area out of several strips on the ground (wattle.gd, Bands), in the same checker as every other strike: all that is nearer than `broad` to one of its ways, over the ground, its edge
// solid. It goes red from `root` outward. As wide here as Bands.holds has it.
uniform vec4 ways[16];                                  // from where to where
uniform int n = 0;
uniform float broad = 34.0;                             // px over the ground
uniform vec2 root = vec2(0.0);
uniform float most = 1.0;                               // px over the ground: so far from there it goes
uniform float fill = 0.0;
uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 flat_ = vec2(1.0, 0.5);
	vec2 px = floor(at);
	float off = 10000.0;
	for (int i = 0; i < n; i++) {
		vec2 a = ways[i].xy / flat_;
		vec2 d = ways[i].zw / flat_ - a;
		vec2 p = px / flat_ - a;
		off = min(off, length(p - d * clamp(dot(p, d) / max(dot(d, d), 0.01), 0.0, 1.0)));
	}
	if (off > broad || off < broad - 2.8 && (length((px - root) / flat_) > most * fill || mod(px.x + px.y, 2.0) > 0.5)) {
		discard;
	}
	COLOR = colour;
}
