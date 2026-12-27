shader_type canvas_item;
// The Eclipse Fields (crowd.gd: Field). Its sheet holds them twice beside each other, in the dark and in the light of the motes, and six times below each other, as the wind goes over them.
// Each pixel is taken from the one whose light falls there. In the end the light goes out over all of it from one place, with a line of white at its edge.
const vec2 SIZE = vec2(800.0, 400.0);
const vec2 CORNER = vec2(-280.0, -48.0);                // Stage.PICTURE
const vec4 SOWN = vec4(-250.0, 0.0, 740.0, 352.0);      // where the mask lies (crowd.gd)
const float SKY = 25.0;
const vec3 EDGE = vec3(255.0, 246.0, 214.0) / 255.0;

uniform sampler2D mask : filter_nearest;
uniform int turn = 0;
uniform vec2 middle = vec2(120.0, 200.0);
uniform float wide = -20.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float far = length((px - middle) / vec2(1.0, 0.8));
	bool even = mod(px.x + px.y, 2.0) < 0.5;
	bool lit = px.y >= SKY && (texture(mask, (px - SOWN.xy + 0.5) / SOWN.zw).r > 0.5 || far < wide - 9.0 || far < wide - 4.0 && even);
	COLOR = vec4(texture(TEXTURE, (px - CORNER + vec2(lit ? SIZE.x : 0.0, float(turn) * SIZE.y) + 0.5) / vec2(SIZE.x * 2.0, SIZE.y * 6.0)).rgb, 1.0);
	if (px.y >= SKY && far >= wide - 4.0 && far < wide) {
		COLOR = vec4(EDGE, 1.0);
	}
}
