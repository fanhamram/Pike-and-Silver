// A war horn, and what comes out of it.
#define VIEW vec3(-.35, .12, .0)
#define SHIFT vec2(-.10, -.08)
Hit map(vec3 p) {
	Hit h = none(); float t; vec3 q = p; q.xy -= vec2(0, .05); float d = bez(q, vec3(-.86, .44, 0), vec3(-.52, -.86, 0), vec3(.52, .06, .10), .050, .27, t); float in_ = length(q - vec3(.66, .16, .11)) - .30; float R = mix(.050, .27, t);
	d = max(d, -in_); d = max(d, dot(q - vec3(.54, .08, .10), normalize(vec3(1.04, .92, .10)))); add(h, d * .8, BONE, vec3(q.x * .4, t * 3., q.z)); 
	float bell = abs(dot(q - vec3(.50, .04, .10), normalize(vec3(1.04, .92, .10)))) - .055; add(h, max(max(bez(q, vec3(-.86, .44, 0), vec3(-.52, -.86, 0), vec3(.56, .10, .10), .052, .278, t) - .035, bell), -in_ - .04) * .7, GOLD, q);
	float u; float b = bez(q, vec3(-.86, .44, 0), vec3(-.52, -.86, 0), vec3(.52, .06, .10), .050, .27, u); add(h, max(b - .030, min(abs(u - .26) - .035, abs(u - .60) - .040)) * .7, GOLD, q); add(h, max(b - .020, abs(u - .43) - .10) * .7, CLOTH, q * 2.);
	add(h, cap(q, vec3(-.86, .44, 0), vec3(-.90, .62, 0), .055, .080), GOLD, q); add(h, torz(q - vec3(-.52, -.42, 0), .09, .022), GOLD, q); add(h, torz(q - vec3(.10, -.52, .03), .09, .022), GOLD, q); float s; add(h, bez(q, vec3(-.52, -.50, 0), vec3(-.30, -1.05, .05), vec3(.10, -.60, .03), .030, .030, s), BLUE, q); return h;
}
void behind(vec2 u, inout vec3 c) {
	vec2 k = rot(-.05) * (u - vec2(.42, .16)); k = rot(.80) * k; float r = length(k), a = abs(atan(k.x, k.y)); for (int i = 0; i < 4; i++) { float R = .30 + .24 * float(i), w = .055 + .012 * float(i), sp = .62 + .05 * float(i); c += (HUE * 1.5 + .25) * (1.1 - .18 * float(i)) * sst(w, w * .2, abs(r - R)) * sst(sp + .06, sp - .30, a); }
}
