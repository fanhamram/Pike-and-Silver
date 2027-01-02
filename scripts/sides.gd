class_name Sides
## Whose ability it is, as the player sees it: your own side's keep the hero's own colours, the enemy's are red. Every effect of every ability asks here.
## team: the side of whoever used it, not of whoever it hits.

static var mine := -1   ## the player's team, -1 while nobody plays
static var reds := {}   ## reds worked out before, by the colour they came from

static func foe(team: int) -> bool:
	return mine >= 0 and team != mine

## For rings, edges and areas: the plain red for the enemy's. own: what it is for your side, the blue of the aiming markers when left out.
static func mark(team: int, own := Marks.YOURS) -> Color:
	return Marks.THEIRS if foe(team) else own

## The colour itself for your side, and for the enemy's a red as light or dark as it. So an effect keeps its shades: a deep edge, a bright heart.
static func of(team: int, c: Color) -> Color:
	if not foe(team):
		return c
	if not reds.has(c):
		reds[c] = Color.from_ok_hsl(Marks.THEIRS.ok_hsl_h, maxf(c.ok_hsl_s, 0.9), clampf(c.ok_hsl_l, 0.3, 0.7), c.a)  # paler than that looks white
	return reds[c]
