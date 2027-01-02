class_name Data
## Every number a designer would want to change. Nothing here draws or decides anything.

const RULES := {
	start_offerings = 500, passive_per_sec = 2.0, share_range = 1200.0,
	wave_every = 28.0, first_wave = 8.0, cannon_every = 3,
	lane_time = 120.0,  # how long the computer players keep to the lanes the lane screen showed, before they go wherever they are needed
	camp_respawn = 85.0, camp_first = 35.0, camp_timer_shown = 60.0,
	turn = 0.18, facing = 0.2,   # seconds a hero takes to turn right round, unless they have a `turn` of their own, and how nearly they must face something to act, in radians. Dota 2: 0.15 to 0.19, and 11.5 degrees
	recall_time = 10.0, recall_hit_stun = 1.0,
	slots = 4, bonus_slots_max = 4,   # item slots to start with, and how many more second towers can open; boots have a slot of their own
	skillshot_refund = 0.3, skillshot_mana = 0.5, skillshot_offerings = 15,
	sight_hero = 1100.0, sight_troop = 700.0, sight_struct = 950.0, brush_stir = 1.2,
	day = 240.0, night = 150.0, dusk = 16.0,  # how long the day and the night last, and how long the light takes to go or come back. See scripts/hours.gd
	night_hero = 800.0, night_troop = 550.0,  # how far they see in the dark. Towers and guardians have fires and see as far as ever
	bounty = 200, bounty_per_level = 20,      # what a fallen hero is worth
	final_blow = 0.5, took_part = 10.0,       # the final blow's own share; the rest is split evenly between all who took part in these last seconds
	backdoor_cut = 0.6, sell_back = 0.6,
	troop_hp_per_min = 0.07, troop_dmg_per_min = 0.08,
	levels = [0, 250, 600, 1050, 1600, 2250, 3000, 3900, 4900, 6000, 7300, 8800, 10300, 11800, 13300, 14800, 16300, 17800, 19300, 20800],   # offerings earned to reach each level
	innate_levels = [1, 7, 13],   # the hero levels at which the numbers of an innate passive that are lists move on to their next entry
	ranks = 5, ult_levels = [6, 9, 12, 15, 18],   # each level gives a point. How far a basic ability goes, and the level each rank of an ultimate waits for
}

## The ship of Isis, which brings an offering along the river. See scripts/wilds.gd.
const SHIP := {
	first = 100.0, every = 125.0,             # when the first one sets out, and how long after one is gone the next does
	out = 6300.0, pace = 230.0, slows = 2.5,  # how far from the map's middle it starts, how fast it sails, and how long it takes to stop
	near = 2000.0, far = 3400.0,              # it lands somewhere between these, measured along the river from the map's middle
	waits = 50.0, leaves = 2.5,               # how long it waits to be claimed, and how long it takes to vanish
	r = 190.0, take = 2.5,                    # a side claims it by standing this near for this long with no enemy hero there
	long = 97.0, wide = 37.0,                 # its hull, which nobody walks through
}

## What it may bring. Every living hero of the side that claims it gets the gift.
const GIFTS := {
	swift = { name = "Fair winds", text = "You move %d%% faster", n = 0.2, time = 40.0, c = Color("5fd6c6") },
	might = { name = "Strength", text = "You deal %d%% more damage", n = 0.15, time = 40.0, c = Color("ff8a3c") },
	health = { name = "Healing", text = "Gives back %d%% of your health and mana", n = 0.45, time = 8.0, c = Color("8fe06a") },
	sight = { name = "Clear sight", text = "You see every enemy hero", n = 0.0, time = 20.0, c = Color("c9a2ff") },
	wealth = { name = "Riches", text = "Offerings for everyone", n = 120.0, more = 8.0, time = 6.0, c = Color("ffd24a") },   # more: how much it grows with each minute of the match
}

## The two rings of standing stones, which are open by night. See scripts/wilds.gd. Where they stand is in scripts/map.gd.
const RING := {
	r = 165.0,      # how near the middle of a ring a hero has to stand
	takes = 3.0,    # how long, without moving or being hit, before the stones carry them to the other ring
	rests = 20.0,   # how long until they carry the same hero again
	c = Color("b9a4ff"),
}

## The signal fires in the jungle. See scripts/beacons.gd. Where the towers stand is in scripts/map.gd.
const BEACON := {
	r = 200.0, takes = 2.5,   # a side lights one by standing this near for this long with no enemy hero there
	burns = 75.0,             # how long it burns once they leave
	sees = 1250.0,            # how far around it that side sees
	wet = 0.5,                # how hard it has to rain, from 0 to 1, to put it out
}

## Storms come and go. See scripts/weather.gd.
const STORM := {
	first = 140.0, every = 130.0, more = 60.0,   # when the first clouds gather, and the least and the most added dry time between two storms
	gathers = 14.0, rains = 46.0,                # how long the clouds gather before it rains, and how long it rains
	passes = 9.0, dries = 24.0,                  # how long afterwards the sky takes to clear, and the ground to dry
	bolt = 5.0, bolts = 16.0, bolts_more = 10.0, # when the first lightning strikes brush, and the least and the most added time until the next, as long as the storm lasts
	flow = 80.0,                                 # how fast the river carries a hero who wades in it while it rains
}

## Brush burns when fire touches it, and hides nobody until it has grown back. Lightning starts fires in a storm, at two mirrored spots at once. See scripts/wilds.gd.
const WILDFIRE := {
	warns = 2.6, r = 150.0, hits = 140.0,        # how long the spot is marked before it strikes, how wide it is, and what it does to anyone there
	pace = 230.0, burns = 4.5, hurts = 45.0,     # how fast the fire runs along a strip, how long each plant burns, and the damage a second to whoever is in it
	gone = 1.6,                                  # how soon after catching fire a strip hides nobody
	bare = 38.0, grows = 7.0,                    # how long only ashes are left, and how long the plants take to come back. They hide again a second before that is over
	rained = 2.2,                                # how many times as fast all that goes while it rains
}

## Jormungandr, the great serpent in the middle of the river. What grows does so with every minute of the match. See scripts/serpent.gd.
const SERPENT := {
	name = "Jörmungandr",
	first = 280.0, every = 300.0, warns = 20.0,   # when the water first stirs, how long after its death it is back, and how long before that everybody is told
	rises = 2.2, r = 125.0, far = 1000.0,         # how long it takes to come up, how much room it takes, and how far off it still goes for somebody
	hp = 2200.0, hp_each = 1100.0, grows = 0.09, armor = 25.0, mres = 25.0,   # hp_each: for every hero on a side
	calms = 5.0, mends = 0.08,                    # left alone for this long it goes back to rest, and heals this share of its health a second
	turns = 2.6, reach = 330.0, rests = 1.0,      # how fast its neck turns, in radians a second, how far it bites, and how long it waits after each thing it does
	bite = 145.0, bite_more = 10.0, jaws = 100.0, bites = 0.45,
	spit = { every = 8.0, r = 165.0, lands = 1.05, stays = 5.0, hits = 110.0, hits_more = 7.0, burns = 45.0, burns_more = 3.0, slows = 0.3 },   # burns: the damage a second to whoever stands in it
	wave = { at = [0.66, 0.33], r = 560.0, lands = 1.15, fades = 0.7, hits = 120.0, hits_more = 8.0, throws = 420.0, slows = 0.4 },   # at: the shares of its health at which it does that
	takes = { attack = 1.05, spit = 1.25, wave = 2.43 },   # how long each lasts, as in sculpt/serpent_moves.py. The wave is played slower there than it was made
	pay = 120.0, pay_more = 6.0,                  # offerings for each hero of the side that kills it
	strong = 0.35, time = 120.0,                  # how much more health and damage the troops have that it summons, and for how long
	c = Color("54ecac"), eitr = Color("a6e84a"),  # its runes, and its venom
}

## The golden urn, which a hero carries from one altar to the other. See scripts/urn.gd. Where the altars stand is in scripts/map.gd.
const URN := {
	first = 408.0, every = 240.0, falls = 12.0,   # when the first one comes down, how long after that the next does, and how long it takes to come down
	waits = 120.0,                                # how long it waits for somebody to take it. Once it has been taken, `fresh` and `fades` count instead
	r = 125.0, take = 1.0,                        # a hero takes it by standing this near for this long with no enemy hero there
	rests = 0.8, shy = 3.0,                       # how long nobody can take it after it fell, and how much longer whoever put it down cannot
	quick = 0.15,                                 # how much faster its carrier is
	arm = 260.0,                                  # a hero's attack from no farther than this knocks it out of the carrier's hands
	sings = 6.0, heard = 1500.0,                  # how often it sings while it is carried, and how near an enemy hero has to be to hear it
	gives = 1.5,                                  # how long the carrier stands at the other altar to pour it out
	fresh = 45.0, fades = 45.0,                   # how long after it was first taken it keeps its worth, and how long it then takes to lose it all
	pay = 90.0, more = 9.0, courier = 0.5,        # offerings for each hero on a side, more for each minute of the match, and the share of it all that whoever brings it home gets. The others split the rest
	behind = 2.0, behind_most = 0.6,              # a side that has earned less than the other gets this many times the gap on top, as a share of the offerings, and no more than that
	draws = 3, blessings = { steel = ["dmg", 5.0], health = ["hp", 50.0], magic = ["ap", 0.04] },   # the courier also keeps this many blessings for good, drawn from these
	solid = 36.0,                                 # how much room the block takes that it stands on
	c = Color("ffd873"), water = Color("7fe6ff"),
}

const TEAMS := [
	{ name = "The Pantheon", main = Color("c22a35"), dark = Color("6d111d"), stone = Color("e9e2d6"), stone2 = Color("b3a99b"), gold = Color("e5b445"), glow = Color("ff8d6a") },
	{ name = "The Balance", main = Color("2a62cc"), dark = Color("12306d"), stone = Color("deb468"), stone2 = Color("a87c3a"), gold = Color("f0c14b"), glow = Color("6fc0ff") },
]

## Along each lane, in the order they must fall. `at` is the share of the lane's length from the base.
const STRUCT_ORDER := ["tower1", "tower2", "guardian", "circle"]
const STRUCT := {
	tower1 = { name = "First tower", at = 0.3624, hp = 1500.0, dmg = 105.0, range = 700.0, rate = 1.0, r = 58.0, armor = 35.0, pay = 300, splash = 0.0 },
	tower2 = { name = "Second tower", at = 0.2084, hp = 2100.0, dmg = 90.0, range = 700.0, rate = 1.0, r = 66.0, armor = 45.0, pay = 450, splash = 0.0, beam = true },
	guardian = { name = "Base guardian", at = -1.0, hp = 3000.0, dmg = 190.0, range = 720.0, rate = 0.9, r = 84.0, armor = 55.0, pay = 600, splash = 150.0 },
	circle = { name = "Summoning circle", at = 0.0, hp = 1500.0, dmg = 0.0, range = 0.0, rate = 0.0, r = 95.0, armor = 30.0, pay = 300, splash = 0.0 },
	throne = { name = "God's throne", at = 0.0, hp = 3400.0, dmg = 0.0, range = 0.0, rate = 0.0, r = 120.0, armor = 50.0, pay = 0, splash = 0.0 },
}

