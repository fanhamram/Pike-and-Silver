class_name Data
## Every number a designer would want to change. Nothing here draws or decides anything.

const RULES := {
	start_offerings = 500, passive_per_sec = 2.0, share_range = 1200.0,
	wave_every = 28.0, first_wave = 8.0, cannon_every = 3,
	camp_respawn = 85.0, camp_first = 35.0, camp_timer_shown = 60.0,
	recall_time = 10.0, recall_hit_stun = 1.0,
	slots = 6, bonus_slots_max = 4, ult_level = 4,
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
	tower2 = { name = "Second tower", at = 0.235, hp = 2100.0, dmg = 145.0, range = 700.0, rate = 1.0, r = 66.0, armor = 45.0, pay = 450, splash = 0.0 },
	guardian = { name = "Base guardian", at = -1.0, hp = 3000.0, dmg = 190.0, range = 720.0, rate = 0.9, r = 84.0, armor = 55.0, pay = 600, splash = 150.0 },
	circle = { name = "Summoning circle", at = 0.0, hp = 1500.0, dmg = 0.0, range = 0.0, rate = 0.0, r = 95.0, armor = 30.0, pay = 300, splash = 0.0 },
	throne = { name = "God's throne", at = 0.0, hp = 3400.0, dmg = 0.0, range = 0.0, rate = 0.0, r = 120.0, armor = 50.0, pay = 0, splash = 0.0 },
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
			Q = { name = "Firebrand", cd = 7.5, mana = 50, range = 900.0, w = 165.0, cast = 0.28, aim = "spot", text = "Hurl a burning bundle at a spot. It bursts where it lands and leaves the ground on fire for 3 seconds." },
			W = { name = "Melt Armor", cd = 11.0, mana = 60, range = 520.0, w = 520.0, cast = 0.3, aim = "cone", text = "A wide sheet of flame that melts away 25% of its victims' armor for 5 seconds, or 45% if they were already on fire. They take more damage from everyone." },
			E = { name = "Wall of Fire", cd = 15.0, mana = 65, range = 750.0, w = 560.0, cast = 0.3, aim = "wall", text = "Raise a wall of flame across your aim for 4 seconds. Enemies who touch it are set on fire and slowed by 40%." },
			R = { name = "The Pyre", cd = 90.0, mana = 120, range = 1050.0, w = 360.0, cast = 0.4, aim = "spot", text = "The ground glows, and a second later a huge pyre erupts for heavy damage and keeps burning for 4 seconds." },
		},
	},
}

## Spending in a category scales you in it: [offerings spent, bonus].
const SCALE := {
	steel = { label = "Steel", stat = "attack damage", mana = 0.0, steps = [[500, 0.06], [1500, 0.14], [3000, 0.26], [5000, 0.42]] },
	health = { label = "Health", stat = "maximum health", mana = 0.0, steps = [[500, 0.06], [1500, 0.13], [3000, 0.23], [5000, 0.36]] },
	magic = { label = "Magic", stat = "ability damage and healing", mana = 2.0, steps = [[500, 0.08], [1500, 0.18], [3000, 0.32], [5000, 0.52]] },
}
const CATEGORIES := ["steel", "health", "magic", "boots"]
const CAT_COLOR := { steel = Color("e8a24a"), health = Color("7cc46a"), magic = Color("a98bf0"), boots = Color("8fb7c9") }

