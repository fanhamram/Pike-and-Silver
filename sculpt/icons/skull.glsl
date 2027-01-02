float skull(vec3 p) {   // about 1.3 tall, looks toward you
	vec3 q = vec3(abs(p.x), p.yz); float d = ell(q - vec3(0, .22, -.10), vec3(.47, .46, .54)); d = smin(d, box(q - vec3(0, -.16, .12), vec3(.27, .22, .25), .12), .16); d = smin(d, ell(q - vec3(.28, -.06, .22), vec3(.15, .11, .14)), .09);
	d = smin(d, cap(q, vec3(.04, .17, .41), vec3(.34, .15, .27), .060, .070), .06);                                                          // brow
	d = smax(d, -ell(q - vec3(.185, .01, .42), vec3(.135, .125, .20)), .05); d = smax(d, -ell(vec3(q.x, q.y, q.z) - vec3(.045, -.165, .42), vec3(.045, .085, .12)), .03); d = smax(d, -ell(q - vec3(.42, -.22, .12), vec3(.15, .14, .22)), .06);
	float j = smin(box(p - vec3(0, -.50, .17), vec3(.20, .085, .17), .07), cap(q, vec3(.21, -.48, .08), vec3(.31, -.20, -.06), .060, .055), .07); d = min(d, j);
	for (int i = 0; i < 3; i++) { float x = .050 + .092 * float(i); d = min(d, ell(q - vec3(x, -.355, .355 - .05 * float(i * i) * .5), vec3(.045, .065, .045))); d = min(d, ell(q - vec3(x, -.445, .335 - .05 * float(i * i) * .5), vec3(.040, .055, .040))); } return d * .85;
}