## The second tower's beam. A tower with `beam` burns one target without a break: `dmg` is what it does each second at first.
const BEAM := {
	most = 4.0, climb = 4.0,                   # it grows to this many times as strong, over this many seconds on the same target
	beat = 0.2,                                # how often it burns
}

## What the spring of a base does to enemies on the terrace round it, hero or troop, for as long as they stay.
const GUARD := {
	wait = 0.5,                                # how long they are there before it strikes
	beat = 0.25, share = 0.15,                 # then it takes this share of their full health at every beat, whatever armor they have
}

const TROOP := {
	pike = { hp = 440.0, dmg = 15.0, range = 70.0, rate = 0.8, r = 20.0, ms = 260.0, armor = 8.0, pay = 38, proj = 0.0 },
	shot = { hp = 280.0, dmg = 24.0, range = 430.0, rate = 0.6, r = 18.0, ms = 260.0, armor = 0.0, pay = 42, proj = 900.0 },
	cannon = { hp = 760.0, dmg = 52.0, range = 560.0, rate = 0.4, r = 30.0, ms = 245.0, armor = 20.0, pay = 85, proj = 700.0 },
}
const NEUTRAL := {
	sprite = { hp = 300.0, dmg = 16.0, range = 60.0, rate = 0.9, r = 18.0, ms = 260.0, armor = 0.0, pay = 35 },
	stump = { hp = 720.0, dmg = 38.0, range = 80.0, rate = 0.6, r = 34.0, ms = 220.0, armor = 20.0, pay = 80 },
}

const SPIN_TIME := 0.42
const RALLY_TIME := 8.0
const CHARGE_SPEED := 1000.0
const CHARGE_WIDE := 48.0  ## how far to each side the charge picks people up

## Leshy. Poison and healing both land once every `beat` seconds.
const LESHY := {
	beat = 0.5,
	rot_time = 4.0, drain_range = 900.0,       # Draining Rot: how long it poisons, and how near an ally must be to get the health
	cloud_time = 6.0, cloud_linger = 1.0,      # Spore Cloud: how long it lasts, and how long the poison stays once you step out
	bloom_time = 6.0,                          # Fungal Bloom
	troop_share = 0.33,                        # troops are healed this much of what a hero is
}

## Kratt. Distances are from his own middle.
const KRATT := {
	sweep_time = 0.22, sweep_arc = 2.2,         # Scythe Sweep: how long the blade takes, and how wide it swings, in radians
	tip = 205.0, near = 0.6,                   # past this far the blade does full damage, and closer in only this much of it
	fade_time = 2.5,                           # On the Wind: how long he takes to fade from sight. A hit, or a blow of his own, cancels it
	stalk_time = 8.0, stalk_speed = 0.3,       # how long he can stay unseen after that, and the move speed it adds, which grows as he fades
	haste_time = 3.0,                          # how long he attacks faster once it ends, however it ends
	seen_from = 420.0,                         # enemy heroes and towers this close see him all the same; troops and creatures never notice
	drag_speed = 950.0, drag_far = 450.0, drag_stop = 235.0,   # Drawing Wind: how fast and how far it drags, and how near to him it lets go
	whirl_time = 2.25, blades = 300.0,         # Whirlwind: how long it lasts, and how far out its blades cut
	beat = 0.45, first = 0.2,                  # it cuts and interrupts once a beat
	pull = 170.0, whirl_speed = 0.85,          # how fast it draws people in, and his own speed meanwhile
}

## Condamne. All her fire sets people alight. Being alight hurts once every `beat` seconds, and only the strongest flame on someone counts.
const CONDAMNE := {
	beat = 0.5, linger = 1.5,                  # how long someone stays alight after stepping out of a fire
	flight = 0.4, cinders_time = 3.0,          # Firebrand: how long it is in the air, and how long the ground burns after
	melt_time = 5.0, melt_arc = 1.15, melt_speed = 1900.0,   # Melt Armor: for how long, how wide the sheet of flame is in radians, and how fast it spreads
	wall_time = 4.0, wall_half = 42.0,      # Wall of Fire: how long it stands, and half its thickness
	pyre_wait = 0.9, pyre_time = 4.0,          # The Pyre: how long the ground glows before it erupts, and how long it burns after
}

## Osman. He grows stronger while he trades blows with enemy heroes, and the dead he raises fight for him.
const OSMAN := {
	full = 12.0, hold = 2.5, fade = 4.0,       # War Drums: seconds of fighting to full strength, how long after the last blow it holds, and how long it then takes to fade
	rain = 0.6,                                # Dead Men's Volley: how long the arrows are in the air once they are loosed; everyone can see where they will land
	dead_time = 10.0, rise = 0.6,              # Raise Swordsmen: how long they fight, and how long they take to climb out
	grave_time = 1.0, graves = 72.0,           # how long those they come up under are slowed, and how far from the middle they come up when there are several
	leash = 900.0, heed = 650.0,               # how far the dead go from Osman or the banner, and how near an enemy has to be for them to notice
	banner_time = 12.0, every = 2.0, first = 2,  # Banner of the Dead: how long it stands, how often it raises someone, and how many at once when it is planted
	most = 6,                                  # how many of its dead fight at a time
}
const DEAD := { range = 75.0, rate = 0.85, r = 20.0, ms = 350.0, armor = 12.0, pay = 10 }  # a raised swordsman; his health and damage come with the ability
const BANNER := { armor = 20.0, r = 26.0 }

## Corvino. Each of his attacks is two shots, and what is about to hit someone by a bounce cannot miss them.
const CORVINO := {
	gap = 0.16, part = 0.55,                   # the second shot of an attack: how long after the first, and how much of his attack damage each of the two does
	stray = 1500.0,                            # how fast a ball flies on after a bounce
	behind = 480.0, spread = 1.1,              # Both Barrels: how far behind the first enemy the next may be, and how far off the line to either side, in radians
	flight = 0.4,                              # Smoke Pot: how long it is in the air
	blind_sight = 190.0,                       # Flash in the Pan: how far a blinded enemy can still see
	balls = 5, leap = 650.0, climb = 0.2,      # Blessed Ball: how many it can hit, how far it jumps from one to the next, and how much harder it hits after each jump
}

## Swan. Distances are from his own middle.
const SWAN := {
	flail_time = 1.0,                          # Long Flail: how long his blows slow
	arc = 2.1,                                 # the planted shield: how wide it covers him, in radians
	plate = 58.0, plate_at = 52.0,             # half its width and how far in front of him it stands, for shots that were meant for someone behind it
	wagons = 8, wagon = 44.0,                  # the wagon fort: how many stand in the ring, and half the thickness of the wall they make
}

## Wolfe, and the werewolf he turns into. Distances are from his own middle.
const WOLFE := {
	spread = 0.3, spread_far = 110.0, spread_part = 0.4,   # his shotgun: how far to each side of his target it scatters, in radians, how far past them, and how much of the damage the others take
	flight = 0.4,                              # Hunting Net: how long it is in the air
	recoil_time = 0.26, recoil = 300.0,        # how long it throws him back, and how far
	throw_time = 0.3, throw = 260.0,           # how long it throws whoever it hits, and how far
	leap_time = 0.32,                          # Leap: how long he is in the air, however far it goes
}

## The Green Man.
const GREENMAN := {
	quick_time = 3.0,                          # Out of the Greenwood: how long he stays quick after leaving brush
	bramble_time = 4.0, bramble_beat = 0.5,    # the brambles: how long they stand, and how often their thorns hurt whoever is among them
	bramble_linger = 0.4,                      # how long they still slow someone who got out
	vine_speed = 1700.0, haul = 1150.0,        # the vines: how fast they fly, and how fast they pull him along
	vine_time = 3.0, vine_beat = 0.5,          # how long they drain, and how often
	leash = 480.0,                             # how far away someone must get to tear loose, once he has been pulled in
	wake_time = 3.0, wake_health = 0.5,        # Second Spring: how long until the fallen stand up again, and with how much of their health
}

## Kalthoff. His turrets are troops that stay where he puts them.
const KALTHOFF := {
	twice = 2.0,                               # Overwound: how many times as fast he and his turrets shoot
	forget = 2.5,                              # how long he remembers whom he was shooting at, while they are out of reach and he walks
	gap = 0.1, leash = 150.0,                  # Rapid Fire: the time between two shots, and how much farther than its range they may get before he gives up
	turret_time = 30.0, setup = 0.9,           # Clockwork Turret: how long one stands, and how long before it can shoot
	flight = 0.5, knock = 240.0, fly = 0.35,   # Powder Keg: how long it is in the air, how far it throws people, and in what time
}
const TURRET := { range = 540.0, rate = 0.9, r = 24.0, armor = 15.0, pay = 12, proj = 1700.0, wind = 0.12 }  # its health and damage come with the ability

## The Golem of Prague.
const GOLEM := {
	leap_time = 0.5, slow_time = 1.5,          # Heavy Landing: how long he is in the air, however far it goes, and how long the ground he shook slows people
	hold = 5.0, laden = 0.8,                   # Grab and Throw: how long he can hold someone, and how fast he walks with them
	flight = 0.55,                             # how long whoever he throws is in the air
	roll = 1150.0, bowled = 0.5,               # River Boulder: how fast it goes, and for how much of the time it stuns whoever is no hero
	beat = 0.6, dazed = 0.8,                   # Pounding Fists: the time from one blow to the next, and how long each of them stuns
}

## Jacinto. Silence itself is a rule of the game, not his alone: see Game.silence.
const JACINTO := {
	weak_time = 3.0,                           # Penance: how long the one he shot deals less damage
	tithe_hurts = 0.9,                         # Tithe: damage for each point of mana it burns
	voice = 1900.0,                            # Vow of Silence: how fast his voice carries
	linger = 0.25,                             # Interdict: how long the silence stays once you step out
}

## MacCrimmon, the piper. What he plays reaches everyone near him at once, but for the Skirl and the Fairy Tune, which have to get there. Losing one's bearings is a rule of the game, not his alone: see Game.bewilder.
const PIPER := {
	hand = 1500.0, hand_far = 140.0,           # Third Hand: how fast the sword flies to its extra blow, and how much farther than his attacks it then goes
	skirl = 1500.0, slow_time = 1.5,           # Skirl: how fast it travels, and how long it slows
	march_time = 5.0,                          # Battle March: how long it stays in their legs and arms
	reel_time = 3.0,                           # Quick Reel: how long it takes to fade, and nothing slows them until it has
	tune = 950.0,                              # The Fairy Tune: how fast it spreads
	gait = 0.42, sways = 0.4, veers = 2.2,     # whoever has lost their bearings: how much of their speed is left, how often they set off another way, and how far round that may be, in radians
}

