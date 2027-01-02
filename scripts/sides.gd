class_name Sides
## Whose ability it is, as the player sees it: blue for their own side, red for the enemy's. Every effect of every ability takes its colours from here.
## team: the side of whoever used it, not of whoever it hits.

static var mine := -1          ## the player's team, -1 while nobody plays
static var turned := [{}, {}]  ## colours worked out before, for yours and for theirs

static func foe(team: int) -> bool:
	return mine >= 0 and team != mine

## The plain colour, for markers, rings and areas.
static func mark(team: int) -> Color:
	return Marks.THEIRS if foe(team) else Marks.YOURS

## The same colour in that side's hue, as light or dark as it was. So an effect keeps its shades: a deep edge, a bright heart.
static func of(team: int, c: Color) -> Color:
	var known: Dictionary = turned[int(foe(team))]
	if not known.has(c):
		var to := mark(team)
		known[c] = Color.from_ok_hsl(to.ok_hsl_h, maxf(c.ok_hsl_s, 0.9), clampf(c.ok_hsl_l, 0.3, 0.7), c.a)  # paler than that and both sides look white
	return known[c]
