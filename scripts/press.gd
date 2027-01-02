class_name Press
extends RefCounted
## One person's ability keys. An ability asked for a moment too early goes off as soon as it can.
## The player at this computer has one in Main, and the host keeps one for everybody who joined, so that it feels the same for all.

const EARLY := 0.3   ## how long an ability pressed too early still counts

var g: Game
var h: Unit
var waiting := {}    ## the ability asked for too early: key, at, t

func _init(game: Game, hero: Unit) -> void:
	g = game
	h = hero

## Ready, or so nearly ready that pressing it counts.
func soon(k: String) -> bool:
	var left: float = h.cd[k]
	h.cd[k] = minf(left, 0.0)
	var yes := left <= EARLY and g.ready(h, k)
	h.cd[k] = left
	return yes and h.mute <= EARLY

## Whether something that will soon be over keeps an ability from going off now.
func busy(k: String) -> bool:
	return not h.cast.is_empty() or not h.dash.is_empty() or h.brace or h.carried != null or h.stun > 0 or h.lost > 0 or h.mute > 0 or h.cd[k] > 0

## Uses it now or as soon as it can. False when it will not happen.
func fire(k: String, at: Vector2) -> bool:
	waiting = {}
	if g.use(h, k, at) or h.dead:
		return true
	if busy(k) and soon(k):
		waiting = { key = k, at = at, t = EARLY }
		return true
	return false

## The same question without doing it, for somebody who has to ask the host.
func would(k: String, at: Vector2) -> bool:
	if h.dead or h.brace and k == "W" or busy(k) and soon(k):
		return true
	return g.can_act(h) and h.mute <= 0 and h.cast.is_empty() and g.ready(h, k) and not (Data.of(h).abilities[k].has("lock") and g.lock_target(h, at) == null) and not (Data.of(h).abilities[k].has("prey") and g.single_out(h, at, Data.of(h).abilities[k].range) == null)

## It goes off on the first tick that allows it, at the spot it was aimed at.
func tick(dt: float) -> void:
	if waiting.is_empty():
		return
	if h.dead:
		waiting = {}
		return
	if h.cast.is_empty() and h.dash.is_empty():
		waiting.t -= dt
	if g.use(h, waiting.key, waiting.at) or waiting.t <= 0:
		waiting = {}