## Three basic abilities and an ultimate each. Every ability, passives too, is learned with a point and does nothing before that.
## A number that grows with each further point is a list, one entry for each of its five ranks. A plain number stays the same.
## Any number can be a list but range and cast. Read w with Game.wide if it may be one. RANKED below names those the player is shown, and {name} in the text is where it goes.
## share: how much of the hero's attack damage is added to dmg. A passive takes the place of a basic.
## range 0 means centred on the hero, so it fires the moment the key is pressed.
## lock: follows an enemy hero. prey: one enemy of any kind, whoever is nearest the cursor, heroes first. pick: cast on one hero or troop of either side, whoever is nearest the cursor.
## aim: what it covers when that is not a line. spot: a circle of w round the cursor. cone: out to its range. wall: a line of length w across the aim. guard: what the planted shield covers.
##
## innate: a passive every hero is to have besides those four. It works from the start, has no key and no ranks, and takes no points.
## A number in it that is a list has one entry for each of `innate_levels`, so it grows with the hero's own level. Read them with Game.gift. Its picture is ui/abilities/<hero>_innate.png (scripts/ability_icon.gd).
## `reach` in it is added to the hero's attack range.
const HEROES := {
	jacques = {
		name = "Jacques", role = "Ranged skirmisher",
		hp = 590.0, hp_l = 86.0, dmg = 58.0, dmg_l = 5.0, rate = 0.68, rate_l = 0.025, mana = 300.0, mana_l = 28.0, mana_regen = 3.2,
		range = 610.0, ms = 325.0, armor = 20.0, armor_l = 3.0, mres = 25.0, regen = 1.6, r = 28.0, proj = 1900.0, turn = 0.17, wind = 0.2,
		innate = { name = "Headshot", every = 5, more = [0.6, 0.7, 0.8], more_other = 1.1, far = 1200.0, window = 1.8,   # after Caitlyn in League of Legends: see _strike and lined_up in game.gd
			text = "After 5 attacks, Jacques's next one is a headshot for {more} more damage, or 110% more to anyone who is not a hero. Attacks from brush count twice. A hero he traps or wounds can be shot in the head at once, from up to twice as far." },
		abilities = {
			Q = { name = "Long Shot", cd = [9.0, 8.5, 8.0, 7.5, 7.0], mana = 45, range = 1350.0, w = 46.0, cast = 0.55,
				dmg = [60, 105, 150, 195, 240], share = 0.7,
				text = "Wind up, then fire a ball that passes through everything in a long line. Full damage to the first target, 65% after." },
			W = { name = "Bear Trap", cd = [15.0, 14.0, 13.0, 12.0, 11.0], mana = 40, range = 750.0, w = 62.0, cast = 0.25, aim = "spot",
				dmg = [40, 68, 96, 124, 152], hold = [1.1, 1.3, 1.5, 1.7, 1.9],
				text = "Set a hidden trap, up to 3 at once. The first enemy hero to step on it is held for {hold}." },
			E = { name = "Wounding Shot", cd = [16.0, 15.0, 14.0, 13.0, 12.0], mana = 50, range = 1000.0, w = 56.0, cast = 0.2,
				dmg = [55, 90, 125, 160, 195], share = 0.3, slow = [0.35, 0.4, 0.45, 0.5, 0.55],
				text = "Hits the first enemy, slowing it by {slow} for 1.5 seconds and revealing it for 5 seconds, even out of sight." },
			R = { name = "The Pact's Due", cd = [95.0, 87.5, 80.0, 72.5, 65.0], mana = 100, range = 3000.0, w = 60.0, cast = 1.0, lock = true,
				dmg = [400, 480, 560, 640, 720], share = 0.75,
				text = "Lock onto an enemy hero you can see and take aim for 1 second. The bullet follows them for huge damage, but another enemy hero in its path takes the hit instead." },
		},
	},
	augustine = {
		name = "Augustine", role = "Melee vanguard",
		hp = 735.0, hp_l = 110.0, dmg = 62.0, dmg_l = 4.5, rate = 0.7, rate_l = 0.022, mana = 280.0, mana_l = 24.0, mana_regen = 3.0,
		range = 150.0, ms = 345.0, armor = 32.0, armor_l = 4.0, mres = 32.0, regen = 4.0, r = 32.0, proj = 0.0, turn = 0.18, wind = 0.24,
		innate = { name = "Against the Odds", tough = [6, 9, 12], near = 700.0,
			text = "Augustine gains {tough} armor against attacks and abilities for each enemy hero near him. Those his side cannot see do not count." },
		abilities = {
			Q = { name = "Halberd Spin", cd = [8.0, 7.5, 7.0, 6.5, 6.0], mana = 40, range = 0.0, w = 290.0, cast = 0.12,
				dmg = [80, 135, 190, 245, 300], share = 0.8,
				text = "Spin the halberd in a full circle, damaging every enemy it hits. Augustine can move while spinning." },
			W = { name = "Shrug It Off", passive = true, cd = 0.0, mana = 0, range = 0.0, w = 0.0, cast = 0.0,
				delay = [0.3, 0.35, 0.4, 0.45, 0.5], delay_time = 4.0,
				text = "{delay} of the damage Augustine takes is delayed, and drains from him over the next 4 seconds instead." },
			E = { name = "Headlong Charge", cd = [14.0, 13.0, 12.0, 11.0, 10.0], mana = 60, range = 650.0, w = 60.0, cast = 0.18,
				dmg = [60, 100, 140, 180, 220], share = 0.4,
				text = "Charge in a line, picking up every enemy in the way and carrying them until the charge stops. They are stunned while carried." },
			R = { name = "Rallying Cry", cd = [95.0, 87.5, 80.0, 72.5, 65.0], mana = 100, range = 0.0, w = 900.0, cast = 0.4,
				boost = [0.4, 0.45, 0.5, 0.55, 0.6],
				text = "Every allied hero in a large area, Augustine included, gains {boost} attack speed and move speed for 8 seconds." },
		},
	},
	leshy = {
		name = "Leshy", role = "Support, heals and poisons", support = true, shot = "spore",
		hp = 610.0, hp_l = 88.0, dmg = 48.0, dmg_l = 3.0, rate = 0.66, rate_l = 0.018, mana = 340.0, mana_l = 34.0, mana_regen = 4.2,
		range = 525.0, ms = 330.0, armor = 22.0, armor_l = 3.0, mres = 30.0, regen = 2.5, r = 30.0, proj = 1200.0, turn = 0.23, wind = 0.22,
		innate = { name = "New Growth", mushroom = [30, 45, 60], big = 3.0, time = 10.0, most = 6,
			text = "When anyone Leshy has poisoned dies, a mushroom grows where they fell. The first hurt hero of his side to reach it within 10 seconds gets {mushroom} health back, or three times as much if a hero died there." },
		abilities = {
			Q = { name = "Draining Rot", cd = [8.0, 7.5, 7.0, 6.5, 6.0], mana = 50, range = 950.0, w = 60.0, cast = 0.3,
				dmg = [20, 34, 48, 62, 76], dps = [14, 21.5, 29, 36.5, 44],
				text = "Throw a clump of rot that poisons the first enemy it hits for 4 seconds. All the health it drains goes to your most wounded ally nearby, or to Leshy." },
			W = { name = "Spore Cloud", cd = [13.0, 12.0, 11.0, 10.0, 9.0], mana = 70, range = 800.0, w = 230.0, cast = 0.26, pick = true,
				heal = [10, 16.5, 23, 29.5, 36], dps = [9, 15, 21, 27, 33],
				text = "Put a cloud on one hero or troop, friend or enemy. It follows them for 6 seconds, healing allies inside it and poisoning enemies." },
			E = { name = "Grasping Roots", cd = [16.0, 15.0, 14.0, 13.0, 12.0], mana = 60, range = 850.0, w = 84.0, cast = 0.34,
				dmg = [35, 58, 81, 104, 127], hold = [1.05, 1.15, 1.25, 1.35, 1.45],
				text = "Roots tear along the ground in a line and hold every enemy they reach for {hold}." },
			R = { name = "Fungal Bloom", cd = [105.0, 97.5, 90.0, 82.5, 75.0], mana = 120, range = 0.0, w = 650.0, cast = 0.46,
				heal = [47, 59, 71, 83, 95], dps = [43, 54.5, 66, 77.5, 89],
				text = "Mushrooms erupt all around Leshy for 6 seconds. They heal every ally among them, and poisoned enemies among them take extra damage." },
		},
	},
	kratt = {
		name = "Kratt", role = "Melee ambusher",
		hp = 690.0, hp_l = 102.0, dmg = 62.0, dmg_l = 4.8, rate = 0.66, rate_l = 0.022, mana = 290.0, mana_l = 26.0, mana_regen = 3.2,
		range = 225.0, ms = 342.0, armor = 29.0, armor_l = 3.5, mres = 28.0, regen = 3.0, r = 30.0, proj = 0.0, turn = 0.15, wind = 0.24,
		innate = { name = "Light Fingers", steal = [0.03, 0.04, 0.05], times = 5, time = 5.0,
			text = "Each of Kratt's attacks on an enemy hero steals {steal} of their attack damage and adds it to his own, up to 5 times. He keeps it until he has not hit them for 5 seconds, or falls." },
		abilities = {
			Q = { name = "Scythe Sweep", cd = [8.0, 7.5, 7.0, 6.5, 6.0], mana = 45, range = 330.0, w = 330.0, cast = 0.3,
				dmg = [85, 140, 195, 250, 305], share = 0.8,
				text = "Sweep the scythe in a long arc, damaging every enemy it crosses. The outer end of the blade does full damage, closer in it does 60%." },
			W = { name = "On the Wind", cd = [20.0, 18.0, 16.0, 14.0, 12.0], mana = 60, range = 0.0, w = 420.0, cast = 0.12,
				haste = [0.3, 0.35, 0.4, 0.45, 0.5],
				text = "Kratt fades away over 2.5 seconds and speeds up by 30%. Once faded, he is invisible to enemies outside the dashed ring for 8 seconds. Attacking or being attacked ends it at any time. If he had faded, he then attacks {haste} faster for 3 seconds." },
			E = { name = "Drawing Wind", cd = [15.0, 14.0, 13.0, 12.0, 11.0], mana = 60, range = 800.0, w = 120.0, cast = 0.38,
				dmg = [45, 75, 105, 135, 165], share = 0.3,
				text = "A gust blows back along a line and drags every enemy in it toward Kratt. They cannot act while they are dragged." },
			R = { name = "Whirlwind", cd = [100.0, 92.5, 85.0, 77.5, 70.0], mana = 100, range = 0.0, w = 480.0, cast = 0.25,
				dmg = [63, 79.5, 96, 112.5, 129], share = 0.14,
				text = "Come apart into a storm of flying tools for 2.25 seconds. It draws in everyone around, cuts them and interrupts their abilities. Nothing can target or hurt Kratt meanwhile." },
		},
	},
	condamne = {
		name = "Condamne", role = "Ranged mage, burns wide areas", shot = "ember",
		hp = 565.0, hp_l = 82.0, dmg = 50.0, dmg_l = 3.2, rate = 0.66, rate_l = 0.018, mana = 360.0, mana_l = 36.0, mana_regen = 4.6,
		range = 550.0, ms = 328.0, armor = 18.0, armor_l = 2.8, mres = 28.0, regen = 1.6, r = 28.0, proj = 1250.0, turn = 0.19, wind = 0.22,
		innate = { name = "Softened Steel", shred = 0.03, most = [0.24, 0.3, 0.36], time = 4.0,
			text = "Everything Condamne does that hurts an enemy also softens their armor by 3% for 4 seconds, up to {most}. Each beat of her fire counts. They take more damage from everyone, and Melt Armor comes on top." },
		abilities = {
			Q = { name = "Firebrand", cd = [9.0, 8.6, 8.2, 7.8, 7.4], mana = 50, range = 900.0, w = 165.0, cast = 0.28, aim = "spot",
				dmg = [54, 71, 88, 105, 122], dps = [10, 13, 16, 19, 22],
				text = "Hurl a burning bundle at a spot. It bursts where it lands and leaves the ground on fire for 3 seconds." },
			W = { name = "Melt Armor", cd = [13.0, 12.0, 11.0, 10.0, 9.0], mana = 60, range = 520.0, w = 520.0, cast = 0.3, aim = "cone",
				dmg = [50, 68, 86, 104, 122], melt = [0.15, 0.2, 0.25, 0.3, 0.35], melt_hot = [0.35, 0.4, 0.45, 0.5, 0.55],
				text = "A wide sheet of flame that melts away {melt} of its victims' armor for 5 seconds, or {melt_hot} if they were already on fire. They take more damage from everyone." },
			E = { name = "Wall of Fire", cd = [17.0, 16.0, 15.0, 14.0, 13.0], mana = 65, range = 750.0, w = 560.0, cast = 0.3, aim = "wall",
				dmg = [40, 54, 68, 82, 96], dps = [14, 18.5, 23, 27.5, 32], slow = [0.3, 0.35, 0.4, 0.45, 0.5],
				text = "Raise a wall of flame across your aim for 4 seconds. Enemies who touch it are set on fire and slowed by {slow}." },
			R = { name = "The Pyre", cd = [105.0, 97.5, 90.0, 82.5, 75.0], mana = 120, range = 1050.0, w = 360.0, cast = 0.4, aim = "spot",
				dmg = [235, 280, 325, 370, 415], dps = [29, 35, 41, 47, 53],
				text = "The ground glows, and a second later a huge pyre erupts for heavy damage and keeps burning for 4 seconds." },
		},
	},
	osman = {
		name = "Osman", role = "Ranged summoner, strongest in long fights", shot = "reed",
		hp = 600.0, hp_l = 90.0, dmg = 52.0, dmg_l = 3.7, rate = 0.66, rate_l = 0.022, mana = 320.0, mana_l = 30.0, mana_regen = 3.6,
		range = 575.0, ms = 330.0, armor = 21.0, armor_l = 3.0, mres = 26.0, regen = 1.8, r = 28.0, proj = 1700.0, wind = 0.22,
		innate = { name = "Not Buried Yet", last = [2.5, 3.25, 4.0],
			text = "A killing blow does not stop Osman at once. He fights on for {last}, and nothing can hurt or heal him. Then he falls." },
		abilities = {
			Q = { name = "Dead Men's Volley", cd = [9.0, 8.5, 8.0, 7.5, 7.0], mana = 50, range = 900.0, w = [150, 170, 190, 210, 230], cast = 0.4, aim = "spot",
				dmg = [65, 97, 129, 161, 193], share = 0.5, archers = [2, 3, 4, 5, 6],
				text = "{archers} dead archers rise around Osman and shoot into the sky with him. A moment later their arrows rain down on the spot he chose and hit every enemy there." },
			W = { name = "War Drums", passive = true, cd = 0.0, mana = 0, range = 0.0, w = 0.0, cast = 0.0,
				war = [0.15, 0.2, 0.25, 0.3, 0.35],
				text = "Osman grows stronger while he fights enemy heroes, up to {war} more attack damage and attack speed after 12 seconds. It fades over 4 seconds once he leaves the fight." },
			E = { name = "Raise Swordsmen", cd = [15.0, 14.0, 13.0, 12.0, 11.0], mana = 65, range = 700.0, w = 115.0, cast = 0.3, aim = "spot",
				dmg = [70, 100, 130, 160, 190], share = 0.25, slow = 0.3, men = [1, 2, 3, 4, 5], dead_hp = [240, 190, 170, 160, 150], dead_dmg = [18, 13, 11, 10, 9], dead_share = 0.08,
				text = "Dead swordsmen claw out of the ground, {men} at a time, hurting and slowing enemies there by 30%. They fight for 10 seconds and go for whoever Osman attacks." },
			R = { name = "Banner of the Dead", cd = [105.0, 97.5, 90.0, 82.5, 75.0], mana = 110, range = 600.0, w = 420.0, cast = 0.45, aim = "spot",
				slow = [0.25, 0.275, 0.3, 0.325, 0.35], banner_hp = [670, 845, 1020, 1195, 1370], dead_hp = [290, 360, 430, 500, 570], dead_dmg = [18, 23, 28, 34, 39], dead_share = 0.14,
				text = "Plant a banner for 12 seconds. It slows enemies around it by {slow} and raises a skeleton every 2 seconds to fight for it. Enemy heroes can attack the banner to break it." },
		},
	},
	corvino = {
		name = "Corvino", role = "Ranged skirmisher, blinds enemies", shot = "lead",
		hp = 595.0, hp_l = 88.0, dmg = 57.0, dmg_l = 4.6, rate = 0.66, rate_l = 0.023, mana = 300.0, mana_l = 28.0, mana_regen = 3.3,
		range = 560.0, ms = 325.0, armor = 21.0, armor_l = 3.1, mres = 26.0, regen = 1.7, r = 28.0, proj = 1900.0, turn = 0.17, wind = 0.2,
		innate = { name = "Ricochet", chance = [0.2, 0.3, 0.4], keeps = 0.6, leap = 420.0,
			text = "Each attack is two shots, one right after the other. Each shot has a {chance} chance to bounce off whoever it hits to the nearest other enemy, for 60% of its damage." },
		abilities = {
			Q = { name = "Both Barrels", cd = [9.0, 8.5, 8.0, 7.5, 7.0], mana = 45, range = 900.0, w = 64.0, cast = 0.32,
				dmg = [60, 100, 140, 180, 220], share = 0.75, rebound = [0.6, 0.7, 0.8, 0.9, 1.0],
				text = "Fire both barrels at once at the first enemy in a line. The shots bounce on to the enemy behind them, a hero if there is one, for {rebound} of the damage." },
			W = { name = "Smoke Pot", cd = [18.0, 17.0, 16.0, 15.0, 14.0], mana = 55, range = 750.0, w = 260.0, cast = 0.26, aim = "spot",
				slow = [0.15, 0.2, 0.25, 0.3, 0.35], lasts = [3.0, 3.5, 4.0, 4.5, 5.0],
				text = "Throw a pot of burning pitch that smokes for {lasts}. Enemies inside can't see out of the smoke and are slowed by {slow}. Corvino's side sees and moves through it freely." },
			E = { name = "Flash in the Pan", cd = [15.0, 14.0, 13.0, 12.0, 11.0], mana = 50, range = 430.0, w = 430.0, cast = 0.2, aim = "cone", arc = 1.1,
				dmg = [50, 80, 110, 140, 170], share = 0.3, blind = 1.0,
				text = "Set off loose powder in a blinding flash. Enemies in front of Corvino are hurt and blinded for 1 second. They see only what is right beside them, and lose their minimap." },
			R = { name = "Blessed Ball", cd = [100.0, 92.5, 85.0, 77.5, 70.0], mana = 100, range = 1300.0, w = 76.0, cast = 0.8,
				dmg = [190, 235, 280, 325, 370], share = 0.6,
				text = "Bless a single ball, then fire it. It bounces between up to 5 enemies, heroes first, and hits 20% harder with each bounce." },
		},
	},
	kalthoff = {
		name = "Kalthoff", role = "Ranged builder, shoots without a pause", shot = "slug",
		hp = 630.0, hp_l = 94.0, dmg = 47.0, dmg_l = 3.9, rate = 0.95, rate_l = 0.024, mana = 320.0, mana_l = 30.0, mana_regen = 3.6,
		range = 525.0, ms = 325.0, armor = 25.0, armor_l = 3.5, mres = 28.0, regen = 2.2, r = 28.0, proj = 1800.0, turn = 0.17, wind = 0.14,
		innate = { name = "Never Reloads", walking = [0.6, 0.75, 0.9],
			text = "While Kalthoff walks he goes on shooting at whoever he attacked last, for as long as they are in range. Those shots do {walking} of the damage." },
		abilities = {
			Q = { name = "Rapid Fire", cd = [9.0, 8.5, 8.0, 7.5, 7.0], mana = 45, range = 560.0, w = 0.0, cast = 0.15, prey = true,
				dmg = [18, 20, 22, 24, 26], share = 0.17, shots = [4, 5, 6, 7, 8],
				text = "Empty {shots} shots into one enemy as fast as the lock will turn. Kalthoff can walk while he does." },
			W = { name = "Clockwork Turret", cd = [16.0, 15.0, 14.0, 13.0, 12.0], mana = 60, range = 450.0, w = 540.0, cast = 0.3, aim = "spot",
				guns = [1, 1, 2, 2, 3], gun_hp = [220, 290, 360, 430, 500], gun_dmg = [17, 22, 27, 32, 37], gun_share = 0.18,
				text = "Set up a small clockwork gun for 30 seconds. It shoots whoever Kalthoff is shooting at, or else the nearest enemy. {guns} can stand at a time, and enemies can break them." },
			E = { name = "Powder Keg", cd = [15.0, 14.0, 13.0, 12.0, 11.0], mana = 60, range = 700.0, w = 200.0, cast = 0.25, aim = "spot",
				dmg = [70, 110, 150, 190, 230], share = 0.4,
				text = "Throw a keg of gunpowder with its fuse lit. It blows up where it lands, and throws every enemy near it back." },
			R = { name = "Overwound", cd = [100.0, 92.5, 85.0, 77.5, 70.0], mana = 100, range = 0.0, w = 0.0, cast = 0.35,
				lasts = [5.0, 6.0, 7.0, 8.0, 9.0],
				text = "Wind every spring too tight. For {lasts} Kalthoff and all his turrets shoot twice as fast, and the turrets start their 30 seconds over." },
		},
	},
	swan = {
		name = "Swan", role = "Support, shields allies and holds the line", support = true,
		hp = 700.0, hp_l = 110.0, dmg = 58.0, dmg_l = 4.2, rate = 0.64, rate_l = 0.018, mana = 300.0, mana_l = 27.0, mana_regen = 3.6,
		range = 160.0, ms = 330.0, armor = 34.0, armor_l = 4.2, mres = 30.0, regen = 3.6, r = 32.0, proj = 0.0, turn = 0.2, wind = 0.28,
		innate = { name = "Long Flail", slow = 0.15, slow_run = 0.3, reach = [15, 40, 65],
			text = "Swan's attacks slow enemies by 15% for 1 second, or by 30% if they are running from him. His flail reaches {reach} further than other close weapons." },
		abilities = {
			Q = { name = "Shield Bash", cd = [11.0, 10.25, 9.5, 8.75, 8.0], mana = 50, range = 230.0, w = 130.0, cast = 0.2,
				dmg = [70, 110, 150, 190, 230], share = 0.35, stun = [0.8, 0.9, 1.0, 1.1, 1.2],
				text = "Lunge behind the shield and hit everyone right in front of him, stunning them for {stun}." },
			W = { name = "Plant the Shield", cd = [17.0, 16.0, 15.0, 14.0, 13.0], mana = 55, range = 300.0, w = 300.0, cast = 0.24, aim = "guard",
				block = [0.55, 0.65, 0.75, 0.85, 0.95], lasts = [3.0, 3.5, 4.0, 4.5, 5.0],
				text = "Set the shield down for up to {lasts}. It blocks {block} of the damage from the front and stops shots, so allies can shelter behind it. Swan can't move, turn or attack meanwhile. Press again to take it up." },
			E = { name = "One Armor", passive = true, cd = 0.0, mana = 0, range = 0.0, w = 900.0, cast = 0.0,
				lend = [0.18, 0.23, 0.28, 0.33, 0.38], friends = [1, 2, 3, 4, 5],
				text = "Swan's armor is linked to the allied heroes nearest to him, {friends} at most. Each of them gains {lend} of it, and he keeps his own." },
			R = { name = "Wagon Fort", cd = [100.0, 92.5, 85.0, 77.5, 70.0], mana = 110, range = 600.0, w = 330.0, cast = 0.45, aim = "spot",
				lasts = [4.0, 4.5, 5.0, 5.5, 6.0],
				text = "Hussite war wagons close into a ring for {lasts}. Enemies can't cross it or shoot through it, in or out. Allies can." },
		},
	},
	wolfe = {
		name = "Wolfe", role = "Hunter who turns into a werewolf", shot = "scatter",
		hp = 640.0, hp_l = 94.0, dmg = 58.0, dmg_l = 4.6, rate = 0.64, rate_l = 0.022, mana = 300.0, mana_l = 27.0, mana_regen = 3.2,
		range = 430.0, ms = 330.0, armor = 26.0, armor_l = 3.3, mres = 28.0, regen = 2.4, r = 30.0, proj = 1900.0, turn = 0.17, wind = 0.2,
		innate = { name = "Scent of Blood", below = 0.25, scent = [1800, 2400, 3000], hunt = [0.12, 0.16, 0.2],
			text = "Wolfe deals {hunt} more damage to anyone below 25% health, as a man and as a werewolf. He also smells enemy heroes that weak from up to {scent} away, and his whole side can then see them, even in brush." },
		abilities = {
			Q = { name = "Hunting Net", cd = [13.0, 12.0, 11.0, 10.0, 9.0], mana = 50, range = 750.0, w = 170.0, cast = 0.27, aim = "spot",
				dmg = [50, 80, 110, 140, 170], share = 0.3, slow = [0.35, 0.4, 0.45, 0.5, 0.55], tangle = [2.0, 2.25, 2.5, 2.75, 3.0],
				text = "Throw a weighted net. It comes down a moment later and slows every enemy under it by {slow} for {tangle}." },
			W = { name = "Double Charge", cd = [12.0, 11.25, 10.5, 9.75, 9.0], mana = 55, range = 400.0, w = 400.0, cast = 0.2, aim = "cone", arc = 0.8,
				dmg = [80, 130, 180, 230, 280], share = 0.75,
				text = "Fire twice the powder in one blast that hits everyone in front of him. The recoil throws Wolfe backward." },
			E = { name = "Wolf Arm", cd = [14.0, 13.0, 12.0, 11.0, 10.0], mana = 55, range = 240.0, w = 240.0, cast = 0.2, aim = "cone", arc = 2.3,
				dmg = [60, 100, 140, 180, 220], share = 0.5,
				text = "The arm that is no longer his lashes out. Its claws hit everyone close in front of him and knock them back." },
			R = { name = "Werewolf", cd = [100.0, 92.5, 85.0, 77.5, 70.0], mana = 100, range = 0.0, w = 0.0, cast = 0.55, turns = "werewolf",
				lasts = [12, 14.5, 17, 19.5, 22], beast_hp = [150, 250, 350, 450, 550], beast_dmg = [10, 18, 26, 34, 42],
				text = "Become a werewolf for {lasts}: faster and tougher, with {beast_hp} more health, {beast_dmg} more attack damage, and a leap, a silencing maul and a stunning howl as abilities. Press again to turn back early. It recharges once he is a man again." },
		},
	},
	greenman = {
		name = "The Green Man", role = "Melee brawler, drains and revives",
		hp = 715.0, hp_l = 106.0, dmg = 58.0, dmg_l = 4.3, rate = 0.68, rate_l = 0.022, mana = 300.0, mana_l = 26.0, mana_regen = 3.2,
		range = 140.0, ms = 340.0, armor = 30.0, armor_l = 3.6, mres = 30.0, regen = 3.6, r = 32.0, proj = 0.0, turn = 0.18, wind = 0.24,
		innate = { name = "Out of the Greenwood", quick = [0.2, 0.25, 0.3], gives = [0.2, 0.3, 0.4], near = 900.0,
			text = "For 3 seconds after leaving tall brush, the Green Man moves and attacks {quick} faster. {gives} of what his vines and attacks heal him also goes to the most wounded ally near him." },
		abilities = {
			Q = { name = "Bramble Thicket", cd = [12.0, 11.25, 10.5, 9.75, 9.0], mana = 55, range = 650.0, w = [200, 220, 240, 260, 280], cast = 0.34, aim = "spot",
				dps = [22, 36, 50, 64, 78], slow = [0.3, 0.35, 0.4, 0.45, 0.5],
				text = "A mass of brambles bursts from the ground and stands for 4 seconds. Enemies among the thorns are slowed by {slow} and take {dps} damage per second." },
			W = { name = "Hungry Vines", cd = [15.0, 14.0, 13.0, 12.0, 11.0], mana = 60, range = 750.0, w = 80.0, cast = 0.25,
				dps = [30, 48, 66, 84, 102],
				text = "Throw out vines that latch onto the first enemy in the way and pull the Green Man to them. For 3 seconds they drain {dps} health per second and give it to him, unless the victim gets far enough away to tear loose." },
			E = { name = "Ground Slam", cd = [16.0, 15.0, 14.0, 13.0, 12.0], mana = 70, range = 0.0, w = 270.0, cast = 0.4,
				dmg = [60, 100, 140, 180, 220], share = 0.5, stun = [0.8, 0.9, 1.0, 1.1, 1.2],
				text = "Bring both fists down on the ground. Every enemy around the Green Man is hurt and stunned for {stun}." },
			R = { name = "Second Spring", passive = true, cd = [90.0, 90.0, 90.0, 90.0, 80.0], mana = 0, range = 0.0, w = [500, 600, 700, 800, 900], cast = 0.0,
				text = "When an allied hero falls within {w} of the Green Man, or he falls himself, they stand up again after 3 seconds with half their health. It happens by itself, for one hero, and then has to recharge." },
		},
	},
	golem = {
		name = "The Golem of Prague", role = "Melee giant, grabs, throws and stuns",
		hp = 720.0, hp_l = 90.0, dmg = 62.0, dmg_l = 4.2, rate = 0.62, rate_l = 0.02, mana = 300.0, mana_l = 26.0, mana_regen = 3.2,
		range = 150.0, ms = 345.0, armor = 30.0, armor_l = 2.8, mres = 30.0, regen = 3.4, r = 34.0, proj = 0.0, turn = 0.2, wind = 0.28,
		innate = { name = "Ever Growing", grows = 0.018, stout = 26.0, heavy = 2.5,   # for each level after the first: how much bigger, how much more health, how much slower. See `grown`
			text = "The Golem grows with every level. Each one gives his fists and his abilities 1.8% more reach and adds 26 health on top of what other heroes gain, but he walks 2.5 slower." },
		abilities = {
			Q = { name = "Heavy Landing", cd = [14.0, 13.0, 12.0, 11.0, 10.0], mana = 55, range = 560.0, w = 200.0, cast = 0.18, aim = "leap",
				dmg = [60, 100, 140, 180, 220], share = 0.45, slow = [0.3, 0.35, 0.4, 0.45, 0.5],
				text = "Leap to a spot and come down with both fists. Enemies there are hurt and slowed by {slow} for 1.5 seconds." },
			W = { name = "Grab and Throw", cd = [20.0, 18.5, 17.0, 15.5, 14.0], mana = 70, range = 210.0, w = 150.0, cast = 0.22,
				stun = [0.4, 0.5, 0.6, 0.7, 0.8], dmg = [80, 130, 180, 230, 280], share = 0.4,
				text = "Grab the first enemy in front of him, heroes before others, and stun them for {stun}. He can carry them for 5 seconds, a little slower and with no hand free for anything else. Press again to throw them: they and everyone where they land take the damage.",
				then = { name = "Throw", mana = 0, range = 650.0, w = 190.0, cast = 0.22, aim = "spot",
					text = "Throw whoever is in his hand. They and everyone where they land take the damage." } },
			E = { name = "River Boulder", cd = [14.0, 13.0, 12.0, 11.0, 10.0], mana = 60, range = 850.0, w = 110.0, cast = 0.52,
				dmg = [70, 115, 160, 205, 250], share = 0.4, stun = [1.0, 1.1, 1.2, 1.3, 1.4],
				text = "Tear a boulder out of the ground and throw it. It bowls over everyone who is not a hero, breaks on the first hero it meets and stuns them for {stun}." },
			R = { name = "Pounding Fists", cd = [120.0, 110.0, 100.0, 90.0, 80.0], mana = 110, range = 0.0, w = 330.0, cast = 0.36,
				dmg = [35, 50, 65, 80, 95], share = 0.12, slams = [4, 4, 5, 5, 6],
				text = "Pound the ground {slams} times. Each blow does light damage to every enemy around him and stuns them until after the next. It stops if he is stunned himself." },
		},
	},
	jacinto = {
		name = "Jacinto", role = "Ranged, silences and drains mana", shot = "silver",
		hp = 640.0, hp_l = 94.0, dmg = 56.0, dmg_l = 5.0, rate = 0.72, rate_l = 0.027, mana = 320.0, mana_l = 30.0, mana_regen = 3.6,
		range = 540.0, ms = 330.0, armor = 24.0, armor_l = 3.2, mres = 30.0, regen = 2.0, r = 28.0, proj = 1900.0, turn = 0.17, wind = 0.2,
		innate = { name = "Caught in the Act", caught = [0.18, 0.26, 0.34], window = 3.0,
			text = "Jacinto's attacks and abilities deal {caught} more damage to an enemy hero who has used an ability in the last 3 seconds." },
		abilities = {
			Q = { name = "Penance", cd = [8.5, 7.9, 7.3, 6.7, 6.1], mana = 45, range = 950.0, w = 52.0, cast = 0.28,
				dmg = [75, 120, 165, 210, 255], share = 0.7, weaken = [0.15, 0.2, 0.25, 0.3, 0.35],
				text = "Shoot the first enemy in a line. For 3 seconds they deal {weaken} less damage, whatever they do." },
			W = { name = "Tithe", cd = [12.0, 11.0, 10.0, 9.0, 8.0], mana = 40, range = 900.0, w = 52.0, cast = 0.28,
				dmg = [55, 85, 115, 145, 175], share = 0.5, tithe = [50, 75, 100, 125, 150],
				text = "A silver bullet that burns up to {tithe} mana of the first enemy it hits. It hurts them more for every bit of mana it burns." },
			E = { name = "Vow of Silence", cd = [20.0, 19.0, 18.0, 17.0, 16.0], mana = 65, range = 560.0, w = 560.0, cast = 0.3, aim = "cone", arc = 0.95,
				dmg = [50, 75, 100, 125, 150], mute = [1.0, 1.25, 1.5, 1.75, 2.0],
				text = "Order everyone in front of him to be silent. It breaks off any ability they are winding up, and they can't use another for {mute}. Their passives go on." },
			R = { name = "Interdict", cd = [105.0, 97.5, 90.0, 82.5, 75.0], mana = 110, range = 850.0, w = 420.0, cast = 0.5, aim = "spot",
				lasts = [3.5, 4.0, 4.5, 5.0, 5.5],
				text = "Put a circle of ground under the Church's ban for {lasts}. Enemies can't use any ability while they stand in it." },
		},
	},
	piper = {
		name = "MacCrimmon", role = "Support, speeds allies up and bewilders enemies", support = true, shot = "hand",
		hp = 620.0, hp_l = 92.0, dmg = 50.0, dmg_l = 3.4, rate = 0.68, rate_l = 0.02, mana = 330.0, mana_l = 32.0, mana_regen = 4.0,
		range = 480.0, ms = 330.0, armor = 25.0, armor_l = 3.3, mres = 30.0, regen = 2.6, r = 30.0, proj = 1400.0, turn = 0.2, wind = 0.24,
		innate = { name = "Third Hand", third = [0.5, 0.65, 0.8],
			text = "A fairy hand fights with MacCrimmon's sword, so his own never leave the pipes. Each tune he plays also sends it at the nearest enemy, heroes first, for {third} of his attack damage." },
		abilities = {
			Q = { name = "Skirl", cd = [9.0, 8.5, 8.0, 7.5, 7.0], mana = 45, range = 900.0, w = 130.0, cast = 0.3,
				dmg = [65, 105, 145, 185, 225], share = 0.3, slow = [0.25, 0.3, 0.35, 0.4, 0.45], hurries = [1.0, 1.25, 1.5, 1.75, 2.0],
				text = "A shriek of the pipes that goes through everyone in a line, hurting them and slowing them by {slow} for 1.5 seconds. For each enemy hero it hits, Battle March and Quick Reel are ready {hurries} sooner." },
			W = { name = "Battle March", cd = [15.0, 14.0, 13.0, 12.0, 11.0], mana = 60, range = 0.0, w = 700.0, cast = 0.25,
				march = [0.15, 0.2, 0.25, 0.3, 0.35], stirs = [10, 16, 22, 28, 34],
				text = "MacCrimmon and every allied hero who hears it attack {march} faster for 5 seconds, and each of their attacks deals {stirs} more damage, except to towers." },
			E = { name = "Quick Reel", cd = [18.0, 17.0, 16.0, 15.0, 14.0], mana = 55, range = 0.0, w = 700.0, cast = 0.15,
				reel = [0.3, 0.35, 0.4, 0.45, 0.5],
				text = "MacCrimmon and every allied hero who hears it shake off slows and run {reel} faster. That fades over 3 seconds, and nothing can slow them until then." },
			R = { name = "The Fairy Tune", cd = [110.0, 102.5, 95.0, 87.5, 80.0], mana = 110, range = 0.0, w = 620.0, cast = 0.5,
				dmg = [70, 110, 150, 190, 230], astray = [1.25, 1.5, 1.75, 2.0, 2.25],
				text = "The tune the fairies taught him spreads out around MacCrimmon. Every enemy it reaches loses their bearings for {astray}: they stagger about and can't attack or use abilities." },
		},
	},
}

