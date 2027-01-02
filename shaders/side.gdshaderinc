// Fire from its dark edge (0) to its bright heart (4): in its natural colours where side is white, and in shades of side where it is not, for an enemy's.
vec3 blaze(vec3 side, float step_) {
	vec3 own[5] = { vec3(0.62, 0.06, 0.02), vec3(0.95, 0.20, 0.03), vec3(1.0, 0.50, 0.06), vec3(1.0, 0.80, 0.22), vec3(1.0, 0.97, 0.72) };
	int i = int(step_);
	if (dot(side, vec3(1.0)) > 2.95) {
		return own[i];
	}
	side = pow(side, vec3(2.0));
	vec3 lit[5] = { side * side * 0.40, side * 0.80, mix(side, vec3(1.0), 0.08), mix(side, vec3(1.0), 0.36), mix(side, vec3(1.0), 0.82) };
	return lit[i];
}
