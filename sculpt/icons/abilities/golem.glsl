// What he is made of: river clay that has dried and split over a fire, tiles from the roof he lay under, and cobbles for knuckles.
const float CLAY = 30., TILE = 31., COBBLE = 32., RIVER = 33., EARTH = 34., WHITE = 35.;      // RIVER is his boulder, WHITE the slip of parchment
vec2 split(vec3 x) {   // how near a border between two lumps, 0 on it, and a number of the lump's own
	vec3 i = floor(x), f = fract(x); float a = 9., b = 9., w = 0.;
	for (int n = 0; n < 27; n++) { vec3 g = vec3(float(n % 3), float(n / 3 % 3), float(n / 9)) - 1., c = i + g; vec3 o = vec3(hash(c + 3.7), hash(c + 11.3), hash(c + 23.9)); float d = length(g + o - f); if (d < a) { b = a; a = d; w = o.x; } else if (d < b) { b = d; } }
	return vec2(b - a, w);
}
void clay(float m, vec3 q, vec3 p, inout Mat a) {
	if (m == CLAY) { vec2 s = split(q * 2.1 + .25 * fbm(q * 4.)); float v = fbm(q * 4.); vec3 c = mix(vec3(.13, .16, .23), vec3(.62, .60, .53), sst(.25, .75, v * .6 + .4 * s.y)); a.c = c * (.85 + .3 * noise(q * 30.)); a.c *= mix(.25, 1., sst(.02, .12, s.x)); a.rough = .8; a.metal = 0.; a.bump = .010; float on = sst(.085, .02, s.x) * sst(.40, .56, fbm(q * 1.7 + 5.)); a.glow = mix(vec3(.9, .12, .0), vec3(2.4, 1.25, .30), sst(.05, .0, s.x)) * on; }
	if (m == TILE) { float v = hash(floor(q * 1.01 + .5) + 2.); a.c = mix(vec3(.50, .10, .04), vec3(.86, .34, .13), v * .7 + .3 * fbm(q * 7.)); a.rough = .7; a.metal = 0.; a.bump = .005; }
	if (m == COBBLE) { a.c = vec3(.30, .33, .40) * (.7 + .7 * fbm(q * 3.)); a.rough = .45; a.metal = 0.; a.bump = .004; }
	if (m == RIVER) { float v = fbm(q * vec3(2., 6., 2.)); a.c = mix(vec3(.14, .15, .20), vec3(.52, .53, .52), v); vec2 s = split(q * 1.25 + .4 * fbm(q * 3.)); a.c *= mix(.3, 1., sst(.0, .05, s.x)); a.rough = .85; a.metal = 0.; a.bump = .012; }
	if (m == EARTH) { a.c = mix(vec3(.075, .045, .035), vec3(.30, .19, .11), fbm(q * 6.)); a.rough = .95; a.metal = 0.; a.bump = .014; }
	if (m == WHITE) { a.c = vec3(.90, .84, .68); a.rough = .8; a.metal = 0.; a.glow = vec3(.08, .07, .05); }
}
// His fist, the palm toward you and the knuckles down, about 1 wide, with the arm going up out of the picture.
void fist(inout Hit h, vec3 q, float seed) {
	float d = box(q - vec3(.0, .14, -.08), vec3(.47, .34, .28), .16); d = smin(d, cap(q, vec3(.02, .40, -.06), vec3(.04, 1.9, -.25), .30, .47), .10);
	float ar = atan(q.x, q.z + .1); d += .022 * sin(ar * 5. + q.y * 7. + seed); add(h, d * .7, CLAY, q * 1.1 + seed);
	for (int i = 0; i < 4; i++) { float f = float(i), x = -.375 + .250 * f, l = .02 * sin(f * 2.1 + .5 + seed); float s = cap(q, vec3(x, -.30 - l, -.10), vec3(x, -.30 - l, .15), .142, .140); s = smin(s, cap(q, vec3(x, -.28 - l, .19), vec3(x * .98, .05, .25), .134, .114), .03); add(h, s * .8, CLAY, q * 1.1 + f * 3. + seed); add(h, ell(q - vec3(x, -.36 - l, -.02), vec3(.115, .105, .15)), COBBLE, q * 2. + f); }
	add(h, cap(q, vec3(-.50, .36, .10), vec3(-.36, .17, .38), .150, .135) * .8, CLAY, q * 1.1 + 5.); add(h, cap(q, vec3(-.36, .17, .38), vec3(.06, .04, .45), .130, .105) * .8, CLAY, q * 1.1 + 7.);
}
// A tile hanging on him: its foot round, like a beaver's tail. z is out of the wall it hangs on.
float tile(vec3 p, float w) { return ext(box2(p.xy - vec2(0, .06), vec2(w, w * 1.1), w * .95), p.z - .10 * p.y * -1., .022, .012); }
// The word on his brow, emet, read from the right: each letter about .6 wide and tall.
float word(vec2 p) {
	vec2 a = p - vec2(.72, 0), b = p, c = p + vec2(.72, 0); float d = seg2(a, vec2(-.26, .30), vec2(.26, -.30)); d = min(d, seg2(a, vec2(.24, .30), vec2(.20, .12))); d = min(d, seg2(a, vec2(.20, .12), vec2(.05, -.04))); d = min(d, seg2(a, vec2(-.10, .10), vec2(-.25, -.06))); d = min(d, seg2(a, vec2(-.25, -.06), vec2(-.23, -.30)));
	d = min(d, seg2(b, vec2(-.28, .30), vec2(-.15, .10))); d = min(d, seg2(b, vec2(-.15, .10), vec2(-.27, -.30))); d = min(d, seg2(b, vec2(-.15, .10), vec2(.02, .28))); d = min(d, seg2(b, vec2(.02, .28), vec2(.18, .28))); d = min(d, seg2(b, vec2(.18, .28), vec2(.27, .12))); d = min(d, seg2(b, vec2(.27, .12), vec2(.27, -.30))); d = min(d, seg2(b, vec2(.27, -.30), vec2(-.03, -.30)));
	d = min(d, seg2(c, vec2(-.28, .29), vec2(.18, .29))); d = min(d, seg2(c, vec2(.18, .29), vec2(.27, .16))); d = min(d, seg2(c, vec2(.27, .16), vec2(.27, -.30))); d = min(d, seg2(c, vec2(-.15, .29), vec2(-.16, -.28))); return min(d, seg2(c, vec2(-.16, -.28), vec2(-.30, -.30)));
}
// Broken ground seen from a little above, its top at y = 0: cracks run out from (0,0) with fire at the bottom of them.
float cracks(vec2 o) { float r = length(o), a = atan(o.x, o.y); return abs(sin(a * 3.5 + 1.1 * sin(r * 5.) + .4 * sin(r * 17.))) * r * .30; }
float broken(vec3 p, float lip) { float r = length(p.xz), a = atan(p.x, p.z), e = p.y - .05 * (fbm(p * 4.) - .5) - .18 * sst(.28, .0, abs(r - lip)) * (.4 + fbm(vec3(a * 3., 1., 1.))); return max(e, -max(cracks(p.xz) - .050 * sst(1.7, .2, r), -p.y - .30)); }
void clods(vec2 u, vec2 at, float seed, inout vec3 c) {
	for (int i = 0; i < 12; i++) { float f = float(i) + seed, s = mod(f, 2.) < 1. ? -1. : 1.; vec2 o = at + vec2(s * (.50 + .46 * hash(vec3(f, 4., 8.))), .60 * hash(vec3(f, 1., 8.))); float q = .035 + .050 * hash(vec3(f, 2., 8.)), t = tri2(rot(f * 1.7) * (u - o), vec2(-q, -q), vec2(q * 1.2, -q * .6), vec2(0, q * 1.3)); c = mix(c, vec3(.02), sst(.022, .004, t) * .8); c = mix(c, vec3(.26, .20, .16) * (.7 + hash(vec3(f, 3., 8.))), sst(.006, -.008, t)); }
}