## s holds the stats an item adds. See Game.STATS for what each one means.
const ITEMS := {
	dmg1 = { cat = "steel", cost = 500, name = "Attack Damage", text = "+12 attack damage", s = { dmg = 12 } },
	as1 = { cat = "steel", cost = 500, name = "Attack Speed", text = "+20% attack speed", s = { aspd = 0.2 } },
	ls1 = { cat = "steel", cost = 1250, name = "Attack Lifesteal", text = "Attacks heal for 14% of damage dealt", s = { ls = 0.14, dmg = 6 } },
	pen = { cat = "steel", cost = 1250, name = "Armor Piercing", text = "+15 attack damage, ignore 30% of armor", s = { dmg = 15, pen = 0.3 } },
	siege = { cat = "steel", cost = 1250, name = "Structure Damage", text = "+35% damage to towers and the base", s = { siege = 0.35, dmg = 8 } },
	crit = { cat = "steel", cost = 3000, name = "Critical Hits", text = "+30 attack damage, 25% chance to deal double", s = { dmg = 30, crit = 0.25 } },
	hp1 = { cat = "health", cost = 500, name = "Extra Health", text = "+160 health", s = { hp = 160 } },
	reg = { cat = "health", cost = 500, name = "Health Regeneration", text = "+5 health per second", s = { regen = 5 } },
	arm = { cat = "health", cost = 1250, name = "Attack Armor", text = "+150 health, +35 armor against attacks", s = { hp = 150, armor = 35 } },
	mr = { cat = "health", cost = 1250, name = "Magic Armor", text = "+150 health, +35 armor against magic", s = { hp = 150, mres = 35 } },
	hp2 = { cat = "health", cost = 3000, name = "Massive Health", text = "+700 health", s = { hp = 700 } },
	cheat = { cat = "health", cost = 3000, name = "Survive Death", text = "+250 health. A killing blow leaves you at 1 health and unhurtable for 1.5 seconds, once every 2 minutes", s = { hp = 250, cheat = 1 } },
	ap1 = { cat = "magic", cost = 500, name = "Ability Damage", text = "+12% ability damage and healing", s = { ap = 0.12 } },
	mana = { cat = "magic", cost = 500, name = "Extra Mana", text = "+200 mana, +2 mana per second", s = { mana = 200, mana_regen = 2 } },
	cd1 = { cat = "magic", cost = 500, name = "Shorter Cooldowns", text = "Abilities recharge 12% faster", s = { cdr = 0.12 } },
	als = { cat = "magic", cost = 1250, name = "Ability Lifesteal", text = "Abilities heal for 15% of damage dealt to heroes", s = { als = 0.15, ap = 0.06 } },
	aslow = { cat = "magic", cost = 1250, name = "Slowing Abilities", text = "Abilities slow heroes by 30% for 1.2 seconds", s = { aslow = 0.3, ap = 0.08 } },
	ap2 = { cat = "magic", cost = 3000, name = "Huge Ability Damage", text = "+40% ability damage and healing", s = { ap = 0.4 } },
	ref = { cat = "magic", cost = 3000, name = "Skillshot Recharge", text = "Landing a skillshot returns another 25% of its cooldown", s = { ref = 0.25, ap = 0.15 } },
	boot1 = { cat = "boots", cost = 500, name = "Move Speed", text = "+40 move speed", s = { ms = 40 } },
	boot2 = { cat = "boots", cost = 1000, name = "Move and Attack Speed", text = "+45 move speed, +15% attack speed", s = { ms = 45, aspd = 0.15 } },
	boot3 = { cat = "boots", cost = 1000, name = "Move Speed, Fast Recall", text = "+55 move speed, recall takes 6 seconds", s = { ms = 55, recall = 4 } },
}

## The computer opponent. Difficulty changes reflexes and aim only; it gets no extra stats or offerings.
const BOT := {
	easy = { react = 0.5, dodge = 0.1, aim = 0.45, noise = 130.0, last = 0.35, abil = 0.35, aggr = 0.8 },
	normal = { react = 0.28, dodge = 0.35, aim = 0.8, noise = 65.0, last = 0.7, abil = 0.7, aggr = 1.0 },
	hard = { react = 0.14, dodge = 0.7, aim = 1.0, noise = 22.0, last = 0.97, abil = 1.0, aggr = 1.15 },
}
const BUILD := {
	jacques = ["dmg1", "boot1", "as1", "ls1", "pen", "crit", "hp1", "siege"],
	augustine = ["hp1", "boot1", "dmg1", "arm", "ls1", "hp2", "pen", "crit"],
	leshy = ["mana", "boot1", "ap1", "cd1", "hp1", "als", "ap2", "ref"],
	kratt = ["dmg1", "boot1", "hp1", "pen", "ls1", "cd1", "arm", "crit"],
	condamne = ["ap1", "boot1", "mana", "cd1", "aslow", "ap2", "hp1", "ref"],
}
