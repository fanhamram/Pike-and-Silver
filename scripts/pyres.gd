class_name Pyres
extends Node3D
## The towers of the signal fires (sculpt/beacons.py), the fires on them and the ring to stand in while lighting one.
## Reads the match and never changes it.

const SIZE := 1.35                     ## how large the towers stand
const TOP := [188.0, 184.0]           ## how high the fire sits on the Greek tower and on the Egyptian one
const FLAME := Vector2(150, 190)
const OWN := { core = Color("f2feff"), mid = Color("7fd0ff"), rim = Color("2466ee") }      ## the fire of the player's side
const FOE := { core = Color("fff2b0"), mid = Color("ff7a2c"), rim = Color("d8150c") }      ## and the other side's
const COLD := Color("d9d2c4")
const SMOKE := Color("4a4550")

var w: World
var towers: Array[Dictionary] = []    ## { p, top, fire, burns (0 to 1), team, was (whose fire it was last) }
var sparks := 0.0

func _init(world: World) -> void:
	w = world

func build() -> void:
	for p in GameMap.beacons:
		var bank := 0 if Scenery.side(p) < 0 else 1
		w.ramparts._stand("beacon", bank, p, 0, Vector2.DOWN, SIZE)
		var t := { p = p, top = TOP[bank] * SIZE, burns = 0.0, team = -1, was = 0 }
		t.fire = w.bases._fire(self, Vector3(p.x, TOP[bank] * SIZE, p.y), FLAME, p.x)
		t.fire.visible = false
		towers.append(t)

func clear() -> void:
	for t in towers:
		t.burns = 0.0
		t.team = -1
		t.fire.visible = false

static func colour(team: int) -> Color:
	return Marks.THEIRS if Sides.foe(team) else Marks.YOURS

## Blue for the player's side and red for the other. Behind the menus, where there is no player, The Pantheon's is the red one.
static func flame(team: int) -> Dictionary:
	return FOE if Sides.foe(team) or Sides.mine < 0 and team == 0 else OWN

func frame(dt: float) -> void:
	sparks += dt
	var spark := sparks > 0.11
	if spark:
		sparks = 0
	for n in towers.size():
		var t: Dictionary = towers[n]
		var z := Beacons.at(w.g, n)
		var side: int = z.team if z else -1
		if side >= 0 and side != t.team:
			for k in OWN:
				t.fire.material_override.set_shader_parameter(k, flame(side)[k])
			t.burns = minf(t.burns, 0.25)
			t.was = side
		t.team = side
		var late: float = z.t - w.blend * Game.STEP if z else 0.0
		var want := 0.0 if side < 0 else lerpf(0.5, 1.0, clampf(late / 12, 0, 1))   # it sinks before it goes out
		t.burns = move_toward(t.burns, want, dt * (1.6 if want > t.burns else 1.1))
		var near := w.in_view(t.p, 260)
		t.fire.visible = t.burns > 0.02 and near
		if not near:
			continue
		if t.fire.visible:
			var k: float = t.burns * (1 + 0.05 * sin(w.clock * 9 + n))
			t.fire.material_override.set_shader_parameter("size", FLAME * Vector2(lerpf(0.5, 1, k), k))
			if spark and randf() < t.burns:
				w.puff(t.p + Vector2.from_angle(randf() * TAU) * 16, t.top + 30, null, 1, flame(maxi(t.was, 0)).mid, 70, 5, 1.3, true)
		_ring(t, z, side, late)

## Who may light it, who is at it, and how long it still burns. Only for those close enough to care.
func _ring(t: Dictionary, z: Dictionary, side: int, late: float) -> void:
	var B := Data.BEACON
	var close := w.me != null and not w.me.dead and w.me.pos.distance_to(t.p) < 620
	if not close and not (z and z.held > 0):
		return
	var c := COLD if side < 0 else colour(side)
	var wet := Beacons.too_wet(w.g)
	w.marks.reach(t.p, B.r, c, 0.35 if wet else 0.85, 0 if side >= 0 else 20, w.clock * 0.02, 5)
	if side >= 0:
		w.ink.wedge(t.p, B.r + 7, B.r + 12, -PI / 2, TAU * clampf(late / B.burns, 0, 1), c, 0.6)
	if z and z.held > 0:
		w.ink.wedge(t.p, B.r - 24, B.r - 7, -PI / 2, TAU * clampf(z.held / B.takes, 0, 1), colour(z.side), 0.9)

func event(e: Dictionary) -> void:
	match e.what:
		"lit":
			w.puff(e.pos, 290, null, 26, flame(e.team).mid, 300, 8, 1.0, true)
		"drowned", "out":
			w.puff(e.pos, 275, null, 16 if e.what == "drowned" else 7, SMOKE, 90, 34, 2.2)

## The light they throw at night: [place, how far it reaches, how bright]
func lamps() -> Array:
	var out := []
	for t in towers:
		if t.burns > 0.05:
			out.append([t.p, 820.0, 0.95 * t.burns * (0.95 + 0.05 * sin(w.clock * 10 + t.p.x))])
	return out
