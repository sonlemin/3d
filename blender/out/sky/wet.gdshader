shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_back, fog_disabled;
// Rain or snow on what is there: laid over a model as its material_overlay (sky.gd, cover()). Wet wood and stone are darker and smooth, in the flat
// places stand puddles with rings; snow lies where a thing looks up. Never on the dead, and never on the hands.
// The cheaper way for the finished game: set the numbers of sky.json ("surfaces") in the materials themselves, and keep this for the deck alone.

uniform float air = 0.01;               // how thick the mist is: far off it hides the water too (Godot would lay the mist on twice)
uniform float film = 0.0;              // rain: 0 dry, 1 wet
uniform float rings = 0.0;             // how strongly drops ring in the puddles
uniform float snow = 0.0;              // 0 none, 1 as in the pictures
uniform vec3 snow_colour = vec3(0.72, 0.75, 0.80);
uniform float darker = 0.44;
uniform float pools_darker = 0.30;
uniform sampler2DArray ring_maps : repeat_enable, filter_linear_mipmap;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
varying vec3 place;
varying vec3 up;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

vec2 ringing(vec2 at, float seconds) {
	float now = fract(TIME / seconds) * 16.0;
	float a = floor(now);
	vec2 one = texture(ring_maps, vec3(at, a)).rg, two = texture(ring_maps, vec3(at, mod(a + 1.0, 16.0))).rg;
	return mix(one, two, now - a) * 2.0 - 1.0;
}

void fragment() {
	vec3 u = normalize(up);
	float flat_ = smoothstep(0.75, 0.97, u.y);
	float spots = texture(noise, place.xz * 0.23).r * 0.65 + texture(noise, place.xz * 0.9 + 0.3).r * 0.35;
	float pool = film * flat_ * smoothstep(0.44, 0.74, spots);
	float lies = snow * smoothstep(0.52, 0.80, u.y) * smoothstep(0.22, 0.42, spots + (u.y - 0.8) * 0.8);
	vec2 rough = vec2(texture(noise, place.xy * 1.7 + place.z).r, texture(noise, place.zy * 1.7 + place.x + 0.4).r) - 0.5;
	vec3 bent = normalize(u + vec3(rough.x, 0.0, rough.y) * 0.5 * (1.0 - pool) * (1.0 - lies));       // wood and stone are not glass: without this a whole face of rock flashes at once
	if (rings > 0.0 && pool > 0.01) {
		vec2 lean = ringing(place.xz, 0.8) + ringing(place.zx * 0.83 + 0.37, 1.1);
		bent = normalize(bent + vec3(lean.x, 0.0, -lean.y) * rings * 0.5 * pool);
	}
	float dark = 1.0 - (1.0 - darker * film * (0.75 + 0.25 * spots)) * (1.0 - pools_darker * pool);
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(NORMAL, bent, 1.0), 0.0)).xyz);
	float clear = exp(-length(VERTEX) * air);
	ALBEDO = snow_colour * lies * clear;
	ROUGHNESS = mix(mix(mix(0.42, 0.21, flat_), 0.10, pool), 0.85, lies);
	SPECULAR = mix(film * mix(0.18, 0.5, flat_), 0.25 * snow, lies) * clear;
	ALPHA = mix(dark, 1.0, lies) * clear;
	PREMUL_ALPHA_FACTOR = 1.0;
}
