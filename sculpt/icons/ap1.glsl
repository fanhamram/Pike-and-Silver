#define VIEW vec3(.25, .12, -.20)
#define ZOOM .88
#define SHIFT vec2(-.02, -.05)
float shard(vec3 p, float w, float l) { vec3 f = fan(p, 6.); float y = abs(p.y); return max(f.z - w, dot(vec2(f.z, y), normalize(vec2(1., .46))) - l * .43) * .9; }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .24, 0); q.y = q.y > 0. ? q.y * .92 : q.y * 1.12; add(h, shard(q, .30, .86), GEM, q);
	vec3 s = q - vec3(.34, -.20, .06); s.xy = rot(-.42) * s.xy; add(h, shard(s, .135, .46), GEM, s); s = q - vec3(-.34, -.24, .04); s.xy = rot(.50) * s.xy; add(h, shard(s, .120, .42), GEM, s);
	vec3 c = fan(p - vec3(0, -.56, 0), 5.); float t; add(h, bez(c, vec3(0, -.08, .05), vec3(0, -.10, .52), vec3(0, .40, .36), .075, .022, t), GOLD, c);    // claws that hold it
	add(h, cone(p - vec3(0, -.66, 0), .07, .16, .25, .03), GOLD, p); add(h, tor(p - vec3(0, -.74, 0), .17, .050), GOLD, p); add(h, cyl(p - vec3(0, -.98, 0), .085, .26, .02), WOOD, p);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == GEM) { float v = fbm(q * vec3(4., 1.6, 4.) + 3.), e = .55 + .45 * dot(n, normalize(vec3(-.3, .6, .7))); a.glow = HUE * HUE * (.07 + .95 * sst(.44, .74, v)) * (.3 + e) + vec3(.10, .05, .16) * sst(.4, .0, abs(q.y)); a.c = HUE * .55 * e * e; } }
vec4 haze(vec3 p) { vec3 k = p * 7.; vec3 i = floor(k); float g = hash(i + 3.); vec3 f = fract(k) - .5; return vec4(HUE * .8 + .2, 26. * step(.965, g) * exp(-dot(f, f) * 60.) * sst(1.2, .5, length(p))); }
