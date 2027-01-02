class_name Turret
extends SkeletonModifier3D
## Turns what stands on a tower, or on the legs of Kalthoff's turret, toward whoever it is shooting at, on top of the clip that is playing. Its base stays where it was built.
## It also keeps track of where the shots and the beam leave from.

var tops: Array[int] = []          ## every bone that stands on the base
var mirror := -1                   ## what tips down to look at the target: the mirror, or the eye
var hand := -1                     ## what it throws, when that is part of the model: the scarab's sun
var from := -1
var yaw := 0.0                     ## how far round it has turned, in radians
var tilt := 0.0                    ## how far down it looks
var held := 1.0                    ## 0 while the hand is empty, 1 once the next bolt is in it
var muzzle := Vector3.ZERO         ## in the world
var seat := Vector3.ZERO           ## the middle of what turns, where the fire under the bull burns
var fitted := false

func fit(s: Skeleton3D) -> void:
	var base := s.find_bone("Root")
	for b in s.get_bone_count():
		if s.get_bone_parent(b) == base and s.get_bone_name(b) != "Stand":  # the turret's legs
			tops.append(b)
	var stem := s.find_bone("Neck0")
	if stem >= 0:   # the great serpent: only its neck turns
		tops = [stem]
	mirror = s.find_bone("Mirror")
	from = s.find_bone("Muzzle") if stem < 0 else s.find_bone("Head")
	hand = s.find_bone("Sun")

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
	muzzle = s.global_transform * s.get_bone_global_pose(from).origin
	seat = s.global_transform * s.get_bone_global_pose(tops[0]).origin
