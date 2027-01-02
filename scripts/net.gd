class_name Net
extends Node
## Playing with others, on Godot's own multiplayer: one player hosts, the others join by the host's address, and everything goes through @rpc calls.
## Only the host's computer plays the match. Those who joined send what they want to do (`ask`), and are sent what their side can see (`Feed` packs it, `Mirror` unpacks it).
## `call_remote` functions marked "authority" run on those who joined, and "any_peer" ones on the host.

signal changed             ## who is here, what they picked, or how the connection stands: for the screen in `friends.gd`

const PORT := 16220        ## UDP. The host's router has to let this through for players outside the house
const MOST := 11           ## besides the host
const WAIT := 10.0         ## seconds to wait for an answer when joining
const ORDERS := ["move", "attack", "attack_move", "stop", "start_recall", "learn", "buy", "sell", "use", "call_out", "put_down"]
const NAME := 16           ## letters in a player's name

var main: Main
var mode := ""             ## "", host or guest
var stage := ""            ## joining, lobby or match
var note := ""             ## what went wrong last, for the screen
var size := 6
var skill := "normal"
var seats: Array[Dictionary] = []  ## everybody here: peer, name, team, hero, lane, index (their place among the heroes), skin (what their hero wears)
var feed: Feed
var mirror: Mirror
var hands := {}            ## the host's: peer -> { press, looks, asks }
var wait := 0.0
var look_t := 0.0
var tokens := {}           ## the host's: whose hero is whose, so that somebody who drops out gets theirs back: index -> token
var outside := ""          ## the address for players outside the house, once the router has told us
var router := ""           ## "", asking, open or shut
var upnp: RefCounted
var thread: Thread
var me := {}               ## this player's name and token, kept between games

func _ready() -> void:
	multiplayer.peer_disconnected.connect(_left)
	multiplayer.connected_to_server.connect(_hello)
	multiplayer.connection_failed.connect(func(): _fail("Nobody answered at that address."))
	multiplayer.server_disconnected.connect(func(): _fail("The host has left, so the match is over." if stage == "match" else "The host closed the match."))
	var f := ConfigFile.new()
	f.load("user://player.cfg")
	me = { name = f.get_value("me", "name", ""), token = f.get_value("me", "token", "%x%x" % [randi(), randi()]), address = f.get_value("me", "address", "") }

func _exit_tree() -> void:
	_shut_router()

func remember() -> void:
	var f := ConfigFile.new()
	for k in me:
		f.set_value("me", k, me[k])
	f.save("user://player.cfg")

## A web page may not open the kind of connection this needs.
static func possible() -> bool:
	return not OS.has_feature("web") and ClassDB.class_exists("ENetMultiplayerPeer")

func online() -> bool:
	return mode != ""

func guest() -> bool:
	return mode == "guest"

func hosting() -> bool:
	return mode == "host"

## This computer's own place.
func mine() -> Dictionary:
	return seat_of(multiplayer.get_unique_id()) if online() and stage != "joining" else {}

func seat_of(peer: int) -> Dictionary:
	for s in seats:
		if s.peer == peer:
			return s
	return {}

# ---------------------------------------------------------------- coming and going

func host(player: String) -> bool:
	leave()
	var p: Object = ClassDB.instantiate("ENetMultiplayerPeer")
	if p.create_server(PORT, MOST) != OK:
		_fail("Could not open port %d. Is another match already hosted on this computer?" % PORT)
		return false
	_open(p)
	(multiplayer as SceneMultiplayer).server_relay = false  # those who joined need not know of each other
	mode = "host"
	stage = "lobby"
	size = main.size
	skill = main.skill
	seats = [_seat(1, player, 0, main.pick, main.lane, Skins.worn(main.pick))]
	_ask_router()
	changed.emit()
	return true

func join(address: String, player: String) -> void:
	leave()
	var at := address.strip_edges()
	var port := PORT
	if at.count(":") == 1:
		port = int(at.get_slice(":", 1))
		at = at.get_slice(":", 0)
	var p: Object = ClassDB.instantiate("ENetMultiplayerPeer")
	if at == "" or p.create_client(at, port) != OK:
		_fail("That is not an address.")
		return
	_open(p)
	mode = "guest"
	stage = "joining"
	wait = WAIT
	me.name = player
	changed.emit()

