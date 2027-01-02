float bulbs(vec3 p) { float y = abs(p.y); float r = mix(.055, .40, sst(.0, .34, y)) - .10 * sst(.34, .66, y); return (length(p.xz) - r) * .62; }
float glass(vec3 p) { return max(bulbs(p), abs(p.y) - .60); }
void frame(inout Hit h, vec3 p, float wood, float trim) {
	vec3 q = vec3(p.x, abs(p.y), p.z);
	add(h, cyl(q - vec3(0, .74, 0), .54, .075, .035), wood, p.yxz); add(h, tor(q - vec3(0, .655, 0), .47, .042), trim, p); add(h, tor(q - vec3(0, .80, 0), .53, .03), trim, p);
	vec3 f = fan(p, 4.) - vec3(0, 0, .46); float y = abs(f.y); add(h, max((length(f.xz) - .038 - .026 * exp(-y * y * 60.) - .016 * exp(-pow(abs(y - .36) * 11., 2.))) * .85, y - .7), trim, f);
}
void sand(inout Hit h, vec3 p, float m) {
	float in_ = bulbs(p) + .045; float top = max(in_, max(p.y - .30 + .25 * length(p.xz) * -1. , -p.y)); float low = max(in_, p.y + .34 + .45 * length(p.xz)); low = max(low, -p.y - .6);
	add(h, min(top, low), m, p); add(h, cap(p, vec3(0, -.5, 0), vec3(0, .05, 0), .018, .018), m, p);
}
