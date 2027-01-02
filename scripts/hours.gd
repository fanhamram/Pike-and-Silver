class_name Hours
## Day and night. Both follow from the match's clock alone, so every player's computer agrees on them without being told.
## A match begins by day. How long each lasts is `day`, `night` and `dusk` in `RULES` in scripts/data.gd.

const R := Data.RULES
const ROUND: float = R.day + R.night   ## a whole day and night

const NOON := Color(1, 1, 1)
const GLOW := Color(1.06, 0.84, 0.67)   ## the sun near the edge of the world
const MOON := Color(0.45, 0.58, 0.88)

## 0 by day, 1 by night, and between them while the light goes or comes. Half way is the moment the day or the night counts as begun.
static func dark(t: float) -> float:
	var s := fposmod(t, ROUND)
	if s < R.day / 2 and t > R.day:
		return smoothstep(0.5, -0.5, s / R.dusk)
	return smoothstep(-0.5, 0.5, (s - R.day) / R.dusk) * smoothstep(0.5, -0.5, (s - ROUND) / R.dusk)

static func is_night(t: float) -> bool:
	return fposmod(t, ROUND) >= R.day

## Seconds until it changes.
static func left(t: float) -> float:
	var s := fposmod(t, ROUND)
	return (R.day if s < R.day else ROUND) - s

## How much of the day or the night is over, from 0 to 1.
static func part(t: float) -> float:
	return 1 - left(t) / (R.night if is_night(t) else R.day)

## Which night it is or was last, counted from 1, and 0 before the first.
static func nights(t: float) -> int:
	return int((t + R.night) / ROUND)

## The colour everything is seen in.
static func light(t: float) -> Color:
	var k := dark(t)
	return NOON.lerp(GLOW, k / 0.45) if k < 0.45 else GLOW.lerp(MOON, (k - 0.45) / 0.55)
