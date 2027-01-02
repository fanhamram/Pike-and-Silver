class_name Figure
extends Node3D
## Poses one figure from what the rules say it is doing. Works for the stand-ins and for sculpted models.

## A sculpted model can name its animations any of these ways. A missing one falls back to the next, then to idle.
const CLIPS := {
	idle = ["idle"], walk = ["walk", "run"], attack = ["attack", "attack1"], attack_left = ["attack_left", "attack"], Q = ["ability_q", "attack"], E = ["ability_e", "attack"],
	R = ["ability_r", "attack"], W = ["ability_w", "attack"], stun = ["stun", "idle"], charge = ["charge", "ability_e", "run", "walk"],
	beam = ["beam", "aim"], aim = ["aim", "idle"], ready = ["ready", "idle"], stalk = ["stalk", "walk"], whirl = ["whirl", "ability_r"], die = ["die", "stun"], rise = ["rise", "idle"], plant = ["plant", "idle"],
	press = ["walk_aim", "walk"], guard = ["guard", "ability_w"], spit = ["spit", "attack"], wave = ["wave", "attack"], lift = ["lift", "idle"], wake = ["wake", "idle"],
	hold = ["hold", "idle"], carry = ["carry", "walk"], throw = ["throw", "ability_w"], pound = ["pound", "ability_r"],
}
## The speed at which the feet in a hero's walk keep hold of the ground. It is the speed the clip was made for, see sculpt/.
const STRIDE := { jacques = 325.0, augustine = 345.0, leshy = 330.0, kratt = 342.0, condamne = 328.0, osman = 330.0, corvino = 325.0, swan = 330.0, greenman = 340.0, golem = 340.0, jacinto = 330.0, kalthoff = 325.0, piper = 330.0, wolfe = 330.0, werewolf = 375.0 }
## The same for Osman's dead.
const DEAD_STRIDE := 273.0
## The same for the creatures of the neutral camps.
const CREATURE_STRIDE := { draugr = 210.0, boar = 228.0, idol = 204.0, basajaun = 219.0, dwarf = 162.0, reborn = 180.0, domovoi = 130.0, lamia = 211.0 }
## How long a clip takes to take over from the last. Kratt jerks from one to the next.
const EASE := { kratt = 0.05 }

var body: Node3D
var arm: Node3D
var legs: Array[Node3D] = []
var orb: Node3D
var disk: Node3D
var height := 100.0
var float_by := 0.0
var walk := 0.0
var player: AnimationPlayer
var stride := 345.0  # the walking speed at which a troop's feet keep hold of the ground
var clip := ""
var was_cast := ""  # the last ability they used
var unasked := false             ## whether that went off by itself
var mats: Array[ShaderMaterial] = []  # a hero's own materials, see shaders/hero.gdshader
var shown := {}  # what each effect in them stands at
var flash := 0.0  # power let go when an ability goes off, fading
var casting := ""
var age := 9.0  # seconds since they arrived
var storm := 0.0  # how long Kratt's pieces have been flying
var kick := 9.0  # seconds since an ability went off
var who := ""
var sub := ""
var quirks: Quirks
var turret: Turret  # on towers and guardians: what turns toward the target
var gaze: Gaze  # on the two gods: what turns toward whom they look at
var hurt := 0.0
var backward := false    ## he walks backward, to keep his gun on someone behind him
var fired := 9.0         ## seconds since the last shot, as it was a moment ago
var pressing := 0.0      ## how far he has turned at the waist for that, 0 to 1
var planted := -1.0      ## how long a turret has been there, as it is drawn
var lifted := 9.0        ## how long ago a planted shield was taken up
var changing := 0.0  # seconds left of standing up in a new shape
var drawn := 0.0  # how far into a wind-up the clip is
var winding := false
var fires: Array[Dictionary] = []  # the flames Condamne carries, see Flames
var fell := 0.0  # seconds since they died
var held := 0.0  # a blow has just met something: for this long the clip stands almost still, which gives it weight. The rules do not wait
var jolt := Vector2.ZERO  # knocked this far aside for a moment, only to look at
var tilt := 0.0  # and leaning this far that way
var lit := 0.0  # how white a troop flashes
var stung := 1.0  # how hard the last blow was: a tap hardly flashes
var skins: Array[GeometryInstance3D] = []
var reel := 0.0  # how long they have been staggering about
var size := 0.0  # how big a hero who grows is drawn, next to how they began

