class_name Data
## Every number a designer would want to change. Nothing here draws or decides anything.

const RULES := {
	start_offerings = 500, passive_per_sec = 2.0, share_range = 1200.0,
	wave_every = 28.0, first_wave = 8.0, cannon_every = 3,
	camp_respawn = 85.0, camp_first = 35.0, camp_timer_shown = 60.0,
	recall_time = 10.0, recall_hit_stun = 1.0,
	slots = 4, bonus_slots_max = 4, ult_level = 4,   # item slots to start with, and how many more second towers can open; boots have a slot of their own
	skillshot_refund = 0.3, skillshot_mana = 0.5, skillshot_offerings = 15,
	sight_hero = 1100.0, sight_troop = 700.0, sight_struct = 950.0, brush_stir = 1.2,
	bounty = 200, bounty_per_level = 20,      # what a fallen hero is worth
	final_blow = 0.5, took_part = 10.0,       # the final blow's own share; the rest is split evenly between all who took part in these last seconds
	backdoor_cut = 0.6, sell_back = 0.6,
	troop_hp_per_min = 0.07, troop_dmg_per_min = 0.08,
	levels = [0, 250, 600, 1050, 1600, 2250, 3000, 3900, 4900, 6000, 7300, 8800],
}

const TEAMS := [
	{ name = "The Pantheon", main = Color("c22a35"), dark = Color("6d111d"), stone = Color("e9e2d6"), stone2 = Color("b3a99b"), gold = Color("e5b445"), glow = Color("ff8d6a") },
	{ name = "The Balance", main = Color("2a62cc"), dark = Color("12306d"), stone = Color("deb468"), stone2 = Color("a87c3a"), gold = Color("f0c14b"), glow = Color("6fc0ff") },
]

## Along each lane, in the order they must fall. `at` is the share of the lane's length from the base.
const STRUCT_ORDER := ["tower1", "tower2", "guardian", "circle"]
const STRUCT := {
	tower1 = { name = "First tower", at = 0.375, hp = 1500.0, dmg = 105.0, range = 700.0, rate = 1.0, r = 58.0, armor = 35.0, pay = 300, splash = 0.0 },
	tower2 = { name = "Second tower", at = 0.235, hp = 2100.0, dmg = 90.0, range = 700.0, rate = 1.0, r = 66.0, armor = 45.0, pay = 450, splash = 0.0, beam = true },
	guardian = { name = "Base guardian", at = -1.0, hp = 3000.0, dmg = 190.0, range = 720.0, rate = 0.9, r = 84.0, armor = 55.0, pay = 600, splash = 150.0 },
	circle = { name = "Summoning circle", at = 0.0, hp = 1500.0, dmg = 0.0, range = 0.0, rate = 0.0, r = 95.0, armor = 30.0, pay = 300, splash = 0.0 },
	throne = { name = "God's throne", at = 0.0, hp = 3400.0, dmg = 0.0, range = 0.0, rate = 0.0, r = 120.0, armor = 50.0, pay = 0, splash = 0.0 },
}

