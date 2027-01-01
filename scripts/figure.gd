class_name Figure
extends Node3D
## Poses one figure from what the rules say it is doing. Works for the stand-ins and for sculpted models.

## A sculpted model can name its animations any of these ways. A missing one falls back to the next, then to idle.
const CLIPS := {
	idle = ["idle"], walk = ["walk", "run"], attack = ["attack", "attack1"], Q = ["ability_q", "attack"], E = ["ability_e", "attack"],
	R = ["ability_r", "attack"], W = ["ability_w", "attack"], stun = ["stun", "idle"], spin = ["ability_q", "attack"], charge = ["ability_e", "run", "walk"],
	aim = ["aim", "idle"], fired = ["attack"], stalk = ["stalk", "walk"], whirl = ["whirl", "ability_r"],
}

var body: Node3D
var arm: Node3D
var legs: Array[Node3D] = []
var orb: Node3D
var disk: Node3D
var height := 100.0
var float_by := 0.0
var walk := 0.0
var player: AnimationPlayer
var clip := ""
var was_cast := ""  # the shot being aimed, so the gun can kick when it goes off
var mats: Array[ShaderMaterial] = []  # a hero's own materials, see shaders/hero.gdshader
var shown := {}  # what each effect in them stands at
var flash := 0.0  # power let go when an ability goes off, fading
var casting := ""
var age := 9.0  # seconds since they arrived
var kick := 9.0  # seconds since an aimed shot went off

func sculpt(model: Node3D) -> void:
	body = model
	add_child(model)
	var found := model.find_children("*", "AnimationPlayer", true, false)
	if found:
		player = found[0]
		for a in ["idle", "walk", "run", "stun", "stalk", "whirl"]:
			var n := _find(a)
			if n:
				player.get_animation(n).loop_mode = Animation.LOOP_LINEAR

func _find(want: String) -> String:
	for n in player.get_animation_list():
		if n.get_slice("/", n.get_slice_count("/") - 1).to_lower() == want:
			return n
	return ""

func _play(state: String) -> void:
	if clip == state:
		return
	clip = state
	for want in CLIPS[state] + ["idle"]:
		var n := _find(want)
		if n:
			player.play(n, 0.12)
			if player.get_animation(n).loop_mode != Animation.LOOP_NONE:  # so a line of troops does not march as one
				player.seek(randf() * player.get_animation(n).length)
			return

## since: seconds since this unit last attacked
## How long a hero's clips run on after an ability has gone off.
const REST := { leshy = { Q = 0.3, W = 0.36, E = 0.5, R = 0.84 }, kratt = { Q = 0.54, W = 0.36, E = 0.62, R = 0.0 } }
const SIDES := { me = Color("ffe9b8"), ally = Color("9fd4ff"), foe = Color("ff5a3c") }

## Shows on a hero's body what is happening to them. side: me, ally or foe. pointed: the cursor is on them.
func glow(u: Unit, side: String, pointed: bool, dt: float) -> void:
	if mats.is_empty():
		return
	age += dt
	var key: String = "spin" if u.spin or u.whirl else "dash" if u.dash else u.cast.key if u.cast else ""
	if casting and key != casting and u.stun <= 0:  # it went off
		flash = 1.0
	casting = key
	flash = move_toward(flash, 0.0, dt / 0.55)
	_fx("power", maxf(flash * flash, 0.55 if u.spin or u.dash or u.whirl else 0.0), dt, 30.0)
	_fx("charge", clampf(1 - u.cast.t / u.cast.dur, 0.02, 1) if u.cast else 0.0, dt, 60.0 if u.cast else 9.0)
	_fx("blessed", 1.0 if u.rally > 0 or u.immune > 0 else 0.0, dt, 6.0)
	_fx("veil", 1.0 if u.veil > 0 else 0.0, dt, 9.0)
	_fx("hit", clampf(u.hurt / 0.12, 0, 1), dt, 60.0 if u.hurt > 0 else 14.0)
	_fx("dazed", 1.0 if u.stun > 0 or u.carried else 0.0, dt, 12.0)
	_fx("gone", maxf(1 - age / 0.8, 0.0), dt, 1000.0)
	if shown.get("side") != side or shown.get("pointed") != pointed:
		shown.side = side
		shown.pointed = pointed
		for m in mats:
			m.set_shader_parameter("rim", SIDES[side])
			m.next_pass.set_shader_parameter("line_colour", Color(Color("ff3b28") if side == "foe" else Color("bfe6ff"), 1.0 if pointed else 0.0))
			m.next_pass.set_shader_parameter("width", 2.6 if pointed else 1.1)

