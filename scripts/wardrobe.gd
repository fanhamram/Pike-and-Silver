class_name Wardrobe
extends Control
## The screen where a hero changes clothes: the hero on a turntable on the left, everything they can wear on the right.
## Drag to turn them, click them to see a move. Whatever you click in the list is put on at once.

const VIEW := Vector2(740, 800)
const SIDE := 640.0
const SHOW := ["streak", "attack", "Q", "W", "E", "R"]   ## the moves a click goes through

var hud: Hud
var hero := ""
var turn := Node3D.new()        ## the turntable
var figure: Figure
var body := Unit.new()
var eye := Camera3D.new()
var clock := 0.0
var held := false
var pulled := 0.0               ## how far this drag has gone
var rest := 0.0                 ## the turntable waits this long after a drag
var move := -1
var move_t := 0.0
var list := VBoxContainer.new()
var heroes := HBoxContainer.new()
var title := Look.label("", 46, Look.INK, Look.title)
var other := Look.button("", _other)   ## shows what the hero turns into, for those who do

func setup(h: Hud) -> void:
	hud = h
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.03, 0.06, 0.04, 0.82)
	shade.set_anchors_preset(PRESET_FULL_RECT)
	add_child(shade)
	var mid := CenterContainer.new()
	mid.set_anchors_preset(PRESET_FULL_RECT)
	add_child(mid)
	var both := HBoxContainer.new()
	both.add_theme_constant_override("separation", 26)
	mid.add_child(both)
	both.add_child(_stage())
	var right := VBoxContainer.new()
	right.custom_minimum_size.x = SIDE
	right.add_theme_constant_override("separation", 14)
	both.add_child(right)
	var top := HBoxContainer.new()
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	top.add_child(title)
	other.size_flags_vertical = SIZE_SHRINK_CENTER
	top.add_child(other)
	right.add_child(top)
	heroes.add_theme_constant_override("separation", 8)
	right.add_child(heroes)
	list.add_theme_constant_override("separation", 10)
	list.size_flags_vertical = SIZE_EXPAND_FILL
	right.add_child(list)
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 16)
	right.add_child(foot)
	foot.add_child(Look.button("Done", _done, true))
	foot.add_child(Look.label("Everyone in a match sees what you wear. Outfits change nothing but the look.", 16, Look.DIM))
	var me := hud.main.net.mine()
	show_hero(me.hero if me else hud.main.pick)

func _done() -> void:
	if hud.main.net.online():
		hud.main.to_friends()
	else:
		hud.first_screen()