func _open(p: Object) -> void:
	note = ""
	p.host.compress(ENetConnection.COMPRESS_RANGE_CODER)
	multiplayer.multiplayer_peer = p

func leave() -> void:
	if not online():
		return
	mode = ""
	stage = ""
	multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	seats = []
	feed = null
	mirror = null
	hands.clear()
	tokens.clear()
	_shut_router()
	changed.emit()

func _fail(why: String) -> void:
	var playing := stage == "match"
	leave()
	note = why
	if playing or main.playing:
		main.to_start()
		main.to_friends()
	changed.emit()

func _seat(peer: int, player: String, team: int, hero: String, lane: int, skin: String) -> Dictionary:
	return { peer = peer, name = _name(player), team = team, hero = hero, lane = lane, index = -1, skin = Skins.ok(hero, skin) }

## What a player calls themselves, made fit to show.
func _name(s: String) -> String:
	var out := ""
	for c in s.strip_edges():
		if c.unicode_at(0) >= 32:
			out += c
	return out.left(NAME) if out else "Player"

func _hello() -> void:
	_patient(1)
	hello.rpc_id(1, Wire.version(), me.name, me.token, main.pick, main.lane, Skins.worn(main.pick))

## Loading a match can keep a computer busy for a while. That is no reason to drop it.
func _patient(peer: int) -> void:
	var p: Object = multiplayer.multiplayer_peer.get_peer(peer)
	if p:
		p.set_timeout(32, 15000, 30000)

@rpc("any_peer", "call_remote", "reliable", 1)
func hello(version: int, player: String, token: String, hero: String, lane: int, skin: String) -> void:
	var peer := multiplayer.get_remote_sender_id()
	if not hosting() or seat_of(peer):
		return
	_patient(peer)
	if version != Wire.version():
		_refuse(peer, "You and the host have different versions of the game.")
		return
	if not Data.HEROES.has(hero):
		hero = Data.HEROES.keys()[0]
	var s := _seat(peer, player, 0, hero, clampi(lane, 0, GameMap.LANES - 1), skin)
	if stage == "match":
		_come_in(s, token)
		return
	s.team = 0 if on_side(0).size() <= on_side(1).size() else 1
	if on_side(s.team).size() >= size:
		_refuse(peer, "That match is full.")
		return
	s.token = token
	seats.append(s)
	_tell_all()

func _refuse(peer: int, why: String) -> void:
	refused.rpc_id(peer, why)
	get_tree().create_timer(1.0).timeout.connect(func():
		if hosting() and peer in multiplayer.get_peers():
			multiplayer.multiplayer_peer.disconnect_peer(peer))

@rpc("authority", "call_remote", "reliable", 1)
func refused(why: String) -> void:
	_fail(why)

func _left(peer: int) -> void:
	if not hosting():
		return
	var s := seat_of(peer)
	hands.erase(peer)
	if s.is_empty():
		return
	seats.erase(s)
	if stage == "match" and s.index >= 0:
		var h: Unit = main.g.heroes[s.index]
		h.bot = skill  # the computer plays on for them
		h.player = ""
		main.g.emit("say", { s = "%s has left. The computer plays %s now" % [s.name, h.name], team = h.team })
	_tell_all()

func on_side(team: int) -> Array:
	return seats.filter(func(s): return s.team == team)

# ---------------------------------------------------------------- the lobby

## Everyone hears who is here and what they picked.
func _tell_all() -> void:
	var out := seats.map(func(s): return [s.peer, s.name, s.team, s.hero, s.lane, s.index, s.skin])
	for s in seats:
		if s.peer != 1:
			room.rpc_id(s.peer, stage, size, skill, out)
	changed.emit()

