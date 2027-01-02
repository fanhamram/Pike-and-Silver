class_name Wire
## Packs what the rules keep (numbers, words, places, units) into as few bytes as it can, and unpacks it on the other computer.
## Words that both computers know from Data travel as a number. Any other word is spelled out, so nothing has to be registered here.

const PROTOCOL := 2   ## raise this when the way things are packed changes: computers with different ones refuse each other

enum { NULL, FALSE, TRUE, ZERO, ONE, BYTE, SHORT, INT, FLOAT, DOWN, UP, WORD, SPELL, PLACE, UNIT, LIST, BOOK, PATCH, COLOR, OTHER }

## What an event or an effect is often described with. Only to save bytes.
const COMMON := ["k", "id", "pos", "team", "sub", "kind", "key", "src", "a", "to", "n", "r", "s", "c", "by", "from", "at", "with", "share", "crit", "cast", "echo", "dot", "burn", "fire", "beam", "head", "own", "assist", "bounty",
	"big", "god", "wood", "lane", "level", "rank", "hero", "look", "homing", "lock", "sp", "left", "vel", "pierce", "fall", "hold", "slow", "splash", "done", "t", "dur", "arm", "beat", "host", "heal", "dps", "ends", "melt", "dir",
	"turn", "block", "hit", "atk", "dmg", "mend", "coin", "die", "text", "say", "use", "summon", "landed", "gold", "bad", "deny", "troop", "neutral", "struct", "winner", "camps", "alive", "on", "far", "bite", "slain", "raised", "helpers"]

static var words: PackedStringArray = []
static var number := {}

static func setup() -> void:
	if words:
		return
	var all := {}
	_gather((load("res://scripts/data.gd") as Script).get_script_constant_map(), all)
	for w in COMMON:
		all[w] = true
	for w in all:
		words.append(w)
	words.sort()
	for i in words.size():
		number[words[i]] = i

static func _gather(v: Variant, all: Dictionary) -> void:
	if v is Dictionary:
		for k in v:
			_gather(k, all)
			_gather(v[k], all)
	elif v is Array:
		for x in v:
			_gather(x, all)
	elif v is String and v.length() < 20 and not " " in v:
		all[v] = true

## Two computers can play together only when this is the same on both: the same heroes, numbers and fields.
static func version() -> int:
	setup()
	var fields: Array = Unit.new().get_script().get_script_property_list().map(func(p): return p.name)
	return hash([PROTOCOL, var_to_str((load("res://scripts/data.gd") as Script).get_script_constant_map()), fields, words])

## know: called with every unit that is mentioned, so that the other side can be told about it first.
static func put(b: StreamPeerBuffer, v: Variant, know: Callable) -> void:
	match typeof(v):
		TYPE_NIL:
			b.put_u8(NULL)
		TYPE_BOOL:
			b.put_u8(TRUE if v else FALSE)
		TYPE_INT:
			if v >= 0 and v < 256:
				b.put_u8(BYTE)
				b.put_u8(v)
			elif v >= -32768 and v < 32768:
				b.put_u8(SHORT)
				b.put_16(v)
			else:
				b.put_u8(INT)
				b.put_64(v)
		TYPE_FLOAT:
			if v == 0.0:
				b.put_u8(ZERO)
			elif v == 1.0:
				b.put_u8(ONE)
			else:
				b.put_u8(FLOAT)
				b.put_float(v)
		TYPE_STRING, TYPE_STRING_NAME:
			var n: int = number.get(String(v), -1)
			if n >= 0:
				b.put_u8(WORD)
				b.put_u16(n)
			else:
				b.put_u8(SPELL)
				b.put_utf8_string(v)
		TYPE_VECTOR2:
			b.put_u8(PLACE)
			b.put_float(v.x)
			b.put_float(v.y)
		TYPE_COLOR:
			b.put_u8(COLOR)
			b.put_u32(v.to_rgba32())
		TYPE_OBJECT:
			if v is Unit:
				b.put_u8(UNIT)
				b.put_u16(v.id)
				know.call(v)
			else:
				b.put_u8(NULL)
		TYPE_ARRAY:
			b.put_u8(LIST)
			b.put_u16(v.size())
			for x in v:
				put(b, x, know)
		TYPE_DICTIONARY:
			b.put_u8(BOOK)
			b.put_u16(v.size())
			for k in v:
				put(b, k, know)
				put(b, v[k], know)
		_:
			b.put_u8(OTHER)
			b.put_var(v)

## find: gives the unit with an id, or null. DOWN and UP come back as plain numbers; whoever cares looks at the tag before.
static func take(b: StreamPeerBuffer, find: Callable) -> Variant:
	return body(b, b.get_u8(), find)

static func body(b: StreamPeerBuffer, tag: int, find: Callable) -> Variant:
	match tag:
		FALSE: return false
		TRUE: return true
		ZERO: return 0.0
		ONE: return 1.0
		BYTE: return b.get_u8()
		SHORT: return b.get_16()
		INT: return b.get_64()
		FLOAT, DOWN, UP: return b.get_float()
		WORD: return words[b.get_u16()]
		SPELL: return b.get_utf8_string()
		PLACE:
			var x := b.get_float()
			return Vector2(x, b.get_float())
		COLOR: return Color.hex(b.get_u32())
		UNIT: return find.call(b.get_u16())
		LIST:
			var out := []
			for i in b.get_u16():
				out.append(take(b, find))
			return out
		BOOK:
			var out := {}
			for i in b.get_u16():
				var k: Variant = take(b, find)
				out[k] = take(b, find)
			return out
		OTHER: return b.get_var()
	return null
