class_name Quirks
extends SkeletonModifier3D
## What a hero's bones do on top of the clip that is playing: Kratt's cartwheel, which has to keep turning from one clip to the next,
## how each hero takes a hit, and how Kalthoff turns at the waist to shoot one way while he walks another.

## How a hit shows. Each: the bone, the axis it turns about, how far in radians, how many times a second it swings, how fast it dies away, and how late it starts.
const TAKES := {
	kratt = [["Chest", Vector3(0.3, 1, 0.6), 0.16, 9.0, 9.0, 0.0], ["Yoke", Vector3(0.2, 0.3, 1), 0.26, 13.0, 8.0, 0.02], ["Head", Vector3(0, 1, 0.5), 0.5, 11.0, 7.0, 0.03], ["Jaw", Vector3.RIGHT, 0.5, 15.0, 6.0, 0.03],
		["Sickle", Vector3.RIGHT, 0.35, 16.0, 6.0, 0.05], ["Fork", Vector3(1, 0, 1), 0.3, 14.0, 6.0, 0.05], ["UpperArm_L", Vector3(1, 0, 0.6), 0.28, 10.0, 7.0, 0.03], ["UpperArm_R", Vector3(1, 0, -0.5), 0.2, 12.0, 8.0, 0.04]],
	leshy = [["Spine", Vector3(-1, 0.25, 0.2), 0.13, 1.5, 4.5, 0.0], ["Head", Vector3(-1, 0.4, 0.3), 0.3, 1.9, 4.2, 0.08], ["Jaw", Vector3.RIGHT, 0.3, 3.0, 5.0, 0.05]],
	augustine = [["Spine", Vector3(-0.5, 0.9, 0), 0.10, 3.0, 9.0, 0.0], ["Head", Vector3(-0.3, -1, 0), 0.16, 3.4, 8.0, 0.03], ["Plume", Vector3(1, 0, 0.4), 0.6, 4.5, 6.0, 0.04]],
	condamne = [["Spine", Vector3(-1, -0.4, 0), 0.12, 2.4, 6.5, 0.0], ["Head", Vector3(0.3, 0.3, 1), 0.34, 2.8, 5.0, 0.04], ["Plume", Vector3(1, 0, 0.5), 0.4, 2.6, 4.5, 0.06], ["Rope", Vector3(1, 0, 0.7), 0.5, 2.9, 4.0, 0.05]],
	# his bones knock together, quick and small, and the tall hat is the last to be still
	osman = [["Spine", Vector3(-0.8, 0.6, 0), 0.09, 5.0, 8.0, 0.0], ["Chest", Vector3(0.2, 1, 0.3), 0.07, 13.0, 9.0, 0.01], ["Head", Vector3(-0.6, 0.7, 0.5), 0.2, 7.0, 6.0, 0.03], ["Plume", Vector3(1, 0, 0.3), 0.3, 3.2, 4.5, 0.05], ["Quiver", Vector3(0.4, 0, 1), 0.25, 9.0, 6.0, 0.04], ["UpperArm_L", Vector3(1, 0, 0.5), 0.08, 12.0, 8.0, 0.02]],
	# a sentry is trained not to show it: short and stiff, and only the air bag on his chest goes on swinging
	corvino = [["Spine", Vector3(-1, 0.4, 0), 0.10, 3.2, 9.0, 0.0], ["Head", Vector3(-0.5, 0.8, 0.2), 0.16, 3.6, 8.5, 0.03], ["Bag", Vector3(1, 0, 0.5), 0.45, 3.4, 4.5, 0.04], ["Sword", Vector3(0.5, 0, 1), 0.14, 3.0, 5.0, 0.05]],
	# wood gives little, and the leaves on him are the last to be still
	greenman = [["Spine", Vector3(-1, 0.4, 0), 0.10, 2.3, 7.5, 0.0], ["Head", Vector3(-0.5, 0.7, 0.3), 0.17, 2.8, 6.5, 0.04], ["Beard", Vector3.RIGHT, 0.34, 4.4, 5.0, 0.05], ["Cape", Vector3.RIGHT, 0.24, 3.6, 4.5, 0.05], ["KiltF", Vector3.RIGHT, 0.26, 3.9, 4.5, 0.05], ["UpperArm_L", Vector3(1, 0, 0.5), 0.12, 2.6, 7.0, 0.03]],
	# a craftsman takes it with a grunt, and everything that hangs on him rattles
	kalthoff = [["Spine", Vector3(-1, 0.4, 0), 0.09, 2.8, 8.5, 0.0], ["Head", Vector3(-0.5, 0.7, 0.3), 0.16, 3.3, 8.0, 0.03], ["Pack", Vector3(0.8, 0, 1), 0.13, 5.5, 6.0, 0.03], ["Pot", Vector3(1, 0, 0.6), 0.6, 4.2, 4.0, 0.05], ["WindingKey", Vector3(1, 0, 0.6), 0.5, 4.8, 4.0, 0.05], ["Purse", Vector3(1, 0, 0.3), 0.3, 4.0, 5.0, 0.05], ["ApronL", Vector3.RIGHT, 0.2, 3.6, 5.0, 0.05], ["ApronR", Vector3.RIGHT, 0.2, 3.4, 5.0, 0.05]],
	# some tons of clay: it is the blow that stops, and only his head says that he noticed
	golem = [["Spine", Vector3(-1, 0.4, 0), 0.045, 1.9, 8.0, 0.0], ["Head", Vector3(-0.4, 0.8, 0.2), 0.11, 2.2, 6.0, 0.05]],
	# he does not give an inch: his back takes it, and only his head turns with the blow
	jacinto = [["Spine", Vector3(-1, 0.3, 0), 0.07, 2.8, 10.0, 0.0], ["Head", Vector3(-0.3, 0.9, 0.2), 0.22, 3.4, 7.5, 0.02], ["Cloak", Vector3.RIGHT, 0.26, 3.2, 4.5, 0.05], ["ScapTip", Vector3.RIGHT, 0.3, 4.0, 5.0, 0.06]],
	# a man with that much breath in him hardly sways, but everything that hangs on him and on the pipes does
	piper = [["Spine", Vector3(-1, 0.4, 0), 0.09, 2.9, 8.5, 0.0], ["Head", Vector3(-0.4, 0.8, 0.3), 0.15, 3.4, 8.0, 0.03], ["Drones", Vector3(1, 0, 0.7), 0.16, 4.0, 5.5, 0.03], ["Feather", Vector3(1, 0, 0.4), 0.5, 4.6, 5.0, 0.04], ["Ribbon", Vector3(1, 0, 0.6), 0.5, 3.4, 4.0, 0.05], ["Fly", Vector3.RIGHT, 0.24, 3.2, 4.5, 0.05], ["Pouch", Vector3(1, 0, 0.3), 0.3, 4.2, 5.0, 0.05]],
	swan = [["Spine", Vector3(-1, 0.3, 0), 0.09, 2.6, 9.0, 0.0], ["Head", Vector3(-0.4, -0.8, 0.3), 0.17, 3.2, 8.0, 0.03]],
	wolfe = [["Spine", Vector3(-0.9, 0.5, 0), 0.13, 2.6, 8.5, 0.0], ["Head", Vector3(-0.5, 0.8, 0.3), 0.2, 3.2, 8.0, 0.03], ["Plume", Vector3(1, 0, 0.4), 0.45, 4.0, 5.5, 0.05], ["Horn", Vector3(1, 0, 0.6), 0.4, 3.4, 4.5, 0.05], ["Forearm_L", Vector3(1, 0, 0.5), 0.3, 7.0, 6.0, 0.02]],   # the wolf's arm takes it worst
	werewolf = [["Spine", Vector3(-0.8, 0.7, 0), 0.10, 3.2, 8.0, 0.0], ["Head", Vector3(-0.6, 0.9, 0.4), 0.24, 4.2, 7.0, 0.02], ["Jaw", Vector3.RIGHT, 0.3, 5.0, 6.0, 0.02], ["Tail1", Vector3(0, 1, 0), 0.35, 2.6, 4.0, 0.05], ["Horn", Vector3(1, 0, 0.6), 0.4, 3.2, 4.5, 0.05]],
	jacques = [["Spine", Vector3(-1, 0.5, 0), 0.2, 3.2, 8.0, 0.0], ["Head", Vector3(0.9, -0.5, 0.2), 0.3, 3.6, 7.5, 0.05], ["Cape", Vector3.RIGHT, 0.4, 3.0, 5.0, 0.05]],
}
const SPOKE := TAU / 10

