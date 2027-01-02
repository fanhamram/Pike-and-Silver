//use boots.glsl
#define VIEW vec3(-.36, .20, .07)
#define HUE vec3(.34, .56, 1.)
#define SHIFT vec2(.02, .0)
float bolt2(vec2 p) { float d = tri2(p, vec2(-.02, -.02), vec2(.13, .30), vec2(-.10, .02)); d = min(d, tri2(p, vec2(-.10, .02), vec2(.13, .30), vec2(-.005, .30))); d = min(d, tri2(p, vec2(.02, .02), vec2(-.13, -.32), vec2(.11, .03))); return min(d, box2(rot(.1) * p, vec2(.095, .035), .0)); }
float zap(vec3 p, vec3 a, vec3 b, float s) { vec3 q = b - a; float t = clamp(dot(p - a, q) / dot(q, q), 0., 1.); vec3 o = p - a - q * t; o.x += .16 * (abs(fract(t * 3.3 + s) - .5) - .25) * sst(0., .1, t); o.y += .11 * (abs(fract(t * 5.1 + s * 2.) - .5) - .25); return length(o); }
Hit map(vec3 p) {
	Hit h = none(); boot(h, p, .62, .31, BLUE, IRON); add(h, band(p, .58, .62, .31, .065, .032), STEEL, p); add(h, band(p, -.06, .62, .31, .035, .028), STEEL, p); add(h, max(foot(p, .026), .34 - p.x - .25 * (p.y + .6)) * .85, STEEL, p); add(h, ankle(p, .045, .026), STEEL, p);
	vec3 b = p - vec3(-.20, .27, .31); add(h, ext(bolt2(b.xy / 1.0), b.z, .045, .012) * .8, MAGIC, b); vec3 f = p - vec3(-.42, .60, .0); for (int i = 0; i < 4; i++) { float k = float(i); vec3 e = f - vec3(.0, -.02 - .165 * k, .0); e.xy = rot(-(2.45 + .10 * k)) * e.xy; float l = .27 - .035 * k; add(h, ell(e - vec3(l - .04, 0, 0), vec3(l, .065, .03)) * .8, STEEL, e.yxz * 2.); }    // fins behind, like a helmet's wing
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BLUE) { a.c = vec3(.030, .060, .23) * (1. + .9 * (fbm(q * 4.) - .5)); a.rough = .36; float d = bolt2(p.xy - vec2(-.20, .27)); a.glow = HUE * .5 * exp(-max(d, 0.) * 12.) * step(0., n.z); } if (m == MAGIC) { a.glow = vec3(.75, .90, 1.3); } }
vec4 haze(vec3 p) { float d = zap(p, vec3(-.9, .95, -.2), vec3(.35, -.66, .32), .1); d = min(d, zap(p, vec3(.95, .80, -.2), vec3(.10, -.20, .30), .45)); d = min(d, zap(p, vec3(.95, -.15, .1), vec3(.45, -.62, .30), .8)); return vec4(mix(HUE, vec3(.85, .95, 1.), exp(-d * 40.)), 20. * exp(-d * 48.) + .55 * exp(-d * 11.)); }
