class_name Unit
extends RefCounted
## One thing on the battlefield: a hero, troop, neutral creature or structure.

var id := 0
var kind := ""            ## hero, troop, neutral, struct
var sub := ""             ## which one: jacques, pike, stump, tower1...
var team := 0             ## 0 The Pantheon, 1 The Balance, 2 neutral
var name := ""
var pos := Vector2.ZERO
var prev := Vector2.ZERO  ## where it was last tick, so drawing can blend between ticks
var vel := Vector2.ZERO
var face := 0.0
var turning := false      ## a hero about to walk who has to turn round first
var r := 20.0
var hp := 1.0
var max_hp := 1.0
var dmg := 0.0
var attack_range := 0.0
var rate := 1.0
var ms := 0.0
var armor := 0.0
var mres := 0.0
var proj := 0.0
var splash := 0.0
var payout := 0
var maker: Unit = null    ## the dead, the banner and the turrets: the hero who made them
var under: Unit = null    ## the dead: the banner they fight for, when there is one
var life := 0.0           ## the dead, the banner and the turrets: seconds until they come apart
var shove := {}           ## a blow is throwing it: v, t, dur. The Golem's throw goes through the air, and has to, lands, by, dmg and cast as well
var rise := 0.0           ## seconds until it has climbed out of the ground
var dead := false
var target: Unit = null
var atk_cd := 0.0
var wind := 0.0
var aggro := -9.0
var heat := 0.0           ## towers: shots in a row at one hero, or how far the beam has grown, from 0 to 1
var beam := false         ## burns its target without a break instead of shooting
var burning := false      ## the beam is on its target now
var beat := 0.0
var grudge: Unit = null   ## towers: the hero it turned on for hurting one of its own
var lane := -1
var step_at := 0          ## next point of the lane to walk to
var off := 0.0            ## place in the marching line
var camp := -1
var home := Vector2.ZERO
var going_home := false
# conditions, in seconds left
var stun := 0.0
var root := 0.0
var slow := 0.0
var slow_t := 0.0
var hurt := 0.0
var revealed := 0.0
var brush := -1           ## which patch of brush it stands in
var stirred := 0.0        ## an attack or ability from the brush gives it away for this long
var immune := 0.0
var trespass := 0.0       ## how long it has been on the terrace of the other side, whose spring strikes it after a moment
var rally := 0.0
var rally_by := 0.0       ## how much faster that makes it
var poisons: Array[Dictionary] = []  ## what is poisoning it: src, key, dps, t, drains, cast
var poison_beat := 0.0
var fire := {}            ## the flame on it: src, dps, t, beat, cast
var melt_hot := false     ## it was on fire when its armor melted, so more of it went
var melt := 0.0           ## the share of its armor that has melted away, while melt_t runs
var melt_t := 0.0
var shred := 0.0          ## the share of its armor that Condamne's innate passive has softened, while shred_t runs
var shred_t := 0.0
var robbed := 0.0         ## the share of its attack damage that robbed_by, a Kratt, holds while robbed_t runs
var robbed_t := 0.0
var robbed_by: Unit = null
var exposed_to: Unit = null  ## the Jacques who can shoot it in the head at once, from afar, while exposed_t runs
var exposed_t := 0.0
var blind_t := 0.0        ## it sees only what is right beside it, and nothing its own side tells it, for this long
var smoke := {}           ## the enemy smoke it stands in, its pos and r, while smoke_t runs: it cannot see out of it
var smoke_t := 0.0
var root_most := 1.0      ## how long it was held for
var root_look := "snare"  ## what holds it while root runs: a snare or roots
var lost := 0.0           ## it has lost its bearings: it staggers about and can do nothing else
var lost_most := 1.0      ## how long it lost them for
var veer := 0.0           ## which way it is staggering
var carried: Unit = null
var carry_slot := 0
var held: Unit = null     ## the Golem who has it in his hand
var hidden := [false, false]  ## out of sight of each team
var smite := 2.0
var scaled := false       ## a trooper with the strength of the great serpent in it

