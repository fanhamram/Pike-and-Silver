// A stone saint with its mouth locked.
#define VIEW vec3(-.32, .04, .04)
#define SHIFT vec2(.0, -.04)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); vec3 q = vec3(abs(p.x), p.yz); float d = ell(q - vec3(0, .22, -.10), vec3(.56, .66, .60)); d = smin(d, ell(q - vec3(0, -.28, .08), vec3(.40, .46, .44)), .22); d = smin(d, ell(q - vec3(.25, -.05, .30), vec3(.16, .15, .14)), .12); d = smin(d, ell(q - vec3(0, -.60, .36), vec3(.15, .12, .12)), .10);
	d = smin(d, cap(q, vec3(.05, .27, .46), vec3(.36, .25, .30), .065, .055), .07); d = smax(d, -ell(q - vec3(.21, .12, .54), vec3(.135, .085, .10)), .06); add(h, 1e3, STONE, p); d = smin(d, ell(q - vec3(.205, .115, .405), vec3(.115, .075, .08)), .015); d = smax(d, -(length(vec2(q.y - .075 - .9 * (q.x - .205) * (q.x - .205), max(abs(q.x - .205) - .10, 0.))) - .010 - 9. * step(q.z, .3) * -1.), .02);
	d = smin(d, cap(p, vec3(0, .24, .48), vec3(0, -.04, .66), .050, .078), .05); d = smin(d, ell(q - vec3(.055, -.065, .58), vec3(.065, .050, .07)), .03); add(h, d * .75, STONE, p); add(h, ell(p - vec3(0, .42, -.22), vec3(.64, .64, .62)) + .03 * sin(atan(p.x, p.z) * 1.) + 9. * step(.26 + .30 * p.x * p.x - .2, p.z - .0 + (p.y - .45) * -.9) , STONE, p * 1.3);
	float y = p.y + .285 + .06 * p.z; float a = atan(p.x, p.z + .1); float band = max(abs(y) - .115, d - .045); add(h, band * .7, IRON, p); add(h, max(abs(abs(y) - .105) - .020, d - .065) * .7, IRON, p); vec3 s = vec3((fract(a * 3.2) - .5) / 3.2 * .55, y, d - .05); add(h, (length(s) - .035) * .6 + 9. * step(p.z, .0), GOLD, p);
	vec3 l = p - vec3(.0, -.50, .74); add(h, box(l, vec3(.190, .165, .085), .05), GOLD, l); float t = max(abs(length(l.xy - vec2(0, .17)) - .115) - .032, -l.y + .1); add(h, max(length(vec2(length(l.xy - vec2(0, .17)) - .115, l.z)) - .034, -l.y + .13) * .9, STEEL, l); add(h, max(min(length(l.xy - vec2(0, .035)) - .038, box2(l.xy - vec2(0, -.04), vec2(.016, .060), .004)), abs(l.z - .08) - .012) * .8, HIDE, l); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STONE) { a.c = vec3(.27, .255, .30) * (.55 + .8 * fbm(p * 3.)); a.rough = .7; a.bump = .005; } if (m == IRON) { a.c *= 1.3; } if (m == HIDE) { a.c = vec3(.01); } }
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(-.20, -.50); c += (HUE * 1.1 + .4) * .8 * burst(rot(.3) * k, 4., .26, .02); }
