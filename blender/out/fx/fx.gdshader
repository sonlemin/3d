// fx.gdshader: smoke, dust and fog on cards (Godot 4.7, Forward+ and Mobile). It reads the six-way pictures of make/fx.py and lights them in light(), so every lamp
// that reaches a card lights the side of the cloud that looks at it. Numbers: fx.json. Set up by fx.gd.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, ambient_light_disabled, specular_disabled;

uniform sampler2D thick : filter_linear_mipmap, repeat_disable;
uniform sampler2D light_a : filter_linear_mipmap, repeat_disable, hint_default_black;     // light from the right, the left, above
uniform sampler2D light_b : filter_linear_mipmap, repeat_disable, hint_default_black;     // from below, the front, the back
uniform sampler2D move : filter_linear, repeat_disable;                                   // how it moves between two pictures
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;

uniform vec2 sheet = vec2(8.0, 8.0);            // columns, rows
uniform vec2 rim = vec2(0.0078, 0.0078);        // the empty border, as a share of one picture
uniform float many = 64.0;                      // pictures; for the fog cards: of one bank
uniform float fps = 12.0;
uniform bool loops = true;
uniform bool slides = true;                     // high setting: blends two pictures along the way the smoke goes
uniform vec2 slide = vec2(0.0);                 // move / fps / metres: how far, in picture widths, a full 255 is
uniform int stands = 0;                         // 0 as it was put, 1 upright and turned to the eye, 2 wholly to the eye
uniform float nearest = 0.42;                   // `ahead` is never more than this share of the way to the eye
uniform float sharp = 2.0;                      // how the six sides are weighed: |way| ^ sharp. 1 for the burst: the lamp's side shows more
uniform float white = 0.3;                      // how much of a lamp's light the cloud throws back
uniform vec3 mist = vec3(0.0215, 0.0222, 0.0240);  // the night's own mist, MIST in tools/ink.py with half of its blue (linear)
uniform float even = 1.0;                       // how much of that light it takes
uniform vec3 tint = vec3(1.0);                  // the colour of what it is made of: dust has its stone's
uniform float soft = 0.3;                       // metres before what stands behind it, over which it thins out
uniform vec2 near = vec2(0.3, 0.9);             // nearer to the eye than x it is not there, beyond y wholly
uniform vec3 pale = vec3(0.93, 0.95, 1.0);      // the colour of its own light, for "Cues everywhere" (linear)

instance uniform float second = 0.0;            // its own time
instance uniform float first = 0.0;             // the first picture of its row (fog cards: 8 times the bank)
instance uniform float much : hint_range(0.0, 1.0) = 1.0;         // how much of it is there: it wears away from its thin places
instance uniform float glow = 0.0;              // its own light
instance uniform float ahead = 0.0;             // stands == 1: so many metres nearer to the eye than its place (the burst's window)

instance uniform float hem = 0.0;               // over a hole: so much of its height, from below, is torn away (0: it stands on a floor)

varying vec3 to_right;
varying vec3 to_up;
varying vec3 to_eye;
varying vec3 six_a;
varying vec3 six_b;

void vertex() {
	mat4 place = MODEL_MATRIX;
	if (stands != 0) {
		vec3 size = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
		vec3 up = stands == 1 ? vec3(0.0, 1.0, 0.0) : INV_VIEW_MATRIX[1].xyz;
		vec3 right = normalize(cross(up, CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz));
		vec3 front = stands == 1 ? cross(right, up) : normalize(CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz);
		up = cross(front, right);
		vec3 foot = MODEL_MATRIX[3].xyz;
		foot += front * min(ahead, nearest * length((CAMERA_POSITION_WORLD - foot).xz));
		place = mat4(vec4(right * size.x, 0.0), vec4(up * size.y, 0.0), vec4(front * size.z, 0.0), vec4(foot, 1.0));
		MODELVIEW_MATRIX = VIEW_MATRIX * place;
		MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
	}
	to_right = normalize((VIEW_MATRIX * vec4(place[0].xyz, 0.0)).xyz);
	to_up = normalize((VIEW_MATRIX * vec4(place[1].xyz, 0.0)).xyz);
	to_eye = normalize((VIEW_MATRIX * vec4(place[2].xyz, 0.0)).xyz);
}

vec2 spot(float k, vec2 at) {                   // where in the sheet a spot of picture k lies; at: right and down
	float row = floor(k / sheet.x + 0.001);
	return (vec2(k - row * sheet.x, row) + rim + clamp(at, 0.0, 1.0) * (1.0 - 2.0 * rim)) / sheet;
}

void fragment() {
	float count = max(second * fps, 0.0);
	count = loops ? mod(count, many) : min(count, many - 1.001);
	float k = floor(count);
	float share = count - k;
	float after = loops ? mod(k + 1.0, many) : min(k + 1.0, many - 1.0);
	k += first;
	after += first;
	vec2 one = spot(k, UV);
	vec2 two = spot(after, UV);
	if (slides) {
		vec2 way = (textureLod(move, one, 0.0).rg * 255.0 - 128.0) / 127.0 * slide * vec2(1.0, -1.0);
		vec2 back = (textureLod(move, two, 0.0).rg * 255.0 - 128.0) / 127.0 * slide * vec2(1.0, -1.0);
		one = spot(k, UV - way * share);
		two = spot(after, UV + back * (1.0 - share));
	}
	// the mip level is taken from the card itself: at the border between two pictures it would jump
	vec2 dx = dFdx(UV) / sheet;
	vec2 dy = dFdy(UV) / sheet;
	float hides = mix(textureGrad(thick, one, dx, dy).r, textureGrad(thick, two, dx, dy).r, share);
	six_a = mix(textureGrad(light_a, one, dx, dy).rgb, textureGrad(light_a, two, dx, dy).rgb, share);
	six_b = mix(textureGrad(light_b, one, dx, dy).rgb, textureGrad(light_b, two, dx, dy).rgb, share);

	float stays = hem > 0.0 ? min(much, smoothstep(0.0, 1.0, (1.0 - UV.y) / hem)) : much;
	float gone = (1.0 - stays) * (hem > 0.0 ? 0.8 : 0.35);            // it wears away from its thin places
	hides = clamp((hides - gone) / (1.0 - gone), 0.0, 1.0) * (1.0 - (1.0 - stays) * (1.0 - stays));
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth, SCREEN_UV).r, 1.0);
	hides *= clamp((VERTEX.z - behind.z / behind.w) / soft, 0.0, 1.0);
	hides *= smoothstep(near.x, near.y, -VERTEX.z);

	float from_all = (six_a.r + six_a.g + six_a.b + six_b.r + six_b.g + six_b.b) / 6.0;
	ALBEDO = vec3(1.0);
	NORMAL = to_eye;
	EMISSION = tint * mist * even * (0.35 + 0.65 * from_all) + pale * glow * (0.35 + 0.65 * six_b.g);
	ALPHA = hides;
}

void light() {
	vec3 way = vec3(dot(LIGHT, to_right), dot(LIGHT, to_up), dot(LIGHT, to_eye));
	vec3 part = pow(abs(way) + 1e-4, vec3(sharp));
	part /= part.x + part.y + part.z;
	float got = part.x * (way.x > 0.0 ? six_a.r : six_a.g) + part.y * (way.y > 0.0 ? six_a.b : six_b.r) + part.z * (way.z > 0.0 ? six_b.g : six_b.b);
	DIFFUSE_LIGHT += tint * got * white * ATTENUATION * LIGHT_COLOR / PI;
}
