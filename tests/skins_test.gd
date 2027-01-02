extends SceneTree
## Checks the outfits: each has its model, moves like its hero and is no smaller for a tall hat: godot --headless -s tests/skins_test.gd
var failed := 0

func ok(what: String, yes: bool, more := "") -> void:
	print("ok    " if yes else "FAIL  ", what, " ", more)
	failed += int(not yes)

func _init() -> void:
	Figures.setup(ImageTexture.create_from_image(Image.create_empty(4, 4, false, Image.FORMAT_RGBA8)))
	for hero in Skins.LIST.keys() + Data.FORMS.keys():
		var usual := _figure(hero, "")
		var seen := []
		for s in Skins.of(hero):
			var what := "%s %s" % [hero, s.id]
			ok(what + " has a model, a name and a line about it", Skins.file(hero, s.id) != "" and s.name != "" and s.about.length() in range(20, 131), "%d letters" % s.about.length())
			ok(what + " has an id accounts can keep", s.id.is_valid_ascii_identifier() and s.id == s.id.to_lower() and s.id != "" and not s.id in seen)
			seen.append(s.id)
			var f := _figure(hero, s.id)
			var a: Skeleton3D = usual.find_children("*", "Skeleton3D", true, false)[0]
			var b: Skeleton3D = f.find_children("*", "Skeleton3D", true, false)[0]
			var lost := []
			for i in a.get_bone_count():
				var j := b.find_bone(a.get_bone_name(i))
				if j < 0 or not a.get_bone_global_rest(i).is_equal_approx(b.get_bone_global_rest(j)):
					lost.append(a.get_bone_name(i))
			ok(what + " has the same bones", lost.is_empty(), str(lost))
			ok(what + " is as big", usual.body.get_child(0).scale.is_equal_approx(f.body.get_child(0).scale))
			var still := []
			for clip in usual.player.get_animation_list():
				f.player.play(clip)
				f.player.seek(f.player.get_animation(clip).length * 0.4, true)
				usual.player.play(clip)
				usual.player.seek(f.player.get_animation(clip).length * 0.4, true)
				for i in a.get_bone_count():
					if not a.get_bone_global_pose(i).origin.is_equal_approx(b.get_bone_global_pose(b.find_bone(a.get_bone_name(i))).origin):
						still.append(clip)
						break
			ok(what + " moves as its hero does", usual.player.get_animation_list().size() > 5 and still.is_empty(), str(still))
			var faces := 0
			for m: MeshInstance3D in f.find_children("*", "MeshInstance3D", true, false):
				if m.mesh is ArrayMesh:  # the game's own flames are not part of the outfit
					for i in m.mesh.get_surface_count():
						faces += m.mesh.surface_get_array_index_len(i) / 3
			ok(what + " is light enough", faces < 35000, str(faces))
			f.free()
		usual.free()
	for hero in Skins.GEAR:   # what goes with an outfit must do everything the usual one does, and look as large
		var usual: Node3D = load("res://models/%s.glb" % Skins.GEAR[hero]).instantiate()
		for s in Skins.of(hero):
			var what := "%s %s" % [Skins.GEAR[hero], s.id]
			var f := Skins.gear(hero, s.id)
			ok(what + " has a model", f != "")
			if f:
				var n: Node3D = load(f).instantiate()
				var a := Figures._bounds(usual).size
				var b := Figures._bounds(n).size
				ok(what + " is about as large", absf(b.x / a.x - 1) < 0.15 and absf(b.z / a.z - 1) < 0.15 and absf(b.y / a.y - 1) < 0.2, "%s %s" % [a, b])
				var names := func(m: Node3D): return m.find_children("*", "Skeleton3D", true, false).map(func(k): return range(k.get_bone_count()).map(k.get_bone_name))
				ok(what + " has the same bones", names.call(n) == names.call(usual))
				n.free()
		usual.free()
	ok("and there is none for the usual look or a wrong one", Skins.gear("golem", "") == "" and Skins.gear("golem", "pyjamas") == "" and Skins.gear("jacques", "royal") == "")
	ok("an outfit nobody knows is the usual look", Skins.ok("jacques", "pyjamas") == "" and Skins.ok("nobody", "royal") == "" and Skins.named("jacques", "pyjamas") == Skins.USUAL and Skins.file("jacques", "pyjamas") == "")
	Skins.wear("jacques", "royal")
	ok("you wear what you chose", Skins.worn("jacques") == "royal" and Skins.worn("augustine") == "")
	Skins.wear("jacques", "pyjamas")
	ok("and nothing that is not there", Skins.worn("jacques") == "")
	Skins.wear("wolfe", "redhood")
	ok("what a hero turns into wears the same", Skins.worn("werewolf") == "redhood" and Skins.file("werewolf", "redhood") != Skins.file("wolfe", "redhood"))
	Skins.wear("wolfe", "")
	var g := Game.new([{ id = "jacques", team = 0, skin = "royal" }, { id = "jacques", team = 1, skin = "pyjamas" }], 3)
	ok("the match knows what everyone wears", g.heroes[0].skin == "royal" and g.heroes[1].skin == "")
	ok("and nobody is stronger for it", g.heroes[0].max_hp == g.heroes[1].max_hp and g.heroes[0].dmg == g.heroes[1].dmg and g.heroes[0].ms == g.heroes[1].ms and g.heroes[0].r == g.heroes[1].r)
	print("%d failed" % failed if failed else "all fine")
	quit(mini(failed, 1))

func _figure(hero: String, skin: String) -> Figure:
	var u := Unit.new()
	u.kind = "hero"
	u.sub = Skins.owner(hero)
	u.form = hero if Data.FORMS.has(hero) else ""
	u.skin = skin
	var f := Figures.make(u)
	root.add_child(f)
	return f
