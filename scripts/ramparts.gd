class_name Ramparts
extends Node3D
## What stands on the walls of both bases: golden eagles or falcons with crowns, fire bowls between the gates, and a flag on each gate post (sculpt/ramparts.py).
## Behind each base, where nobody walks, stands the temple of its god (sculpt/temples.py).
## The flags of a gate come down when its guardian falls. It is only a look, and it reads everything from the state of the match.

const TOP := [118.0, 117.0]          ## how high the walls are
const BIRD := [0.74, 0.86]           ## how large a bird stands there
const ROOF := [236.0, 246.0]         ## where a flagpole stands on its gate post
const POLE := 0.62
const CLOTH := Vector2(138, 69)
const BOWL := [[50.0, Vector2(50, 84)], [48.0, Vector2(38, 70)]]   ## how high the fire sits in a bowl, and how large it is
const BLUE := { core = Color("f2feff"), mid = Color("7fdcff"), rim = Color("2f6df0") }   ## the fire of The Balance
const FALL := 2.6                    ## seconds a flag takes to come down

var w: World
var birds: Array[Dictionary] = []    ## { node, p, team, duck }
var gates: Array[Dictionary] = []    ## { team, lane, flags, up }
var _kinds := {}

func _init(world: World) -> void:
	w = world

func build() -> void:
	for team in 2:
		var c: Vector2 = GameMap.CORNER[team]
		var turn := 1.0 if team == 0 else -1.0
		var ends := Scenery.posts(team)
		for i in range(2, Scenery.STRAIGHT, 2):   # on every other joint of the straight walls, turned so that the camera sees their faces
			_bird(team, c + Vector2(-34, -i * 196.0) * turn, Vector2(turn, 0.9))
			_bird(team, c + Vector2(i * 196.0, 34) * turn, Vector2.DOWN)
		for i in range(0, ends.size(), 2):   # and on the curved one a fire between each two gates
			_bowl(team, c + Vector2.from_angle((ends[i] + ends[i + 1]) / 2) * (GameMap.BASE_R - 1), TOP[team], 1.35, i)
		if team == 0:   # the avenues behind the walls: fires and eagles among the cypresses. Across the map sphinxes lie in their place
			for i in range(0, Scenery.AVENUE, 2):
				for p: Vector2 in [c + Vector2(-150, -Scenery.avenue(i)), c + Vector2(Scenery.avenue(i), 150)]:
					if i % 4 == 0:
						_bowl(team, p, 0, 1.4, i + p.x)
					else:
						_stand("perch", team, p, 0, Vector2(0.5, 1), 1.0)
		var ahead := Vector2(turn, -turn).normalized()
		var hall := c + Scenery.TEMPLE * turn
		_stand("temple", team, hall, 0, ahead, 2.0)
		for s in [-1, 1]:   # fires before the steps of the one, tall masts before the towers of the other
			var q: Vector2 = hall + ahead * (400 if team == 0 else 296) + ahead.orthogonal() * s * (150 if team == 0 else 152)
			if team == 0:
				_bowl(team, q, 0, 1.7, 20 + s)
			else:
				_stand("mast", team, q, 8, Vector2.RIGHT, 2.1)
				_flag(team, q, 8 + 2.0 * 210, 1.7, 20 + s)
		for l in GameMap.LANES:
			var g := { team = team, lane = l, flags = [], up = 1.0 }
			for s: float in [-1.0, 1.0]:
				var a: float = GameMap.gates[team][l] + s * (GameMap.GATE_HALF + 45) / GameMap.BASE_R
				var post := c + Vector2.from_angle(a) * GameMap.BASE_R
				_stand("mast", team, post, ROOF[team], Vector2.RIGHT, POLE)
				g.flags.append(_flag(team, post, ROOF[team] + 2.0 * POLE * 100, 1.0, l * 2 + s))
			gates.append(g)

