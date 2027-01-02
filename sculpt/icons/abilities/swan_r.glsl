// One of the wagons that no army got past for fifteen years.
#define VIEW vec3(-.42, .20, .0)
#define SHIFT vec2(.02, -.10)
#define ZOOM .78
void wheel(inout Hit h, vec3 p, float R) { add(h, max(abs(length(p.xy) - R + .05) - .055, abs(p.z) - .060) * .85, WOOD, p * 2.); add(h, max(abs(length(p.xy) - R) - .020, abs(p.z) - .070) * .85, IRON, p); vec3 f = fanz(p, 10.); add(h, cap(f, vec3(0), vec3(0, R - .06, 0), .036, .030), WOOD, f); add(h, cyl(p.xzy, .095, .12, .03), IRON, p); }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .0, 0); float wall = box(q - vec3(0, .16, .30), vec3(1.05, .50, .045), .02); float pl = (.5 - abs(fract((q.y + .34) / .25) - .5)) * .25; wall = max(wall, .010 - pl); for (int i = 0; i < 3; i++) { vec2 k = q.xy - vec2(-.62 + .62 * float(i), .20); wall = max(wall, -box2(k, vec2(.050, .145), .04)); } add(h, wall * .8, WOOD, q.yxz * 1.0 + floor((q.y + .34) / .25) * 3.);
	add(h, box(q - vec3(0, .16, .18), vec3(1.0, .48, .02), .01), HIDE, q); for (int i = 0; i < 4; i++) { add(h, box(q - vec3(-.96 + .64 * float(i), .18, .36), vec3(.055, .56, .035), .02), WOOD, q + float(i)); for (int j = 0; j < 2; j++) { add(h, length(q - vec3(-.96 + .64 * float(i), .44 - .52 * float(j), .40)) - .036, IRON, q); } }
	add(h, box(q - vec3(0, -.42, .0), vec3(1.12, .060, .36), .03), WOOD, q.yxz); wheel(h, q - vec3(-.66, -.52, .46), .40); wheel(h, q - vec3(.66, -.52, .46), .40); wheel(h, q - vec3(-.66, -.52, -.46), .40); wheel(h, q - vec3(.66, -.52, -.46), .40); add(h, box(q - vec3(0, .16, -.36), vec3(1.05, .40, .04), .02), WOOD, q.yxz);
	add(h, cap(q, vec3(-.30, .5, .0), vec3(-.30, 1.30, .0), .032, .028), WOOD, q); float x = q.x + .30, wv = .05 * sin(x * 8.); float fl = tri2(vec2(x, q.y), vec2(.02, 1.28), vec2(.02, .84), vec2(.86, 1.06 + .03 * sin(x * 7.))); add(h, ext(fl, q.z - wv, .016, .008) * .7, LINEN, q); return h;
}
float cup(vec2 p) { float b = max(ell(vec3(p - vec2(0, .10), 0), vec3(.14, .17, 1.)), p.y - .11); b = min(b, box2(p - vec2(0, -.12), vec2(.026, .09), .01)); return min(b, max(ell(vec3(p - vec2(0, -.23), 0), vec3(.11, .07, 1.)), -p.y - .23)); }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == LINEN) { a.c = mix(a.c, vec3(.48, .02, .02), sst(.008, -.008, cup((p.xy - vec2(-.10, 1.08)) * 1.05) )); } if (m == HIDE) { a.c = vec3(.02); a.glow = vec3(1.2, .5, .1) * .7; } if (m == WOOD) { a.c *= .95; } }
void behind(vec2 u, inout vec3 c) { vec2 k = (u - vec2(0, -.62)) * vec2(1., 2.6); float r = length(k); c += (HUE * 1.2 + .1) * sst(.10, .0, abs(r - 1.12)); }
void before(vec2 u, inout vec3 c) { vec2 k = (u - vec2(0, -.62)) * vec2(1., 2.6); float r = length(k); c += (HUE * 1.2 + .2) * sst(.10, .0, abs(r - 1.12)) * sst(.1, -.4, k.y); }