## The second tower's beam. A tower with `beam` burns one target without a break: `dmg` is what it does each second at first.
const BEAM := {
	most = 4.0, climb = 4.0,                   # it grows to this many times as strong, over this many seconds on the same target
	beat = 0.2,                                # how often it burns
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
const RALLY := 1.5
const RALLY_TIME := 8.0
const CHARGE_SPEED := 1000.0
const CHARGE_WIDE := 48.0  ## how far to each side the charge picks people up

## Leshy. Poison and healing both land once every `beat` seconds.
const LESHY := {
	beat = 0.5,
	rot_time = 4.0, drain_range = 900.0,       # Draining Rot: how long it poisons, and how near an ally must be to get the health
	cloud_time = 6.0, cloud_linger = 1.0,      # Spore Cloud: how long it lasts, and how long the poison stays once you step out
	hold = 1.25,                               # Grasping Roots
	bloom_time = 6.0,                          # Fungal Bloom
	troop_share = 0.33,                        # troops are healed this much of what a hero is
}

## Kratt. Distances are from his own middle.
const KRATT := {
	sweep_time = 0.22, sweep_arc = 2.2,         # Scythe Sweep: how long the blade takes, and how wide it swings, in radians
	tip = 205.0, near = 0.6,                   # past this far the blade does full damage, and closer in only this much of it
	stalk_time = 8.0, stalk_speed = 0.3,       # On the Wind: how long it lasts, and the move speed it adds
	haste = 0.4, haste_time = 3.0,             # the attack speed he has once it ends, however it ends, and for how long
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
	melt = 0.25, melt_hot = 0.45,              # Melt Armor: the share of armor and magic armor that melts, and from those already alight
	melt_time = 5.0, melt_arc = 1.15, melt_speed = 1900.0,   # for how long, how wide the sheet of flame is in radians, and how fast it spreads
	wall_time = 4.0, wall_half = 42.0, wall_slow = 0.4,      # Wall of Fire: how long it stands, half its thickness, and its slow
	pyre_wait = 0.9, pyre_time = 4.0,          # The Pyre: how long the ground glows before it erupts, and how long it burns after
}

## Osman. He grows stronger while he trades blows with enemy heroes, and the dead he raises fight for him.
const OSMAN := {
	full = 12.0, hold = 2.5, fade = 4.0,       # War Drums: seconds of fighting to full strength, how long after the last blow it holds, and how long it then takes to fade
	dmg = 0.35, aspd = 0.35,                   # what full strength adds to his attack damage, which his abilities use too, and to his attack speed
	gap = 74.0, more = 0.4,                    # Dead Men's Volley: how far to each side the dead archers shoot, and the share a second arrow does to the same target
	dead_time = 10.0, rise = 0.6,              # Raise Swordsman: how long he fights, and how long he takes to climb out
	grave_slow = 0.3, grave_time = 1.0,        # the slow on those he comes up under
	leash = 900.0, heed = 650.0,               # how far the dead go from Osman or the banner, and how near an enemy has to be for them to notice
	banner_time = 12.0, every = 2.0, first = 2,  # Banner of the Dead: how long it stands, how often it raises someone, and how many at once when it is planted
	banner_slow = 0.3, most = 6,               # its slow, and how many of its dead fight at a time
}
const DEAD := {                                # a raised swordsman, before what his maker adds
	hp = 240.0, hp_l = 42.0, dmg = 12.0, dmg_l = 3.2, share = 0.22, range = 75.0, rate = 0.85, r = 20.0, ms = 350.0, armor = 12.0, pay = 10,
	weaker = 0.65,                             # those the banner raises have this share of the health and damage
}
const BANNER := { hp = 320.0, hp_l = 70.0, armor = 20.0, r = 26.0 }

## Three basic abilities and an ultimate each. A passive takes the place of a basic.
## range 0 means centred on the hero, so it fires the moment the key is pressed.
## lock: follows an enemy hero. pick: cast on one hero or troop of either side, whoever is nearest the cursor.
## aim: what it covers when that is not a line. spot: a circle of w round the cursor. cone: out to its range. wall: a line of length w across the aim.
const HEROES := {
	jacques = {
		name = "Jacques", role = "Ranged skirmisher",
		hp = 590.0, hp_l = 86.0, dmg = 58.0, dmg_l = 5.0, rate = 0.68, rate_l = 0.025, mana = 300.0, mana_l = 28.0, mana_regen = 3.2,
		range = 610.0, ms = 325.0, armor = 20.0, armor_l = 3.0, mres = 25.0, regen = 1.6, r = 28.0, proj = 1900.0, wind = 0.2, delay = 0.0, delay_time = 1.0,
		abilities = {
			Q = { name = "Long Shot", cd = 8.0, mana = 45, range = 1350.0, w = 46.0, cast = 0.55, text = "Wind up, then fire a ball that passes through everything in a long line. Full damage to the first target, 65% after." },
			W = { name = "Bear Trap", cd = 13.0, mana = 40, range = 750.0, w = 62.0, cast = 0.25, aim = "spot", text = "Set a hidden trap, up to 3 at once. The first enemy hero to step on it is held for 1.5 seconds." },
			E = { name = "Wounding Shot", cd = 14.0, mana = 50, range = 1000.0, w = 56.0, cast = 0.2, text = "Hits the first enemy, slowing it by 45% for 1.5 seconds and revealing it for 5 seconds, even out of sight." },
			R = { name = "The Pact's Due", cd = 80.0, mana = 100, range = 3000.0, w = 60.0, cast = 1.0, lock = true, text = "Lock onto an enemy hero you can see and take aim for 1 second. The bullet follows them for huge damage, but another enemy hero in its path takes the hit instead." },
		},
	},
	augustine = {
		name = "Augustine", role = "Melee vanguard",
		hp = 735.0, hp_l = 110.0, dmg = 62.0, dmg_l = 4.5, rate = 0.7, rate_l = 0.022, mana = 280.0, mana_l = 24.0, mana_regen = 3.0,
		range = 150.0, ms = 345.0, armor = 32.0, armor_l = 4.0, mres = 32.0, regen = 4.0, r = 32.0, proj = 0.0, wind = 0.24, delay = 0.4, delay_time = 4.0,
		abilities = {
			Q = { name = "Halberd Spin", cd = 7.0, mana = 40, range = 0.0, w = 290.0, cast = 0.12, text = "Spin the halberd in a full circle, damaging every enemy it hits. Augustine can move while spinning." },
			W = { name = "Shrug It Off", passive = true, cd = 0.0, mana = 0, range = 0.0, w = 0.0, cast = 0.0, text = "40% of the damage Augustine takes is delayed, and drains from him over the next 4 seconds instead." },
			E = { name = "Headlong Charge", cd = 12.0, mana = 60, range = 650.0, w = 60.0, cast = 0.18, text = "Charge in a line, picking up every enemy in the way and carrying them until the charge stops. They are stunned while carried." },
			R = { name = "Rallying Cry", cd = 80.0, mana = 100, range = 0.0, w = 900.0, cast = 0.4, text = "Every allied hero in a large area, Augustine included, gains 50% attack speed and move speed for 8 seconds." },
		},
	},
	leshy = {
		name = "Leshy", role = "Support, heals and poisons", support = true, shot = "spore",
		hp = 610.0, hp_l = 88.0, dmg = 48.0, dmg_l = 3.0, rate = 0.66, rate_l = 0.018, mana = 340.0, mana_l = 34.0, mana_regen = 4.2,
		range = 525.0, ms = 330.0, armor = 22.0, armor_l = 3.0, mres = 30.0, regen = 2.5, r = 30.0, proj = 1200.0, wind = 0.22, delay = 0.0, delay_time = 1.0,
		abilities = {
			Q = { name = "Draining Rot", cd = 7.0, mana = 50, range = 950.0, w = 60.0, cast = 0.3, text = "Throw a clump of rot that poisons the first enemy it hits for 4 seconds. All the health it drains goes to your most wounded ally nearby, or to Leshy." },
			W = { name = "Spore Cloud", cd = 11.0, mana = 70, range = 800.0, w = 230.0, cast = 0.26, pick = true, text = "Put a cloud on one hero or troop, friend or enemy. It follows them for 6 seconds, healing allies inside it and poisoning enemies." },
			E = { name = "Grasping Roots", cd = 14.0, mana = 60, range = 850.0, w = 84.0, cast = 0.34, text = "Roots tear along the ground in a line and hold every enemy they reach for 1.25 seconds." },
			R = { name = "Fungal Bloom", cd = 90.0, mana = 120, range = 0.0, w = 650.0, cast = 0.46, text = "Mushrooms erupt all around Leshy for 6 seconds. They heal every ally among them, and poisoned enemies among them take extra damage." },
		},
	},
	kratt = {
		name = "Kratt", role = "Melee ambusher",
		hp = 690.0, hp_l = 102.0, dmg = 62.0, dmg_l = 4.8, rate = 0.66, rate_l = 0.022, mana = 290.0, mana_l = 26.0, mana_regen = 3.2,
		range = 225.0, ms = 342.0, armor = 29.0, armor_l = 3.5, mres = 28.0, regen = 3.0, r = 30.0, proj = 0.0, wind = 0.24, delay = 0.0, delay_time = 1.0,
		abilities = {
			Q = { name = "Scythe Sweep", cd = 7.0, mana = 45, range = 330.0, w = 330.0, cast = 0.3, text = "Sweep the scythe in a long arc, damaging every enemy it crosses. The outer end of the blade does full damage, closer in it does 60%." },
			W = { name = "On the Wind", cd = 16.0, mana = 60, range = 0.0, w = 420.0, cast = 0.12, text = "For 8 seconds Kratt is 30% faster, and invisible to enemies outside the dashed ring. Attacking or being attacked ends it. Once it ends he attacks 40% faster for 3 seconds." },
			E = { name = "Drawing Wind", cd = 13.0, mana = 60, range = 800.0, w = 120.0, cast = 0.38, text = "A gust blows back along a line and drags every enemy in it toward Kratt. They cannot act while they are dragged." },
			R = { name = "Whirlwind", cd = 85.0, mana = 100, range = 0.0, w = 480.0, cast = 0.25, text = "Come apart into a storm of flying tools for 2.25 seconds. It draws in everyone around, cuts them and interrupts their abilities. Nothing can target or hurt Kratt meanwhile." },
		},
	},
	condamne = {
		name = "Condamne", role = "Ranged mage, burns wide areas", shot = "ember",
		hp = 565.0, hp_l = 82.0, dmg = 50.0, dmg_l = 3.2, rate = 0.66, rate_l = 0.018, mana = 360.0, mana_l = 36.0, mana_regen = 4.6,
		range = 550.0, ms = 328.0, armor = 18.0, armor_l = 2.8, mres = 28.0, regen = 1.6, r = 28.0, proj = 1250.0, wind = 0.22, delay = 0.0, delay_time = 1.0,
		abilities = {
			Q = { name = "Firebrand", cd = 8.0, mana = 50, range = 900.0, w = 165.0, cast = 0.28, aim = "spot", text = "Hurl a burning bundle at a spot. It bursts where it lands and leaves the ground on fire for 3 seconds." },
			W = { name = "Melt Armor", cd = 11.0, mana = 60, range = 520.0, w = 520.0, cast = 0.3, aim = "cone", text = "A wide sheet of flame that melts away 25% of its victims' armor for 5 seconds, or 45% if they were already on fire. They take more damage from everyone." },
			E = { name = "Wall of Fire", cd = 15.0, mana = 65, range = 750.0, w = 560.0, cast = 0.3, aim = "wall", text = "Raise a wall of flame across your aim for 4 seconds. Enemies who touch it are set on fire and slowed by 40%." },
			R = { name = "The Pyre", cd = 90.0, mana = 120, range = 1050.0, w = 360.0, cast = 0.4, aim = "spot", text = "The ground glows, and a second later a huge pyre erupts for heavy damage and keeps burning for 4 seconds." },
		},
	},
	osman = {
		name = "Osman", role = "Ranged summoner, strongest in long fights", shot = "reed",
		hp = 600.0, hp_l = 90.0, dmg = 52.0, dmg_l = 4.0, rate = 0.66, rate_l = 0.022, mana = 320.0, mana_l = 30.0, mana_regen = 3.6,
		range = 575.0, ms = 330.0, armor = 21.0, armor_l = 3.0, mres = 26.0, regen = 1.8, r = 28.0, proj = 1700.0, wind = 0.22, delay = 0.0, delay_time = 1.0,
		abilities = {
			Q = { name = "Dead Men's Volley", cd = 8.0, mana = 50, range = 950.0, w = 36.0, cast = 0.4, aim = "volley", text = "Two dead archers rise beside Osman and all three shoot at once. Each arrow stops at the first enemy it hits. A second arrow does 40% to the same target." },
			W = { name = "War Drums", passive = true, cd = 0.0, mana = 0, range = 0.0, w = 0.0, cast = 0.0, text = "Osman grows stronger while he fights enemy heroes, up to 35% more attack damage and attack speed after 12 seconds. It fades over 4 seconds once he leaves the fight." },
			E = { name = "Raise Swordsman", cd = 13.0, mana = 65, range = 700.0, w = 115.0, cast = 0.3, aim = "spot", text = "A dead swordsman claws out of the ground, hurting and slowing enemies there by 30%. He fights for 10 seconds and goes for whoever Osman attacks." },
			R = { name = "Banner of the Dead", cd = 90.0, mana = 110, range = 600.0, w = 420.0, cast = 0.45, aim = "spot", text = "Plant a banner for 12 seconds. It slows enemies around it by 30% and raises a skeleton every 2 seconds to fight for it. Enemy heroes can attack the banner to break it." },
		},
	},
}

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

## The computer opponent. Difficulty changes reflexes and aim only; it gets no extra stats or offerings.
const BOT := {
	easy = { react = 0.5, dodge = 0.1, aim = 0.45, noise = 130.0, last = 0.35, abil = 0.35, aggr = 0.8 },
	normal = { react = 0.28, dodge = 0.35, aim = 0.8, noise = 65.0, last = 0.7, abil = 0.7, aggr = 1.0 },
	hard = { react = 0.14, dodge = 0.7, aim = 1.0, noise = 22.0, last = 0.97, abil = 1.0, aggr = 1.15 },
}
## What the computer buys for each hero, in this order, part by part. The shop suggests the same to you.
const BUILD := {
	jacques = ["dmg1", "boot1", "ls1", "crit", "boot2", "over", "boot6", "ramp", "finish", "cheat", "siege"],
	augustine = ["hp1", "boot1", "arm", "ls2", "weaken", "boot5", "over", "boot9", "cheat", "finish", "splash"],
	leshy = ["mana", "boot1", "ap1", "guard", "als", "boot4", "share", "huge", "boot8", "save", "reset", "burn"],
	kratt = ["dmg1", "boot1", "pen", "finish", "boot2", "over", "weaken", "boot6", "reset", "cheat"],
	condamne = ["mana", "boot1", "ap1", "burn", "boot4", "huge", "boot8", "save", "reset"],
	osman = ["dmg1", "boot1", "ls1", "ramp", "boot2", "over", "boot6", "crit", "save", "finish"],
}
