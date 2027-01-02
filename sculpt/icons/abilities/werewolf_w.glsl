//use abilities/wolfe.glsl
// The last thing you see.
#define VIEW vec3(.0, .0, .0)
#define HUE vec3(.95, .20, .06)
#define ZOOM 1.14
void row(inout Hit h, vec3 p, float s) {   // one jaw: an arch of gum with the teeth pointing in, big at the eye teeth
	vec3 q = vec3(p.x, p.y * s, p.z); vec2 e = q.xy / vec2(.80, .62); float a = atan(e.x, e.y), R = length(e); float gum = length(vec2((R - 1.) * .68, q.z - .10 * cos(a * 1.5))) - .085; gum = max(gum, -q.y - .12); add(h, gum * .8, FLESH, q);
	float n = 13., w = 3.3 / n, i = clamp(floor(a / w + .5), -6., 6.), b = i * w; vec2 at = vec2(sin(b), cos(b)) * vec2(.80, .62) * .93, in_ = -normalize(vec2(sin(b) * .35, 1.)); float big = abs(abs(i) - 2.) < .5 ? 1. : 0., L = mix(.21, .48, big) * (1. - .22 * sst(3., 6., abs(i))), r = mix(.070, .100, big); float d = 1e3; for (int j = -1; j <= 1; j++) { float i2 = clamp(i + float(j), -6., 6.), b2 = i2 * w, g = abs(abs(i2) - 2.) < .5 ? 1. : 0., L2 = mix(.21, .48, g) * (1. - .22 * sst(3., 6., abs(i2))), r2 = mix(.072, .105, g); vec2 a2 = vec2(sin(b2), cos(b2)) * vec2(.80, .62) * .94, n2 = -normalize(vec2(sin(b2) * .35, 1.)); float zz = .12 * cos(b2 * 1.5) + .02; d = min(d, cap(q, vec3(a2, zz), vec3(a2 + n2 * L2, zz + .05), r2, .006)); } add(h, d * .85, BONE, q.yxz);
}
Hit map(vec3 p) {
	Hit h = none(); row(h, p - vec3(0, .10, 0), 1.); row(h, p - vec3(0, -.10, -.02), -1.); float R = length(p.xy / vec2(.90, .82)); float a = atan(p.x, p.y), t = .10 * abs(sin(a * 9. + 2. * sin(a * 2.))) + .05 * abs(sin(a * 17.)); add(h, max(length(vec2((R - 1.10 - t) * .8, p.z + .16)) - .24, -1e3) * .6, FUR, p); float u; add(h, bez(p, vec3(0, -.55, -.55), vec3(0, -.18, -.20), vec3(.06, -.34, .22), .26, .15, u), FLESH + .2, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == FUR) { a.c = mix(vec3(.02, .018, .024), vec3(.15, .14, .15), fbm(vec3(atan(p.x, p.y) * 9., length(p.xy) * 3., 1.))); a.rough = .8; a.metal = 0.; } if (m == FLESH) { a.c = vec3(.055, .012, .016) * (.6 + .8 * fbm(p * 9.)); a.rough = .45; } if (m > FLESH && m < FLESH + .4) { a.c = vec3(.62, .14, .14) * (.8 + .4 * fbm(p * 9.)) * (1. - .5 * sst(.03, .0, abs(p.x - .02))); a.rough = .2; a.metal = 0.; } if (m == BONE) { float l = length(p.xy); a.c = mix(vec3(.90, .84, .70), vec3(.60, .42, .22), sst(.52, .70, l)); a.rough = .22; } }
void behind(vec2 u, inout vec3 c) { float r = length(u * vec2(1., 1.15)); c = mix(c, vec3(.10, .004, .008) * sst(.0, .8, r) + vec3(.004), sst(1.0, .9, r)); }
