// What his pictures share: a turned pipe of dark wood with rings of horn, the tartan, and notes as they were written then.
void pipe(inout Hit h, vec3 p, float L, float r) {   // a drone standing on (0,0,0), L tall, its bell on top
	add(h, cap(p, vec3(0, .0, 0), vec3(0, L, 0), r * .74, r * .66), WOOD, p); add(h, cyl(p - vec3(0, L * .10, 0), r * 1.15, .060, .025), BONE, p); add(h, cyl(p - vec3(0, L * .46, 0), r * 1.12, .055, .025), BONE, p); add(h, cyl(p - vec3(0, L * .54, 0), r * .92, .045, .01), STEEL, p);
	vec3 b = p - vec3(0, L * .90, 0); add(h, max(cone(b, L * .10, r * .80, r * 1.45, .02), -cyl(b - vec3(0, L * .10, 0), r * .80, .10, .01)), WOOD, p); add(h, tor(b - vec3(0, L * .10, 0), r * 1.22, r * .34), BONE, p);
}
vec3 tartan(vec2 p) { vec2 q = abs(fract(p) - .5) * 2.; vec3 a = vec3(.20, .07, .42), b = vec3(.07, .20, .52); vec3 c = .5 * (mix(a, b, sst(.42, .46, q.x)) + mix(a, b, sst(.42, .46, q.y))); c *= 1. - .45 * (sst(.10, .06, abs(q.x - .72)) + sst(.10, .06, abs(q.y - .72))); return c + vec3(.75, .45, .06) * .6 * (sst(.05, .02, q.x) + sst(.05, .02, q.y)); }
float lozenge(vec2 u, float s) { float a = atan(u.x, u.y); float d = (abs(u.x) * .86 + abs(u.y)) - s; return min(d * .72, max(abs(u.x) - s * .13, max(-u.y + s * .6, u.y - s * 3.1))); }   // its stem goes up
void notes(vec2 u, inout vec3 c, vec3 w, vec2 at, float s, float lean) { float d = lozenge(rot(lean) * (u - at), s); c = mix(c, c * .25, .8 * sst(.05, .0, d)); c = mix(c, w, sst(.010, -.010, d)); }