func _stage() -> Control:
	var box := SubViewportContainer.new()
	box.custom_minimum_size = VIEW
	box.stretch = true
	box.mouse_default_cursor_shape = CURSOR_DRAG
	box.gui_input.connect(_drag)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	box.add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c8d6f0")
	env.ambient_light_energy = 0.85
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	for l in [[Vector3(-38, -32, 0), Color("ffe6b8"), 1.05, true], [Vector3(-20, 150, 0), Color("8fb4ff"), 0.5, false]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = l[0]
		sun.light_color = l[1]
		sun.light_energy = l[2]
		sun.shadow_enabled = l[3]
		sun.directional_shadow_max_distance = 1500
		vp.add_child(sun)
	for s in [[84.0, 88.0, 9.0, -4.5, "5d5a50"], [94.0, 100.0, 8.0, -13.0, "47453e"]]:  # two round steps of stone
		var disc := MeshInstance3D.new()
		var m := CylinderMesh.new()
		m.top_radius = s[0]
		m.bottom_radius = s[1]
		m.height = s[2]
		m.radial_segments = 72
		disc.mesh = m
		disc.position.y = s[3]
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(s[4])
		mat.roughness = 0.9
		disc.material_override = mat
		vp.add_child(disc)
	vp.add_child(turn)
	eye.fov = 26
	eye.near = 10
	eye.far = 3000
	vp.add_child(eye)
	return box

func show_hero(id: String) -> void:
	hero = id
	body.form = ""
	turn.rotation.y = deg_to_rad(-24)
	_title()
	_put_on()
	_fill()

func _title() -> void:
	title.text = Data.HEROES[hero].name
	var form := _form()
	other.visible = form != ""
	if form:
		other.text = "See the man" if body.form else "See the %s" % Data.FORMS[form].name.to_lower()

## What this hero can turn into, or "".
func _form() -> String:
	for f in Data.FORMS:
		if Data.FORMS[f].who == hero:
			return f
	return ""

func _other() -> void:
	body.form = "" if body.form else _form()
	_title()
	_put_on()
	_fill()

## The figure on the turntable, in what it wears now.
func _put_on() -> void:
	if figure:
		figure.queue_free()
	var form := body.form
	body = Unit.new()
	body.form = form
	body.kind = "hero"
	body.sub = hero
	body.skin = Skins.worn(hero)
	body.face = PI / 2
	figure = Figures.make(body)
	turn.add_child(figure)
	figure.rotation.y = -body.face
	var tall := maxf(figure.height * 1.18, minf(Figures._bounds(figure).end.y * 1.04, figure.height * 1.6))   # an owl or a plume on a hat has to fit in too
	eye.position = Vector3(0, tall * 0.60, tall * 2.75 + 60)
	eye.look_at_from_position(eye.position, Vector3(0, tall * 0.535, 0))
	move = -1

func _fill() -> void:
	for c in heroes.get_children() + list.get_children():
		c.get_parent().remove_child(c)
		c.queue_free()
	var wide := minf((SIDE + 8) / Data.HEROES.size() - 8, 76)
	for id in Data.HEROES:
		var p := _frame(id == hero, 8, 3)
		p.add_child(_pic(hud.faces.get(id), Vector2(wide - 6, (wide - 6) * 1.08)))
		p.tooltip_text = Data.HEROES[id].name
		p.gui_input.connect(func(e):
			if _clicked(e) and id != hero:
				hud.main.pick = id
				if hud.main.net.online():
					hud.main.net.choose("hero", id)
				show_hero(id))
		heroes.add_child(p)
	for s in [{ id = "", name = Skins.USUAL, about = "As everybody knows them." }] + Skins.of(hero):
		list.add_child(_row(s))

func _row(s: Dictionary) -> Control:
	var on: bool = Skins.worn(hero) == s.id
	var p := _frame(on, 12, 10)
	var row := HBoxContainer.new()
	row.mouse_filter = MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 16)
	p.add_child(row)
	var pic := _pic(null, Vector2(190, 152))
	row.add_child(pic)
	_picture(pic, body.shape(), s.id)
	var v := VBoxContainer.new()
	v.mouse_filter = MOUSE_FILTER_IGNORE
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 4)
	row.add_child(v)
	v.add_child(Look.label(s.name, 28, Look.GOLD if on else Look.INK, Look.title))
	v.add_child(Look.wrap(Look.label(s.about, 17, Look.DIM), SIDE - 190 - 16 - 24))
	if on:
		v.add_child(Look.label("Worn now", 16, Look.GOLD, Look.bold))
	p.gui_input.connect(func(e):
		if _clicked(e) and not on:
			_wear(s.id))
	return p

func _wear(id: String) -> void:
	Skins.wear(hero, id)
	if hud.main.net.online():
		hud.main.net.choose("skin", Skins.worn(hero))
	_put_on()
	_fill()
	await hud.dress(hero)
	if _form():
		await hud.dress(_form())
	if is_inside_tree():
		_fill()

## Fills in a picture once it has been taken.
func _picture(pic: TextureRect, id: String, skin: String) -> void:
	var two: Array = await hud.picture(id, skin)
	if is_instance_valid(pic):
		var top := AtlasTexture.new()  # from the knees up: what they wear matters here, not how far their weapon reaches
		top.atlas = two[0]
		top.region = Rect2(275, 10, 330, 264)
		pic.texture = top

func _frame(on: bool, radius: int, pad: int) -> PanelContainer:
	var p := PanelContainer.new()
	var s := Look.flat(Look.PANEL, radius, Look.GOLD if on else Look.LINE, 3 if on else 2, pad)
	s.set_content_margin_all(pad)
	p.add_theme_stylebox_override("panel", s)
	p.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	return p

func _pic(t: Texture2D, size_: Vector2) -> TextureRect:
	var pic := TextureRect.new()
	pic.texture = t
	pic.custom_minimum_size = size_
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	pic.texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	pic.mouse_filter = MOUSE_FILTER_IGNORE
	return pic

static func _clicked(e: InputEvent) -> bool:
	return e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT

func _drag(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		held = e.pressed
		if e.pressed:
			pulled = 0.0
		elif pulled < 6:
			_show_off()
		rest = 3.0
	elif e is InputEventMouseMotion and held:
		turn.rotation.y += e.relative.x * 0.011
		pulled += absf(e.relative.x) + absf(e.relative.y)

## The next of their moves.
func _show_off() -> void:
	move = (move + 1) % SHOW.size()
	move_t = 0.0
	figure.clip = ""
	figure._play(SHOW[move])
	figure.player.speed_scale = 1.0

func _process(dt: float) -> void:
	clock += dt
	rest = maxf(0, rest - dt)
	if not held and rest == 0:
		turn.rotation.y += dt * 0.35
	if figure == null or figure.player == null:
		return
	if move >= 0 and move_t < figure.player.current_animation_length and figure.player.is_playing():
		move_t += dt
		return
	figure.pose(body, Vector2.ZERO, clock, dt, 9.0)
