class_name Figure
extends Node3D
## Poses one figure from what the rules say it is doing. Works for the stand-ins and for sculpted models.

## A sculpted model can name its animations any of these ways. A missing one falls back to the next, then to idle.
const CLIPS := {
	idle = ["idle"], walk = ["walk", "run"], attack = ["attack", "attack1"], Q = ["ability_q", "attack"], E = ["ability_e", "attack"],
	R = ["ability_r", "attack"], W = ["ability_w", "attack"], stun = ["stun", "idle"], spin = ["ability_q", "attack"], charge = ["ability_e", "run", "walk"],
	aim = ["aim", "idle"], fired = ["attack"],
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
var kick := 9.0  # seconds since an aimed shot went off

func sculpt(model: Node3D) -> void:
	body = model
	add_child(model)
	var found := model.find_children("*", "AnimationPlayer", true, false)
	if found:
		player = found[0]
		for a in ["idle", "walk", "run", "stun"]:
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
