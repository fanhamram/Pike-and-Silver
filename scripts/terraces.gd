class_name Terraces
extends Node3D
## The corner of each base, where its heroes arrive, heal and shop (sculpt/market.py): a low wall round it with one way in, the shop, the healer who watches over the spring,
## and an old tree with a bench round it. Whoever stands anywhere inside the wall heals and can buy: GameMap.at_home.
## The Pantheon buys from Hephaestus and is healed by Asclepius. The Balance buys from Ptah, and its water runs over a stone of Horus, which people drank from to get well.
## Everything that stands in the way is in GameMap._fence, the same for both sides. It is only a look, and it reads everything from the state of the match.

const FACE := [Vector2(-0.28, 1), Vector2(0.30, 1)]   ## which way the shops look: at the camera, and a little toward the spring
const GAZE := [Vector2(0.35, 1), Vector2(-0.3, 1)]    ## and the healers
const HEALS := [1.0, 1.12]               ## and how large the healers stand
const FENCE := 5                         ## how many pieces make half the wall
const PIER := 87.0                       ## how high the posts at the way in are
const COALS := Vector3(0.70, 0.50, 0.28) ## where the fire burns in Hephaestus' shop, in the model's own measure
const ANVIL := Vector3(0.0, 0.74, 0.44)
const BLOWS := [0.55, 1.45, 2.35]        ## when his hammer lands, as in sculpt/market_moves.py

var w: World
var tall: Array[Dictionary] = []         ## what can hide the player's hero: { mats, p, wide, high, thin }
var players: Array[Dictionary] = []      ## { player, p, was }
var anvil := Vector3.ZERO

func _init(world: World) -> void:
	w = world

func build() -> void:
	for team in 2:
		var c: Vector2 = GameMap.CORNER[team]
		for f in GameMap.fences(team):
			for i in FENCE:
				var out_ := Vector2.from_angle(lerpf(f.x, f.y, (i + 0.5) / FENCE))
				_stand("fence", team, c + out_ * GameMap.TERRACE, 0, out_)
		for s in [-1, 1]:
			var out_ := Vector2.from_angle((GameMap.THRONE[team] - c).angle() + s * deg_to_rad(GameMap.TERRACE_DOOR))
			_stand("pier", team, c + out_ * GameMap.TERRACE, 0, out_)
			w.ramparts._bowl(team, c + out_ * GameMap.TERRACE, PIER, 0.85, 40 + s)
		var shop := _stand("shop", team, GameMap.MARKET[team], 0, FACE[team])
		_gives_way(shop, GameMap.MARKET[team], 120, 290)   # its roof reaches back
		var healer := _stand("healer", team, GameMap.HEALER[team], 0, GAZE[team], HEALS[team])
		_gives_way(healer, GameMap.HEALER[team], 52, 205)
		_stand("seat", team, GameMap.GROVE[team], 0, Vector2.DOWN)
		w.ramparts._bowl(team, GameMap.BRAZIER[team], 0, 1.3, 50)
		w.lanterns.append({ p = GameMap.MARKET[team] + Vector2(0, 60), r = 520.0, k = 0.95 })
		w.lanterns.append({ p = GameMap.HEALER[team] + Vector2(0, 40), r = 330.0, k = 0.6 })
		if team == 0:
			w.bases._fire(self, place(shop, COALS), Vector2(44, 62), 7)
			anvil = place(shop, ANVIL)

func _stand(kind: String, team: int, p: Vector2, y: float, face: Vector2, size := 1.0) -> Node3D:
	var node := w.ramparts._stand(kind, team, p, y, face, size)
	for a: AnimationPlayer in node.find_children("*", "AnimationPlayer", true, false):
		if kind == "shop":
			a.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
			a.play("idle")
			players.append({ player = a, p = p, was = 0.0 })
		else:
			a.active = false
	return node

## A point of a model, given as in its sculpture, where it stands in the match.
static func place(node: Node3D, at: Vector3) -> Vector3:
	var t := node.transform
	var n := node.get_child(0) as Node3D
	while n:
		t = t * n.transform
		if n.has_meta("tall"):
			break
		n = n.get_child(0) as Node3D
	return t * at

func _gives_way(node: Node3D, p: Vector2, wide: float, high: float) -> void:
	var mats := []
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat: ShaderMaterial = m.get_surface_override_material(i)
			mat.shader = preload("res://shaders/tower_thin.gdshader")
			mats.append(mat)
	tall.append({ mats = mats, p = p, wide = wide, high = high, thin = 0.0 })

func frame(dt: float) -> void:
	for t in tall:
		var thin := move_toward(t.thin, float(w.ramparts._hides(t.p, t.wide, t.high)), dt * 4)
		if thin > 0 or t.thin > 0:
			for m: ShaderMaterial in t.mats:
				m.set_shader_parameter("thin", thin)
				if w.me:
					m.set_shader_parameter("hero", Vector3(w.me.pos.x, 60, w.me.pos.y))
		t.thin = thin
	for a in players:   # nobody sees the others move
		var seen := w.in_view(a.p, 250)
		a.player.active = seen
		if not seen:
			continue
		var now: float = a.player.current_animation_position
		if a.p == GameMap.MARKET[0]:
			for b: float in BLOWS:
				if a.was < b and now >= b and now - a.was < 1:
					w.puff(Vector2(anvil.x, anvil.z), anvil.y, null, 9, Color("ffc35a"), 190, 3.5, 0.4)
		a.was = now
