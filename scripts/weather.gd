class_name Weather
## Storms. Clouds gather over the map, and lightning strikes brush under them. Then it rains: the river runs fast and carries whoever wades in it,
## and burnt brush grows back sooner. The rules only say when a storm begins (`Game.storm`). Everything else follows from that and the match's clock, on every player's computer alike.

const S := Data.STORM
const LONG: float = S.gathers + S.rains   ## from the first cloud to the last drop
const NEVER := -1000.0

## Seconds since the first cloud of the last storm.
static func age(g: Game) -> float:
	return g.t - g.storm

## How hard it rains, from 0 to 1.
static func wet(g: Game) -> float:
	var s := age(g)
	return smoothstep(S.gathers, S.gathers + 4, s) * smoothstep(LONG, LONG - 4, s)

## How thick the clouds are, from 0 to 1.
static func dull(g: Game) -> float:
	var s := age(g)
	return smoothstep(0, S.gathers, s) * smoothstep(LONG + S.passes, LONG - 2, s)

## How wet the ground is. It takes a while to dry.
static func damp(g: Game) -> float:
	var s := age(g)
	return smoothstep(S.gathers + 1, S.gathers + 10, s) * smoothstep(LONG + S.dries, LONG, s)

## How bright the sky flashes somewhere behind the clouds. These flashes strike nothing.
static func flash(g: Game) -> float:
	if dull(g) < 0.6:
		return 0.0
	var n := floori(g.t / 8.5)
	var s := g.t - n * 8.5 - 5.0 * fposmod(sin(n * 12.9898) * 43758.5453, 1.0)
	return exp(-s * 5.0) * smoothstep(0, 0.05, s) if s > 0 else 0.0

static func step(g: Game, dt: float) -> void:
	g.next_storm -= dt
	if g.next_storm <= 0:
		g.next_storm = LONG + S.every + g.rng.randf() * S.more
		g.next_bolt = S.bolt
		g.storm = g.t
		g.emit("storm", {})
	g.next_bolt -= dt
	if g.next_bolt <= 0:
		Wilds.strike(g)
		g.next_bolt = S.bolts + g.rng.randf() * S.bolts_more
		if age(g) + g.next_bolt > LONG:
			g.next_bolt = INF

## The river takes a hero who wades in it along.
static func carry(g: Game, h: Unit, dt: float) -> void:
	var k := wet(g)
	if k > 0 and absf(Scenery.river(h.pos)) < Scenery.RIVER_HALF:
		h.pos += Scenery.current(h.pos) * S.flow * k * smoothstep(Scenery.RIVER_HALF, Scenery.RIVER_HALF - 70, absf(Scenery.river(h.pos))) * dt
