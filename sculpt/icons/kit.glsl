// What every icon of an item or an ability is made with: shapes, materials, light and the painted background.
// Each is a file, an item's beside this one and an ability's in abilities/, with `Hit map(vec3 p)`, its solid as a distance formula. It may also have
//   void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a)   to change a material where it likes
//   float glass(vec3 p)                                 a clear shell in front of the rest
//   vec4 haze(vec3 p)                                   light that hangs in the air: colour, and how much
//   void behind(vec2 u, inout vec3 c)                   painted straight onto the wall behind it, and
//   void before(vec2 u, inout vec3 c)                   onto the picture in front of it: streaks, flames, sparks. u is x and y as the screen has them
//   #define VIEW vec3(yaw, pitch, roll)                 how the thing is turned: to the right, from above, and leaning right
//   #define RIM, #define SHINE                          less than 1 for less light from behind, or a duller glass
//   #define HUE, #define ZOOM, #define SHIFT            the glow behind it, its size, its place. Without HUE it is the category's colour:
//                                                       keep near that (steel amber to red, health green to teal, magic violet to blue or pink).
//                                                       For an ability it is the colour of its hero's magic
// The picture shows x and y from about -1 to 1. +Y is up and +Z comes toward you.
shader_type canvas_item;
render_mode unshaded, blend_disabled;
uniform float tier = 1.;
uniform vec3 hue = vec3(1.);

mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(vec2(c, s), vec2(-s, c)); }
float sst(float a, float b, float x) { return smoothstep(a, b, x); }
float hash(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
	vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float fbm(vec3 p) { float s = 0., a = .5; for (int i = 0; i < 4; i++) { s += a * noise(p); p = p * 2.03 + 7.1; a *= .5; } return s / .9375; }

// ---- shapes. Names end in 2 when they are flat, for `ext` to give them a thickness or `spin` to turn them round
float smin(float a, float b, float k) { float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
float smax(float a, float b, float k) { return -smin(-a, -b, k); }
float ell(vec3 p, vec3 r) { float a = length(p / r), b = length(p / (r * r)); return a * (a - 1.) / max(b, 1e-4); }
float cap(vec3 p, vec3 a, vec3 b, float r0, float r1) { vec3 q = b - a; float t = clamp(dot(p - a, q) / dot(q, q), 0., 1.); return length(p - a - t * q) - mix(r0, r1, t); }
float box(vec3 p, vec3 h, float r) { vec3 q = abs(p) - h + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float cyl(vec3 p, float r, float h, float e) { vec2 q = vec2(length(p.xz) - r + e, abs(p.y) - h + e); return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - e; }
float cone(vec3 p, float h, float r1, float r2, float e) {   // r1 at the bottom, r2 at the top
	vec2 q = vec2(length(p.xz), p.y), k1 = vec2(r2 - e, h), k2 = vec2(r2 - r1, 2. * h); float lo = q.y < 0. ? r1 - e : r2 - e;
	vec2 ca = vec2(q.x - min(q.x, lo), abs(q.y) - h), cb = q - k1 + k2 * clamp(dot(k1 - q, k2) / dot(k2, k2), 0., 1.);
	return ((cb.x < 0. && ca.y < 0.) ? -1. : 1.) * sqrt(min(dot(ca, ca), dot(cb, cb))) - e;
}
float tor(vec3 p, float R, float r) { return length(vec2(length(p.xz) - R, p.y)) - r; }          // lies flat
float torz(vec3 p, float R, float r) { return length(vec2(length(p.xy) - R, p.z)) - r; }         // faces you
float ext(float d, float z, float h, float e) { vec2 w = vec2(d + e, abs(z) - h + e); return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - e; }
float box2(vec2 p, vec2 h, float r) { vec2 q = abs(p) - h + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
float seg2(vec2 p, vec2 a, vec2 b) { vec2 q = b - a; return length(p - a - q * clamp(dot(p - a, q) / dot(q, q), 0., 1.)); }
float tri2(vec2 p, vec2 a, vec2 b, vec2 c) {
	vec2 e0 = b - a, e1 = c - b, e2 = a - c, v0 = p - a, v1 = p - b, v2 = p - c;
	vec2 q0 = v0 - e0 * clamp(dot(v0, e0) / dot(e0, e0), 0., 1.), q1 = v1 - e1 * clamp(dot(v1, e1) / dot(e1, e1), 0., 1.), q2 = v2 - e2 * clamp(dot(v2, e2) / dot(e2, e2), 0., 1.);
	float s = sign(e0.x * e2.y - e0.y * e2.x);
	vec2 d = min(min(vec2(dot(q0, q0), s * (v0.x * e0.y - v0.y * e0.x)), vec2(dot(q1, q1), s * (v1.x * e1.y - v1.y * e1.x))), vec2(dot(q2, q2), s * (v2.x * e2.y - v2.y * e2.x)));
	return -sqrt(d.x) * sign(d.y);
}
float arc2(vec2 p, float R, float half_angle) {   // a thin arc open at the bottom, its middle at the top
	p.x = abs(p.x); vec2 e = vec2(sin(half_angle), cos(half_angle)); return e.y * p.x > e.x * p.y ? length(p - e * R) : abs(length(p) - R);
}
float heart2(vec2 p) {   // the point at (0,0), about 1.1 tall
	p.x = abs(p.x); if (p.y + p.x > 1.) { return sqrt(dot(p - vec2(.25, .75), p - vec2(.25, .75))) - .35355; }
	vec2 a = p - vec2(0, 1), b = p - .5 * max(p.x + p.y, 0.); return sqrt(min(dot(a, a), dot(b, b))) * sign(p.x - p.y);
}
float star2(vec2 p, float R, float r, float n) {
	float w = PI / n, a = mod(atan(p.x, p.y) + w, 2. * w) - w; p = length(p) * vec2(abs(sin(a)), cos(a));
	vec2 o = vec2(0, R), i = r * vec2(sin(w), cos(w)), e = i - o, q = p - o; float t = clamp(dot(q, e) / dot(e, e), 0., 1.); return length(q - e * t) * sign(q.y * e.x - q.x * e.y);
}
vec3 fan(vec3 p, float n) { float w = 2. * PI / n, a = atan(p.x, p.z); a = mod(a + w * .5, w) - w * .5; float r = length(p.xz); return vec3(r * sin(a), p.y, r * cos(a)); }   // n copies round the upright axis, each out along +Z
vec3 fanz(vec3 p, float n) { float w = 2. * PI / n, a = atan(p.x, p.y); a = mod(a + w * .5, w) - w * .5; float r = length(p.xy); return vec3(r * sin(a), r * cos(a), p.z); }   // and round the axis toward you, each up along +Y
float bez(vec3 p, vec3 a, vec3 b, vec3 c, float r0, float r1, out float t) {   // a bent tube
	float d = 1e9; t = 0.; vec3 u = a;
	for (int i = 1; i <= 12; i++) {
		float k = float(i) / 12.; vec3 v = mix(mix(a, b, k), mix(b, c, k), k), q = v - u; float s = clamp(dot(p - u, q) / dot(q, q), 0., 1.), f = (float(i) - 1. + s) / 12., e = length(p - u - q * s) - mix(r0, r1, f);
		if (e < d) { d = e; t = f; } u = v;
	}
	return d;
}
float edge(float x, float z, float w, float th) { return (abs(x) * th + abs(z) * w - w * th) / length(vec2(th, w)); }   // a blade's section: a flat diamond

// ---- light and fire for `behind` and `before`, flat on the screen
float streak(vec2 u, vec2 head, vec2 tail, float w) { vec2 q = tail - head; float t = clamp(dot(u - head, q) / dot(q, q), 0., 1.), k = w * (1. - t) + .003; return sst(k, k * .15, length(u - head - q * t)) * (1. - t); }   // what flies leaves this behind it
float swipe(vec2 u, float R, float from, float to, float w) {   // an arc round (0,0), thickest and brightest where it ends. Angles go clockwise from the top
	float a = mod(atan(u.x, u.y) - min(from, to), 2. * PI), span = abs(to - from), t = clamp(a / span, 0., 1.); if (to < from) { t = 1. - t; } if (a > span) { return 0.; }
	float k = w * sqrt(t) * sst(1., .96, t) + .002, r = length(u) - R; return sst(k, k * .1, abs(r + k * .5)) * t;
}
float burst(vec2 u, float n, float R, float r) { float a = atan(u.x, u.y), k = hash(vec3(floor(a / (2. * PI) * n + .5), 3., 7.)); return sst(.02, -.03, star2(u, R * (.72 + .55 * k), r, n)); }   // a flash with uneven points
vec2 fire(vec2 u, float w, float h, float seed) {   // tongues of flame rising from (0,0): how hot, 0 at the edge to 1, and how much of it there is
	float y = max(u.y, 0.), f = -1e3; u.x += (fbm(vec3(u.x * 2.2, u.y * 1.8 - 3., seed)) - .5) * .55 * min(y * 1.6, .7) + (fbm(vec3(u.x * 6., u.y * 3.5, seed + 4.)) - .5) * .16;
	for (int i = 0; i < 9; i++) {
		float a = float(i) / 4. - 1., r = hash(vec3(float(i), seed, 1.)), r2 = hash(vec3(float(i), seed, 2.)), x = a * w * .74, H = h * (1. - .55 * a * a) * (.62 + .50 * r), t = u.y / H;
		float mid = x * (1. - .30 * clamp(t, 0., 1.)) + .16 * w * sin(t * 4.2 + r2 * 6.3) * clamp(t, 0., 1.), wide = w * (.24 + .14 * r2) * (1. - t) * sst(-.20, .14, t); f = smax(f, wide - abs(u.x - mid) - .02 * step(t, -.2), .05);
	}
	return vec2(clamp(f / (w * .30) * (1.15 - .45 * y / h), 0., 1.), sst(-.004, .022, f));
}
vec3 flame(float k) { return mix(mix(vec3(.62, .03, .01), vec3(1.5, .30, .02), sst(.02, .38, k)), vec3(2.3, 1.35, .45), sst(.35, .95, k)); }   // the colour of ordinary fire
vec3 ghost(vec3 c, float k) { return mix(mix(c * c * .55, c * 1.15, sst(.02, .50, k)), c * .8 + 1.1, sst(.50, 1., k)); }                                         // and of fire in a hero's own colour

struct Hit { float d; float m; vec3 q; };
void add(inout Hit h, float d, float m, vec3 q) { if (d < h.d) { h.d = d; h.m = m; h.q = q; } }
Hit none() { Hit h; h.d = 1e3; h.m = 0.; h.q = vec3(0); return h; }

// ---- materials. q is a place on the thing itself, with the grain along y
struct Mat { vec3 c; float rough; float metal; vec3 glow; float bump; };
const float STEEL = 1., IRON = 2., GOLD = 3., LEATHER = 4., HIDE = 5., WOOD = 6., CLOTH = 7., BONE = 8., BRONZE = 9., STONE = 10., BLOOD = 11., EMBER = 12., FLESH = 13., PAPER = 14., GEM = 15., ICE = 16., SAND = 17., MAGIC = 18., HERB = 19., LINEN = 20., BREAD = 21., ROPE = 22., BLUE = 23., LEAD = 24., WAX = 25.;
#ifndef HUE
#define HUE hue
#endif
Mat stuff(float m, vec3 q) {
	Mat a; a.c = vec3(.5); a.rough = .7; a.metal = 0.; a.glow = vec3(0); a.bump = .0;
	float big = fbm(q * 3.) - .5, fine = noise(q * vec3(34, 3., 34)) - .5, dots = noise(q * 26.) - .5;
	int i = int(m + .5);
	if (i == 1) { a.c = vec3(.66, .70, .77) * (1. + .35 * big + .18 * fine); a.rough = .30 - .15 * big; a.metal = .9; }
	else if (i == 2) { a.c = vec3(.25, .26, .31) * (1. + .6 * big + .25 * dots); a.rough = .42; a.metal = .8; a.bump = .004; }
	else if (i == 3) { a.c = vec3(1., .66, .20) * (1. + .3 * big + .12 * fine); a.rough = .28; a.metal = .9; }
	else if (i == 4) { a.c = vec3(.50, .27, .13) * (1. + .9 * big + .10 * dots); a.rough = .50; a.bump = .0035; }
	else if (i == 5) { a.c = vec3(.235, .14, .10) * (1. + .9 * big + .10 * dots); a.rough = .46; a.bump = .0035; }
	else if (i == 6) { float r = noise(q * vec3(9, .9, 9)); r = abs(fract(r * 5.) - .5) * 2.; a.c = mix(vec3(.30, .155, .07), vec3(.56, .32, .15), r) * (1. + .5 * big + .3 * fine); a.rough = .55; a.bump = .004; }
	else if (i == 7) { a.c = vec3(.60, .10, .09) * (1. + .8 * big); a.rough = .9; a.bump = .004; }
	else if (i == 8) { a.c = vec3(.86, .79, .62) * (1. + .4 * big + .25 * fine); a.rough = .5; a.bump = .004; }
	else if (i == 9) { a.c = vec3(.66, .37, .17) * (1. + .5 * big + .15 * fine); a.rough = .36; a.metal = .85; }
	else if (i == 10) { a.c = vec3(.46, .48, .52) * (1. + .7 * big + .4 * dots); a.rough = .85; a.bump = .012; }
	else if (i == 11) { a.c = vec3(.58, .03, .045) * (1. + .6 * big); a.rough = .10; a.glow = vec3(.07, .0, .003); }
	else if (i == 12) { float k = sst(.35, .62, fbm(q * 5.)); a.c = vec3(.12, .06, .05); a.rough = .8; a.glow = mix(vec3(.7, .07, .0), vec3(1.5, .55, .07), k) * k; a.bump = .012; }
	else if (i == 13) { a.c = vec3(.66, .13, .12) * (1. + .7 * big); a.rough = .28; a.bump = .008; }
	else if (i == 14) { a.c = vec3(.90, .81, .60) * (1. + .35 * big + .12 * dots); a.rough = .85; }
	else if (i == 15) { a.c = HUE * .55; a.rough = .10; a.glow = HUE * HUE * (.35 + .9 * sst(.4, .8, fbm(q * 2.6))); }
	else if (i == 16) { a.c = vec3(.62, .86, 1.) * (1. + .5 * big); a.rough = .10; a.glow = vec3(.05, .20, .36) * (1. + 1.5 * sst(.5, .8, fbm(q * 4.))); a.bump = .006; }
	else if (i == 17) { a.c = vec3(1., .74, .34) * (1. + .4 * dots); a.rough = .9; a.glow = vec3(.30, .16, .03); }
	else if (i == 18) { a.c = HUE * .4; a.glow = HUE * .95 + .05; }
	else if (i == 19) { a.c = vec3(.24, .50, .13) * (1. + .8 * big); a.rough = .55; a.bump = .006; }
	else if (i == 20) { a.c = vec3(.86, .82, .73) * (1. + .3 * big); a.rough = .95; a.bump = .004; }
	else if (i == 21) { a.c = mix(vec3(.50, .24, .07), vec3(.90, .58, .24), sst(-.16, .12, big)); a.rough = .7; a.bump = .012; }
	else if (i == 22) { a.c = vec3(.66, .50, .28) * (1. + .5 * big); a.rough = .9; a.bump = .004; }
	else if (i == 23) { a.c = vec3(.10, .22, .62) * (1. + .6 * big); a.rough = .9; a.bump = .004; }
	else if (i == 24) { a.c = vec3(.40, .41, .47) * (1. + .6 * big + .2 * dots); a.rough = .40; a.metal = .75; a.bump = .005; }
	else if (i == 25) { a.c = vec3(.92, .84, .62) * (1. + .3 * big); a.rough = .4; a.glow = vec3(.06, .04, .01); }
	a.c = pow(max(a.c, 0.), vec3(mix(1.75, 1.3, a.metal)));
	return a;
}
//ITEM
#ifndef VIEW
#define VIEW vec3(0)
#endif
#ifndef ZOOM
#define ZOOM 1.
#endif
#ifndef SHINE
#define SHINE 1.
#endif
#ifndef RIM
#define RIM 1.
#endif
#ifndef SHIFT
#define SHIFT vec2(0)
#endif

vec3 normal(vec3 p, float e) { vec2 k = vec2(1, -1); return normalize(k.xyy * map(p + k.xyy * e).d + k.yyx * map(p + k.yyx * e).d + k.yxy * map(p + k.yxy * e).d + k.xxx * map(p + k.xxx * e).d); }
float shade(vec3 p, vec3 l) { float r = 1., t = .03; for (int i = 0; i < 22; i++) { float d = map(p + l * t).d; r = min(r, 9. * d / t); t += clamp(d, .025, .16); if (r < .01 || t > 2.2) { break; } } return clamp(r, 0., 1.); }
float nook(vec3 p, vec3 n) { float o = 0., w = 1.; for (int i = 1; i <= 5; i++) { float h = .035 * float(i) * float(i) * .55; o += (h - map(p + n * h).d) * w; w *= .72; } return clamp(1. - 2.6 * o, 0., 1.); }
// the room that metal mirrors: a big window up on the left, a dark floor, a warm wall, and the item's own glow from behind on the right
vec3 room(vec3 r, float rough) {
	float w = .05 + rough * .8; vec3 c = mix(vec3(.035, .030, .045), vec3(.20, .24, .34), sst(-.35 - w, .95, r.y)); c *= 1. - .55 * sst(.30 + w, .0, abs(r.y + .12));
	c += vec3(1.9, 1.75, 1.5) * sst(.80 - w * .9, .93 + w * .2, dot(r, normalize(vec3(-.55, .72, .5)))) * (1. - .55 * rough);
	c += vec3(.75, .8, .95) * sst(.90 - w, 1., dot(r, normalize(vec3(.75, .35, .55)))) * .7;
	c += HUE * 1.15 * sst(.35 - w, 1., dot(r, normalize(vec3(.8, -.15, -.35))));
	c += vec3(.55, .32, .16) * sst(.2, 1., dot(r, normalize(vec3(-.3, -.9, .3)))) * .6; return c;
}

void fragment() {
	vec2 uv = (UV * 2. - 1.) * vec2(1, -1); vec3 v = VIEW; float yaw = -v.x, pitch = -v.y, roll = v.z;
	// turn(x) takes a direction on the screen to the thing's own axes, and back(x) the other way
	mat3 M = mat3(vec3(cos(yaw), 0, -sin(yaw)), vec3(0, 1, 0), vec3(sin(yaw), 0, cos(yaw))) * mat3(vec3(1, 0, 0), vec3(0, cos(pitch), sin(pitch)), vec3(0, -sin(pitch), cos(pitch))) * mat3(vec3(cos(roll), sin(roll), 0), vec3(-sin(roll), cos(roll), 0), vec3(0, 0, 1)); mat3 W = transpose(M);
	vec2 s = (uv - SHIFT) * 1.08 / ZOOM; vec3 ro = M * vec3(0, 0, 6.), rd = M * normalize(vec3(s, -6.));
	vec3 L = M * normalize(vec3(-.55, .78, .62)), F = M * normalize(vec3(.8, .1, .55)), K = M * normalize(vec3(.72, .18, -.62)), K2 = M * normalize(vec3(-.75, .45, -.55));

	// the background: a dark wall, a glow behind the thing, and rays when it is one of the strongest
	vec2 g = uv - SHIFT * .5; float r = length(g), an = atan(g.x, g.y), st = fbm(vec3(uv * 2.2 + 3., 1.)), br = fbm(vec3(rot(.7) * uv * vec2(1.6, 7.), 4.));
	vec3 deep = mix(vec3(.030, .036, .048), HUE * .10, .55);
	float lit = tier < 1.5 ? .13 : tier < 2.5 ? .27 : .46;
	vec3 bg = deep * (.75 + .9 * st) + HUE * lit * exp(-r * r * (tier > 2.5 ? 1.7 : 2.4)) * (.55 + .9 * br);
	if (tier > 2.5) { vec3 k = vec3(g / max(r, .01), 0.); float ray = noise(k * 3.4 + 9.) * .6 + noise(k * 9. + 3.) * .4; bg += (HUE * .85 + .15) * .42 * sst(.46, .78, ray) * exp(-r * 1.3); }
	bg *= 1. - .62 * sst(.75, 1.45, r);

	float air = 0.;
#ifdef BEHIND
	{ vec3 c = bg; behind(s, c); vec3 k = c - bg; air = clamp(max(k.r, max(k.g, k.b)) * 1.5, 0., 1.); bg = c; }
#endif

	// walk along the ray until it meets the thing
	float t = 4., hit = 0.; Hit h;
	for (int i = 0; i < 170; i++) { h = map(ro + rd * t); if (h.d < .0012) { hit = 1.; break; } t += h.d * .72; if (t > 8.2) { break; } }
	vec3 col = bg; float mask = max(hit, .5 * air);
	if (hit > .5) {
		vec3 p = ro + rd * t, n = normal(p, .0015); Mat a = stuff(h.m, h.q);
#ifdef PAINT
		paint(h.m, h.q, p, n, a);
#endif
		if (a.metal > .5) { vec3 k = vec3(noise(h.q * 4.), noise(h.q * 4. + 9.), noise(h.q * 4. + 21.)) - .5; n = normalize(n + k * .20); }   // beaten by hand, so no side of it is quite flat
		if (a.bump > 0.) { float e = .012, f = 15.; vec3 k = vec3(fbm((h.q + vec3(e, 0, 0)) * f), fbm((h.q + vec3(0, e, 0)) * f), fbm((h.q + vec3(0, 0, e)) * f)) - fbm(h.q * f); n = normalize(n - (k - n * dot(k, n)) * a.bump / e * 2.2); }
		float e = .030, lap = (map(p + M * vec3(e, 0, 0)).d + map(p - M * vec3(e, 0, 0)).d + map(p + M * vec3(0, e, 0)).d + map(p - M * vec3(0, e, 0)).d) / e;
		float worn = sst(.35, 1.3, lap), dug = sst(-.10, -.9, lap);
		float ao = nook(p, n), sh = shade(p + n * .006, L), nv = clamp(-dot(n, rd), 0., 1.), nl = dot(n, L);
		// painted edges: lighter where an edge is rubbed, darker in the grooves
		a.c *= mix(vec3(1), vec3(.42, .36, .44), dug * .8); a.c = mix(a.c, a.c * 1.5 + .05 * a.metal, worn * (.35 + .5 * a.metal));
		float dif = clamp(nl * .78 + .22, 0., 1.) * mix(.28, 1., sh);
		vec3 amb = mix(vec3(.085, .065, .085), vec3(.17, .20, .29), (W * n).y * .5 + .5) * mix(.35, 1., ao);
		vec3 light = vec3(1.62, 1.47, 1.25) * dif * mix(.6, 1., ao) + amb + vec3(.20, .24, .36) * clamp(dot(n, F), 0., 1.) * ao;
		vec3 hv = normalize(L - rd); float gl = mix(140., 6., sqrt(a.rough)), sp = pow(clamp(dot(n, hv), 0., 1.), gl) * mix(1.7, .10, sqrt(a.rough)) * mix(.3, 1., sh);
		float fr = pow(1. - nv, 4.); vec3 ref = room(W * reflect(rd, n), a.rough) * mix(.25, 1., ao) * mix(.55, 1., sh);
		vec3 f0 = mix(vec3(.04), a.c, a.metal); vec3 o = a.c * light * (1. - .82 * a.metal) + ref * (f0 + (1. - f0) * fr * (1. - a.rough)) * mix(.45, 1.05, a.metal) + sp * mix(vec3(1), a.c * 1.6, a.metal) * vec3(1., .95, .85) * .9;
		// light from behind, in the glow's colour: what makes it stand out at the size of a thumbnail
		float rim = pow(1. - nv, 2.4); o += (HUE * .8 + .2) * rim * sst(-.1, .7, dot(n, K)) * 1.5 * RIM * mix(.5, 1., ao); o += vec3(.75, .85, 1.) * rim * sst(.0, .8, dot(n, K2)) * .5 * mix(.4, 1., ao);
		col = o + a.glow;
	}
#ifdef GLASS
	{ float u = 4., got = 0.; for (int i = 0; i < 90; i++) { float d = glass(ro + rd * u); if (d < .0015) { got = 1.; break; } u += d * .85; if (u > t || u > 8.) { break; } }
	if (got > .5 && u < t) {
		vec3 p = ro + rd * u; vec2 k = vec2(1, -1) * .002; vec3 n = normalize(k.xyy * glass(p + k.xyy) + k.yyx * glass(p + k.yyx) + k.yxy * glass(p + k.yxy) + k.xxx * glass(p + k.xxx)); float nv = clamp(-dot(n, rd), 0., 1.), fr = pow(1. - nv, 2.6);
		col = mix(col * vec3(.90, .95, 1.), vec3(.62, .74, .86) * .8 + HUE * .25, fr * .75) + room(W * reflect(rd, n), .04) * (.07 + .75 * fr) * SHINE + (pow(clamp(dot(n, normalize(L - rd)), 0., 1.), 90.) * 1.6 + pow(clamp(dot(n, normalize(F - rd)), 0., 1.), 60.) * .35) * SHINE;
		mask = 1.;
	} }
#endif
#ifdef HAZE
	{ float a = 1.; vec3 add_up = vec3(0); float j = hash(vec3(uv * 91., 3.)); for (int i = 0; i < 64; i++) { float u = 4.4 + (float(i) + j) * 3.2 / 64.; if (u > t) { break; } vec4 f = haze(ro + rd * u); add_up += f.rgb * f.a * .05; a *= 1. - clamp(f.a * .02, 0., 1.); } col = col * a + add_up; mask = max(mask, .5 * clamp(max(add_up.r, max(add_up.g, add_up.b)) * 2., 0., 1.)); }
#endif
#ifdef BEFORE
	{ vec3 c = col; before(s, c); vec3 k = c - col; mask = max(mask, .5 * clamp(max(k.r, max(k.g, k.b)) * 1.5, 0., 1.)); col = c; }
#endif
	col = max(col, 0.); col = (col * (2.51 * col + .03)) / (col * (2.43 * col + .59) + .14);   // like film: bright places roll off instead of burning out
	col = pow(clamp(col, 0., 1.), vec3(1. / 2.2)); float lum = dot(col, vec3(.3, .59, .11)); col = clamp(mix(vec3(lum), col, 1.18), 0., 1.);
	COLOR = vec4(col, mask);   // the second pass draws the dark line round whatever is marked here
}