## What a hero can turn into for a time. Whatever is named here takes the place of the same thing in their HEROES entry, and the rest stays as it was.
## Each ability here has the rank of the one on the same key, so a point counts for both shapes. Read a hero's numbers with `of`, which knows their shape.
const FORMS := {
	werewolf = {
		name = "Werewolf", who = "wolfe", dmg = 64.0, rate = 0.8, range = 155.0, ms = 375.0, armor = 36.0, proj = 0.0, r = 32.0, turn = 0.14, wind = 0.22,
		abilities = {
			Q = { name = "Leap", cd = [9.0, 8.5, 8.0, 7.5, 7.0], mana = 40, range = 620.0, w = 150.0, cast = 0.14, aim = "leap",
				dmg = [70, 115, 160, 205, 250], share = 0.6,
				text = "Leap to a spot and come down with both claws on every enemy there." },
			W = { name = "Maul", cd = [10.0, 9.5, 9.0, 8.5, 8.0], mana = 45, range = 210.0, w = 130.0, cast = 0.24,
				dmg = [90, 140, 190, 240, 290], share = 0.8, silence = [1.0, 1.25, 1.5, 1.75, 2.0],
				text = "Sink his jaws into the first enemy in front of him, heroes before others, and silence them: they can't use abilities for {silence}." },
			E = { name = "Howl", cd = [14.0, 13.0, 12.0, 11.0, 10.0], mana = 40, range = 0.0, w = [380, 430, 480, 530, 580], cast = 0.28, stun = 0.2,
				text = "Howl, and stun every enemy around him for 0.2 seconds, which breaks off whatever they were doing." },
			R = { name = "Turn Back", cd = 0.0, mana = 0, range = 0.0, w = 0.0, cast = 0.0,
				text = "Become a man again. What was left of the time is lost." },
		},
	},
}

