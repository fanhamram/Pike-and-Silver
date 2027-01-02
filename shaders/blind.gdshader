shader_type canvas_item;
// What is left to see for someone who is blinded, or stands in an enemy's smoke: a small round place, and everything past it gone.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec2 eye = vec2(0.5);        // the middle of what they still see, in shares of the screen
uniform vec2 reach = vec2(0.1);      // how far they see from there, to the side and up and down
uniform float dark = 0.0;            // blinded: the rest is black
uniform float white = 0.0;           // the flash itself
uniform vec2 eye2 = vec2(0.5);       // the same for the smoke
uniform vec2 reach2 = vec2(0.2);
uniform float fog = 0.0;             // in the smoke: the rest is grey

void fragment() {
	float drift = texture(noise, UV * vec2(0.62, 0.36) + vec2(TIME * 0.030, TIME * 0.012)).r * 0.62 + texture(noise, UV * vec2(1.5, 0.86) - vec2(TIME * 0.045, TIME * 0.010)).r * 0.38;
	float far2 = length((UV - eye2) / reach2);
	float f = fog * smoothstep(0.80, 1.22, far2 + (drift - 0.5) * 0.5) * 0.965;
	vec3 c = mix(vec3(0.43, 0.42, 0.45), vec3(0.60, 0.59, 0.62), smoothstep(0.28, 0.74, drift));
	float far = length((UV - eye) / reach);
	float d = dark * smoothstep(0.78, 1.30, far + (drift - 0.5) * 0.35) * 0.985;
	float glow = dark * exp(-pow((far - 1.25) / 0.42, 2.0)) * 0.30;                     // the light still swims at the edge of it
	vec4 o = vec4(c, f);
	o = vec4(mix(o.rgb, vec3(0.015, 0.012, 0.03) + vec3(0.62, 0.52, 0.95) * glow, d), 1.0 - (1.0 - o.a) * (1.0 - d));
	o = vec4(mix(o.rgb, vec3(1.0, 0.98, 1.0), white), 1.0 - (1.0 - o.a) * (1.0 - white));
	COLOR = o;
}
