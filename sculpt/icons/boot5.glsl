//use boots.glsl
#define VIEW vec3(-.45, .24, .10)
#define SHIFT vec2(.02, .08)
#define ZOOM 1.06
Hit map(vec3 p) {
	Hit h = none(); boot(h, p, .46, .30, LEATHER, IRON); float f = foot(p, .030); add(h, max(f, max(.27 - p.x - .25 * (p.y + .6), -p.y - .76)) * .85, STEEL, p); add(h, max(foot(p, .045), abs(p.x + .25 * (p.y + .6) - .28) - .035) * .85, BRONZE, p);    // a steel cap over the toes
	add(h, max(foot(p, .028), p.x + .36) * .85, STEEL, p); add(h, band(p, .36, .46, .30, .085, .030), STEEL, p); add(h, band(p, .08, .46, .30, .060, .030), STEEL, p); vec3 s = p; s.xy = rot(.05) * s.xy; add(h, max(leg(p, .46, .225, .30) - .034, max(abs(p.z) - .07, max(-p.x - .15, max(p.y - .38, -p.y - .18)))) * .85, STEEL, p);
	for (int i = 0; i < 3; i++) { float k = -.9 + .7 * float(i); vec3 c = vec3(-.235 + .325 * sin(k), .36, .300 * cos(k)); add(h, length(p - c) - .034, BRONZE, p); c = vec3(-.220 + .295 * sin(k), .08, .270 * cos(k)); add(h, length(p - c) - .030, BRONZE, p); } return h;
}
