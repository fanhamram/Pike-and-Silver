// A tenth of whatever they had saved up, and it burns.
#define VIEW vec3(.10, .08, .10)
#define SHIFT vec2(.0, -.10)
#define ZOOM 1.0
#define SHINE 1.2
float tear(vec3 p) { float y = p.y + .12; float k = sst(-.1, 1.0, y); float r = length(p.xz); float d = length(vec3(p.x, y * mix(1., .55, step(0., y)), p.z)) - .56 * (1. - .62 * k); return smin(d, cap(p, vec3(0, .45, 0), vec3(.05, .84, 0), .135, .010), .14) * .75; }
float glass(vec3 p) { return tear(p); }
Hit map(vec3 p) { Hit h = none(); float in_ = tear(p) + .05; float lev = p.y - .18 - .05 * sin(p.x * 6. + 1.) - .03 * sin(p.z * 9.); add(h, max(in_, lev), MAGIC, p); vec3 b = p - vec3(.02, -.16, .30); b = p - vec3(.02, -.16, .0); add(h, length(p - vec3(.0, -.20, .36)) - .235, STEEL, p); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == MAGIC) { vec3 w = vec3(.08, .30, 1.); float v = fbm(p * 3. + 2.); a.c = w * .3; a.glow = mix(w * .55, vec3(.45, .80, 1.3), sst(.5, .75, v)) * mix(.55, 1.2, sst(-.7, .2, p.y)); a.rough = .15; } if (m == STEEL) { vec2 k = p.xy - vec2(.0, -.19); float cr = min(max(abs(k.x) - .030, abs(k.y) - .145), max(abs(k.y - .035) - .030, abs(k.x) - .110)); a.c = mix(vec3(.86, .88, .95), vec3(.12, .10, .2), sst(.008, -.008, cr)); a.rough = .22; } }
void behind(vec2 u, inout vec3 c) { vec2 f = fire(u - vec2(-.02, -.62), .74, 1.85, 5.), g = fire(u - vec2(.04, -.62), .62, 1.5, 9.); c = mix(c, ghost(HUE, f.x * .7), f.y); c = mix(c, ghost(HUE, .2 + .7 * g.x), g.y * .8); }
void before(vec2 u, inout vec3 c) { vec2 f = fire(u - vec2(-.44, -.72), .30, .85, 3.), g = fire(u - vec2(.44, -.74), .30, .72, 7.), e = fire(u - vec2(.0, -.90), .52, .48, 12.); f = max(f, max(g, e)); c = mix(c, ghost(HUE, .15 + .8 * f.x), f.y * .85); for (int i = 0; i < 9; i++) { float k = float(i); vec2 o = vec2(1.5 * (hash(vec3(k, 1., 2.)) - .5), .1 + .95 * hash(vec3(k, 2., 2.))); float r = .016 + .018 * hash(vec3(k, 3., 2.)); c += (vec3(.3, .55, 1.) + .3) * 1.1 * sst(r, r * .3, length(u - o)); } }