var takes: Array = []
var since := 9.0   # seconds since the last hit that showed
var side := 1.0    # every other hit knocks them the other way
var wheel := -1
var turned := 0.0  # how far the wheel has gone round
var pace := 0.0    # how fast it goes, in radians a second
var loose := false # the wheel has come off and the clip moves it
var waist: Array[int] = []   ## for whoever can turn at the waist: the two bones it is shared between, the lower first
var gun := -1                ## and what they hold, which hangs on no bone of theirs and has to come along
var twist := 0.0             ## how far round they are turned, in radians
var recoil := 9.0            ## seconds since the last shot that shook them

const TWISTS := ["kalthoff"]
const JUMP := 0.085          ## how far one shot throws them back, in radians

func fit(who: String, s: Skeleton3D) -> void:
	wheel = s.find_bone("Wheel")
	for a in TAKES.get(who, []):
		var b := s.find_bone(a[0])
		if b >= 0:
			takes.append([b, a[1].normalized()] + a.slice(2))
	if who in TWISTS:
		waist = [s.find_bone("Spine"), s.find_bone("Chest")]
		gun = Figure.weapon(s)

func hit() -> void:
	if since > 0.18:
		since = 0.0
		side = -side

## The wheel picks up speed faster than it loses it.
func spin(want: float, dt: float) -> void:
	pace = lerpf(pace, want, 1 - exp(-dt * (9.0 if want > pace else 2.2)))
	turned = fposmod(turned + pace * dt, TAU)