## What holds for a hero in the shape they have now.
static func of(h: Unit) -> Dictionary:
	var d := shaped(h.sub, h.form)
	return grown(h.sub, h.level, not h.grip.is_empty()) if d.innate.has("grows") else d

## How big a hero is, next to the size they began at.
static func size(id: String, level: int) -> float:
	return 1 + HEROES[id].innate.get("grows", 0.0) * (level - 1)

## A hero who grows with every level, as they are at that one: everything that reaches or covers ground does so by their size.
## full: they have someone in their hands, and `then` has taken the place of the ability that put them there.
static func grown(id: String, level: int, full := false) -> Dictionary:
	var key := "%s%d%s" % [id, level, "+" if full else ""]
	if shapes.has(key):
		return shapes[key]
	var d: Dictionary = HEROES[id].duplicate(true)
	var k := size(id, level)
	d.hp += d.innate.stout * (level - 1)
	d.ms -= d.innate.heavy * (level - 1)
	d.range = roundf(d.range * k)
	d.r = minf(d.r * (1 + 0.7 * (k - 1)), 42)  # any wider and he would stick in the gates
	for a in d.abilities.values():
		if full and a.has("then"):
			a.merge(a.then, true)
		for what in ["range", "w"]:
			a[what] = a[what].map(func(v): return roundf(v * k)) if a[what] is Array else roundf(a[what] * k)
	shapes[key] = d
	return d

