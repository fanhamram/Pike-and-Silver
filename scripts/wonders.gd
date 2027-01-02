class_name Wonders
extends Node3D
## What the map brings by itself: the ship of Isis on the river, and the gift it leaves on a side's heroes.
## Reads the match and never changes it.

const SCALE := 92.0          ## how many steps of the map one metre of the sculpted ship is
const MAST := 0.12           ## where its mast stands, in those metres
const FOAM := Color("e8fbf6")

var w: World
var ships := {}              ## zone id -> { body, sail, hull, cloth }
var sparks := 0.0

func _init(world: World) -> void:
	w = world

func clear() -> void:
	for id in ships:
		ships[id].body.queue_free()
	ships.clear()

func frame(dt: float) -> void:
	var on := {}
	sparks += dt
	var spark := sparks > 0.16
	if spark:
		sparks = 0
	for z in w.g.zones:
		if z.look == "ship":
			on[z.id] = true
			_ship(z, spark)
	for id in ships.keys():
		if not on.has(id):
			ships[id].body.queue_free()
			ships.erase(id)
	for h in w.g.heroes:
		if h.boon_t > 0 and not h.dead and w.shown(h) and w.in_view(h.pos, 60):
			_blessed(h, spark)

static func colour(gift: String) -> Color:
	return Data.GIFTS[gift].c

## One piece of it, with a material of its own.
func _piece(file: String) -> Array:
	var n: Node3D = load("res://models/%s.glb" % file).instantiate()
	var m: MeshInstance3D = n.find_children("*", "MeshInstance3D", true, false)[0]
	var mat: ShaderMaterial = Figures._sighted(m.get_active_material(0)).duplicate()
	m.material_override = mat
	return [n, mat]

func _build(z: Dictionary) -> Dictionary:
	var body := Node3D.new()
	var turn := Node3D.new()
	turn.rotation.y = PI / 2   # the models face +Z, the game's figures +X
	turn.scale = Vector3.ONE * SCALE
	body.add_child(turn)
	var hull := _piece("isis_ship")
	var sail := _piece("isis_sail")
	turn.add_child(hull[0])
	turn.add_child(sail[0])
	sail[1].set_shader_parameter("tint", Color.WHITE.lerp(colour(z.gift), 0.72))
	sail[1].set_shader_parameter("glow", 0.18)
	add_child(body)
	return { body = body, sail = sail[0], hull = hull[1], full = 1.0 }

func _ship(z: Dictionary, spark: bool) -> void:
	if not ships.has(z.id):
		ships[z.id] = _build(z)
	var s: Dictionary = ships[z.id]
	var late := w.blend * Game.STEP
	var left := maxf(0, z.sail - late)
	var p := Wilds.ship_at(z, left)
	var a := Wilds.ship_way(z, left)
	var d := Vector2.from_angle(a)
	var c := colour(z.gift)
	var ends: float = clampf(1 - (z.t - late) / Data.SHIP.leaves, 0, 1)
	var shore := not ends and left <= 0
	if shore:
		_claim(z, c)
	elif not ends:
		w.ink.dashes(z.pos, z.r, 5, c, 0.55, w.clock * 0.25)   # where it will land
	s.body.visible = w.in_view(p, 260)
	if not s.body.visible:
		return
	var t := w.clock
	s.body.position = Vector3(p.x, -3 + sin(t * 1.7) * 2.2 - ends * ends * 110, p.y)
	s.body.rotation = Vector3(0, -a, 0)
	s.body.rotate_object_local(Vector3.RIGHT, sin(t * 1.25) * 0.035)
	s.body.rotate_object_local(Vector3.FORWARD, sin(t * 1.7 + 1) * 0.02 - ends * 0.22)
	s.full = lerpf(s.full, 1.0 + 0.07 * sin(t * 2.1) if left > 0.6 else 0.42 + 0.10 * sin(t * 1.3), 0.06)   # the wind goes out of the sail
	s.sail.scale.z = s.full
	s.sail.position.z = MAST * (1 - s.full)
	s.hull.set_shader_parameter("embers", 1.5 + 0.35 * sin(t * 13) * sin(t * 7.3 + 1))
	if left > 0:
		var fast := minf(1, left)
		var stern := p - d * 120
		for side in [-1.0, 1.0]:
			w.ink.line(p + d * 100, stern - d * 150 + d.orthogonal() * side * 105, 9, FOAM, 0.30 * fast, 12.5, 2)
			w.ink.line(stern + d.orthogonal() * side * 20, stern - d * 190 + d.orthogonal() * side * 46, 7, FOAM, 0.25 * fast, 12.5, 2)
		if spark:
			w.puff(p + d * 118, 10, null, 2, FOAM, 90, 6, 0.5)
	else:
		for i in 2:
			var k := fmod(t * 0.4 + i * 0.5, 1.0)
			w.ink.ring(p, 90 + 90 * k, 5 - 3 * k, FOAM, 0.35 * (1 - k) * (1 - ends), 12.5)
	if spark and ends:
		w.puff(p + d * randf_range(-90, 90), 40, null, 5, c, 260, 7, 0.9)

## The ring to stand in, who is claiming it and how long the ship still waits.
func _claim(z: Dictionary, c: Color) -> void:
	w.marks.reach(z.pos, z.r, c, 0.95, 0, 0, 6)
	w.ink.wedge(z.pos, z.r + 7, z.r + 11, -PI / 2, TAU * clampf((z.t - Data.SHIP.leaves) / (Data.SHIP.waits - Data.SHIP.leaves), 0, 1), c, 0.55)
	if z.held > 0:
		w.ink.wedge(z.pos, z.r - 24, z.r - 7, -PI / 2, TAU * clampf(z.held / Data.SHIP.take, 0, 1), side(z.side), 0.9)

## Blue for your side and red for the other, as on the health bars.
static func side(team: int) -> Color:
	return Marks.THEIRS if Sides.foe(team) else Marks.YOURS

## Two wisps that run round whoever has the gift.
func _blessed(h: Unit, spark: bool) -> void:
	var p := w.at(h)
	var c := colour(h.boon)
	var k := minf(1, h.boon_t)
	for i in 2:
		w.ink.arc(p, h.r + 15, h.r + 22, w.clock * 3.1 + i * PI, 2.0, c, 0.75 * k, 7)
	if spark and randf() < 0.5:
		w.puff(p + Vector2.from_angle(randf() * TAU) * h.r, 20, null, 1, c, 90, 5, 0.8, true)

## Where the lights of the map's guests are at night: [place, how far they reach, how bright]
func lamps() -> Array:
	var out := []
	for z in w.g.zones:
		if z.look == "ship":
			out.append([Wilds.ship_at(z, maxf(0, z.sail)), 430.0, 0.85])
	return out
