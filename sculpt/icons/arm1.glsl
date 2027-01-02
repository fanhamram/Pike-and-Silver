//use cuirass.glsl
#define VIEW vec3(-.38, .08, .06)
#define ZOOM 1.04
Hit map(vec3 p) {
	Hit h = none(); plate(h, p, STEEL, GOLD); vec3 q = vec3(abs(p.x), p.yz); add(h, length(q - vec3(.43, .60, .36)) - .050, GOLD, p);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STEEL) { float d = abs(length((p.xy - vec2(0, 1.06)) * vec2(.95, 1.)) - .54); float w = min(abs(p.y + .58 - .05 * cos(p.x * 5.)), d); a.c *= mix(1., .38, sst(.016, .006, w)); } }