func _stand(kind: String, team: int, p: Vector2, y: float, face: Vector2, size: float) -> Node3D:
	var path := "res://models/%s_%d.glb" % [kind, team]
	if not _kinds.has(path):
		var made := Figures._sculpted(path, 1.0, [], Bases.GLOW[team], true)
		made.scale = Vector3.ONE * 100 * made.get_child(0).get_meta("tall")
		_kinds[path] = made
		var first := Node3D.new()
		first.add_child(made)
		_kinds[path] = first
	var node: Node3D = _kinds[path].duplicate()   # the copies share their materials
	node.position = Vector3(p.x, y, p.y)
	node.rotation.y = -face.angle()
	node.scale = Vector3.ONE * size
	add_child(node)
	return node

## A bowl with a fire in it, which burns for as long as the match lasts.
func _bowl(team: int, p: Vector2, y: float, size: float, seed: float) -> void:
	_stand("lamp", team, p, y, Vector2.DOWN, size)
	var fire := w.bases._fire(self, Vector3(p.x, y + BOWL[team][0] * size, p.y), BOWL[team][1] * size, seed)
	if team == 1:
		for k in BLUE:
			fire.material_override.set_shader_parameter(k, BLUE[k])
	w.lanterns.append({ p = p, r = 430.0, k = 0.6 })

func _bird(team: int, p: Vector2, face: Vector2) -> void:
	birds.append({ node = _stand("perch", team, p, TOP[team], face, BIRD[team]), p = p, team = team, duck = 0.0 })

## top: how high its upper corner hangs.
func _flag(team: int, p: Vector2, top: float, size: float, seed: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var cloth := PlaneMesh.new()
	cloth.size = CLOTH
	cloth.subdivide_width = 18
	cloth.subdivide_depth = 5
	cloth.orientation = PlaneMesh.FACE_Z
	m.mesh = cloth
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/flag.gdshader")
	var set_to := { cloth = load("res://scenery/flag_%s.webp" % ["greek", "desert"][team]), noise = w.noise_tex, sight = w.sight.get_texture(), size = CLOTH, seed = seed, drop = ROOF[team] - TOP[team] + 2.0 * POLE * 100 }
	for k in set_to:
		mat.set_shader_parameter(k, set_to[k])
	m.material_override = mat
	m.position = Vector3(p.x, top, p.y)
	m.scale = Vector3.ONE * size
	m.custom_aabb = AABB(Vector3(-60, -320, -80), Vector3(260, 360, 200))
	add_child(m)
	return m

func _exit_tree() -> void:
	for k in _kinds:
		_kinds[k].free()

## Whether something this high at `p` stands between the camera and the player's hero.
func _hides(p: Vector2, wide: float, tall: float) -> bool:
	return w.me != null and not w.me.dead and absf(p.x - w.me.pos.x) < wide + 45 and p.y - w.me.pos.y > -25 and p.y - w.me.pos.y < tall * 0.58 + 20

func frame(dt: float) -> void:
	for b in birds:   # they duck behind the wall, as the trees do
		b.duck = move_toward(b.duck, float(_hides(b.p, 65, TOP[b.team] + 105)), dt * 4)
		if b.node.visible != (b.duck < 1):
			b.node.visible = b.duck < 1
		b.node.scale = Vector3(1, 1 - 0.9 * b.duck, 1) * BIRD[b.team]
	for g in gates:
		var stands := w.g.ward_up(g.team, g.lane)
		g.up = move_toward(g.up, float(stands), dt / (FALL if not stands else 0.5))
		for f: MeshInstance3D in g.flags:
			f.visible = g.up > 0
			var mat: ShaderMaterial = f.material_override
			mat.set_shader_parameter("down", 1 - g.up)
			var thin: float = f.get_meta("thin", 0.0)
			thin = move_toward(thin, float(_hides(Vector2(f.position.x + CLOTH.x / 2, f.position.z), CLOTH.x / 2, f.position.y)), dt * 4)
			f.set_meta("thin", thin)
			mat.set_shader_parameter("thin", thin)
