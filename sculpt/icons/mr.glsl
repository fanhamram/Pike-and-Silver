//use heater.glsl
#define VIEW vec3(.40, .06, -.08)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p; q.z += .32 * q.x * q.x; float d = heater2(q.xy); add(h, ext(d, q.z, .05, .03) * .85, BLUE, q); add(h, max(ext(d, q.z - .01, .085, .03), -d - .105) * .85, STEEL, q);
	float s = star2(q.xy - vec2(0, .14), .42, .165, 8.); add(h, max(ext(s, q.z - .05, .055, .03), -s - .5) * .7, STEEL, q); add(h, ell(q - vec3(0, .14, .10), vec3(.125, .125, .09)), ICE, q);
	vec3 k = vec3(abs(q.x), q.yz); add(h, length(k - vec3(.60, .70, .10)) - .042, GOLD, q); add(h, length(k - vec3(.56, -.12, .10)) - .042, GOLD, q); add(h, length(k - vec3(0., -.82, .10)) - .042, GOLD, q);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BLUE) { float c = abs(fbm(q * 3.4 + 2.) - .5), g = sst(.020, .004, c) * sst(.85, .2, length(q.xy - vec2(0, .14))); a.c = mix(vec3(.02, .05, .20), vec3(.04, .11, .36), fbm(q * 4.)) ; a.rough = .35; a.glow += vec3(.38, .62, 1.) * g * 1.3; } }
vec4 haze(vec3 p) { float r = length(p.xy - vec2(-.1, .14)), a = atan(p.x + .1, p.y - .14), v = noise(vec3(a * 5., r * 1.5, 1.)) * .6 + noise(vec3(a * 11., r * 2., 4.)) * .4, z = exp(-pow((p.z - .38) * 7., 2.)); return vec4(vec3(.70, .35, 1.), 3.4 * sst(.52, .80, v) * sst(1.0, .15, r) * z); }
