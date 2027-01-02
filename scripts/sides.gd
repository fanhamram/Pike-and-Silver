class_name Sides
## Whose ability it is, as the player sees it: your own side's keep the hero's own colours, the enemy's are red. Every effect of every ability asks here.
## team: the side of whoever used it, not of whoever it hits.

static var mine := -1   ## the player's team, -1 while nobody plays
static var who := -1    ## the id of the hero they play
static var reds := {}   ## reds worked out before, by the colour they came from

static func foe(team: int) -> bool:
	return mine >= 0 and team != mine

## For the markers that show where an ability lands or reaches: blue for the player's own, white for a teammate's, red for an enemy's.
## by: the id of the hero who used it, -1 if it was none. own: what the player's own is, if not blue.
static func area(team: int, by: int, own := Marks.YOURS) -> Color:
	return Marks.THEIRS if foe(team) else Marks.OURS if who >= 0 and by != who else own

## For rings and edges that belong to an effect: the plain red for the enemy's, and c for your side.
static func mark(team: int, c: Color) -> Color:
	return Marks.THEIRS if foe(team) else c

## The colour itself for your side, and for the enemy's a red as light or dark as it. So an effect keeps its shades: a deep edge, a bright heart.
static func of(team: int, c: Color) -> Color:
	if not foe(team):
		return c
	if not reds.has(c):
		reds[c] = Color.from_ok_hsl(Marks.THEIRS.ok_hsl_h, maxf(c.ok_hsl_s, 0.9), clampf(c.ok_hsl_l, 0.3, 0.7), c.a)  # paler than that looks white
	return reds[c]
