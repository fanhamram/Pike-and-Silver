// A weighted net, on its way down.
#define VIEW vec3(.24, -.16, .14)
#define SHIFT vec2(.0, .06)
#define ZOOM .90
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.52, 0); float a = atan(q.x, q.z), y = clamp(q.y / 1.30, 0., 1.), hem = .10 * abs(sin(a * 5.)) - .04; float R = .98 * pow(max(1. - pow(y, 1.7), .0), .62) + .02; float r = length(q.xz), s = (r - R) * .62; if (y > .72) { s = (length(q * vec3(1., .78, 1.)) - 1.02) * .7; }
	float n = 20., g = a / (2. * PI) * n, v = acos(clamp(q.y / 1.34, 0., 1.)) * 7.5; vec2 k = vec2(g + v * .5, g - v * .5) ; k = abs(fract(k) - .5); float cell = 2. * PI * max(R, .12) / n; float l = min(.5 - k.x, .5 - k.y) * cell * 1.25; float d = length(vec2(l, s)) - .026; d = max(d, -q.y + hem); add(h, d * .55, ROPE, q);
	float kn = length(vec2(length(vec2(.5 - k.x, .5 - k.y)) * cell * 1.1, s)) - .042; add(h, max(kn, -q.y + hem) * .5, ROPE, q); add(h, (length(vec2(r - .985, q.y - .03 - hem)) - .034) * .6, LEATHER, q); vec3 f = fan(q, 10.); float i = floor(a / (2. * PI) * 10. + .5); add(h, length((f - vec3(0, -.10, 1.0)) * vec3(1., .85, 1.)) - .085, LEAD, f + i); add(h, cap(f, vec3(0, .0, .99), vec3(0, -.06, 1.0), .018, .018), ROPE, f); add(h, tor(q - vec3(0, 1.32, 0), .08, .030), LEATHER, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == ROPE) { a.c *= 1.3; } if (m == LEAD) { a.c *= 1.3; } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 7; i++) { float f = float(i), x = -.96 + .32 * f; c += (HUE * .95 + .05) * streak(u, vec2(x, -.10 + .25 * sin(f * 2.3)), vec2(x * .8, 1.4), .05); } float r = length(u - vec2(0, .05)); c += HUE * .35 * exp(-r * r * 2.); }