## Where their head is now: the model's `Head` bone, or near the top of one that has none.
func head() -> Vector3:
	for s: Skeleton3D in find_children("*", "Skeleton3D", true, false):
		var b := s.find_bone("Head")
		if b >= 0:
			return s.global_transform * s.get_bone_global_pose(b).origin
	return global_transform * Vector3(0, height * 0.85, 0)

## The bone that whatever they hold hangs on. Its mesh has the same name, so the import adds a number to it.
static func weapon(s: Skeleton3D) -> int:
	return maxi(s.find_bone("Weapon"), s.find_bone("Weapon_2"))

func sculpt(model: Node3D) -> void:
	body = model
	add_child(model)
	if who:
		quirks = Quirks.new()
		for s: Skeleton3D in model.find_children("*", "Skeleton3D", true, false):
			s.add_child(quirks)
			quirks.fit(who, s)
	if who == "condamne":
		Flames.kindle(self)
	var found := model.find_children("*", "AnimationPlayer", true, false)
	if found:
		player = found[0]
		for a in ["idle", "walk", "walk_aim", "run", "stun", "stalk", "ready", "charge", "beam", "guard", "hold", "carry"]:
			var n := _find(a)
			if n:
				player.get_animation(n).loop_mode = Animation.LOOP_LINEAR

## For what stands on a base and turns on it.
func stand() -> void:
	for s: Skeleton3D in find_children("*", "Skeleton3D", true, false):
		turret = Turret.new()
		s.add_child(turret)
		turret.fit(s)

## For the great serpent. It was sculpted with its neck a little behind the middle, and the water at nought.
func coils() -> void:
	stand()
	body.get_child(0).position = Vector3(0, 9, 0.4 * Brine.SCALE)

## Its coils lie along the river, and only its neck turns toward whoever it fights. act: [what it is doing, when it began]. dark: how far night has fallen
func coil(u: Unit, act: Array, clock: float, dt: float, dark: float) -> void:
	var rest := Brine.flow().orthogonal().angle()
	position = Vector3(u.pos.x, 0, u.pos.y)
	rotation.y = -rest
	turret.aim(rest - u.face, 0.0, dt, 9.0)
	var pace := 0.7 if act[0] == "wave" else 1.0
	var busy: bool = act[0] != "" and clock - act[1] < Data.SERPENT.takes[act[0]]
	_play("rise" if u.rise > 0 else act[0] if busy else "idle")
	player.speed_scale = pace if busy else 1.0
	light(0.45 * clampf(u.hurt / 0.12, 0, 1), dt)
	shown.embers = lerpf(shown.get("embers", 0.0), (0.5 if busy else 0.3 + 0.08 * sin(clock * 1.7)) * (1 + 0.3 * dark), 1 - exp(-dt * 5))
	_embers(shown.embers)