@rpc("authority", "call_remote", "reliable", 1)
func room(now: String, n: int, how: String, who: Array) -> void:
	var back := stage == "match" and now == "lobby"
	size = n
	skill = how
	seats.assign(who.map(func(s): return { peer = s[0], name = s[1], team = s[2], hero = s[3], lane = s[4], index = s[5], skin = Skins.ok(s[3], s[6]) }))
	if stage == "joining":
		remember()
	if stage != "match" or back:
		stage = now if now == "lobby" else stage
	if back:
		mirror = null
		main.to_start()
	if stage == "lobby" and not main.hud.friends and not main.hud.closet:
		main.to_friends()
	changed.emit()

## Picks a side, hero, outfit or lane. For the host also how many play and how well the computer does.
func choose(what: String, value: Variant) -> void:
	if hosting():
		_chosen(1, what, value)
	else:
		chosen.rpc_id(1, what, value)
	if what == "hero":
		choose("skin", Skins.worn(value))

@rpc("any_peer", "call_remote", "reliable", 1)
func chosen(what: String, value: Variant) -> void:
	if hosting():
		_chosen(multiplayer.get_remote_sender_id(), what, value)

func _chosen(peer: int, what: String, value: Variant) -> void:
	var s := seat_of(peer)
	if s.is_empty() or stage != "lobby":
		return
	match what:
		"team" when value is int and value in [0, 1]:
			if s.team != value and on_side(value).size() < size:
				s.team = value
		"hero" when value is String and Data.HEROES.has(value):
			s.hero = value
			s.skin = ""
		"skin" when value is String:
			s.skin = Skins.ok(s.hero, value)
		"lane" when value is int and value >= 0 and value < GameMap.LANES:
			s.lane = value
		"size" when peer == 1 and value is int and value in [1, 2, 4, 6]:
			if on_side(0).size() <= value and on_side(1).size() <= value:
				size = value
		"skill" when peer == 1 and value is String and Data.BOT.has(value):
			skill = value
	_tell_all()

## Who plays: everybody here, and the computer in every place that is left. Each side gets a support if nobody picked one, and the lanes are shared out round those the players chose.
## Gives `index` to every seat.
static func roster(seats_: Array, size_: int, skill_: String, roll: int) -> Array:
	var out := []
	for team in 2:
		var people := seats_.filter(func(s): return s.team == team)
		var lanes := Game.posts(team, size_)
		for s in people:
			var at: int = lanes.find(s.lane)
			if at < 0:  # more of them want that lane than usual: one fewer where there are most
				at = 0
				for i in lanes.size():
					if lanes.count(lanes[i]) > lanes.count(lanes[at]):
						at = i
			lanes.remove_at(at)
			s.index = out.size()
			out.append({ id = s.hero, team = team, bot = "", post = s.lane, player = s.name, skin = s.get("skin", "") })
		var taken := people.map(func(s): return s.hero)
		var others := seats_.filter(func(s): return s.team != team).map(func(s): return s.hero)
		var pool := Data.HEROES.keys()
		for i in posmod(roll + team * 3, pool.size()):
			pool.append(pool.pop_front())
		pool = pool.filter(func(k): return not k in others) + pool.filter(func(k): return k in others)  # first those nobody on the other side plays
		for l in lanes:
			var helps := func(k: String) -> bool: return Data.HEROES[k].has("support")
			var wants: bool = size_ > 1 and not taken.any(helps)
			var fits := pool.filter(func(k): return not k in taken and helps.call(k) == wants)
			if fits.is_empty():
				fits = pool.filter(func(k): return not helps.call(k))
				var fewest: int = fits.map(func(k): return taken.count(k)).min()
				fits = fits.filter(func(k): return taken.count(k) == fewest)
			taken.append(fits[0])
			out.append({ id = fits[0], team = team, bot = skill_, post = l, player = "", skin = Skins.drawn(fits[0]) })
	return out

func start() -> void:
	if not hosting() or stage != "lobby":
		return
	var list := roster(seats, size, skill, randi() % 100)
	stage = "match"
	tokens.clear()
	_tell_all()
	for s in seats:
		if s.peer != 1:
			tokens[s.index] = s.get("token", "")
			begin.rpc_id(s.peer, list, s.index)
	main.enter(list, mine().index, mine().lane)
	feed = Feed.new(main.g)
	for s in seats:
		if s.peer != 1:
			_hand(s)