# heroes only
var bot := ""             ## how well the computer plays it, or "" for a person. Everything from here on is only told about heroes: see `feed.gd`
var player := ""          ## the name of the person who plays it, in a match with others
var skin := ""            ## what it wears, see Skins. Only to look at
var offerings := 0.0
var earned := 0.0
var level := 1
var ranks := { Q = 0, W = 0, E = 0, R = 0 }  ## how far each ability is learned, 0 for not at all
var items: Array[String] = []
var boots := ""
var bonus_slots := 0
var s := {}               ## stats added by items
var grown := 0.0          ## health gained for good by Trophy Belt
var shield := 0.0         ## soaks up damage before health does
var shield_t := 0.0
var follow_t := 0.0       ## how long the next attack is still boosted by an ability
var run := 0.0            ## extra move speed from boots while run_t lasts
var run_t := 0.0
var walk_t := 0.0         ## how long it has walked since its last attack, for Cavalry Spurs
var trampled := {}        ## unit id -> when Juggernaut Greaves may hurt it again
var ramp := 0             ## attacks landed in a row on heroes, for Frenzy Drum
var ramp_t := 0.0
var weak := 0.0           ## how much less damage it deals while weak_t runs
var weak_t := 0.0
var burn := {}            ## what its burn does: src, n a beat, t, beat
var soak_cd := 0.0
var save_cd := 0.0
var spent := { steel = 0, health = 0, magic = 0 }
var mute := 0.0           ## silenced: a hero can use no ability, but keeps its passives, attacks and whatever it had already started
var mute_most := 1.0      ## how long it was silenced for
var march := 0.0          ## seconds left of a Battle March: it attacks faster by march_by, and each attack does march_hit more
var march_by := 0.0
var march_hit := 0.0
var reel := 0.0           ## seconds left of a Quick Reel, which fades from reel_by more speed to none. Nothing slows it meanwhile
var reel_by := 0.0
var acted := -99.0        ## when it last used an ability, for Jacinto's innate passive
var left := false         ## Jacinto: whether his next attack comes from the left hand
var cd := { Q = 0.0, W = 0.0, E = 0.0, R = 0.0 }
var cd_max := { Q = 1.0, W = 1.0, E = 1.0, R = 1.0 }
var mana := 0.0
var max_mana := 1.0
var mana_regen := 0.0
var regen := 0.0
var power := 1.0
var owed := 0.0           ## damage Augustine has delayed
var owed_rate := 0.0
var owed_to: Unit = null
var order := ""           ## "", move, attack, amove
var path := PackedVector2Array()
var path_i := 0
var goal := Vector2.ZERO
var chase := PackedVector2Array()
var chase_i := 0
var chase_t := 0.0
var recall := 0.0
var recall_max := 1.0
var cast := {}            ## the ability being wound up
var dash := {}
var spin := {}
var sweep := {}           ## Kratt's scythe on its way round
var veil := 0.0           ## seconds left of Kratt on the wind
var hid := 0.0            ## how far he has faded by now: seen as ever until it reaches 1
var haste_by := 0.0       ## how much faster that is
var haste := 0.0          ## seconds left of attacking faster, once the veil is gone
var whirl := {}           ## Kratt's storm: nothing touches him while it turns
var brace := {}           ## Swan behind his planted shield: t, dur, dir, block
var vine := {}            ## the Green Man's vines on a victim: on, t, beat, dps, cast
var quick := 0.0          ## seconds left of him being quick after leaving brush
var lurked := false       ## he stood in brush a moment ago
var waking := {}          ## fallen, and about to stand up again: by, t
var lent := 0.0           ## armor Swan lends this hero while lent_t runs
var lent_t := 0.0
var lent_by: Unit = null
var drag := {}            ## a wind is pulling it: by, left
var grip := {}            ## the Golem with someone in his hand: on, t, dur
var pound := {}           ## the Golem beating the ground: t until the next blow, left, r, dmg, cast
var tangled := 0.0        ## seconds left under Wolfe's net
var form := ""            ## what a hero has turned into, one of Data.FORMS, or "" in their own shape
var form_t := 0.0         ## seconds left of that
var form_dur := 1.0
var spare := { Q = 0.0, W = 0.0, E = 0.0 }      ## the recharge of the abilities of the shape they are not in
var spare_max := { Q = 1.0, W = 1.0, E = 1.0 }
var fervor := 0.0         ## Osman's growing strength, from 0 to 1
var fray := 0.0           ## seconds until it starts to fade
var cheat_cd := 0.0
var combat := 0.0
var loot := 0.0           ## Kratt: the attack damage he has stolen and still holds
var crowd := 0            ## Augustine: how many enemy heroes stand near him, as far as his side can see
var doomed := {}          ## Osman after a killing blow, fighting on: t, dur, by
var second := {}          ## Corvino: the other barrel, about to go off: at, t, dmg, crit
var mark: Unit = null     ## Kalthoff: whoever he attacked last, whom he goes on shooting at while he walks
var mark_t := 0.0         ## how much longer he remembers them once they are out of reach
var aims := false         ## he is walking with his gun trained on them
var burst := {}           ## Kalthoff's Rapid Fire: at, left, t, dmg, cast
var wound := 0.0          ## seconds left of his springs, and his turrets', being wound too tight
var tally := 0            ## Jacques: attacks since his last headshot
var respawn := 0.0
var last_hero: Unit = null
var last_hero_t := -99.0
var fought_by := {}       ## enemy hero id -> when it last hurt, poisoned, slowed or held this hero
var helped_by := {}       ## ally hero id -> when it last healed or boosted this hero
var kills := 0
var deaths := 0
var assists := 0
var denies := 0
var landed := 0
var thrown := 0
var healed := 0.0         ## health given to allies and to itself by its abilities
var boon := ""            ## the ship of Isis's gift to this hero, one of `GIFTS`, while boon_t runs
var boon_t := 0.0
var urn := false          ## the golden urn is in this hero's hands
var blest := { steel = 0, health = 0, magic = 0 }  ## the blessings it has left on this hero for good
var crossed := 0.0        ## seconds until the standing stones carry this hero again
# the computer player's notes
var think := 0.0
var flee := false
var plan_t := 0.0
var post := 0             ## the lane it looks after
var seen_foe := {}
var ward_id := 0          ## the ally a support walks with

## What it looks and sounds like now: a hero who has turned into something else is that.
func shape() -> String:
	return form if form else sub

## Points for abilities it has not spent yet: it gets one with each level.
func points() -> int:
	return level - ranks.Q - ranks.W - ranks.E - ranks.R

## Learns everything at once, whatever its level. For tests and pictures.
func know(rank: int) -> void:
	for k in ranks:
		ranks[k] = clampi(rank, 1, Data.most_rank(k))

func forget() -> void:  # drop links to other units so they can be freed
	target = null
	maker = null
	under = null
	grudge = null
	exposed_to = null
	robbed_by = null
	carried = null
	held = null
	grip = {}
	pound = {}
	owed_to = null
	lent_by = null
	doomed = {}
	poisons.clear()
	fire = {}
	burn = {}
	drag = {}
	shove = {}
	smoke = {}
	second = {}
	mark = null
	burst = {}
	vine = {}
	waking = {}
	last_hero = null
