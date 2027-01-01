class_name Turret
extends SkeletonModifier3D
## Turns what stands on a tower toward whoever it is shooting at, on top of the clip that is playing. Its base stays where it was built.
## It also keeps track of where the shots and the beam leave from.

var tops: Array[int] = []          ## every bone that stands on the base
var mirror := -1                   ## what tips down to look at the target: the mirror, or the eye
var hand := -1                     ## the thrown weapon, when there is one
var from := -1
var tip := Vector3.ZERO            ## where on that bone
var yaw := 0.0                     ## how far round it has turned, in radians
var tilt := 0.0                    ## how far down it looks
var held := 1.0                    ## 0 while the hand is empty, 1 once the next bolt is in it
var muzzle := Vector3.ZERO         ## in the world
var fitted := false

func fit(s: Skeleton3D) -> void:
	var base := s.find_bone("Root")
	for b in s.get_bone_count():
		if s.get_bone_parent(b) == base:
			tops.append(b)
	mirror = s.find_bone("Mirror")
	from = s.find_bone("Muzzle")
	if from < 0:  # a guardian: what leaves its hand, or the flower of its sceptre
		from = s.find_bone("Weapon_2")  # the importer gives the plain name to what hangs from it
		if s.find_bone("Scales") >= 0:
			tip = Vector3(0, 1.16, 0)
		else:
			hand = from

## want: where to face, measured from where the base faces. down: how steeply to look down, when there is someone to look at.
func aim(want: float, down: float, dt: float, quick: float) -> void:
	yaw = lerp_angle(yaw, want, 1 - exp(-dt * quick)) if fitted else want
	tilt = lerpf(tilt, down, 1 - exp(-dt * quick))
	fitted = true

func _process_modification_with_delta(_dt: float) -> void:
	var s := get_skeleton()
	var q := Quaternion(Vector3.UP, yaw)
	for b in tops:
		s.set_bone_pose_position(b, q * s.get_bone_pose_position(b))
		s.set_bone_pose_rotation(b, q * s.get_bone_pose_rotation(b))
	if mirror >= 0:
		s.set_bone_pose_rotation(mirror, s.get_bone_pose_rotation(mirror) * Quaternion(Vector3.RIGHT, tilt))
	if hand >= 0:
		s.set_bone_pose_scale(hand, Vector3.ONE * maxf(held, 0.001))
	muzzle = s.global_transform * (s.get_bone_global_pose(from) * tip)