func _hand(s: Dictionary) -> void:
	var h: Unit = main.g.heroes[s.index]
	hands[s.peer] = { press = Press.new(main.g, h), looks = h.pos, asks = 0 }

@rpc("authority", "call_remote", "reliable", 1)
func begin(list: Array, index: int) -> void:
	stage = "match"
	main.enter(list, index, list[index].post)
	mirror = Mirror.new(main.g)

## Somebody joins while the match is on: back to the hero they left, or into the place of one the computer plays.
func _come_in(s: Dictionary, token: String) -> void:
	var g := main.g
	var free := range(g.heroes.size()).filter(func(i): return g.heroes[i].bot != "")
	var own := free.filter(func(i): return tokens.get(i, "") == token)
	if free.is_empty() or g.winner >= 0:
		_refuse(s.peer, "That match is full." if g.winner < 0 else "That match is over. Try again in a moment.")
		return
	var at: int = own[0] if own else free[0]
	if own.is_empty():  # whichever side has fewer people
		for i in free:
			if on_side(g.heroes[i].team).size() < on_side(g.heroes[at].team).size():
				at = i
	var h := g.heroes[at]
	h.bot = ""
	h.player = s.name
	g.stop(h)
	s.merge({ team = h.team, hero = h.sub, lane = h.post, index = at }, true)
	tokens[at] = token
	seats.append(s)
	_tell_all()
	begin.rpc_id(s.peer, g.heroes.map(func(o): return { id = o.sub, team = o.team, bot = o.bot, post = o.post, player = o.player, skin = o.skin }), at)
	feed.start_over(h.team)
	_hand(s)
	g.emit("say", { s = "%s plays %s now" % [s.name, h.name], team = h.team })

## After a match, back to where everybody picks. The host takes the others along.
func to_lobby() -> void:
	if not hosting():
		return
	stage = "lobby"
	feed = null
	hands.clear()
	for s in seats:
		s.index = -1
	_tell_all()
	main.to_start()
	main.to_friends()

# ---------------------------------------------------------------- during the match

func _process(dt: float) -> void:
	if stage == "joining":
		wait -= dt
		if wait <= 0:
			_fail("Nobody answered at that address. Is the match open, and does the host's router let it through?")
	elif guest() and stage == "match":
		look_t -= dt
		if look_t <= 0:
			look_t = 0.1
			looking.rpc_id(1, main.world.look_at_point)

## The host's, before each tick: abilities that were asked for too early.
func before_step() -> void:
	for peer in hands:
		hands[peer].press.tick(Game.STEP)
		hands[peer].asks = 0

## The host's, after each tick: everybody hears what happened. first: the first event of this tick.
func after_step(first: int) -> void:
	if feed == null or hands.is_empty():
		return
	var told := [null, null]
	for s in seats:
		var hand: Dictionary = hands.get(s.peer, {})
		if hand.is_empty():
			continue
		if told[s.team] == null:
			told[s.team] = feed.news(s.team, first)
		news.rpc_id(s.peer, feed.for_one(told[s.team], hand.press.h, hand.looks))
		moves.rpc_id(s.peer, feed.moves(s.team, hand.press.h, hand.looks))

@rpc("authority", "call_remote", "reliable", 1)
func news(b: PackedByteArray) -> void:
	if mirror:
		mirror.hear(b)

@rpc("authority", "call_remote", "unreliable", 2)
func moves(b: PackedByteArray) -> void:
	if mirror:
		mirror.move(b)

@rpc("any_peer", "call_remote", "unreliable_ordered", 3)
func looking(p: Vector2) -> void:
	var hand: Dictionary = hands.get(multiplayer.get_remote_sender_id(), {})
	if hand and p.is_finite():
		hand.looks = p

