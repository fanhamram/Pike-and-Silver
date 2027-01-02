class_name Skins
## What each hero can wear. Outfits only change how a hero looks, never what they can do, and all of them are free.
##
## An outfit is a model of its own, res://models/<hero>_<id>.glb, made by sculpt/outfits/<hero>_<id>.py. It moves with the hero's own
## animations and is as tall as the hero, whatever it has on its head. "" stands for the usual look.
## Never change an id once it is out: accounts remember it.

const LIST := {
	jacques = [
		{ id = "royal", name = "King's Musketeer", about = "Louis XIII gives a company of guards muskets and blue cassocks. The year is 1622, and Jacques signs up." },
		{ id = "woods", name = "Runner of the Woods", about = "A few French boys left the forts of Canada to live with the Wendat. Jacques stayed one winter and kept the snowshoes." },
	],
	augustine = [
		{ id = "cuirassier", name = "Black Cuirassier", about = "Armor from neck to knee, black from the forge, for the last horsemen in Europe who still wear it. He left the horse at home." },
		{ id = "fool", name = "Fastnacht Fool", about = "In the last days before Lent, a man behind a wooden mask may tell everybody the truth. The bells are to warn them." },
	],
	kratt = [
		{ id = "goat", name = "Yule Goat", about = "At midwinter the boys of Livonia go from door to door in a goat's mask and a fur turned inside out. This one knocked by itself." },
		{ id = "silver", name = "Stolen Silver", about = "Cups, candlesticks and the sun from the altar. His master told him to fetch it all, and could not stop." },
	],
	condamne = [
		{ id = "pendle", name = "Witch of Pendle", about = "Lancashire hanged ten of its witches in 1612. A hat, an owl and a grudge came over the Channel." },
		{ id = "demon", name = "Demon of Fire", about = "Louis XIII danced as a demon of fire at his own court in 1617. Somebody left the costume in a trunk." },
	],
	leshy = [
		{ id = "winter", name = "Deep Winter", about = "The forest sleeps and the mushrooms are gone. Only the firs stay green, and he wears them." },
		{ id = "drowned", name = "The Drowned Forest", about = "They dammed the stream for a mill, and the wood below it drowned. He keeps the souls of swimmers under pot lids." },
	],
	osman = [
		{ id = "sultan", name = "Osman the Young", about = "The sultan of his name was 17 when his own janissaries killed him in May 1622. This one came back dressed for it." },
		{ id = "deli", name = "Border Madman", about = "Deli means madman. They rode ahead of the army in leopard skins and eagle wings, to scare the enemy from far away." },
	],
	swan = [
		{ id = "knight", name = "Swan Knight", about = "A knight in white armor came down the Rhine in a boat drawn by a swan. Nobody was allowed to ask him his name." },
		{ id = "hetman", name = "One-Eyed Hetman", about = "Jan Zizka lost one eye, then the other, and never a battle. Farmers with flails and wagons beat knights under him." },
	],
	greenman = [
		{ id = "may", name = "King of the May", about = "On the first of May whole villages went to the woods for flowers, hung them all on one man and danced around him." },
		{ id = "barley", name = "John Barleycorn", about = "Three men swore that he must die. They mowed him, ground him between two stones and drank him, and he got up again." },
	],
	corvino = [
		{ id = "plague", name = "Plague Doctor", about = "The king's own doctor designed this coat in 1619, with a beak full of herbs against bad air. Corvino means raven." },
		{ id = "colors", name = "Colors of the Guard", about = "Full dress of the pope's own guard: crimson, gold, orange and violet, and a feather for each of them." },
	],
	jacinto = [
		{ id = "cardinal", name = "Cardinal at War", about = "Richelieu got his red hat in 1622 and soon wore armor under the robes. Jacinto thinks that is the right way round." },
		{ id = "ironside", name = "Ironside", about = "A lobster-tailed helmet, a coat of buff leather, and a small Bible inside it. Cromwell's men sang on the way to battle." },
	],
	ruthven = [
		{ id = "corsair", name = "Captain Ward's Silks", about = "Jack Ward of Kent deserted the navy, turned Turk and grew rich as a pirate in Tunis. He died in 1622, and Ruthven got his tailor." },
		{ id = "shroud", name = "Winding Sheet", about = "The English tie their dead in a sheet, with a knot on top and rosemary inside. Ruthven only undid the lower knot." },
	],
	wolfe = [
		{ id = "redhood", name = "The Red Hood", about = "In this telling the huntsman and the wolf are the same man. He kept the hood, the basket and the nightcap." },
		{ id = "hound", name = "Hound of God", about = "Old Thiess told his judges in Livonia that werewolves go down to hell and bring back the grain that witches stole." },
	],
	golem = [
		{ id = "vertumnus", name = "Vertumnus", about = "Arcimboldo painted the emperor Rudolf as the god of the seasons, out of fruit and vegetables. Prague has not forgotten." },
		{ id = "stove", name = "Tiled Stove", about = "Clay and fire also make a good stove. The washing dries on his back and the cat will not be moved." },
	],
	kalthoff = [
		{ id = "court", name = "Court Gunmaker", about = "How he goes to see a king: satin, lace and ostrich plumes. Nobody has dared to mention the apron." },
		{ id = "jack", name = "Jack of the Clock", about = "The painted man who strikes the hour on the tower climbed down one night. Somebody has to keep winding him up." },
	],
}
const USUAL := "The usual look"
const GEAR := { golem = "golem_boulder", kalthoff = "kalthoff_turret" }   ## what a hero throws or builds that has a model for some outfits, res://models/<thing>_<id>.glb
const OFTEN := 0.5            ## how often a computer player dresses up

static func of(hero: String) -> Array:
	return LIST.get(owner(hero), [])

## Whose clothes these are: what a hero turns into wears what the hero wears, in a model of its own, res://models/werewolf_<id>.glb.
static func owner(shape: String) -> String:
	return Data.FORMS[shape].who if Data.FORMS.has(shape) else shape

## The same outfit, or "" when this hero has none by that name: an old account or a friend's newer game may know others.
static func ok(hero: String, skin: String) -> String:
	for s in of(hero):
		if s.id == skin:
			return skin
	return ""

static func named(hero: String, skin: String) -> String:
	for s in of(hero):
		if s.id == skin:
			return s.name
	return USUAL

## What you chose for this hero.
static func worn(hero: String) -> String:
	return ok(hero, Accounts.skin(owner(hero)))

static func wear(hero: String, skin: String) -> void:
	Accounts.wear(owner(hero), ok(hero, skin))

## What a computer player puts on.
static func drawn(hero: String) -> String:
	return of(hero).pick_random().id if of(hero) and randf() < OFTEN else ""

## The model of an outfit, or "" when there is none.
static func file(hero: String, skin: String) -> String:
	var f := "res://models/%s_%s.glb" % [hero, skin]
	return f if ok(hero, skin) and ResourceLoader.exists(f) else ""

## The model of what goes with an outfit, or "" when it is the usual one.
static func gear(hero: String, skin: String) -> String:
	var f := "res://models/%s_%s.glb" % [GEAR.get(hero, ""), skin]
	return f if GEAR.has(hero) and ok(hero, skin) and ResourceLoader.exists(f) else ""