func _embers(k: float) -> void:
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		(m.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("embers", k)

## For a god on its throne.
func face_up() -> void:
	for s: Skeleton3D in find_children("*", "Skeleton3D", true, false):
		gaze = Gaze.new()
		s.add_child(gaze)
		gaze.fit(s)

## Towers and guardians. Their feet stay where they were built; what stands on them turns to the target, gathers the shot and throws it.
func guard(u: Unit, aimed: Vector2, dt: float, since: float) -> void:
	var rest := (u.home - u.pos).angle()
	position = Vector3(u.pos.x, 0, u.pos.y)
	rotation.y = -rest
	var far := maxf(u.pos.distance_to(aimed), 1.0)
	var on := u.target != null
	turret.aim(rest - (aimed - u.pos).angle() if on else 0.0, atan2(height * 0.82 - 70, far) if on else 0.0, dt, 14.0 if on else 2.2)
	var throws: float = 0.0 if u.beam else player.get_animation(_find("attack")).length
	_play("beam" if u.burning else "attack" if since < throws and u.wind <= 0 else "aim" if u.wind > 0 or on and u.beam else "idle")
	player.speed_scale = 1.0
	turret.held = clampf((since - 0.55) / 0.2, 0, 1) if since > 0.1 else 0.0  # the next bolt grows in its hand
	_fx("heat", 0.25 + 0.75 * u.heat if u.burning else maxf(clampf(u.wind / 0.2, 0, 1) * 0.6, 1 - since / 0.35), dt, 22.0)
	_fx("hit", clampf(u.hurt / 0.12, 0, 1), dt, 60.0 if u.hurt > 0 else 14.0)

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
			player.play(n, 0.0 if state == "whirl" else EASE.get(who, 0.25 if state == "idle" else 0.12))
			if who == "" and player.get_animation(n).loop_mode != Animation.LOOP_NONE:  # so a line of troops does not march as one
				player.seek(randf() * player.get_animation(n).length)
			return

## since: seconds since this unit last attacked
## How long a hero's clips run on after an ability has gone off.
const REST := {
	leshy = { Q = 0.6, W = 0.5, E = 0.7, R = 0.94 }, kratt = { Q = 0.54, W = 0.36, E = 0.62, R = 0.0 },
	augustine = { Q = 0.3, R = 0.85 }, jacques = { Q = 0.45, W = 0.35, E = 0.36, R = 0.7 },
	condamne = { Q = 0.42, W = 0.48, E = 0.5, R = 1.4 }, osman = { Q = 0.55, E = 0.5, R = 0.9 },
	corvino = { Q = 0.6, W = 0.45, E = 0.5, R = 0.7 },
	swan = { Q = 0.48, W = 0.3, R = 0.64 }, greenman = { Q = 0.64, W = 0.66, E = 0.7, R = 1.6 },
	kalthoff = { Q = 0.25, W = 0.45, E = 0.5, R = 0.55 },
	golem = { Q = 0.74, W = 0.58, throw = 0.7, E = 0.58, R = 0.42 },
	wolfe = { Q = 0.43, W = 0.38, E = 0.48, R = 0.0 }, werewolf = { Q = 0.39, W = 0.66, E = 0.8, R = 0.0 },
	jacinto = { Q = 0.54, W = 0.52, E = 0.58, R = 0.72 }, piper = { Q = 0.5, W = 0.65, E = 0.57, R = 0.8 },
}
## The ability behind a spin, a sweep or a flight through the air, for somebody who comes into view in the middle of it.
const MIDWAY := { augustine = "Q", kratt = "Q", wolfe = "W", werewolf = "Q", golem = "Q" }
## And how long after a blow, standing still.
const FOLLOW := { leshy = 0.6, golem = 0.6 }
## How long after a fight a hero stays ready for the next, before they stand at ease.
const WARY := 2.5
const SEEN := preload("res://shaders/hero.gdshader")
const UNSEEN := preload("res://shaders/hero_veil.gdshader")
const SIDES := { me = Color("ffe9b8"), ally = Color("9fd4ff"), foe = Color("ff5a3c") }

## Shows on a hero's body what is happening to them. side: me, ally or foe. pointed: the cursor is on them.
## near: for someone unseen, how close an enemy is, from 0 where they can just be made out to 1 beside them.
func glow(u: Unit, side: String, pointed: bool, dt: float, near := 0.0) -> void:
	if mats.is_empty():
		return
	age += dt
	var key: String = "spin" if u.spin or u.whirl else "dash" if u.dash else u.cast.key if u.cast else ""
	if casting and key != casting and u.stun <= 0:  # it went off
		flash = 1.0
	casting = key
	flash = move_toward(flash, 0.0, dt / 0.55)
	_fx("power", maxf(flash * flash, 0.55 if u.spin or u.dash or u.whirl else 0.7 if u.doomed or u.pound else 0.5 if u.quick > 0 or u.grip or u.wound > 0 else maxf(u.fervor * (0.34 + 0.12 * sin(Time.get_ticks_msec() * 0.006)), 0.3 if u.tally > 0 and u.tally >= Game.gift(u, "every") else 0.0)), dt, 30.0)
	_fx("charge", clampf(1 - u.cast.t / u.cast.dur, 0.02, 1) if u.cast else 0.0, dt, 60.0 if u.cast else 9.0)
	_fx("blessed", 1.0 if u.rally > 0 or u.march > 0 or u.reel > 0 or u.waking or u.immune > 0 and not u.doomed else 0.0, dt, 6.0)
	_veil(u.hid, side, near, dt)
	_fx("hit", clampf(u.hurt / 0.12, 0, 1) * stung, dt, 60.0 if u.hurt > 0 else 14.0)
	_fx("dazed", 1.0 if u.stun > 0 or u.carried or u.lost > 0 else 0.0, dt, 12.0)
	_fx("gone", maxf(1 - age / 0.8, 0.0), dt, 1000.0)
	if shown.get("side") != side or shown.get("pointed") != pointed:
		shown.side = side
		shown.pointed = pointed
		Flames.colour(self, u.team)
		for m in mats:
			m.set_shader_parameter("rim", SIDES[side])
			m.set_shader_parameter("force", Sides.mark(u.team, Figures.MAGIC.get(u.shape(), Color("ffd76a"))))
			m.set_shader_parameter("aura", Sides.mark(u.team, Color(1.0, 0.8, 0.25)))
			m.next_pass.set_shader_parameter("line_colour", Color(Color("ff3b28") if side == "foe" else Color("bfe6ff"), 1.0 if pointed else 0.0))
			m.next_pass.set_shader_parameter("width", 2.6 if pointed else 1.1)

## Going unseen. Their own side sees a dark smoky ghost, clearest to whoever plays it and firmer while an enemy is close enough to see it.
## An enemy sees only a flat dark shade, which grows more solid the closer they are.
## hid: how far along that is. Until it reaches 1 an enemy can still make them out, paler and paler.
func _veil(hid: float, side: String, near: float, dt: float) -> void:
	var was: float = shown.get("veil", 0.0)
	var fading := hid < 1
	if hid > 0 and was == 0:
		_wear(UNSEEN)
		if not fading and (age < 0.1 or side == "foe" and shown.is_empty()):  # walked into view already unseen
			was = 1.0
	var to := hid * 0.8 if fading and side == "foe" else hid
	_fx("veil", to, dt, 9.0 if fading and to > was else 4.5 if to > was else 14.0)
	var now: float = shown.get("veil", 0.0)
	if now == 0:
		if was > 0:
			_wear(SEEN)
			shown.erase("pointed")  # have the line drawn in its own colour again
		return
	var close := smoothstep(0.0, 1.0, near)
	_fx("paint", 0.10 * close * close if side == "foe" else (0.34 if side == "me" else 0.22) + 0.22 * close, dt, 8.0)
	_fx("bend", 0.35 if side == "foe" else 0.7, dt, 8.0)
	_fx("smoke", lerpf(0.26, 0.85, close) if side == "foe" else 1.0, dt, 8.0)
	_fx("rim_light", 0.0 if side == "foe" else 1.0 if side == "me" else 0.7, dt, 8.0)
	var c := Color("bfeee6").lerp(Color("ff8a3a"), 0.75 * minf(1, near * 6)) if side == "me" else Color("8fc4ff")
	for m in mats:
		m.set_shader_parameter("glint", Color(c, shown.get("rim_light", 0.0)))
		m.next_pass.set_shader_parameter("drawn", 0.0 if side == "foe" and not fading else 1.0)
		if side != "foe":
			m.next_pass.set_shader_parameter("line_colour", Color(c.darkened(0.15), 0.9 * now))
			m.next_pass.set_shader_parameter("width", 1.5)

## Which of their two hands strikes, for whoever has an animation for each. The rules change hands as soon as a blow has left.
func _hand(u: Unit) -> String:
	return "attack_left" if (u.left if u.wind > 0 else not u.left) and _find("attack_left") != "" else "attack"

## Where the mouth of one of Jacinto's pistols is now.
func muzzle(left: bool) -> Vector3:
	for s: Skeleton3D in find_children("*", "Skeleton3D", true, false):
		var b := s.find_bone("PistolL" if left else "PistolR")
		if b >= 0:
			return s.global_transform * (s.get_bone_global_pose(b) * Vector3(0.197 if left else -0.197, -0.178, 0.386))
	return global_transform * Vector3(60, height * 0.7, 0)

## Where the fairy hand holds MacCrimmon's sword beside him.
func palm() -> Vector3:
	for s: Skeleton3D in find_children("*", "Skeleton3D", true, false):
		var b := weapon(s)
		if b >= 0:
			return s.global_transform * s.get_bone_global_pose(b).origin
	return global_transform * Vector3(0, height * 0.7, 30)

## Whether what he fights with is somewhere else just now.
func disarm(out: bool) -> void:
	for m: MeshInstance3D in find_children("Weapon*", "MeshInstance3D", true, false):
		m.visible = not out

## While they wind up, the clip follows how far along the rules say they are, and it runs free once the blow has landed.
func _strike(u: Unit, since: float) -> void:
	var lands: float = Data.of(u).wind
	player.speed_scale = 1.0  # never nought, or the clip before would not finish fading out
	if u.wind > 0:
		var dt := get_process_delta_time()
		drawn = clampf(drawn + dt, u.wind - Game.STEP * 1.5, u.wind) if winding else u.wind  # the rules tick less often than the screen
		player.seek(clampf(drawn - dt, 0, lands))
	elif winding:
		player.seek(lands + maxf(since, 0))
	winding = u.wind > 0

## The gesture of an ability that went off by itself. It gives way to whatever they do next.
func gesture(key: String) -> void:
	kick = 0.0
	was_cast = key
	unasked = true

## What a sculpted hero is doing. sp: how fast they go.
func _hero(u: Unit, sp: float, moving: bool, dt: float, since: float) -> void:
	kick += dt
	var casts: bool = not u.cast.is_empty() and not u.cast.get("turn", false)  # while they still turn toward it the gesture has not begun
	if casts:
		was_cast = "throw" if u.grip else u.cast.key
		unasked = false
	if casts or u.spin or u.dash:
		kick = 0.0
	lifted = 0.0 if u.brace else lifted + dt
	var presses := moving and _aims_at(u) != null
	if presses and since < fired:  # his walk goes on, so the shot shows only in his shoulders
		quirks.recoil = 0.0
	fired = since
	if u.burst and not moving:  # he goes on hammering until the last ball is out
		kick = 0.0
		was_cast = "Q"
	if u.whirl:  # kept in step with the rules: he has to be whole again when it ends
		var t: float = Data.KRATT.whirl_time - u.whirl.t
		storm = t if clip != "whirl" or absf(storm + dt - t) > 0.08 else storm + dt
		_play("whirl")
		quirks.loose = true
		player.speed_scale = 0.0
		player.seek(storm, true)
		return
	if u.pound:  # every blow lands when the rules say so. After the last he gets up, which is the end of the clip he began with
		kick = 0.0
		var t: float = Data.GOLEM.beat - u.pound.t if u.pound.left else Data.of(u).abilities.R.cast + 0.3 - u.pound.t
		var now := "pound" if u.pound.left else "R"
		storm = t if clip != now or absf(storm + dt - t) > 0.08 else storm + dt
		_play(now)
		player.speed_scale = 1.0
		player.seek(storm)
		return
	if clip == "lie":  # back on their feet
		clip = ""
		quirks.loose = false
	if clip == "whirl":
		for s: Skeleton3D in find_children("*", "Skeleton3D", true, false):
			s.reset_bone_poses()
		player.stop()
		quirks.loose = false
		quirks.turned = 0.0
	var flies: bool = not u.dash.is_empty() and u.dash.has("v")  # thrown back or leaping: that is part of the ability's own clip
	if not casts and (u.spin or u.sweep or flies):
		was_cast = MIDWAY.get(who, was_cast)
	if changing > 0:
		changing = 0.0 if moving or casts or flies or u.wind > 0 or u.stun > 0 else changing - dt
		if changing > 0:
			_play("rise" if u.form else "R")
			player.speed_scale = 1.0
			if not u.form:  # out of the crouch in which he changes, so the other way round
				player.speed_scale = 0.0
				player.seek(changing, true)
			return
	var struck: bool = since < (0.3 if moving else FOLLOW.get(who, 0.45)) and kick > since + 0.05
	var after: bool = kick < REST[who].get(was_cast, 0.0) and not moving and not (unasked and (u.wind > 0 or struck))
	var wary: bool = (u.target != null or minf(since, kick) < WARY) and _find("ready") != ""
	_play("walk" if u.lost > 0 and u.stun <= 0 and not u.held else "stun" if u.stun > 0 or u.held and not (casts or u.wind > 0 or struck or after) else ("carry" if moving else "hold") if u.grip and not casts and kick > 0.16 else "charge" if u.dash and not flies else was_cast if casts or flies or u.sweep or u.spin or after or u.burst and not moving else "press" if presses else "guard" if u.brace else "lift" if lifted < 0.42 and not moving else _hand(u) if u.wind > 0 or struck
		else ("stalk" if u.hid > 0.5 else "walk") if moving else "ready" if wary else "idle")
	player.speed_scale = clampf(sp / (STRIDE[who] * size) / (1 + Data.KRATT.stalk_speed * u.hid if clip == "stalk" else 1.0), 0.5, 2.0) * (-1.0 if clip == "press" and backward else 1.0) if clip in ["walk", "stalk", "carry", "press"] else Data.KALTHOFF.twice if u.burst and u.wound > 0 else 1.0
	if clip in ["attack", "attack_left"]:
		_strike(u, since)
	else:
		winding = false
	if u.spin:  # keep the halberd on the sweep the rules are drawing
		var t: float = Data.HEROES[who].abilities.Q.cast + Data.SPIN_TIME - u.spin.t
		if player.is_playing() and absf(player.current_animation_position - t) > 0.05:
			player.seek(t)
	if quirks.wheel >= 0:
		# walking turns it no faster than standing does, or it would run smoothly instead of catching on every spoke
		quirks.spin(lerpf(2.2, 9.0 + sp / 55.0, u.hid) if u.veil > 0 else 9.0 if clip == "E" else 5.0 if clip in ["Q", "attack", "R"] else -2.0 if clip == "stun" else 2.2, dt)

## Whoever Kalthoff's gun is on while his legs do something else.
func _aims_at(u: Unit) -> Unit:
	return u.burst.at if u.burst else u.mark if u.aims else null

## Which way his hips face. While he walks and shoots, his gun stays on the enemy: he turns at the waist, and from someone behind him he walks away backward.
func _bearing(u: Unit, moving: bool) -> float:
	var tg := _aims_at(u)
	if not moving or tg == null:
		backward = false
		return u.face
	var way := (tg.pos - u.pos).angle()
	backward = absf(angle_difference(u.face, way)) > (1.35 if backward else 1.85)
	var legs := u.face + (PI if backward else 0.0)
	return legs + 0.4 * angle_difference(legs, way)

func _waist(u: Unit, moving: bool, dt: float) -> void:
	var tg := _aims_at(u) if moving else null
	pressing = move_toward(pressing, 1.0 if tg else 0.0, dt * 6)
	if tg:
		quirks.twist = clampf(-angle_difference(-rotation.y, (tg.pos - u.pos).angle()), -1.4, 1.4) * pressing
	else:
		quirks.twist *= exp(-dt * 12)

const THROWN := 0.28   ## how long one of Kalthoff's turrets is in the air

## One of Kalthoff's turrets. He throws it to its place folded up. From then on its legs stay where they bit into the ground, and the gun turns on them.
func _gun(u: Unit, dt: float, since: float) -> void:
	var t: float = Data.KALTHOFF.setup - maxf(u.rise, 0.0)
	planted = t if planted < 0 or absf(planted + dt - t) > 0.08 else planted + dt  # the rules tick less often than the screen
	var k := clampf(planted / THROWN, 0, 1) if u.rise > 0 else 1.0
	var from := u.maker.pos + (u.pos - u.maker.pos).normalized() * 60 if u.maker else u.pos
	var p := from.lerp(u.pos, k)
	position = Vector3(p.x + jolt.x, lerpf(95, 0, k) + 300 * k * (1 - k), p.y + jolt.y)
	scale = Vector3.ONE * 1.1 * (1.05 if u.hurt > 0 else 1.0)
	light(clampf(u.hurt / 0.12, 0, 1), dt)
	_play("plant" if u.rise > 0 else "attack" if since < 0.5 else "aim" if u.target else "idle")
	if clip == "attack" and since < dt * 1.5:
		player.seek(since)
	player.speed_scale = Data.KALTHOFF.twice if Game.overwound(u) and clip != "plant" else 1.0
	turret.aim(-rotation.y - u.face, 0.0, dt, 18.0)

func _wear(s: Shader) -> void:
	for m in mats:
		m.shader = s
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if s == SEEN else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## Someone has just turned into this, or back out of something else.
const STAND := { wolfe = 0.55, werewolf = 0.75 }   ## how long that takes, see models/README.md
func change() -> void:
	changing = STAND.get(who, 0.0)
	flash = 1.0

## The last of someone who slipped out of sight. True once there is nothing left to see.
func slip(dt: float) -> bool:
	_veil(1.0, "foe", 0.0, dt)
	for what in ["paint", "bend", "smoke", "rim_light"]:
		_fx(what, 0.0, dt, 6.0)
	return shown.get("veil", 0.0) > 0.97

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

const FALL := 1.0
const SETTLE := { golem = 1.5 }   ## who takes longer to go down
## A fallen hero drops, and after FALL seconds comes apart into flakes of their own light. True once nothing is left.
func fade(dt: float) -> bool:
	if fell == 0 and player:
		if quirks:
			quirks.loose = true
		_play("die")
		player.speed_scale = 1.0
	fell += dt
	if sub == "serpent":
		_embers(maxf(0, shown.embers * (1 - fell / 1.6)))
		return fell > 3.2
	if fires:
		Flames.stoke(self, clampf(1.15 - fell, 0, 1), 0.0, Vector2.ZERO)
	if fell > SETTLE.get(sub, FALL):
		_fx("gone", minf(shown.get("gone", 0.0) + dt / 1.1, 1.0), dt, 1000.0)
	return shown.get("gone", 0.0) >= 1.0

## Fallen, but not for good: they lie there, and get up in time to stand when `left` has run out.
## Whoever has no clip for getting up goes through their fall backwards.
func lie(left: float) -> void:
	if player == null:
		return
	quirks.loose = true
	var up := _find("rise")
	var n := up if up else _find("die")
	if n == "":
		return
	var long := player.get_animation(n).length
	if left > long:
		_play("die")
		player.speed_scale = 1.0
		return
	clip = "lie"  # not one of CLIPS, so that whatever comes next starts afresh
	if player.current_animation != n:
		player.play(n, 0.12)
	player.speed_scale = 0.0
	player.seek(long - left if up else left, true)

## One of Osman's dead, or his banner, comes down.
func down() -> void:
	player.active = true
	_play("die")
	player.speed_scale = 1.0

## The white flash of a blow on troops and creatures, who share their materials. Heroes and towers have `hit` in their own.
func light(to: float, dt: float) -> void:
	var now := lerpf(lit, to, 1 - exp(-dt * (60.0 if to > lit else 16.0)))
	if now < 0.01:
		now = 0.0
	if now == lit:
		return
	lit = now
	if skins.is_empty():
		for m: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
			skins.append(m)
	for m in skins:
		m.set_instance_shader_parameter("hit", lit)

func pose(u: Unit, at: Vector2, clock: float, dt: float, since: float) -> void:
	if turret and u.sub == "turret":
		_gun(u, dt, since)
		return
	var sp := u.vel.length()
	var moving := (sp > 25 or u.turning) and u.carried == null and u.held == null  # the feet keep stepping through a turn
	position = Vector3(at.x + jolt.x, 0, at.y + jolt.y)
	rotation.x = 0
	rotation.z = 0
	var hero := u.kind == "hero"
	var waisted: bool = quirks != null and not quirks.waist.is_empty()
	rotation.y = lerp_angle(rotation.y, -_bearing(u, moving) if waisted else -u.face, 1 - exp(-dt * (30.0 if hero and pressing == 0 else 16.0)))  # the rules already take their time to turn a hero
	if waisted:
		_waist(u, moving, dt)
	if hero:
		var big := Data.size(u.sub, u.level)
		size = lerpf(size, big, 1 - exp(-dt * 3)) if size > 0 else big  # he can be seen to grow
	scale = Vector3.ONE * (1.18 * size if hero else 1.1) * (1.05 if u.hurt > 0 else 1.0)
	if tilt > 0.002:
		basis = Basis(Vector3(jolt.y, 0, -jolt.x).normalized(), tilt) * basis
	if u.lost > 0:  # they sway like somebody who has danced too long, and hardly know which way is up
		reel += dt
		var k := clampf(u.lost * 4, 0, 1) * clampf(reel * 4, 0, 1)
		basis = Basis(Vector3.RIGHT.rotated(Vector3.UP, reel * 2.3), 0.24 * k * sin(reel * 5.3)) * basis
		rotation.y += 0.5 * k * sin(reel * 4.1)
	else:
		reel = 0.0
	if u.shove and not u.shove.has("lands"):  # blown off their feet
		var k: float = 1 - clampf(u.shove.t / u.shove.dur, 0, 1)
		position.y = 42 * sin(PI * k)
		basis = Basis(Vector3(u.shove.v.y, 0, -u.shove.v.x).normalized(), 0.35 * sin(PI * k)) * basis
	if not hero:
		light(clampf(u.hurt / 0.12, 0, 1), dt)
		if u.scaled:
			scale *= 1.09
			if not shown.has("scaled"):
				shown.scaled = 1.0
				for m: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
					m.set_instance_shader_parameter("aura", Sides.mark(u.team, Color("18e07c")))
	if quirks:
		if u.hurt > 0.1 and hurt <= 0.1:
			quirks.hit()
		hurt = u.hurt
	if player:
		held -= dt
		if hero:
			_hero(u, sp, moving, dt, since)
			if held > 0 and not u.spin and not u.whirl and u.wind <= 0:
				player.speed_scale = 0.03  # never nought, as in _strike
			return
		if u.sub == "banner":
			_play("plant" if Data.OSMAN.banner_time - u.life < 0.85 else "idle")
			return
		_play("rise" if u.rise > 0 else "stun" if u.stun > 0 else "attack" if since < 0.4 else "aim" if u.sub in ["pike", "shot", "risen", "stump", "sprite"] and u.wind > 0 and not moving else "walk" if moving else "idle")
		player.speed_scale = clampf(sp / (DEAD_STRIDE if u.sub == "risen" else stride), 0.6, 2.0 if u.kind == "neutral" else 1.6) if clip == "walk" else 1.0
		if held > 0:
			player.speed_scale = 0.03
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
