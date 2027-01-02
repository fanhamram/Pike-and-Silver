float heater2(vec2 p) {   // the outline of a knight's shield
	p.y += .02; p.x = abs(p.x); float side = length(p - vec2(-.62, .30)) - 1.36; float low = smax(side, p.y - .90, .06); return smax(low, -(length(p - vec2(.37, 1.30)) - .46), .05);
}