func _fx(what: String, to: float, dt: float, quick: float) -> void:
	var was: float = shown.get(what, 0.0)
	var now := lerpf(was, to, 1 - exp(-dt * quick))
	if absf(now - to) < 0.004:
		now = to
	if now != was:
		shown[what] = now
		for m in mats:
			m.set_shader_parameter(what, now)
			if what in ["gone", "veil"]:
				m.next_pass.set_shader_parameter(what, now)

## A fallen hero comes apart into flakes of their own light. True once nothing is left.
func fade(dt: float) -> bool:
	if player:
		player.speed_scale = 0.25
	_fx("gone", minf(shown.get("gone", 0.0) + dt / 1.1, 1.0), dt, 1000.0)
	return shown.get("gone", 0.0) >= 1.0

func pose(u: Unit, at: Vector2, clock: float, dt: float, since: float) -> void:
	var sp := u.vel.length()
	var moving := sp > 25 and u.carried == null
	position = Vector3(at.x, 0, at.y)
	rotation.y = lerp_angle(rotation.y, -u.face, minf(1, dt * 16))
	var hero := u.kind == "hero"
	scale = Vector3.ONE * (1.18 if hero else 1.1) * (1.05 if u.hurt > 0 else 1.0)
	if player:
		kick += dt
		if u.sub == "jacques":
			if was_cast in ["Q", "E", "R"] and not u.cast and u.stun <= 0 and not u.dead:
				kick = 0.0
			was_cast = u.cast.key if u.cast else ""
		if REST.has(u.sub):
			if u.cast:
				was_cast = u.cast.key
				kick = 0.0
			var swings := u.wind > 0 or (since < 0.22 and kick > since + 0.05)
			_play("stun" if u.stun > 0 else "whirl" if u.whirl else was_cast if u.cast or u.sweep or (was_cast and kick < REST[u.sub][was_cast] and not moving) else "attack" if swings else ("stalk" if u.veil > 0 else "walk") if moving else "idle")
			player.speed_scale = clampf(sp / (440.0 if clip == "stalk" else 300.0), 0.6, 1.6) if clip in ["walk", "stalk"] else 1.0
			return
		_play("stun" if u.stun > 0 else "spin" if u.spin else "charge" if u.dash else u.cast.key if u.cast else "fired" if kick < 0.4 else "attack" if since < 0.4 else "aim" if u.sub in ["jacques", "pike", "shot"] and u.wind > 0 and not moving else "walk" if moving else "idle")
		if u.sub == "augustine" and (u.spin or (u.cast and u.cast.key == "Q")):  # keep the halberd on the sweep the rules are drawing
			player.seek(Data.SPIN_TIME - u.spin.t if u.spin else 0.0, true)
		player.speed_scale = clampf(sp / 345.0, 0.6, 1.6) if clip == "walk" else 1.0
		return
	walk += dt * minf(14, 6 + sp / 45) if moving else 0.0
	var w := sin(walk) if moving else 0.0
	body.position.y = float_by + sin(clock * 3 + u.id) * 6 if float_by else (absf(cos(walk)) * 3 if moving else sin(clock * 2 + u.id) * 0.8)
	body.rotation = Vector3(0, 0, 0.2 if u.stun > 0 else -0.08 if moving and hero else 0.0)
	for i in legs.size():
		legs[i].rotation.z = w * (0.7 if i else -0.7)
	if arm == null:
		return
	var k := clampf(since / 0.34, 0, 1)
	var hit := 1 - k
	var a := Vector3.ZERO
	arm.position.x = 0
	match u.sub:
		"jacques":
			a.z = 0.0 if u.cast else hit * 0.35 if hit > 0 else 0.5 if moving else 0.16
			arm.position.x = -hit * 9
		"augustine":
			if u.spin:
				body.rotation.y = -(1 - u.spin.t / Data.SPIN_TIME) * TAU
				a.z = -0.08
			elif u.cast and u.cast.key == "R":
				a.z = 1.3
			elif u.cast:
				a = Vector3(0, -0.9, 0.25)
			elif u.dash:
				body.rotation.z = -0.25
			elif k < 1:
				a = Vector3(0, 1.1 - 2.3 * minf(1, k * 1.5), -0.1)
			else:
				a.z = 0.72
		"pike":
			arm.position.x = sin(k * PI) * 17 if k < 1 else 0.0
			a.z = 0.0 if u.target else 0.75
		"shot":
			arm.position.x = -hit * 9
			a.z = 0.0 if u.target else 0.6
		"cannon":
			arm.position.x = -hit * 12
		"guardian":
			a.z = -0.6 * sin(k * PI) if k < 1 else 0.0
		_:
			a.z = hit * 1.2
	arm.rotation = a
