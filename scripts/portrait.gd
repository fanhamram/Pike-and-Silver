class_name Portrait
extends TextureRect
## A hero, alive, in a small world of their own that is filmed for the screen: their face in the bar at the bottom,
## and the whole bust of whoever is on a killstreak when that is announced (scripts/herald.gd).
## It shows what it is told to and never looks at the match by itself.

const TICK := 1.0 / 30       ## it is filmed this often, which is enough for something so small
const ROUND := 2.0           ## the last seconds of every hero's `streak` animation, which repeat for as long as the pose is held
## How the killstreak pose is framed: like FACE in scripts/hud.gd, but measured from where the head is once the pose is struck.
const POSE := { up = -12.0, side = 0.0, tall = 96.0, turn = 18.0 }
## Some hold something big, or are bigger than others.
const POSES := {
	augustine = { up = 2.0, tall = 122.0 },
	golem = { up = -16.0, tall = 142.0 },
	jacinto = { side = 2.0, tall = 106.0 },
	kratt = { up = -2.0, tall = 134.0 },
	leshy = { up = -4.0, tall = 136.0 },
	osman = { up = 6.0, tall = 118.0 },
	swan = { up = 2.0, tall = 146.0 },
	werewolf = { up = -8.0, side = 2.0, tall = 108.0 },
	wolfe = { side = 4.0, tall = 102.0 },
}
static var lit: ImageTexture   ## nothing hides a portrait, and by night it is seen by lamplight

var vp := SubViewport.new()
var eye := Camera3D.new()
var body := Unit.new()
var figure: Figure
var cast := {}               ## everyone it has shown so far, by shape and outfit
var wide := 1.0              ## how much more of the hero to show in the pose than POSE says
var hold := 0.0              ## how much longer the pose is held
var burns := 0.0             ## how high the fire in Condamne's hand is
var late := 0.0              ## time that has gone by since the last picture
var clock := 0.0
var at := Vector3.ZERO       ## the middle of the picture, how much fits in it, and how far they look away
var tall := 39.0
var pose_at := {}            ## where the head is in the pose, by hero
var power := 0.0             ## how brightly the hero's own marks glow

func _init() -> void:
	expand_mode = EXPAND_IGNORE_SIZE
	stretch_mode = STRETCH_SCALE
	mouse_filter = MOUSE_FILTER_IGNORE
	material = CanvasItemMaterial.new()
	material.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c8d6f0")
	env.ambient_light_energy = 0.95
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, -35, 0)
	sun.light_color = Color("ffe6b8")
	vp.add_child(sun)
	eye.fov = 20
	eye.near = 5
	eye.far = 2000
	vp.add_child(eye)
	add_child(vp)
	texture = vp.get_texture()
	body.kind = "hero"

func _ready() -> void:
	resized.connect(_fit)
	_fit()

## As many dots as the screen has there, and more where it is small, so that the lines stay smooth.
func _fit() -> void:
	var k := maxf(1.5, get_viewport().get_final_transform().get_scale().x)
	vp.size = Vector2i((size * k).max(Vector2(16, 16)))

func _key(u: Unit) -> String:
	return u.shape() + " " + u.skin

## Makes the figure of somebody who will be needed soon, so that the game does not stop for a moment when they are.
func expect(u: Unit) -> Figure:
	var k := _key(u)
	if not cast.has(k):
		if lit == null:
			var im := Image.create_empty(1, 1, false, Image.FORMAT_RGBA8)
			im.fill(Color.WHITE)
			lit = ImageTexture.create_from_image(im)
		var f := Figures.make(u)
		for m in f.mats:
			m.set_shader_parameter("sight", lit)
		if f.player:
			f.player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		f.visible = false
		vp.add_child(f)
		cast[k] = f
	return cast[k]

## Shows this hero as they are now: their shape, and what they wear.
func of(u: Unit) -> void:
	body.sub = u.sub
	body.form = u.form
	body.skin = u.skin
	body.team = u.team
	body.id = u.id
	var f := expect(u)
	if f == figure:
		return
	if figure:
		figure.visible = false
	figure = f
	figure.visible = true
	for m in f.mats:
		m.set_shader_parameter("force", Sides.of(u.team, Figures.MAGIC.get(u.shape(), Color("ffd76a"))))
		m.next_pass.set_shader_parameter("width", 900.0 / vp.size.y * 1.2)
	Flames.colour(f, u.team)
	_cut()
	for other in Data.FORMS:   # whatever they can turn into stands ready
		if Data.FORMS[other].who == u.sub and u.form == "":
			var then := Unit.new()
			then.kind = "hero"
			then.sub = u.sub
			then.form = other
			then.skin = u.skin
			expect(then)

