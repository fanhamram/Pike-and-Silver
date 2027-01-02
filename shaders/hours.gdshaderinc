// The hour of the day, the same for everything. scripts/world.gd sets both each frame.
global uniform vec3 daylight;      // the colour everything is seen in: white by day, blue by night
global uniform float lamps;        // how much fires and lanterns show: 0 by day, 1 by night

// s: what `sight` says of a spot. Red is how well your team sees it, green how near a fire is.
vec3 hour(vec4 s) { return daylight + vec3(0.86, 0.58, 0.27) * lamps * s.g; }
