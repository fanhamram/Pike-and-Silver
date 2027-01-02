class_name Gaze
extends SkeletonModifier3D
## Turns a god's chest and head toward whom it looks at, on top of the clip that is playing. What it sits on stays where it is.

const CHEST := 0.30   ## the most its chest turns, in radians. Its hand has to stay on the sceptre
const HEAD := 1.05    ## and its head on top of that

var chest := -1
var head := -1
var bolt := -1                 ## what it holds and throws
var yaw := 0.0
var held := 1.0                ## 0 while its hand is empty, 1 once the next one is in it
var muzzle := Vector3.ZERO     ## in the world

func fit(s: Skeleton3D) -> void:
	chest = s.find_bone("Chest")
	head = s.find_bone("Head")
	bolt = s.find_bone("Muzzle")

## want: how far round from where it sits facing, in radians, seen from above and clockwise.
func look(want: float, dt: float, quick: float) -> void:
	if absf(want) > 2.4:
		want = 0.0   # behind its back
	yaw = lerpf(yaw, -want, 1 - exp(-dt * quick))

func _process_modification_with_delta(_dt: float) -> void:
	var s := get_skeleton()
	var c := clampf(yaw * 0.35, -CHEST, CHEST)
	s.set_bone_pose_rotation(chest, Quaternion(Vector3.UP, c) * s.get_bone_pose_rotation(chest))
	s.set_bone_pose_rotation(head, Quaternion(Vector3.UP, clampf(yaw - c, -HEAD, HEAD)) * s.get_bone_pose_rotation(head))
	s.set_bone_pose_scale(bolt, Vector3.ONE * maxf(held, 0.001))
	muzzle = s.global_transform * s.get_bone_global_pose(bolt).origin