## Asks the host for something this player's hero should do. A unit goes as its id.
func ask(what: String, args: Array) -> void:
	asked.rpc_id(1, what, args.map(func(a): return a.id if a is Unit else a))

@rpc("any_peer", "call_remote", "reliable", 1)
func asked(what: String, args: Array) -> void:
	var hand: Dictionary = hands.get(multiplayer.get_remote_sender_id(), {})
	if hand.is_empty() or not what in ORDERS or hand.asks >= 12:
		return
	hand.asks += 1
	order(main.g, hand.press, what, args)

## Does what somebody asked for, if it makes sense: what comes from another computer is never trusted.
static func order(g: Game, press: Press, what: String, args: Array) -> void:
	var h := press.h
	var a: Variant = args[0] if args else null
	match what:
		"move", "attack_move", "call_out" when a is Vector2 and a.is_finite():
			g.call(what, h, a.clamp(Vector2.ZERO, Vector2.ONE * GameMap.SIZE))
		"attack" when a is int:
			for u in g.units:
				if u.id == a and not u.dead and g.sees(h.team, u) and g.vulnerable(u):
					g.attack(h, u)
					return
		"stop":
			press.waiting = {}
			g.stop(h)
		"start_recall":
			g.start_recall(h)
		"put_down":
			g.put_down(h)
		"learn" when a is String and h.ranks.has(a):
			g.learn(h, a)
		"buy" when a is String and Data.ITEMS.has(a):
			g.buy(h, a)
		"sell" when a is String and Data.ITEMS.has(a):
			g.sell(h, a)
		"use" when a is String and h.ranks.has(a) and args.size() == 2 and args[1] is Vector2 and args[1].is_finite():
			if not Data.of(h).abilities[a].has("passive"):
				press.fire(a, args[1])

## How long a word to the host and back takes, in milliseconds.
func ping() -> int:
	if not guest() or stage == "joining":
		return 0
	var p: Object = multiplayer.multiplayer_peer.get_peer(1)
	return int(p.get_statistic(ENetPacketPeer.PEER_ROUND_TRIP_TIME)) if p else 0

# ---------------------------------------------------------------- addresses

## This computer's addresses in the house, the likeliest first.
static func inside() -> Array:
	var out := Array(IP.get_local_addresses()).filter(func(a): return _private(a))
	out.sort_custom(func(a, b): return a.begins_with("192.168.") and not b.begins_with("192.168."))
	return out

static func _private(a: String) -> bool:
	return a.begins_with("192.168.") or a.begins_with("10.") or a.begins_with("172.") and a.count(".") == 3 and int(a.get_slice(".", 1)) >= 16 and int(a.get_slice(".", 1)) < 32

## Many routers open a port when a program in the house asks (UPnP). It takes a few seconds, so it happens on the side.
func _ask_router() -> void:
	outside = ""
	router = "shut"
	if not ClassDB.class_exists("UPNP") or DisplayServer.get_name() == "headless":
		return
	router = "asking"
	upnp = ClassDB.instantiate("UPNP")
	thread = Thread.new()
	thread.start(_talk_to_router.bind(upnp))

func _talk_to_router(u: RefCounted) -> void:
	var at := ""
	if u.discover(2500, 2, "InternetGatewayDevice") == 0 and u.get_gateway() and u.get_gateway().is_valid_gateway():
		if u.add_port_mapping(PORT, PORT, "Pike and Silver", "UDP", 0) == 0:
			at = u.query_external_address()
	_router_said.call_deferred(u, at)

func _router_said(u: RefCounted, at: String) -> void:
	if u != upnp:
		return
	var shared := at.begins_with("100.") and int(at.get_slice(".", 1)) >= 64 and int(at.get_slice(".", 1)) < 128  # the provider has a router of its own in between
	outside = "" if shared or _private(at) else at
	router = "open" if outside else "shut"
	changed.emit()

func _shut_router() -> void:
	if thread:
		thread.wait_to_finish()
		thread = null
	if upnp and upnp.get_gateway():
		upnp.delete_port_mapping(PORT, "UDP")
	upnp = null
	router = ""
	outside = ""
