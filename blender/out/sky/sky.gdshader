shader_type sky;
render_mode use_debanding;
// Lays a whole sky together: the photographed or painted clouds (sky_<id>.jpg), and behind them stars and moon, before them the rainbow, and for a
// moment lightning. sky.gd sets every number from sky.json. Made by make/sky_files.py's settings; light is counted as in the Blender pictures.
// The middle column of a panorama is +z here (the town, home); -z (the far side) is at its left and right edge, +x at a quarter.

uniform sampler2D panorama : source_color, repeat_enable, filter_linear_mipmap, hint_default_black;
uniform sampler2D open_map : repeat_enable, filter_linear_mipmap, hint_default_white;      // how much of the sky behind shows between the clouds
uniform sampler2D stars_map : source_color, repeat_enable, filter_linear_mipmap, hint_default_black;
uniform sampler2D moon_map : source_color, repeat_disable, filter_linear_mipmap, hint_default_transparent;
uniform sampler2D bow_map : source_color, repeat_disable, filter_linear_mipmap, hint_default_transparent;
uniform sampler2D flash_map : source_color, repeat_enable, filter_linear_mipmap, hint_default_black;
uniform sampler2D bolt_map : source_color, repeat_disable, filter_linear_mipmap, hint_default_transparent;
uniform sampler2D bolt_glow_map : source_color, repeat_disable, filter_linear_mipmap, hint_default_transparent;

uniform float bright = 1.0;            // everything, for a dawn that grows or a sky that goes over into the next
uniform float multiply = 1.0;          // the picture is stored as bright as it can be: this gives its light back
uniform float turns = 0.0;             // whole turns of the clouds in an hour, for a sky without sun and moon
uniform vec2 wind = vec2(0.0);         // for a sky with sun or moon: how far the clouds go in a second, by their height (x, z)
uniform float period = 72.0;           // they go for so long and fade into the next ones; 3600 must be a multiple of it
uniform vec3 still_at = vec3(0.0, 0.0, -1.0);      // round the sun or the moon they stand still, for their edges shine there
uniform float still_wide = 0.35;
uniform float stars = 0.0;
uniform vec3 moon_way = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_right = vec3(1.0, 0.0, 0.0);
uniform vec3 moon_up = vec3(0.0, 0.0, -1.0);
uniform float moon = 0.0;              // how bright its face is
uniform float moon_size = 0.0419;      // the sine of half its width
uniform float bow = 0.0;
uniform vec3 bow_middle = vec3(0.0, -1.0, 0.0);    // the point opposite the sun
uniform float bow_scale = 1.25;
uniform float flash = 0.0;             // lightning, 0 to 1, in the clouds
uniform vec3 flash_multiply = vec3(1.0);
uniform float bolt = 0.0;              // the bolt itself
uniform vec3 bolt_way = vec3(0.0, 0.0, -1.0);
uniform vec2 bolt_size = vec2(0.33, 0.5);          // half its width, and its height, as seen (tangents)
uniform vec3 even_middle = vec3(0.0);  // what makes the sky's light on things exactly the even light of the pictures
uniform vec3 even_up = vec3(0.0);
uniform float even_share = 1.0;

vec2 place(vec3 d) {
	return vec2(atan(d.x, -d.z) / TAU, acos(clamp(d.y, -1.0, 1.0)) / PI);
}

vec4 clouds(vec3 d) {                  // rgb: their light; a: how open they are
	vec2 at = place(d);
	return vec4(textureLod(panorama, at, 0.0).rgb * multiply, textureLod(open_map, at, 0.0).r);
}

vec3 carried(vec3 d, float phase) {
	float free = 1.0 - exp(-(1.0 - dot(d, still_at)) / (still_wide * still_wide * 0.5));
	vec2 gone = wind * (phase - 0.5) * period * max(d.y, 0.0) * free;
	return normalize(d - vec3(gone.x, 0.0, gone.y));
}

void sky() {
	vec3 d = EYEDIR;
	if (AT_CUBEMAP_PASS) {             // what lights the things below and mirrors in them: no stars, no flash; it stands still
		COLOR = max(vec3(0.0), textureLod(panorama, place(d), 3.0).rgb * multiply * even_share + even_middle + even_up * d.y) * bright;
	} else {
		vec4 seen;
#ifndef STILL
		if (turns != 0.0) {
			float a = TIME / 3600.0 * turns * TAU;
			seen = clouds(vec3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a)));
		} else if (dot(wind, wind) > 0.0) {
			float first = fract(TIME / period), second = fract(TIME / period + 0.5);
			seen = mix(clouds(carried(d, second)), clouds(carried(d, first)), 1.0 - abs(2.0 * first - 1.0));
		} else
#endif
		{
			seen = clouds(d);
		}
		vec3 light = seen.rgb;
		float covered = 0.0;
		if (moon > 0.0) {
			vec2 p = vec2(dot(d, moon_right), dot(d, moon_up)) / moon_size;
			float inside = step(0.0, dot(d, moon_way)) * step(max(abs(p.x), abs(p.y)), 1.03);
			vec4 face = texture(moon_map, vec2(p.x, -p.y) / 2.06 + 0.5) * inside;
			covered = clamp(face.a / 0.45, 0.0, 1.0);
			light += seen.a * (face.rgb * moon * covered - 0.45 * covered * min(light, vec3(0.02)));
		}
		if (stars > 0.0) {
			light += seen.a * stars * (1.0 - covered) * texture(stars_map, place(d)).rgb;
		}
		if (bow > 0.0) {
			float off = degrees(acos(clamp(dot(d, bow_middle), -1.0, 1.0)));
			vec4 ring = textureLod(bow_map, vec2(clamp((off - 38.0) / 17.0, 0.0, 1.0), 0.5), 0.0);
			float up = smoothstep(0.0, 0.06, d.y);
			float in_strip = 1.0 - step(55.0, off);
			light = light * mix(1.0, ring.a, in_strip * up) + ring.rgb * bow_scale * bow * in_strip * up * seen.a;
		}
		if (flash > 0.0) {
			light += textureLod(flash_map, place(d), 0.0).rgb * flash_multiply * flash;
			float ahead = dot(d, bolt_way);
			if (bolt > 0.0 && ahead > 0.05) {
				vec3 side = normalize(cross(bolt_way, vec3(0.0, 1.0, 0.0)));
				vec2 p = vec2(dot(d, side) / ahead / (2.0 * bolt_size.x) + 0.5, 1.0 - d.y / ahead / bolt_size.y);
				if (p.x > 0.0 && p.x < 1.0 && p.y > 0.0 && p.y < 1.0) {
					vec4 glow = texture(bolt_glow_map, p), core = texture(bolt_map, p);
					light += glow.rgb * glow.a * bolt * 0.22;
					light = mix(light, core.rgb * 2.2, core.a * bolt);      // brighter than white: the mist before it takes some
				}
			}
		}
		COLOR = light * bright;
	}
}