static var shapes := {}
static func shaped(id: String, form := "") -> Dictionary:
	if form == "":
		return HEROES[id]
	if not shapes.has(id + form):
		shapes[id + form] = HEROES[id].merged(FORMS[form], true)
	return shapes[id + form]

## How the numbers that grow are named to the player. pct shows a share as a percentage, unit follows the number.
const RANKED := {
	reach = { label = "Weapon reach" },
	more = { label = "Headshot damage", pct = true },
	steal = { label = "Attack damage stolen", pct = true },
	most = { label = "Most armor softened", pct = true },
	tough = { label = "Armor for each enemy hero" },
	mushroom = { label = "Mushroom's healing" },
	last = { label = "Fights on", unit = " seconds" },
	hunt = { label = "More damage to the weak", pct = true },
	scent = { label = "Smells them from" },
	chance = { label = "Chance to bounce", pct = true },
	walking = { label = "Damage while walking", pct = true },
	shots = { label = "Shots" },
	guns = { label = "Turrets at a time" },
	gun_hp = { label = "Turret's health" },
	gun_dmg = { label = "Turret's damage" },
	rebound = { label = "Damage after the bounce", pct = true },
	quick = { label = "Move and attack speed", pct = true },
	gives = { label = "Healing shared", pct = true },
	w = { label = "Radius" },
	archers = { label = "Archers" },
	men = { label = "Swordsmen" },
	dmg = { label = "Damage" },
	dps = { label = "Damage per second" },
	heal = { label = "Healing per second" },
	hold = { label = "Hold", unit = " seconds" },
	stun = { label = "Stun", unit = " seconds" },
	mute = { label = "Silence", unit = " seconds" },
	weaken = { label = "Damage taken away", pct = true },
	tithe = { label = "Mana burned" },
	caught = { label = "Extra damage", pct = true },
	third = { label = "The sword's extra blow", pct = true },
	hurries = { label = "Sooner for each hero hit", unit = " seconds" },
	march = { label = "Attack speed", pct = true },
	stirs = { label = "Damage added to attacks" },
	reel = { label = "Move speed", pct = true },
	astray = { label = "Bearings lost", unit = " seconds" },
	lasts = { label = "Lasts", unit = " seconds" },
	block = { label = "Damage blocked", pct = true },
	friends = { label = "Allies" },
	lend = { label = "Armor shared", pct = true },
	slow = { label = "Slow", pct = true },
	slams = { label = "Blows" },
	tangle = { label = "Slowed for", unit = " seconds" },
	silence = { label = "Silence", unit = " seconds" },
	beast_hp = { label = "More health" },
	beast_dmg = { label = "More attack damage" },
	delay = { label = "Damage delayed", pct = true },
	boost = { label = "Attack and move speed", pct = true },
	haste = { label = "Attack speed after", pct = true },
	melt = { label = "Armor melted", pct = true },
	melt_hot = { label = "Armor melted if on fire", pct = true },
	war = { label = "Attack damage and attack speed", pct = true },
	banner_hp = { label = "Banner's health" },
	dead_hp = { label = "Skeleton's health" },
	dead_dmg = { label = "Skeleton's damage" },
	cd = { label = "Recharge", unit = " seconds" },
	mana = { label = "Mana" },
}

