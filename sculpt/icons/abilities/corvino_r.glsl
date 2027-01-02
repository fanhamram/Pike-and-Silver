// One ball of silver, with a cross cut into it, and the blessing still on it.
#define VIEW vec3(.22, .10, .0)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); float d = length(p) - .50; vec2 k = p.xy - vec2(.0, .02); float cr = min(max(abs(k.x) - .060 - .05 * sst(.20, .36, abs(k.y)), abs(k.y) - .36), max(abs(k.y - .07) - .060 - .05 * sst(.16, .30, abs(k.x)), abs(k.x) - .30)); d = smax(d, -max(cr, -p.z + .2) - .0, .02); d = max(d, -max(max(cr, .2 - p.z), .44 - length(p))); add(h, d * .8, STEEL, p); add(h, length(p) - .455, GOLD, p); add(h, max(abs(length(p) - .50) - .018, abs(p.y + .36) - .030) * .8, GOLD, p); 
	vec3 q = p - vec3(0, 0, -.28); float n = 24., a = atan(q.x, q.y), i = floor(a / (2. * PI) * n + .5), L = mod(i, 2.) < .5 ? 1.02 : .80; vec3 f = fanz(q, n); float w = .105 * (1. - f.y / L) + .002; w += .018 * sin(f.y * 16.) * step(mod(i, 2.), .5) * 0.; add(h, max(edge(f.x, f.z, max(w, .004), .030), max(.55 - f.y, f.y - L)) * .6, GOLD, f); add(h, max(abs(length(q.xy) - .62) - .050, abs(q.z) - .045) * .8, GOLD, q); vec3 g = fanz(q, 12.); add(h, length(g - vec3(0, .62, .05)) - .038, BLOOD, g); return h;    // the rays of a monstrance
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STEEL) { a.c = vec3(.86, .88, .95); a.rough = .22; } if (m == GOLD && length(p) > .55) { a.glow = vec3(.50, .27, .06); a.rough = .35; } if (m == GOLD && length(p) < .47) { a.glow = vec3(1.1, .62, .14); } }
void behind(vec2 u, inout vec3 c) { float r = length(u); c += HUE * .25 * exp(-r * r * 1.6); }
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(-.20, .24); c += vec3(1.2, 1.1, 1.) * .8 * burst(rot(.4) * k, 4., .22, .02); k = u - vec2(.55, .60); c += vec3(1.2, 1.1, .9) * burst(k, 4., .24, .02); k = u - vec2(-.72, -.42); c += vec3(1.2, 1.1, .9) * .8 * burst(k, 4., .17, .015); }
