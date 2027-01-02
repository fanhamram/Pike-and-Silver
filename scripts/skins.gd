class_name Skins
## What each hero can wear. Outfits only change how a hero looks, never what they can do, and all of them are free.
##
## An outfit is a model of its own, res://models/<hero>_<id>.glb, made by sculpt/outfits/<hero>_<id>.py. It moves with the hero's own
## animations and is as tall as the hero, whatever it has on its head. "" stands for the usual look.
## Never change an id once it is out: accounts remember it.

const LIST := {
	jacques = [
		{ id = "royal", name = "King's Musketeer", about = "Louis XIII gives a company of guards muskets and blue cassocks. The year is 1622, and Jacques signs up." },
	],
	augustine = [
		{ id = "cuirassier", name = "Black Cuirassier", about = "Armor from neck to knee, black from the forge, for the last horsemen in Europe who still wear it. He left the horse at home." },
	],
	kratt = [
		{ id = "goat", name = "Yule Goat", about = "At midwinter the boys of Livonia go from door to door in a goat's mask and a fur turned inside out. This one knocked by itself." },
	],
	condamne = [
		{ id = "pendle", name = "Witch of Pendle", about = "Lancashire hanged ten of its witches in 1612. A hat, an owl and a grudge came over the Channel." },
	],
	leshy = [
		{ id = "winter", name = "Deep Winter", about = "The forest sleeps and the mushrooms are gone. Only the firs stay green, and he wears them." },
	],
	osman = [
		{ id = "sultan", name = "Osman the Young", about = "The sultan of his name was 17 when his own janissaries killed him in May 1622. This one came back dressed for it." },
	],
	swan = [
		{ id = "knight", name = "Swan Knight", about = "A knight in white armor came down the Rhine in a boat drawn by a swan. Nobody was allowed to ask him his name." },
	],
	greenman = [
		{ id = "may", name = "King of the May", about = "On the first of May whole villages went to the woods for flowers, hung them all on one man and danced around him." },
	],
	corvino = [
		{ id = "plague", name = "Plague Doctor", about = "The king's own doctor designed this coat in 1619, with a beak full of herbs against bad air. Corvino means raven." },
	],
	jacinto = [
		{ id = "cardinal", name = "Cardinal at War", about = "Richelieu got his red hat in 1622 and soon wore armor under the robes. Jacinto thinks that is the right way round." },
	],
	wolfe = [
		{ id = "redhood", name = "The Red Hood", about = "In this telling the huntsman and the wolf are the same man. He kept the hood, the basket and the nightcap." },
	],
}
const USUAL := "The usual look"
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