func forget() -> void:
	for k in cast:
		cast[k].queue_free()
	cast.clear()
	figure = null
	hold = 0

## Strikes the killstreak pose, and holds it for so many seconds.
func strike(time: float) -> void:
	hold = time
	if figure and figure.player:
		figure.clip = ""   # from the beginning, even out of the same pose

## Goes straight to where the camera belongs, without moving there.
func _cut() -> void:
	figure.pose(body, Vector2.ZERO, clock, 0.0, 9.0)   # so that they have their size
	var w := _wish()
	body.face = deg_to_rad(90 - w.turn)
	figure.rotation.y = -body.face
	figure.pose(body, Vector2.ZERO, clock, 0.0, 9.0)
	if figure.player:
		figure.player.advance(0)
	w = _wish()
	at = w.at
	tall = w.tall
	_film()

## Where the camera should be now.
func _wish() -> Dictionary:
	if hold > 0:
		var l: Dictionary = POSE.merged(POSES.get(body.shape(), {}), true)
		return { at = _pose_head() + Vector3(l.side, l.up, 0) * wide, tall = l.tall * wide, turn = l.turn }
	var l: Dictionary = Hud.FACE.merged(Hud.FACES.get(body.shape(), {}), true)
	return { at = figure.head() + Vector3(l.side, l.up, 0), tall = l.tall, turn = l.turn }

## The head moves while they hold the pose, and the camera does not run after it. It does until they have struck it.
func _pose_head() -> Vector3:
	var who := body.shape()
	if figure.player and figure.player.current_animation.ends_with("streak") and figure.player.current_animation_position < figure.player.current_animation_length - ROUND - 0.2:
		return figure.head()
	if not pose_at.has(who):
		var p := figure.player
		var n := figure._find("streak") if p else ""
		if n == "":
			return figure.head()
		var was := p.current_animation
		var when := p.current_animation_position if was else 0.0
		var turned := figure.rotation.y
		figure.rotation.y = deg_to_rad(POSE.merged(POSES.get(who, {}), true).turn - 90)
		p.play(n, 0.0)
		p.seek(p.get_animation(n).length - ROUND, true)
		pose_at[who] = figure.head() / figure.scale.y   # whoever grows is larger later on
		figure.rotation.y = turned
		if was:
			p.play(was, 0.0)
			p.seek(when, true)
	return pose_at[who] * figure.scale.y

func _film() -> void:
	eye.position = at + Vector3(0, 0, tall / 2 / tan(deg_to_rad(eye.fov / 2)))
	eye.look_at(at)

func _process(dt: float) -> void:
	if figure == null or not is_visible_in_tree():
		return
	late += dt
	if late < TICK * 0.95:
		return
	tick(late)
	late = 0.0
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE

## Moves everything on.
func tick(dt: float) -> void:
	clock += dt
	hold = maxf(0, hold - dt)
	var w := _wish()
	body.face = deg_to_rad(90 - w.turn)
	var k := 1 - exp(-dt * 7)
	at = at.lerp(w.at, k)
	tall = lerpf(tall, w.tall, k)
	_film()
	figure.boasting = hold > 0
	figure.pose(body, Vector2.ZERO, clock, dt, 9.0)
	_play_on(dt)
	figure._fx("power", power, dt, 5.0)
	if figure.fires:   # Condamne: the fire in her hand
		burns = lerpf(burns, 1.2 if hold > 0 else 0.0, k)
		Flames.stoke(figure, 1.0 + 0.3 * burns, burns, Vector2.ZERO)

## The last part of the killstreak pose repeats for as long as it is held.
func _play_on(dt: float) -> void:
	var p := figure.player
	if p == null:
		return
	if figure.boasting and p.current_animation and p.current_animation_position + dt >= p.current_animation_length:
		p.seek(p.current_animation_position + dt - ROUND, true)
	else:
		p.advance(dt)
