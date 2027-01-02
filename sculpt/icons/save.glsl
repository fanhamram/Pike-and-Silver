#define VIEW vec3(-.42, .06, .08)
#define HUE vec3(.16, .78, .50)
#define ZOOM .98
void arrow(inout Hit h, vec3 p, vec3 at, vec3 d, float l) { vec3 y = normalize(d), x = normalize(cross(y, vec3(0, 1, .2))), z = cross(x, y); vec3 q = p - at; q = vec3(dot(q, x), dot(q, y), dot(q, z)); add(h, cyl(q - vec3(0, l * .5, 0), .024, l * .5, .004), WOOD, q); vec3 f = fan(q, 3.); add(h, max(box(f - vec3(0, l - .10, .055), vec3(.008, .12, .055), .006), 0. * f.y), CLOTH, f); }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p; q.z += .55 * q.x * q.x; float top = smax(abs(q.x) - .60, q.y - .92 + .35 * q.x * q.x, .08), d = smax(top, -q.y - .96 + .25 * q.x * q.x, .08); d = max(d, -(length(q.xy - vec2(.66, .66)) - .15));    // somebody has taken a bite out of it
	add(h, ext(d, q.z, .060, .02) * .75, WOOD, q); add(h, max(ext(d, q.z, .095, .02), -d - .085) * .75, IRON, q); add(h, max(max(abs(abs(q.y - .02) - .52) - .065, abs(q.z) - .085), d) * .75, IRON, q); add(h, max(max(abs(q.x) - .065, abs(q.z) - .085), d) * .75, IRON, q);
	float r = length(q.xy - vec2(0, .02)); add(h, ell(q - vec3(0, .02, .07), vec3(.27, .27, .19)), GOLD, q); add(h, torz(q - vec3(0, .02, .09), .29, .045) * .8, IRON, q); vec3 k = vec3(abs(q.x), abs(q.y - .02), q.z); add(h, length(k - vec3(.50, .52, .09)) - .045, GOLD, q); add(h, length(k - vec3(.0, .52, .09)) - .050, GOLD, q); add(h, length(k - vec3(0., .84, .09)) - .040, GOLD, q);
	arrow(h, p, vec3(-.32, .30, .0), vec3(-.35, .30, 1.), .72); arrow(h, p, vec3(.34, .22, .0), vec3(.75, .55, 1.), .62); arrow(h, p, vec3(-.28, -.66, .0), vec3(-.55, .05, 1.), .60);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == WOOD) { float pl = abs(fract(q.x * 4.) - .5); a.c *= mix(.35, 1., sst(.01, .05, pl)); } }