## The order the computer raises the basic abilities in, and what the game suggests to you: one point in each first, then the first as far
## as it goes, and so on. The ultimate comes before all of them whenever it can be raised.
const LEARN := {
	jacques = ["Q", "E", "W"],
	augustine = ["Q", "E", "W"],
	leshy = ["W", "Q", "E"],
	kratt = ["Q", "E", "W"],
	condamne = ["Q", "W", "E"],
	osman = ["Q", "W", "E"],
	corvino = ["Q", "E", "W"],
	kalthoff = ["Q", "W", "E"],
	swan = ["Q", "E", "W"],
	wolfe = ["W", "Q", "E"],
	greenman = ["W", "Q", "E"],
	golem = ["E", "Q", "W"],
	jacinto = ["Q", "E", "W"],
	piper = ["W", "Q", "E"],
}

static func most_rank(key: String) -> int:
	return RULES.ult_levels.size() if key == "R" else RULES.ranks

## The level a hero needs for that rank of an ability. A basic never goes past half the hero's level, rounded up.
static func rank_level(key: String, rank: int) -> int:
	return RULES.ult_levels[rank - 1] if key == "R" else rank * 2 - 1

## A number of an ability at a rank, whether it grows or not.
static func at_rank(a: Dictionary, what: String, rank: int) -> float:
	var v: Variant = a.get(what, 0.0)
	return v[clampi(rank, 1, v.size()) - 1] if v is Array else v

## The numbers of an ability that grow, in the order RANKED has them.
static func growing(a: Dictionary) -> Array:
	return RANKED.keys().filter(func(k): return a.get(k) is Array)

## Which entry of its lists an innate passive has come to at that level, counted from 1.
static func innate_step(level: int) -> int:
	return RULES.innate_levels.filter(func(l): return level >= l).size()

static func plain(what: String, v: float) -> String:
	return String.num(v * 100 if RANKED[what].has("pct") else v, 2).trim_suffix(".0")

static func _unit(what: String) -> String:
	return "%" if RANKED[what].has("pct") else RANKED[what].get("unit", "")

## What an ability does, with its numbers at that rank. Before it is learned they run from the first rank to the last.
static func ability_text(a: Dictionary, rank := 0) -> String:
	var t: String = a.text
	for k in growing(a):
		var n := plain(k, at_rank(a, k, rank))
		if rank == 0:
			n += " to " + plain(k, a[k][-1])
		t = t.replace("{%s}" % k, n + _unit(k))
	return t

## Spending in a category scales you in it: [offerings spent, bonus].
const SCALE := {
	steel = { label = "Steel", stat = "attack damage", mana = 0.0, steps = [[500, 0.06], [1500, 0.14], [3000, 0.26], [5000, 0.42]] },
	health = { label = "Health", stat = "maximum health", mana = 0.0, steps = [[500, 0.06], [1500, 0.13], [3000, 0.23], [5000, 0.36]] },
	magic = { label = "Magic", stat = "ability damage and healing", mana = 2.0, steps = [[500, 0.08], [1500, 0.18], [3000, 0.32], [5000, 0.52]] },
}
const CAT_COLOR := { steel = Color("e8a24a"), health = Color("7cc46a"), magic = Color("a98bf0") }

## What each stat does, as the shop says it. %d is the number, and pct shows a share as a percentage.
## once: an effect rather than a number, so having it from two items counts once, the stronger one.
const STATS := {
	dmg = { text = "+%d attack damage" },
	aspd = { text = "+%d%% attack speed", pct = true },
	ls = { text = "Attacks heal you for %d%% of their damage", pct = true },
	hp = { text = "+%d health" },
	regen = { text = "+%d health per second" },
	armor = { text = "+%d armor against attacks and weapon abilities" },
	ward = { text = "+%d armor against every ability, on top of other armor" },
	ap = { text = "+%d%% ability damage and healing", pct = true },
	mana = { text = "+%d mana" },
	mana_regen = { text = "+%d mana per second" },
	cdr = { text = "Abilities recharge %d%% faster", pct = true },
	ms = { text = "+%d move speed" },
	recall = { text = "Recall takes %d seconds less" },
	hitrun = { text = "Attacking a hero gives +%d%% move speed for 2 seconds", pct = true, once = true },
	castrun = { text = "Using an ability gives +%d%% move speed for 2 seconds", pct = true, once = true },
	shake = { text = "Using an ability shakes off slows", once = true },
	sure = { text = "Slows are %d%% weaker on you", pct = true, once = true },
	gallop = { text = "After 3 seconds of walking, your next attack deals +%d%% damage", pct = true, once = true },
	swift = { text = "+%d%% move speed out of a fight", pct = true, once = true },
	trample = { text = "Enemies you walk into take %d%% of your health as damage. Once every 4 seconds each", pct = true, once = true },
	pen = { text = "Your hits ignore %d%% of armor", pct = true, once = true },
	follow = { text = "After you use an ability, your next attack within 5 seconds deals +%d%% damage", pct = true, once = true },
	hitslow = { text = "Attacks slow heroes by %d%% for 1 second", pct = true, once = true },
	siege = { text = "+%d%% damage to towers and the base", pct = true, once = true },
	crit = { text = "%d%% chance for an attack to deal double", pct = true, once = true },
	finish = { text = "+%d%% damage to heroes below 40%% health", pct = true, once = true },
	ramp = { text = "Each attack on a hero adds %d%% attack speed for 3 seconds, up to 6 times", pct = true, once = true },
	splash = { text = "Attacks also hit every enemy around the target for %d%% damage", pct = true, once = true },
	over = { text = "Attack healing above full health becomes a shield, up to %d%% of your health", pct = true, once = true },
	thorns = { text = "Return %d%% of attack damage to the attacker", pct = true, once = true },
	rest = { text = "Out of a fight, heal %d%% of your health per second", pct = true, once = true },
	soak = { text = "When an ability hits you, gain a shield of %d%% of your health. Once every 12 seconds", pct = true, once = true },
	grow = { text = "+%d health for good when an enemy troop dies near you, 8 times that for a hero. Up to +600", once = true },
	cheat = { text = "A killing blow leaves you at 1 health and unhurtable for 1.5 seconds. Once every 2 minutes", once = true },
	save = { text = "Dropping below 35%% health gives a shield of %d%% of your health. Once every 45 seconds", pct = true, once = true },
	weaken = { text = "Enemy heroes close to you deal %d%% less damage", pct = true, once = true },
	als = { text = "Abilities heal you for %d%% of their damage to heroes", pct = true, once = true },
	aslow = { text = "Abilities slow heroes by %d%% for 1.2 seconds", pct = true, once = true },
	guard = { text = "Using an ability gives you a shield of %d, growing with your level, for 4 seconds", once = true },
	ref = { text = "Landing a skillshot returns another %d%% of its cooldown", pct = true, once = true },
	share = { text = "Allied heroes near you get %d%% of what your abilities heal you for", pct = true, once = true },
	burn = { text = "Abilities burn heroes for %d%% of their health over 3 seconds", pct = true, once = true },
	reset = { text = "When a hero you fought falls, your basic abilities are ready again and your ultimate gets %d%% of its cooldown back", pct = true, once = true },
}
## The finer numbers of those effects.
const EFFECT := {
	follow_time = 5.0, hitslow_time = 1.0, finish_below = 0.4,
	ramp_time = 3.0, ramp_most = 6, splash_range = 170.0,
	over_time = 8.0,
	soak_every = 12.0, soak_time = 5.0, save_every = 45.0, save_below = 0.35, save_time = 5.0,
	grow_most = 600.0, grow_hero = 8.0,
	weaken_range = 450.0, guard_time = 4.0, guard_level = 11.0,
	share_range = 900.0, burn_time = 3.0, burn_beat = 0.5,
	run_time = 2.0, gallop_after = 3.0, trample_every = 4.0,
	cdr_most = 0.45,
}

