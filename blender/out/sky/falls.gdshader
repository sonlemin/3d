shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, shadows_disabled, specular_disabled, fog_disabled, world_vertex_coords;
// Rain, splashes and snow as particles, lit by the sky's even light and by every lamp from all sides, as water and ice are. sky.gd sets it.
// Water in the dark is only seen where light falls on it: a drop shows itself the more the brighter it is (as in tools/fall.py), and it is added to what
// is behind it. The particle gives the place, the size, and for rain the way it falls (its y); the leaf turns itself to the eye here.

uniform sampler2D picture : source_color, repeat_disable, filter_linear_mipmap;      // 4 x 4 pictures; not for rain
uniform bool strokes = false;          // rain: a soft stroke along its way
uniform vec2 leaf = vec2(0.0032, 0.34);      // metres, wide and high
uniform float pixels = 1.15;           // a stroke is never thinner than this many pixels of a picture 1080 high, a flake's leaf never smaller
uniform vec3 even = vec3(0.03);        // the light of the whole sky
uniform float gain = 0.11;             // how much of a lamp's light it throws to the eye
uniform float much = 0.85;
uniform float air = 0.01;              // how thick the mist is
uniform float sway = 0.0;             // metres a flake swings to and fro on its way down
uniform float near_gone = 0.35;        // nearer than this it fades: nothing jumps into the eye
varying flat vec2 cell;
varying flat float share;

vec3 shows(vec3 light) {
	return light * smoothstep(0.004, 0.20, max(light.r, max(light.g, light.b)));
}

void vertex() {
	vec3 middle = MODEL_MATRIX[3].xyz;
	vec2 at = UV * vec2(1.0, -1.0) + vec2(-0.5, 0.5);
	vec3 see = middle - CAMERA_POSITION_WORLD;
	float far = length(see), size = length(MODEL_MATRIX[1].xyz);
	float least = far * 2.0 / abs(PROJECTION_MATRIX[1][1]) / 1080.0 * pixels, one = far * 2.0 / abs(PROJECTION_MATRIX[1][1]) / VIEWPORT_SIZE.y;
	share = 1.0;
	cell = vec2(0.0);
	if (strokes) {
		vec3 down = MODEL_MATRIX[1].xyz / max(size, 1e-6);
		float wide = max(leaf.x * 0.5, least);
		share = min(1.0, wide / one);              // on a small screen it is one pixel wide, and as much weaker
		VERTEX = middle + down * at.y * leaf.y + normalize(cross(down, see) + vec3(1e-6, 0.0, 0.0)) * at.x * max(wide, one) * 1.6;
	} else {
		float own = INSTANCE_CUSTOM.x * 3.0 + INSTANCE_CUSTOM.z * 40.0;
		middle += vec3(sin(TIME * 1.1 + own), 0.35 * sin(TIME * 1.7 + own * 1.3), cos(TIME * 0.9 + own * 1.9)) * sway;
		float grown = max(1.0, least / max(leaf.x * size, 1e-6));
		size *= grown;
		float c = cos(INSTANCE_CUSTOM.x), s = sin(INSTANCE_CUSTOM.x);
		at = vec2(at.x * c - at.y * s, at.x * s + at.y * c) * leaf * size;
		VERTEX = middle + INV_VIEW_MATRIX[0].xyz * at.x + INV_VIEW_MATRIX[1].xyz * at.y;
		float number = floor(clamp(INSTANCE_CUSTOM.z, 0.0, 0.9999) * 16.0);
		cell = vec2(mod(number, 4.0), floor(number / 4.0));
	}
	NORMAL = -see / max(far, 1e-3);
}

void fragment() {
	float seen;
	if (strokes) {
		vec2 p = UV * 2.0 - 1.0;
		seen = exp(-p.x * p.x * 2.5) * sqrt(max(0.0, 1.0 - p.y * p.y));
	} else {
		seen = texture(picture, (UV + cell) / 4.0).a;
	}
	ALBEDO = vec3(1.0);
	float far = length(VERTEX);
	EMISSION = shows(even);
	ALPHA = seen * much * share * smoothstep(near_gone, near_gone * 2.5, far) * exp(-far * air);
}

void light() {
	DIFFUSE_LIGHT += shows(LIGHT_COLOR / PI * ATTENUATION * gain * (LIGHT_IS_DIRECTIONAL ? 0.45 : 1.0));
}