func _process_modification_with_delta(dt: float) -> void:
	var s := get_skeleton()
	since += dt
	if wheel >= 0 and not loose:
		var t := turned + 0.22 * SPOKE * sin(turned / SPOKE * TAU)  # it catches a little on every spoke
		s.set_bone_pose_rotation(wheel, s.get_bone_pose_rotation(wheel) * Quaternion(Vector3.BACK, t))
	recoil += dt
	var held := s.get_bone_global_pose(waist[1]) if waist else Transform3D.IDENTITY
	var turns: bool = waist and not loose and (absf(twist) > 0.001 or recoil < 0.5)
	if turns:
		for b in waist:
			_turn(s, b, Quaternion(Vector3.UP, twist / waist.size()))
		_turn(s, waist[0], Quaternion(Vector3.RIGHT.rotated(Vector3.UP, twist), -JUMP * minf(1, recoil * 40) * exp(-recoil * 13)))
	_shaken(s)
	if waist and (turns or since < 1.2):  # the gun stays in their hands
		s.set_bone_global_pose(gun, s.get_bone_global_pose(waist[1]) * held.affine_inverse() * s.get_bone_global_pose(gun))

## Turns a bone and all that hangs on it, with the axis given as the whole figure has it.
func _turn(s: Skeleton3D, b: int, q: Quaternion) -> void:
	var up := s.get_bone_global_pose(s.get_bone_parent(b)).basis.get_rotation_quaternion()
	s.set_bone_pose_rotation(b, up.inverse() * q * up * s.get_bone_pose_rotation(b))

func _shaken(s: Skeleton3D) -> void:
	if since > 1.2:
		return
	for a in takes:
		var t: float = since - a[5]
		if t > 0:
			s.set_bone_pose_rotation(a[0], s.get_bone_pose_rotation(a[0]) * Quaternion(a[1], side * a[2] * exp(-t * a[4]) * sin(t * a[3] * TAU)))