## Items build into each other: `from` lists the parts an item is made of, and `cost` is the whole price, parts included.
## Parts you own come off the price and leave their slots. An upgrade always keeps at least everything its parts gave.
## Names are things from the time that hint at what the item does, like Siege Ballista for damage to towers.
## s holds what an item gives, see STATS. The shop writes its description from that, so there is no text to keep in step.
const ITEMS := {
	# steel
	dmg1 = { cat = "steel", cost = 500, name = "Whetstone", s = { dmg = 12 } },
	as1 = { cat = "steel", cost = 500, name = "Quick Gloves", s = { aspd = 0.18 } },
	ls1 = { cat = "steel", cost = 500, name = "Leech Blade", s = { ls = 0.08 } },
	pen = { cat = "steel", cost = 1250, name = "Bodkin Point", from = ["dmg1"], s = { dmg = 22, pen = 0.25 } },
	follow = { cat = "steel", cost = 1250, name = "Spell-Primed Blade", from = ["dmg1", "cd1"], s = { dmg = 14, cdr = 0.08, follow = 0.5 } },
	hitslow = { cat = "steel", cost = 1250, name = "Hamstring Hook", from = ["as1"], s = { aspd = 0.3, hitslow = 0.18 } },
	siege = { cat = "steel", cost = 1250, name = "Siege Ballista", from = ["as1", "dmg1"], s = { dmg = 14, aspd = 0.18, siege = 0.35 } },
	ls2 = { cat = "steel", cost = 1250, name = "Vampiric Sabre", from = ["ls1"], s = { ls = 0.16, dmg = 14 } },
	crit = { cat = "steel", cost = 3000, name = "Lucky Bullet", from = ["pen", "as1"], s = { dmg = 38, aspd = 0.2, pen = 0.25, crit = 0.25 } },
	finish = { cat = "steel", cost = 3000, name = "Executioner's Axe", from = ["pen", "follow"], s = { dmg = 36, cdr = 0.08, pen = 0.25, follow = 0.5, finish = 0.2 } },
	ramp = { cat = "steel", cost = 3000, name = "Frenzy Drum", from = ["hitslow", "dmg1"], s = { dmg = 20, aspd = 0.4, hitslow = 0.18, ramp = 0.07 } },
	splash = { cat = "steel", cost = 3000, name = "Grapeshot", from = ["siege", "ls1"], s = { dmg = 30, aspd = 0.25, ls = 0.08, siege = 0.35, splash = 0.45 } },
	over = { cat = "steel", cost = 3000, name = "Blood Aegis", from = ["ls2", "hp1"], s = { dmg = 30, hp = 250, ls = 0.22, over = 0.2 } },
	# health
	hp1 = { cat = "health", cost = 500, name = "Hearty Rations", s = { hp = 160 } },
	reg = { cat = "health", cost = 500, name = "Healing Salve", s = { regen = 5 } },
	arm1 = { cat = "health", cost = 500, name = "Steel Breastplate", s = { armor = 15 } },
	mr1 = { cat = "health", cost = 500, name = "Warding Charm", s = { ward = 15 } },
	hp2 = { cat = "health", cost = 1250, name = "Ox Heart", from = ["hp1"], s = { hp = 420 } },
	rest = { cat = "health", cost = 1250, name = "Camp Bedroll", from = ["reg"], s = { hp = 120, regen = 7, rest = 0.03 } },
	arm = { cat = "health", cost = 1250, name = "Spiked Cuirass", from = ["arm1", "hp1"], s = { hp = 180, armor = 28, thorns = 0.25 } },
	mr = { cat = "health", cost = 1250, name = "Spellbreaker Shield", from = ["mr1", "hp1"], s = { hp = 180, ward = 22, soak = 0.1 } },
	grow = { cat = "health", cost = 3000, name = "Trophy Belt", from = ["rest", "hp1"], s = { hp = 450, regen = 8, rest = 0.03, grow = 5 } },
	cheat = { cat = "health", cost = 3000, name = "Phoenix Reliquary", from = ["hp2", "arm1"], s = { hp = 520, armor = 25, cheat = 1 } },
	save = { cat = "health", cost = 3000, name = "Last Stand Bulwark", from = ["mr", "reg"], s = { hp = 380, regen = 6, ward = 30, soak = 0.1, save = 0.3 } },
	weaken = { cat = "health", cost = 3000, name = "Dread Banner", from = ["arm", "hp2"], s = { hp = 640, armor = 40, thorns = 0.25, weaken = 0.15 } },
	# magic
	ap1 = { cat = "magic", cost = 500, name = "Arcane Focus", s = { ap = 0.1 } },
	mana = { cat = "magic", cost = 500, name = "Mana Flask", s = { mana = 200, mana_regen = 2 } },
	cd1 = { cat = "magic", cost = 500, name = "Hourglass", s = { cdr = 0.08 } },
	ap2 = { cat = "magic", cost = 1250, name = "Sorcerer's Staff", from = ["ap1"], s = { ap = 0.24 } },
	als = { cat = "magic", cost = 1250, name = "Leeching Grimoire", from = ["ap1"], s = { ap = 0.12, als = 0.15 } },
	aslow = { cat = "magic", cost = 1250, name = "Frost Talisman", from = ["ap1"], s = { ap = 0.14, aslow = 0.3 } },
	guard = { cat = "magic", cost = 1250, name = "Runeshield Amulet", from = ["mana"], s = { mana = 250, mana_regen = 3, guard = 60 } },
	ref = { cat = "magic", cost = 1250, name = "Marksman's Hourglass", from = ["cd1"], s = { cdr = 0.12, ref = 0.2 } },
	huge = { cat = "magic", cost = 3000, name = "Archmage's Sceptre", from = ["ap2", "guard"], s = { ap = 0.5, mana = 300, mana_regen = 3, guard = 60 } },
	share = { cat = "magic", cost = 3000, name = "Communion Chalice", from = ["als", "hp1"], s = { hp = 250, ap = 0.24, als = 0.22, share = 0.6 } },
	burn = { cat = "magic", cost = 3000, name = "Hellfire Brazier", from = ["aslow", "mana"], s = { ap = 0.3, mana = 250, mana_regen = 3, aslow = 0.3, burn = 0.06 } },
	reset = { cat = "magic", cost = 3000, name = "Reaper's Hourglass", from = ["ref", "ap1"], s = { ap = 0.22, cdr = 0.2, ref = 0.2, reset = 0.3 } },
	# boots belong to a category like the rest, but go in a slot of their own
	boot1 = { cat = "health", boots = true, cost = 500, name = "Marching Boots", s = { ms = 40 } },
	boot2 = { cat = "steel", boots = true, cost = 1250, name = "Duelist's Boots", from = ["boot1", "as1"], s = { ms = 50, aspd = 0.2, hitrun = 0.12 } },
	boot3 = { cat = "health", boots = true, cost = 1250, name = "Homeward Boots", from = ["boot1", "reg"], s = { ms = 55, regen = 5, recall = 5 } },
	boot4 = { cat = "magic", boots = true, cost = 1250, name = "Sorcerer's Boots", from = ["boot1", "cd1"], s = { ms = 50, cdr = 0.1, castrun = 0.15 } },
	boot5 = { cat = "health", boots = true, cost = 1250, name = "Ironshod Boots", from = ["boot1", "arm1"], s = { ms = 45, armor = 18, sure = 0.35 } },
	boot6 = { cat = "steel", boots = true, cost = 3000, name = "Cavalry Spurs", from = ["boot2", "hitslow"], s = { ms = 60, aspd = 0.5, hitslow = 0.18, hitrun = 0.15, gallop = 0.5 } },
	boot7 = { cat = "health", boots = true, cost = 3000, name = "Seven-League Boots", from = ["boot3", "rest"], s = { ms = 70, hp = 200, regen = 12, rest = 0.03, recall = 6, swift = 0.15 } },
	boot8 = { cat = "magic", boots = true, cost = 3000, name = "Stormrider Boots", from = ["boot4", "ref"], s = { ms = 60, cdr = 0.22, ref = 0.2, castrun = 0.25, shake = 1 } },
	boot9 = { cat = "health", boots = true, cost = 3000, name = "Juggernaut Greaves", from = ["boot5", "arm"], s = { ms = 55, hp = 250, armor = 48, thorns = 0.25, sure = 0.5, trample = 0.03 } },
}

static func is_boots(id: String) -> bool:
	return ITEMS[id].has("boots")

static func parts(id: String) -> Array:
	return ITEMS[id].get("from", [])

## 1 for a part, 2 for what is made of parts, 3 for what is made of those.
static func tier(id: String) -> int:
	var n := 0
	for p in parts(id):
		n = maxi(n, tier(p))
	return n + 1

static func made_into(id: String) -> Array:
	return ITEMS.keys().filter(func(k): return id in parts(k))

## Everything that goes into an item, down to the smallest parts.
static func all_parts(id: String) -> Array:
	var out := []
	for p in parts(id):
		out.append(p)
		out.append_array(all_parts(p))
	return out

## What was spent on an item, by category. Parts count toward their own, so crossing over scales you in both.
## Boots count toward the category they are for, along with the plainer pair inside them.
static func spent_on(id: String, into := {}, boots_toward := "") -> Dictionary:
	var own: int = ITEMS[id].cost
	var cat: String = boots_toward if boots_toward else ITEMS[id].cat
	for p in parts(id):
		own -= ITEMS[p].cost
		spent_on(p, into, cat if is_boots(p) else "")
	into[cat] = into.get(cat, 0) + own
	return into

static func stat_text(k: String, v: float) -> String:
	var t: String = STATS[k].text
	return t % roundi(v * 100 if STATS[k].has("pct") else v) if "%d" in t else t

## One line for each thing an item gives.
static func item_text(id: String) -> String:
	return "\n".join(ITEMS[id].s.keys().map(func(k): return stat_text(k, ITEMS[id].s[k])))

## The computer opponent. Difficulty changes reflexes, aim and judgement only; it gets no extra stats or offerings.
## team: whether it goes for the best target and comes to the help of friends. Without that it goes for the nearest and often misjudges a fight.
const BOT := {
	easy = { react = 0.5, dodge = 0.1, aim = 0.45, noise = 130.0, last = 0.35, abil = 0.35, aggr = 0.8, team = false },
	normal = { react = 0.28, dodge = 0.35, aim = 0.8, noise = 65.0, last = 0.7, abil = 0.7, aggr = 1.0, team = true },
	hard = { react = 0.14, dodge = 0.7, aim = 1.0, noise = 22.0, last = 0.97, abil = 1.0, aggr = 1.15, team = true },
}
## What the computer players hold to when they judge a match. Shares of health, or how good the odds of a fight are, where 1 is even.
const MIND := {
	flee = 0.24, mended = 0.7, rest = 0.5,     # with this little health they run home, with this much they turn back, and with less than `rest` they go and heal once it is quiet
	dare = 0.8, cede = 0.9,                    # when the odds are better than `dare` they use what gets them closer, and when they are worse than `cede` they give ground unless they can finish someone off
	urge = 1.5, trip = 1500.0,                 # how many times the price of what they want they carry before they leave their troops to buy it, and the least a trip is made for
	help = 1700.0,                             # how far they go to help a friend
	walk = 0.14,                               # how much a lane loses by being far away
	party = 300.0, party_from = 600.0,         # how much more the lane they gather in is worth to the second, third and fourth who go there, and from when on
	rush = 300.0,                              # how much more a lane is worth to them for each enemy who is down
}
## What the computer buys for each hero, in this order, part by part. The shop suggests the same to you.
const BUILD := {
	jacques = ["dmg1", "boot1", "ls1", "crit", "boot2", "over", "boot6", "ramp", "finish", "cheat", "siege"],
	augustine = ["hp1", "boot1", "arm", "ls2", "weaken", "boot5", "over", "boot9", "cheat", "finish", "splash"],
	leshy = ["mana", "boot1", "ap1", "guard", "als", "boot4", "share", "huge", "boot8", "save", "reset", "burn"],
	kratt = ["dmg1", "boot1", "pen", "finish", "boot2", "over", "weaken", "boot6", "reset", "cheat"],
	condamne = ["mana", "boot1", "ap1", "burn", "boot4", "huge", "boot8", "save", "reset"],
	osman = ["dmg1", "boot1", "ls1", "ramp", "boot2", "over", "boot6", "crit", "save", "finish"],
	corvino = ["dmg1", "boot1", "ls1", "finish", "boot2", "over", "boot6", "crit", "save", "reset"],
	kalthoff = ["dmg1", "boot1", "ls1", "ramp", "boot2", "over", "boot6", "crit", "finish", "save"],
	swan = ["hp1", "boot1", "arm", "boot5", "weaken", "boot9", "ref", "reset", "save", "cheat"],
	wolfe = ["dmg1", "boot1", "ls1", "crit", "boot2", "over", "weaken", "boot6", "finish", "cheat"],
	greenman = ["hp1", "boot1", "arm", "als", "boot5", "share", "weaken", "boot9", "save", "burn"],
	golem = ["hp1", "boot1", "arm", "weaken", "boot5", "save", "boot9", "burn", "cheat"],
	jacinto = ["dmg1", "boot1", "follow", "finish", "boot4", "over", "boot8", "crit", "save", "cheat"],
	piper = ["mana", "boot1", "ap1", "guard", "boot4", "ref", "huge", "boot8", "save", "reset", "cheat"],
}
