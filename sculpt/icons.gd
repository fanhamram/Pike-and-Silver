extends SceneTree
## Makes the picture of every item, ui/items/<id>.png. Each item is a small sculpture in sculpt/icons/<id>.glsl, lit and painted by kit.glsl.
## xvfb-run -s "-screen 0 640x480x24" godot --rendering-method gl_compatibility -s sculpt/icons.gd -- [out=folder] [size=192] [sheet=file.png] [ids...]
## With no ids it makes all of them. sheet also puts them side by side, large and at the size of the item bar.

const AT := "res://sculpt/icons/"
const EXTRA := { PAINT = "void paint(", GLASS = "float glass(", HAZE = "vec4 haze(" }
const DRAWN := 512     ## painted at this size, then shrunk

func _init() -> void:
	var opt := { out = "res://ui/items", size = "192", sheet = "" }
	var ids := []
	for a in OS.get_cmdline_user_args():
		if "=" in a:
			opt[a.get_slice("=", 0)] = a.get_slice("=", 1)
		else:
			ids.append(a)
	if not ids:
		ids = Data.ITEMS.keys()
	DirAccess.make_dir_recursive_absolute(opt.out)
	var kit := FileAccess.get_file_as_string(AT + "kit.glsl")
	var solid := _stage()      # the thing itself, then a dark line round it, then brush strokes
	var ink := _stage("ink")
	var brush := _stage("brush")
	var made := {}
	for id in ids:
		if not FileAccess.file_exists(AT + id + ".glsl"):
			print("no sculpture for ", id)
			continue
		var code := ""
		for line in FileAccess.get_file_as_string(AT + id + ".glsl").split("\n"):
			code += (FileAccess.get_file_as_string(AT + line.get_slice(" ", 1)) if line.begins_with("//use ") else line) + "\n"
		var head := ""   # what the item says about itself has to stand before the kit reads it
		for line in code.split("\n"):
			if line.begins_with("#define "):
				head += line + "\n"
				code = code.replace(line + "\n", "")
		for k in EXTRA:
			if EXTRA[k] in code:
				head += "#define %s\n" % k
		var s := Shader.new()
		s.code = kit.replace("blend_disabled;\n", "blend_disabled;\n" + head).replace("//ITEM", code)
		solid.mat.shader = s
		var c: Color = Data.CAT_COLOR[Data.ITEMS[id].cat].srgb_to_linear()
		solid.mat.set_shader_parameter("hue", Vector3(c.r, c.g, c.b))
		for m in [solid.mat, ink.mat]:
			m.set_shader_parameter("tier", float(Data.tier(id)))
		await _paint(solid)
		await _paint(ink, solid)
		var im := await _paint(brush, ink)
		im.convert(Image.FORMAT_RGB8)
		made[id] = im.duplicate()
		im.resize(int(opt.size), int(opt.size), Image.INTERPOLATE_LANCZOS)
		im.save_png(opt.out.path_join(id + ".png"))
		print("made ", id)
	if opt.sheet:
		_sheet(made).save_png(opt.sheet)
	quit()

func _stage(pass_name := "") -> Dictionary:
	var v := SubViewport.new()
	v.size = Vector2i(DRAWN, DRAWN)
	v.transparent_bg = true
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var r := ColorRect.new()
	r.size = v.size
	r.material = ShaderMaterial.new()
	if pass_name:
		var s := Shader.new()
		s.code = FileAccess.get_file_as_string(AT + pass_name + ".glsl")
		r.material.shader = s
		r.material.set_shader_parameter("px", 1.0 / DRAWN)
	v.add_child(r)
	root.add_child.call_deferred(v)
	return { view = v, mat = r.material }

func _paint(stage: Dictionary, from := {}) -> Image:
	if from:
		stage.mat.set_shader_parameter("pic", ImageTexture.create_from_image(from.view.get_texture().get_image()))
	stage.view.render_target_update_mode = SubViewport.UPDATE_ONCE
	await process_frame
	await process_frame
	return stage.view.get_texture().get_image()

func _sheet(made: Dictionary) -> Image:
	var n := mini(made.size(), 7)
	var big := 256
	var all := Image.create_empty(n * (big + 8), ceili(made.size() / float(n)) * (big + 62), false, Image.FORMAT_RGB8)
	all.fill(Color("182a21"))
	for i in made.size():
		var at := Vector2i(i % n * (big + 8), i / n * (big + 62))
		for s in [[big, Vector2i.ZERO], [42, Vector2i(0, big + 6)], [64 - 16, Vector2i(56, big + 4)]]:
			var im: Image = made.values()[i].duplicate()
			im.resize(s[0], s[0], Image.INTERPOLATE_LANCZOS)
			all.blit_rect(im, Rect2i(0, 0, s[0], s[0]), at + s[1])
	return all
