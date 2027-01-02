class_name Marks
extends Ink
## The markers on the ground: where abilities land, how far things reach, and who is aimed at. One look for the whole game, in shaders/marks.gdshader.
## Sizes are the true ones: what is inside the bright rim is hit, and the dark hem outside it is not part of the area.
## done: how much of the cast is over, 0 to 1. It fills the marker.

const HEM := 9.0                      ## the same as in the shader
const YOURS := Color("2fb0ff")        ## the player's own
const OURS := Color("f4f8fc")         ## a teammate's
const THEIRS := Color("ff3d22")

func _init() -> void:
	super(preload("res://shaders/marks.gdshader"), 4)  # under the shots and their trails

static func _kind(n: int, done := 0.0) -> float:
	return n * 10 + clampf(done, 0, 1)

## A line from a to b with round ends, reaching r to every side. arrows: 1 run from a to b, -1 back, 0 none.
func lane(a: Vector2, b: Vector2, r: float, c: Color, o := 1.0, arrows := 1, done := 0.0) -> void:
	var d := (b - a).normalized() if a.distance_to(b) > 0.5 else Vector2.RIGHT
	var x := d * (a.distance_to(b) + (r + HEM) * 2)
	var z := d.orthogonal() * (r + HEM) * 2
	var m := (a + b) / 2
	_put(Transform3D(Basis(Vector3(x.x, 0, x.y), Vector3.UP, Vector3(z.x, 0, z.y)), Vector3(m.x, 4, m.y)), c, o, Color(_kind(1, done), arrows, 0, 0))

## A round area.
func area(p: Vector2, r: float, c: Color, o := 1.0, done := 0.0, turn := 0.0) -> void:
	_put(_round(p, r + HEM, 4), c, o, Color(_kind(2, done), fposmod(turn, 1.0), 0, 0))

## How far something reaches: only a line, because nothing happens to those inside it. dashes: 0 leaves it unbroken. w: how thick the line is.
func reach(p: Vector2, r: float, c: Color, o := 1.0, dashes := 0, turn := 0.0, w := 5.0) -> void:
	_put(_round(p, r + HEM, 3.5), c, o, Color(_kind(3), dashes, fposmod(turn, 1.0), w))

## A swing from angle a0 + turn round to a0, strongest between the radii r0 and r1. With turn below zero it is only an area as wide as that, without arrows.
func sweep(p: Vector2, r0: float, r1: float, a0: float, turn: float, c: Color, o := 1.0, done := 0.0) -> void:
	_put(_round(p, r1 + HEM, 4), c, o, Color(_kind(4, done), r0 / r1, fposmod(a0 / TAU, 1.0), turn / TAU))

## Four points that close on one person.
func sight(p: Vector2, r: float, c: Color, o := 1.0, turn := 0.0) -> void:
	_put(_round(p, r + HEM, 6), c, o, Color(_kind(5), turn, 0, 0))
