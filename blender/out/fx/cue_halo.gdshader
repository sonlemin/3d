// cue_halo.gdshader: "Cues everywhere": the soft light round the seams of a lantern that is shut and leans toward a cry (Godot 4.7, Forward+ and Mobile). The seams alone are
// 1.7 mm high and cannot be made out from 3 m. A flat square that always looks at the eye, 12 cm before the lantern; a round light, drawn out to the side of the cry.
// It lights nothing else, and nothing in it flickers. Numbers: fx.json, cues_everywhere, halo. Set up by fx.gd.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;

uniform vec3 pale = vec3(0.93, 0.95, 1.0);     // the colour of all these signs (linear)
uniform float glow = 0.16;                     // its brightest spot, linear
uniform float wide = 0.30;                     // metres across, to where a tenth of the light is left
uniform float moved = 0.13;                    // how far its middle lies toward the cry, metres
uniform float square = 0.70;                   // the square's side, metres
uniform float before = 0.12;                   // so much nearer to the eye than the lantern's middle
uniform float least = 1.5;                     // nearer to the eye than this it gets smaller, so that a lantern in the hand does not fill the view

instance uniform float there : hint_range(0.0, 1.0) = 0.0;     // comes and goes slowly
instance uniform vec3 toward = vec3(0.0);      // the way from the lantern to the cry in the world, length 1 at most

varying vec2 lean;

void vertex() {
	vec3 middle = (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0)).xyz;
	float far = length(middle);
	float size = min(1.0, far / least);
	middle *= 1.0 - min(before * size, 0.5 * far) / far;
	lean = (VIEW_MATRIX * vec4(toward, 0.0)).xy;            // what the eye sees of that way
	VERTEX = middle + vec3(VERTEX.xy * square * size, 0.0);
	MODELVIEW_MATRIX = mat4(1.0);
	MODELVIEW_NORMAL_MATRIX = mat3(1.0);
}

void fragment() {
	vec2 at = (UV - 0.5) * vec2(1.0, -1.0) * square;
	vec2 to = lean * moved;
	float leans = clamp(length(lean), 0.0, 1.0);
	float light = 0.0;
	for (int k = 0; k < 6; k++) {                            // a drop: small lights from the lantern to the light's middle, each wider and stronger than the last
		float share = float(k) / 5.0;
		float size = 0.5 * wide * mix(1.0, mix(0.62, 1.0, share), leans);
		float off = length(at - to * share) / size;
		light += pow(exp(-2.3 * off * off) * mix(1.0, mix(0.50, 1.0, share), leans), 4.0);
	}
	light = min(pow(light, 0.25), 1.0);                      // together they are as bright as the brightest, without a seam between them
	light *= 1.0 - smoothstep(0.42, 0.5, max(abs(UV.x - 0.5), abs(UV.y - 0.5)));
	ALBEDO = pale;
	ALPHA = glow * light * there;
}
