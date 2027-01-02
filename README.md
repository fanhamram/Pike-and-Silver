# Pike and Silver

A 1622 pike-and-shot MOBA prototype in Godot 4.8. Thirteen heroes, four lanes, six a side, alone against the computer or with friends over the network.

## Open it

1. Get [Godot 4.8](https://godotengine.org/download) (the standard version, not .NET).
2. Clone this repository, then in Godot choose Import and pick `project.godot`.
3. Press F5 to play.

## Play

Pick a hero, then a lane: click it on the map or in the list, or press 1 to 4, and Enter starts the match. With six a side there are always two heroes in each middle lane to begin with, so in an outer lane you go alone.
Somebody on the other side always meets you. Your lane is gold on the minimap until you leave the base. You are free to go anywhere after that.

Killing a hero pays half the bounty to whoever lands the final blow. The other half is shared evenly by everyone who took part in the last 10 seconds,
the killer included: those who hurt, slowed or held the victim, and those who healed or boosted someone who did.

Break the first tower, the second tower (which opens an item slot) and the base guardian in a lane. That opens the lane's
gate, so you can enter the base and destroy its summoning circle. Once all four circles are gone, destroy the throne.

You arrive on the terrace in the corner of your base, behind a low wall with one way out toward the throne. Anywhere on it you heal fast and can shop. Your shop stands there too: click it, or press P.

Two more shops stand in the jungle, and a click on one takes you there and opens it.

Keep off the enemy's terrace. It turns red as you come near, and the spring on it burns every enemy who stands on it: after half a second it takes 15% of their full health four times a second, whatever armor they have, so nobody lasts longer than about two seconds. The numbers are `GUARD` in `scripts/data.gd`.

Items build into each other in three steps: parts for 500, upgrades for 1250 and the strongest for 3000, parts included. An upgrade keeps all its parts gave,
takes their price off its own, and frees their slots. Boots are built the same way, from ordinary parts and upgrades, and count toward steel, health or magic. You start with four item slots and one for boots, and each second tower your side destroys opens another, up to eight.
In the shop, click an item to see what it is made from and builds into, and double-click to buy it with any parts you lack.

**The kill feed.** The top right corner lists who killed whom, with the faces of those who helped, and what a side takes: towers, the serpent, the golden urn, the gift of the ship. You are blue, your side is white and the enemy is red. A line with a gold frame is one you had a part in.
What to destroy next in your lane stands over the minimap.

**Abilities.** You start with one point, and every level up to 20 gives another. A point teaches an ability or raises it a rank, passives too, and nothing works before it is learned.
Every ability has five ranks. Q, W and E can never go past half your level, rounded up. R goes up at levels 6, 9, 12, 15 and 18. Points can be saved, and spent while dead. This is League of Legends' system, with two more ranks for the ultimate and two more levels to pay for them.

**Innate passives.** Besides those four, every hero has a passive that works from the start, takes no points and cannot be upgraded. It is in the round box left of Q.

**Outfits.** Open the wardrobe from the first screen to dress a hero in something else. Drag the hero to turn them, and click to see their moves. Outfits are free, they change nothing but the look, and your account remembers what you chose. Computer players sometimes dress up too.

**Accounts.** Make one from the corner of the first screen and it keeps your experience, your rank, how well you know each hero, your last 40 matches, the feats you have earned with their titles, and your settings.
It also gives you three orders at a time: small goals such as winning as a certain hero, which pay experience and are replaced when done.
Accounts are files on your own computer (`user://accounts`), one each, with no password and nothing sent anywhere. Several people can have one on the same computer. Without one you play as a guest, and an account made before you close the game takes over what you did.
Matches count once they have been played to the end, unless the testing tools in the menu were used. To take an account to another computer, copy its `.json` file (Accounts, Show the files).

| Key | What it does |
| --- | --- |
| Click | move, or attack what you clicked |
| Q, W, E, R | show where the ability lands, then left-click casts it. Right-click or Escape cancels |
| | Augustine's spin (Q) and rallying cry (R), Leshy's bloom (R), Kratt's wind walk (W) and storm (R), the Green Man's slam (E), Wolfe's change (R), the werewolf's howl (E) and Golem's pounding (R) fire straight away |
| | The Green Man's ultimate (R) goes off by itself when he or an ally near him falls |
| W again, as Swan | takes the planted shield up before its time is over |
| W again, as Golem | throws whoever he is holding where you click. He holds them for 5 seconds, and then lets go |
| R again, as the werewolf | turns back into Wolfe before the time is over |
| Ctrl or Shift + Q, W, E, R | spend a point on that ability, or click the + above it. Use Shift in a browser, where Ctrl+W closes the tab |
| A | walk toward the cursor and attack anything on the way. A left click right after it does the same where you click |
| G | call your side to the cursor, or to that spot on the minimap. Up to three computer players who are near and fit enough come: to attack the enemy hero there, take the tower, hold your own tower, fight the serpent, fetch the golden urn, or just be there |
| S | stop |
| D | put the golden urn down |
| B | recall to base |
| P | shop, on the terrace in your base or at either jungle shop. A click on a shop takes you there |
| Y | lock or free the camera |
| Space | centre the camera on your hero |
| Arrow keys, screen edges, mouse wheel | move and zoom a free camera |
| M | sound on or off |

## Play with friends

Everyone needs the same version of the game, on a computer: the browser version cannot host or join.

1. One player clicks **Play with friends**, types a name and clicks **Host**. The screen shows the address to give to the others.
2. The others click **Play with friends**, type that address and click **Join**.
3. Everyone picks a side, a hero and a lane, and the host starts the match. The computer plays in every place that is left, up to 12 players in all.

Friends in the same house use the first address. For friends outside it, the host's router has to let them in: the game asks it to (UPnP), and if it agrees a second address appears. If it does not, forward UDP port 16220 to the host's computer in the router's settings and give out your public address.
Some internet providers share one public address between many homes, and then nobody outside can join. A private network such as Tailscale or ZeroTier, where everyone gets an address as if in the same house, works round that.

The match runs on the host's computer, so it ends if the host leaves, and nobody can pause it. If anyone else leaves, the computer plays their hero until they come back. Somebody who joins late takes over a computer player.

## Change it

| Want to change | Look in |
| --- | --- |
| Any number: heroes, abilities, items, towers, troops, offerings | `scripts/data.gd` |
| How many item slots there are | `slots` and `bonus_slots_max` in `scripts/data.gd` |
| What builds into what | `from` in `ITEMS` in `scripts/data.gd`. The shop's tiles, paths and descriptions follow from it |
| What an item looks like | `sculpt/icons/<id>.glsl`, one small file for each. See "The items' pictures" below |
| What an ability looks like in the bar and on the hero screen | `sculpt/icons/abilities/<hero>_<key>.glsl`, one small file for each. See "The abilities' pictures" below |
| Whether abilities have painted pictures or the older white line drawings | `PAINTED` in `scripts/ability_icon.gd` |
| What the computer buys, and the shop suggests | `BUILD` in `scripts/data.gd` |
| The lanes, gates, camps, shops and trees | `scripts/map.gd` |
| The corner of each base where its heroes arrive, heal and shop | `TERRACE`, `HOME`, `MARKET` and what follows in `scripts/map.gd`. `BASE_R` is how far out the wall of the whole base runs, and `CUT` how deep into it the lanes lead. How fast heroes heal there is in `_tick_hero` in `scripts/game.gd` |
| The footpaths through the forest, and the glades outside the outer lanes | `TRAILS` and `GLADES` in `scripts/map.gd`; each also leads through the mirrored spot |
| Where the brush grows | `BRUSH_LANE` and `BRUSH_WILD` in `scripts/map.gd`; each strip also grows at the mirrored spot. `SHOP_RING` is how far from a jungle shop the ring of brush around it stands, and `RING_PARTS` how many separate hiding places it is |
| How long attacking from brush gives you away | `brush_stir` in `scripts/data.gd` |
| How see-through brush is with someone you can see inside | `shaders/scenery.gdshaderinc`, the parts marked `BRUSH` |
| What a match is worth, the ranks, and what it takes to master a hero | `XP`, `SKILL`, `RANKS`, `need` and `MASTERY` in `scripts/accounts.gd` |
| The feats and their titles | `scripts/feats.gd`. Saved accounts hold their ids, so add to them but never rename one |
| The orders | `scripts/orders.gd` |
| The outfits a hero can wear, and how often computer players wear one | `scripts/skins.gd`. Saved accounts hold their ids too |
| The wardrobe | `scripts/wardrobe.gd` |
| The profile screen, and what you see of an account elsewhere | `scripts/profile.gd` |
| The rules of a match | `scripts/game.gd` |
| When points come, how many ranks there are, and the levels of the ultimate | `levels`, `ranks` and `ult_levels` in `scripts/data.gd` |
| A hero's innate passive | `innate` in `HEROES` in `scripts/data.gd`, and `innate_levels` for the levels at which some of them grow |
| The order the computer learns abilities in, which is also the + that stands out for you | `LEARN` in `scripts/data.gd` |
| Who is on each side for the hero you pick | `line_up` in `scripts/game.gd` |
| Who starts in which lane, and who moves when you choose another | `posts` in `scripts/game.gd` |
| The lane screen | `scripts/lane_select.gd` |
| How a hero's face is framed at the bottom of the screen | `FACE` for everyone and `FACES` for one hero, in `scripts/hud.gd`. It follows the model's `Head` bone, so a new hero with one often needs nothing |
| How long everyone keeps to the lane they start in | `lane_time` in `scripts/data.gd` |
| Calling for help with G | `scripts/calls.gd` |
| How the computer plays | `scripts/bots.gd` for what it does, `scripts/wits.gd` for how it judges a fight, picks a target and shares out the lanes, `MIND` in `scripts/data.gd` for when it gives ground, attacks and shops |
| What Leshy's spores, roots and mushrooms look like | `scripts/growths.gd` |
| What Kratt's wind, scythe sweep and storm look like | `scripts/winds.gd`, `shaders/storm.gdshader` |
| What Condamne's fire looks like | `scripts/flames.gd`, `shaders/flame.gdshader` for the flames, `shaders/scorch.gdshader` for burning ground |
| What Swan's shield, armor links and wagons look like | `scripts/bulwark.gd` |
| How wide his planted shield covers, and how many wagons make the fort | `SWAN` in `scripts/data.gd` |
| What Jacinto's bullets, his voice and the Interdict look like | `scripts/edicts.gd` |
| How long Jacinto weakens, how fast his voice carries, and what mana hurts as it burns | `JACINTO` in `scripts/data.gd` |
| What the Green Man's brambles, vines, slam and revival look like | `scripts/thickets.gd`. Its models come from `sculpt/greenman_growths.py` |
| How long his brambles stand, how his vines pull and drain, and how long the fallen lie before he brings them back | `GREENMAN` in `scripts/data.gd` |
| What Wolfe's shot, net, claws, change, bite and howl look like | `scripts/hunt.gd` |
| How far his recoil and his arm throw, how long the net flies and the leap takes, and how far his shot scatters | `WOLFE` in `scripts/data.gd` |
| What the Golem's boulder, his grip, his landing and the cracks in the ground look like | `scripts/tremors.gd` |
| How long he holds somebody and how much slower he walks with them, how far apart his blows are, and how long they daze | `GOLEM` in `scripts/data.gd` |
| How much a hero grows with each level | `grows`, `stout` and `heavy` in the Golem's `innate` in `scripts/data.gd` |
| What Ruthven's thrust, his guard, the glove, the duel and the exchange of health look like | `scripts/crimson.gd`, `shaders/veil.gdshader` for the mist and the strands |
| How fast he lunges, how much of its recharge a hit gives back, how far round his guard covers, and how far apart two can go before their duel is off | `RUTHVEN` in `scripts/data.gd` |
| How much of a health bar he can trade | `trade` in his R in `scripts/data.gd` |
| What a hero who changes shape is while it lasts | `FORMS` in `scripts/data.gd` |
| What Osman's dead and his growing strength look like | `scripts/risen.gd` |
| What Corvino's musket, smoke, flash and blessed ball look like | `scripts/powder.gd`, `shaders/powder.gdshader` |
| What Kalthoff's gun, turrets, powder keg and Overwound look like | `scripts/clockwork.gd`, with the brushes of `scripts/powder.gd` |
| How long his turrets stand, how far the keg throws people, and how much faster everything he winds too tight shoots | `KALTHOFF` and `TURRET` in `scripts/data.gd` |
| What a blinded player still sees, and someone in an enemy's smoke | `_murk` in `scripts/overlay.gd` and `shaders/blind.gdshader`, and `shut` in `scripts/minimap.gd` for the map |
| How near a blinded hero still sees, how far his shots bounce, and how much harder the blessed ball hits each time | `CORVINO` in `scripts/data.gd` |
| How long Osman's dead and his banner last, and how fast his strength grows and fades | `OSMAN`, `DEAD` and `BANNER` in `scripts/data.gd` |
| How long things burn, and how much armor melts | `CONDAMNE` in `scripts/data.gd` |
| How long Kratt takes to fade, how near he is seen after that, and how far he drags and pulls | `KRATT` in `scripts/data.gd` |
| Hero and troop models | drop `.glb` files in `models/`, see `models/README.md` |
| Where trees, rocks and ruins stand, and their sizes | `scripts/scenery.gd` |
| The ground's look: how rocky, how sandy | `shaders/ground.gdshader` |
| The river: its course, its width | `BENDS` and `RIVER_HALF` in `scripts/scenery.gd`, and the same numbers in `shaders/land.gdshaderinc` |
| The water's colours, foam and speed | `shaders/water.gdshader` |
| How long the day and the night last, and how far everyone sees in the dark | `day`, `night`, `dusk`, `night_hero` and `night_troop` in `scripts/data.gd` |
| How long before a wave the summoning circles light up, and how long their light stays | `GATHER` and `SURGE` in `scripts/bases.gd` |
| The colours of dusk and moonlight | `GLOW` and `MOON` in `scripts/hours.gd` |
| When the ship of Isis comes, how fast it sails, and what it gives | `SHIP` and `GIFTS` in `scripts/data.gd`. Its rules are in `scripts/wilds.gd` and its looks in `scripts/wonders.gd` |
| How long the standing stones take to carry a hero across the map, and how long they rest | `RING` in `scripts/data.gd`. Where they stand is `RING_AT` and `RING_STONES` in `scripts/map.gd` |
| How long brush burns and when it has grown back | `WILDFIRE` in `scripts/data.gd` |
| How often it storms, for how long, how often lightning strikes brush and how fast the river runs in the rain | `STORM` in `scripts/data.gd` |
| When the golden urn comes down, what it pays, its blessings and how it is knocked loose | `URN` in `scripts/data.gd`. Its rules are in `scripts/urn.gd`, and where the altars stand is `ALTAR` in `scripts/map.gd` |
| When the great serpent comes, how strong it is, what it does and what it is worth | `SERPENT` in `scripts/data.gd`. Its rules are in `scripts/serpent.gd`, its water and venom in `scripts/brine.gd` |
| When the computer players leave their lane for any of these | `scripts/errands.gd` |
| The wind and the cloud shadows | `shaders/land.gdshaderinc` |
| Where abilities land, range circles, the rings under heroes | `shaders/marks.gdshader` for the look, `scripts/marks.gd` for the shapes, `_aim` in `scripts/main.gd` for which ability gets which |
| The colours that tell whose ability it is | `scripts/marks.gd`: markers on the ground are `YOURS` (blue) for the player's own, `OURS` (white) for a teammate's and `THEIRS` (red) for an enemy's. `scripts/sides.gd` also turns every effect of the enemy's red, and leaves your side's in the hero's colours |
| Petals and dust in the air | `shaders/motes.gdshader` |
| What a hit looks like: the flash, the jolt, how troops fall, the coins that fly to you | `scripts/impacts.gd`, `shaders/spark.gdshader`. How hard and how loud each hit is: `_hit_seen` in `scripts/main.gd` |
| What hits, kills and coins sound like | `sculpt/sounds.py`, which makes `sounds/`. Or put your own recordings there under the same names, `coins_0.wav`, `coins_1.wav` and so on |
| Which sound a hero's weapon makes where it lands | `LANDS` in `scripts/main.gd` |
| How long a hero takes to turn round | `turn` of each hero in `HEROES` in `scripts/data.gd`, and `turn` in `RULES` for one who has none |
| How much too early you can press an ability | `EARLY` in `scripts/press.gd` |
| The screens for playing with friends | `scripts/friends.gd` |
| Hosting, joining, the lobby, and what a friend's computer may ask for | `scripts/net.gd` |
| What the host tells each side, and how it is rebuilt at the other end | `scripts/feed.gd` and `scripts/mirror.gd`, packed by `scripts/wire.gd`. See [docs/playing-together.md](docs/playing-together.md) |
| The heroes' light, glow, outline and how they vanish | `shaders/hero.gdshader`, `shaders/hero_ink.gdshader`; each hero's own colour, which their marks glow in at rest, is `MAGIC` in `scripts/figures.gd` |
| Lighting | `scripts/world.gd` |
| Menus, bars, shop | `scripts/hud.gd` |
| The kill feed in the top right corner | `scripts/kill_feed.gd` |

Jacques, Augustine, Leshy, Kratt, Condamne, Osman, Corvino, Swan, the Green Man, Jacinto, Wolfe, Kalthoff, Golem and Ruthven are sculpted and painted by the scripts in `sculpt/`, in the style of League of Legends.
So are the troops: hoplites and putti for the Pantheon, jackal-headed troopers and ba-birds for the Balance (`troops.py`, `troop_moves.py`), the towers and the rubble they leave (`towers.py`, `tower_moves.py`), and the base guardians, a brazen bull and a giant scarab (`guardians.py`, `guardian_moves.py`),
and the summoning circles with the ruins they leave, an altar of the twelve gods and the star ceiling of an Egyptian temple (`shrines.py`, `shrine_moves.py`),
and the two gods on their thrones, Zeus after the lost statue at Olympia and Osiris with the scales that weigh hearts (`gods.py`, `gods_moves.py`, and `falling.py`, which works out how they come down), and the kerbs and lamps of the springs heroes return to (`springs.py`). Cannons are still plain stand-ins.
What stands on the walls of the bases is in `ramparts.py`: golden eagles, falcons with the double crown, fire bowls, flagpoles and the cloth of their flags. `temples.py` has the two temples behind the bases, a Doric one and one with a pylon. `scripts/ramparts.gd` puts all of it in its place.
What stands on the two terraces is in `market.py` and `market_moves.py`: the shops of Hephaestus and Ptah, Asclepius with his snake and a healing stone of Horus beside the springs, the low walls with their posts, and a bench round an old tree. `scripts/terraces.gd` sets it up, and `GameMap.blocks` is how much of it stands in the way, the same for both sides.
`masonry.py` is what the towers and the guardians are made of: their marble, sandstone, paint, gilding and carved signs, and the light painted on them, which is the same from every side because towers and their tops face any way.
`common.py` holds what every hero shares, `jacques.py`, `augustine.py`, `leshy.py`, `kratt.py`, `condamne.py`, `osman.py`, `corvino.py`, `swan.py`, `greenman.py`, `jacinto.py` and `kalthoff.py` are the heroes, `swan_arms.py` draws the swan and the chalice on Swan's shield, `swan_wagon.py` is his war wagon, `jacinto_candle.py` is the candle Jacinto rings his Interdict with, `dead.py` is the dead Osman raises and his banner, `ornament.py` draws the Ottoman vines and medallions on their clothes, `leshy_growths.py` is the roots and mushrooms Leshy makes grow, and the `_moves.py` files are their animations. `wolfe.py` and `werewolf.py` are the two shapes of Wolfe, and `wolfe_net.py` is the net he throws. `kalthoff_turret.py` is the turret Kalthoff builds. `golem.py` is the Golem and `golem_boulder.py` the boulder he tears out of the ground. `ruthven.py` is Ruthven and `ruthven_glove.py` the glove he throws.
`foliage.py` is what the Green Man is made with: vines laid along a body, and leaves grown on it. `greenman_growths.py` is what his abilities grow: a clump of brambles, a length of vine that joins on to the next, and the flowers that come up round the fallen.
To rebuild one, inside `sculpt/`: `python jacques.py out.pkl final`, then `python rig.py out.pkl ../models/jacques.glb`. For a troop: `python troops.py hoplite out.pkl`, then `python rig.py out.pkl ../models/pike_0.glb`. For a tower: `python towers.py mirror out.pkl`, then `python rig.py out.pkl ../models/tower2_0.glb`. For a guardian: `python guardians.py bull out.pkl`, then `python rig.py out.pkl ../models/guardian_0.glb`. For a terrace: `python market.py forge out.pkl`, then `python rig.py out.pkl ../models/shop_0.glb`. The names there stand in pairs, Greek and Egyptian: forge and kiosk are `shop`, asclepius and cippus `healer`, parapet and screen `fence`, pier and pillar `pier`, bench and kerb `seat`, with T=1024 for the last three pairs
(needs numpy, scipy, scikit-image, fast_simplification, trimesh, embreex, xatlas and Pillow, and pymeshlab for the troops, towers, guardians and Swan's wagon, which on Linux also needs the packages `libopengl0` and `libglu1-mesa`).
To change only how a hero moves, edit their `_moves.py` and run `python move.py ../models/jacques.glb`, which leaves the shape and the paint alone and takes seconds.

**The items' pictures.** Each of the 46 is a small sculpture in `sculpt/icons/<id>.glsl`, written as distance formulas like the heroes. `sculpt/icons.gd` lights it, draws a dark line round it, turns it into brush strokes and saves it as `ui/items/<id>.png`. It needs only Godot, and all 46 take about a minute without a graphics card:
`xvfb-run -s "-screen 0 640x480x24" godot --rendering-method gl_compatibility -s sculpt/icons.gd` (on a computer with a screen, leave out `xvfb-run` and what belongs to it). Put ids behind a `--` to make only those, and `size=512 out=folder` there to look at them large. After adding one, turn on `mipmaps/generate` in its `.import` file, or it flickers when drawn small.
`kit.glsl` explains at its top what an item's file may hold, and has the shapes, the materials, the light and the background. The background has the category's colour: amber to red for steel, green to teal for health, violet to blue or pink for magic. It glows more with each step, and the strongest have rays. Shared pieces are in `hourglass.glsl`, `cuirass.glsl`, `skull.glsl`, `heater.glsl`, `leaf.glsl`, `drops.glsl` and `boots.glsl`, so that an upgrade looks like what it is made from. An item without a picture shows its first letters instead (`scripts/item_icon.gd`).

**The abilities' pictures.** They are made the same way, from `sculpt/icons/abilities/<hero>_<key>.glsl` (`q`, `w`, `e`, `r` and `innate`; the werewolf has his own four, and `recall` is for everyone), and saved as `ui/abilities/<hero>_<key>.png`. The same command makes them: put `osman_q` and the like behind the `--`. Each shows one big thing that says what the ability does, in front of a background in the colour of the hero's magic (`MAGIC` in `scripts/figures.gd`), and the ultimate has rays. An ability may also paint behind and in front of its sculpture, for flames, shots and sweeps: see `behind` and `before` at the top of `kit.glsl`. Files without a `_` in their name hold what one hero's pictures share, such as Kratt's straw or the wolf's head.
The white line drawings that were there before are still in `ui/` as `<hero>_<key>.svg`. An ability nobody has painted yet shows its drawing, and `PAINTED = false` in `scripts/ability_icon.gd` brings them all back. `tests/ability_pictures.gd` saves every hero's bar and hero screen to look at.

**New heroes.** [docs/making-a-hero.md](docs/making-a-hero.md) goes through making one, from references to testing, and [docs/planned-heroes.md](docs/planned-heroes.md) lists who is still to come and what is undecided about them.

Osman is a dead Janissary officer, and proud of both: a tall cap of white felt with a plume of bird-of-paradise feathers, a plain iron Kipchak war mask with a hooked nose and bronze ears, a red kaftan edged with sable whose front corners are tucked up into a striped sash, yellow boots, and a bare ribcage with his soul burning in it. He never runs: he walks, chest out and chin up, with long heel-first steps, his shoulders rolling (a real man's swagger, measured, with longer steps). He shoots the Turkish way, with the string drawn by the thumb. His bow bends as it is drawn (the `BowU` and `BowD` bones in `rig.py`), and the arrow in his hand is the `Arrow` bone.

Swan is a soldier of the old Hussite faith: a kettle hat, mail over a dagged hood, a quilted coat, a threshing flail made for war, and a tall ridged shield with a swan and a chalice. At rest the shield stands on the ground with his hand on it, and he keeps it between himself and the enemy whatever he does. His shield is placed by itself and his hand follows it (`pavise`, `onL` and `onR` in `rig.py`). The beater of his flail is never posed by hand: it falls and swings from the top of the pole as a real one would (`swing` in `swan_moves.py`), and `rig.py` only points the `Chain` and `Flail` bones where it says.

Jacinto is a Dominican friar dressed for war as Cromwell's horsemen were: a white habit split for riding, a black cloak with its hood thrown back, a shaved crown, a rosary and a book hanging from his belt, and with them a plain square collar, a blackened breastplate, buff sleeves, gauntlets, high boots and spurs. The green cross of two rough branches on his scapular and his cloak is the one on the Inquisition's own banner. He stands stiff and still, looks at people from under his brows, and now and then makes the sign of the cross with his pistol. He has a pistol in each hand (the `PistolL` and `PistolR` bones, which hang from the hands, so `rig.py` needs nothing new for them), and his moves say where each fist is and where its barrel points (`fit` in `jacinto_moves.py`). He shoots with his right hand in `attack` and his left in `attack_left`.

Kalthoff makes guns that kings buy, and dresses as the well-off townsman he is: a tall black felt hat without a feather, a white linen ruff, a black wool jerkin with a close row of pewter buttons over sleeves and breeches of dark red-brown wool, grey knitted stockings, and a purse on his belt. Over it he wears his workshop apron, black with grease, with the marks of his fingers and one whole hand on it, and the grease has got onto his ruff, his cuffs, his handkerchief and his face. The legs of his next turret are in a leather case on his back. The tall hat and the ruff keep him apart from Jacques, who also has a hat and a gun. His gun is the real Kalthoff repeater, a wheel lock with a row of balls under the barrel, and after each shot he throws its lever round as the real one is worked (`lever` in `kalthoff_moves.py`). His apron is never posed by hand: it is pushed forward by whichever knee comes up and hangs from there, and the handkerchief lies on it (`drape`). His turret is a small clockwork gun on three legs like those in the case, with a winding key behind, a funnel of balls on top and one of his lenses to aim with. He can shoot while he walks: the game turns him at the waist toward the enemy, and walks him backward when they are behind him (`_bearing` in `scripts/figure.gd`, `twist` in `scripts/quirks.gd`).

Wolfe is an old soldier turned huntsman, in a green coat, a leather shoulder cape and a tall felt hat, with a short gun whose mouth opens like a bell, and his left arm is turning into a wolf's: it is still his own at the shoulder, in a torn sleeve, then the skin darkens and the first grey hair comes through, and from the elbow on it is all wolf. At rest that arm rises by itself until he notices and shakes it down. In his moves the gun is placed first, and both hands follow it (`gun` and `held` in `wolfe_moves.py`), so that they never leave it unless a pose says so. The werewolf has burst out of the same clothes, and what is left of them still hangs on him, his hunting horn and red neckcloth included. He stands like a man and runs on all fours the way a person would: hips high, palms flat on the ground, knees outside his arms. His hands and feet are set down where they belong, not swung (`plantL`, `plantR`, `kneeL` and `kneeR` in `rig.py`).

Golem is the Golem of Prague, whom Rabbi Loew is said to have shaped from the clay of the Vltava, and after him an older tale is told here too: that of Elijah of Chełm, whose golem went on growing until he was afraid of it. He is river clay that has dried and split over a fire, which shows in the cracks. On his back and shoulders are roof tiles, because he is said to lie in the attic of the Old-New Synagogue, and his knuckles are cobbles. "Emet", truth, is written on his brow, and a slip of parchment with a name on it is in his mouth, blank, because that name is not for a game to write. When he dies the first letter goes out, which leaves "met", dead, and he falls back into a heap of clay. He grows with every level, and the game does that: the model stays one size. His hands are placed by themselves (`plantL` and `plantR` in `rig.py`), so that his fists stop at the ground and do not go through it (`up` in `golem_moves.py`).

Ruthven is a captain in King James's navy who was bitten on Santorini while his ship lay there with the fleet of 1620, and he is named after the first vampire of English novels. There was no uniform yet, so he wears what an officer of means paid for: a long sea coat in dark blue with rows of gold braid, lace at the cuffs, a captain's whistle on a chain and the Lord Admiral's fouled anchor, after two portraits in Greenwich. Two things come from nowhere but the tale: the collar that stands up red behind his head, and his bare left hand with its claws, because he has thrown that glove at so many people. He stands like somebody on a deck, his head level while the rest of him gives a little, with that hand behind his back. Nothing leads up to his blows: he is still, and then it has happened. When he falls he goes stiff first, and over backward like a plank with his arms crossed. His coat is never posed by hand: it is a piece of stiff cloth that hangs from his hips and drags in the wind (`hang` in `ruthven_moves.py`).

Every hero moves in a way of their own, and a new hero needs one too. Kratt twitches, freezes and lurches, with a calmer, limping walk. Leshy is slow and heavy. Augustine swaggers. Jacques is upright and alert, his musket ready across him.
Condamne survived her own hanging: she carries her head a little crooked and now and then cracks it straight. She goes barefoot, holding her skirt clear with one hand, and throws fire with her whole body, without hurry.
Her skirt follows her legs (`dress` in `condamne_moves.py`), and the fire basket on her staff always hangs straight down (the `Basket` bone in `rig.py`).
Her face starts from a measured average face (`sculpt/face.json`). `face.py` bends it to the places listed under `MOVE` in `condamne.py` and adds the skull behind it, so a later human hero can start from the same face.
Corvino is a guardsman of the Pope (`corvino.py`): a black burgonet with the keys of Saint Peter on it, a cloth mask he breathes through, black armor, and a close-cut suit of raven black slit over cardinal red. He is lean where Augustine is puffed out, so that the two are never taken for each other. His cape is narrow and hangs behind him, black outside and red inside, with the crossed keys on its back as the Pope's soldiers once wore them. It is the only part of him that is not posed by hand: `hang` in `corvino_moves.py` lets a small piece of cloth fall, blow and lie over him in every clip, and the twelve bones `CapeL1` to `CapeR4` follow it. He stands and runs like a sentry, with his musket on the ground or sloped on his shoulder and his left hand on the hilt of his sword. Each attack is two shots, one from each barrel. The bag on his chest fills and empties as he breathes (the `Breath` bone), and before his ultimate he holds the musket upright before his face, as one holds a candle.
What people do is taken from real people: `sculpt/human.py` measures runs, walks and stances in motion capture, keeps them in `human.json`, and fits them to a hero's build. The `_moves.py` files then make them bigger.

The Green Man is a man put together out of vines, bark and autumn leaves. His limbs are bundles of vines, and his waist is a twisted stem with one leafy vine climbing across it; the designer did not want to see stomach muscles on him. What sets him apart from Leshy, who is an animal's bones with antlers, is his human face, his upright build, taken from statues of Hercules, and the red, orange and gold all over him.
He has no weapon and fights with his fists. Down every blow comes his whole weight, and then the wood in him shivers. His leaves, his beard and the loose vines at his wrists are never posed by hand: they trail behind him and blow about by themselves (`sway` in `greenman_moves.py`).

The creatures of the neutral camps come from four of Europe's old religions, one to a lane: Norse (a draugr and two dwarfs), Celtic (the boar king Twrch Trwyth and two of the cauldron's reborn), Slavic (a walking idol and two domovoi) and Basque (a basajaun and two lamiak). Both camps beside a lane hold the same ones, and they all fight alike. They are in `neutrals.py` and `neutral_moves.py`: `python neutrals.py draugr out.pkl final`, then `python rig.py out.pkl ../models/draugr.glb`.

What has to carry on from one animation to the next, such as Kratt's wheel, and how each hero takes a hit, is in `scripts/quirks.gd`. Which animation plays when is in `scripts/figure.gd`.
A walk is made for the hero's speed in `scripts/data.gd` (`PACE` in the `_moves.py` file, `STRIDE` in `figure.gd`), and a blow lands at the hero's `wind`, so change them together.

The Pantheon's half of the map is a rocky, grassy Greek landscape and The Balance's half is desert. Only the look differs: every tree, rock or ruin
that blocks the way has a twin of the same size at the mirrored spot. The river between them is only a look too, except in the rain: everyone wades through it at full speed. The pieces are sculpted and painted by `sculpt/scenery_props.py`
(shapes and colours, with the shared steps in `scenery_kit.py`), and the ground by `sculpt/scenery_ground.py`. To rebuild some, inside `sculpt/`:
`python scenery_props.py ../scenery palm olive` or `python scenery_ground.py ../scenery sand` (also needs pymeshlab). Leave the names out to rebuild everything.
The mosaics in the floors of the two bases, and the pictures at the bottom of their springs, are painted by `sculpt/scenery_bands.py`. Where each strip lies is in `base_floor` in `shaders/ground.gdshader`.

**Towers.** A tower shoots the nearest troop in its reach, and a hero only when there is no troop, unless an enemy hero hurts one of its own heroes while both stand in its reach. Then it turns on that hero and stays on them until they
die, leave its reach or go unseen. Attacks and abilities count, poison that is still working does not, and neither does hitting troops. The rule is `_defend` in `scripts/game.gd`.
The second tower does not shoot. It burns its target with a beam that does 90 damage a second at first and climbs to 360 over 4 seconds, and starts over whenever it changes target (`BEAM` in `scripts/data.gd`).
What stands on a tower turns to its target by itself (`scripts/turret.gd`), and the beam, the fire and the flashes are drawn by `scripts/beams.gd` with `shaders/beam.gdshader`, `flare.gdshader` and `brazier.gdshader`. `shaders/tower.gdshader` heats up what glows on them.

**Trails.** Besides the four lanes there are narrow trails through the forest. One runs the length of the jungle between an outer and a middle lane, past the shop. Others cross from lane to lane, also through the thick of the forest between the two middle lanes.
One leaves each outer lane behind its first tower, leads through the wild forest outside the map, over the river at a glade, and comes back behind the enemy's first tower, out of reach of all of them. No troops walk there.

**Day and night.** A match begins by day. The first night falls at 4:00 and lasts two and a half minutes, then it is day again for four, and so on. At night heroes see 800 far instead of 1100 and troops 550 instead of 700,
while towers and guardians have fires and see as far as ever. The sun or the moon beside the clock shows how much is left. Both follow from the match's clock alone (`scripts/hours.gd`), so every computer in a shared match agrees.
Every shader takes the colour of the hour from `shaders/hours.gdshaderinc`. Firelight on the ground is the green of the picture that says what your team sees: `FIRES` and `lanterns` in `scripts/world.gd` list what burns.

**The ship of Isis.** At 1:40, and about two minutes after each one is gone, a small ship without a crew sets out on the river, from the north-west and the south-east by turns. The minimap shows at once where it will land and the sail what it brings.
Once it has landed, a side claims it by standing beside it for two and a half seconds with no enemy hero there. Then every living hero of that side gets its gift: fair winds (20% faster), strength (15% more damage), healing, clear sight (every enemy hero shows) or riches.
Nobody claims it for 50 seconds, and it sinks. Greek and Egyptian ports really launched such a ship each spring, and Apuleius describes the one he saw: see `sculpt/isis_ship.py`. All there is to know about it is in its zone in `g.zones`, so shared matches need nothing more.

**The standing stones.** Two rings of stones stand in the river, where the outermost trails cross it in the north-west and the south-east. By day they sleep. At night the signs on them glow, and a hero who stands still in one for three seconds is carried to the same spot in the other.
Moving, acting or being hit breaks it. Both rings show that somebody is on the way, so nobody arrives unannounced, and the stones carry the same hero only once in 20 seconds. Whoever is on the way is a zone with the look `crossing`. The stones are sculpted by `sculpt/standing_stones.py`.

**Signal fires.** Four old towers stand beside the trails, one in the jungle on either side of each base: Greek watchtowers on the Pantheon's bank and small lighthouses on the other. A hero lights one by standing under it for two and a half seconds with no enemy hero there. While it burns, its whole side sees everything within 1250 steps of it, except who hides in brush.
It burns for 75 seconds after the last of them has left. The other side can take it over in the same way, and rain puts it out. The flame is blue for your own side and red for the enemy, on the minimap too. Greeks really passed news from hill to hill by such fires, and the Pharos of Alexandria was built in the same three steps: see `sculpt/beacons.py`. The rules are in `scripts/beacons.gd`, the numbers in `BEACON` in `scripts/data.gd`, the places in `BEACONS` in `scripts/map.gd`, and the drawing in `scripts/pyres.gd`.

**The great serpent.** At 4:40 the river stirs in the middle of the map, and at 5:00 Jörmungandr comes up there. It lets everyone be until somebody hurts it, and then it roars, so that both sides know who is fighting it.
It bites at the place where its target stood when it drew back, spits venom that leaves a pool for five seconds, and at two thirds and one third of its health it comes down flat on the water and throws everyone back. Left alone for five seconds it goes back to rest and heals.
Every hero of the side that deals the last blow gets offerings, and for two minutes the troops that side summons have 35% more health and damage, and glow. Five minutes later it is back. Its health grows with the size of the teams and with the match, so it takes several heroes.
It is a unit of the kind `neutral` whose rules are in `scripts/serpent.gd`. The runes along its body are real ones and say what a poem of the Edda calls it, and the ox's head hangs from the hook that Thor caught it with: see `sculpt/serpent.py`.

**The golden urn.** Modelled on the Soul Urn of Deadlock. An altar stands on either bank of the river. At 6:48, and every four minutes after that, a golden urn starts to come down on one of them, by turns, and everybody hears of it. Once it is down, a hero takes it by standing by it for a second with no enemy hero there, and has to carry it to the other altar.
Whoever carries it walks 15% faster and can fight, but cannot recall or use the standing stones. A stun, a throw, or an enemy hero's own attack from close by knocks it loose, and then anybody can take it. D puts it down. While an enemy hero is near it sings every six seconds, and the other side sees on the minimap where that was.
It pays the whole side, and whoever brought it gets half of that and three blessings that last for the rest of the match: damage, health or ability power, drawn at random. A side that has earned less than the other gets up to 60% more. 45 seconds after somebody first took it, it begins to lose its worth, and 45 later it is gone. If nobody takes it, it goes after two minutes.
Apuleius saw such an urn carried in the procession for the ship of Isis: round below, with a long spout and an asp reared up on its handle. See `sculpt/urn.py`. The rules are in `scripts/urn.gd`, the numbers in `URN` in `scripts/data.gd`, the place of the altars is `ALTAR` in `scripts/map.gd`, and the drawing is in `scripts/altars.gd`. All there is to know about it is in its zone in `g.zones`.

**Storms.** Every three or four minutes clouds gather over the whole map for 14 seconds, with lightning under them, and then it rains for 46. While it rains the river runs fast toward the south-east: heroes who wade with it move 80 faster, those who wade against it 80 slower, and nobody who stands still is moved. Marks on the minimap show which way it runs. Burnt brush grows back twice as fast.
The rules only keep when the last storm began (`storm` of `Game`). `scripts/weather.gd` works out everything else from that, on every player's computer alike, and `scripts/showers.gd` shows it: it sets four shader globals that the ground, the river and the plants read.

**Fire.** Brush burns. Condamne's fires set it alight, and so does anyone who runs into it burning. Besides, lightning strikes a strip a few times in every storm, always together with the one at the mirrored spot, and the place is marked for 2.6 seconds first. It leaves the rings round the shops alone.
Fire runs along the whole strip and hurts whoever is in it. Then only ashes are left, which hide nobody, and after about 50 seconds the plants have grown back. A burning strip is a zone with the look `wildfire`. In the rules ask `brush_at` and `brush_near` of `Game`, which leave out what has burnt down, not those of `GameMap`.

**Small life.** Doves peck in the clearings of the Pantheon's woods and sacred ibises along the other bank of the river. They fly up when a hero or a troop comes near, but only when the player can see them, so a flock never gives away somebody hidden. They leave for the night and for storms. Fish swim and leap in the river, and butterflies keep to the flowers on dry days. None of it matters to the rules, and every player's computer makes its own: `scripts/critters.gd`.

Brush hides heroes and troops from every enemy outside that strip, towers included. Attacking or using an ability from it shows you for a moment, and so does anything that reveals you.
All sight goes through `_spots` and `sees` in `scripts/game.gd`, so the computer players are fooled by brush too.

## Test

```
godot --headless -s tests/rules_test.gd
godot --headless -s tests/map_test.gd        # what changes on the map during a match
godot --headless -s tests/feel_test.gd       # early presses count, and hits, kills and coins show
godot --headless -s tests/match_test.gd -- 4 30   # a whole match, 4 against 4, with everything drawn: fails if any script stumbles on the way. Takes about 3 minutes
godot --headless -s tests/net_test.gd -- 2.5    # a friend's computer shows the same match as the host's, compared field by field. The number is minutes of play
godot --headless -s tests/online_test.gd     # two copies of the game: host, join, play, drop out, come back, finish
godot --headless -s tests/accounts_test.gd   # accounts keep what was done, also when a file is damaged
godot --headless -s tests/skins_test.gd      # every outfit has the bones, size and moves of its hero
godot --headless -s tests/scenery_test.gd    # the scenery blocks nothing extra and is fair to both sides
python3 tests/bad_line.py 16221 60 25 4      # a bad connection: 60 ms late, 25 ms uneven, 4% lost. Run online_test.gd with -- 127.0.0.1:16221 through it
xvfb-run -a -s "-screen 0 1280x720x24" godot --rendering-method gl_compatibility -s tests/online_events.gd -- out_folder host   # with a second one at once that says guest: what the map does by itself, as two players see it
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/troop_pictures.gd -- out_folder   # pictures of the troops
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/neutral_pictures.gd -- out_folder   # a fight at the neutral camps of every lane
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/tower_pictures.gd -- out_folder game   # the towers shooting, leave out game for the models by themselves
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/base_pictures.gd -- out_folder circle0_wave circle1_broken   # the bases: see the top of the file for what can be shown
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/marks_pictures.gd -- out_folder   # every ability's marker on grass, sand and river
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/side_pictures.gd -- out_folder   # every ability used by your side and by the enemy
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/hero_effects.gd -- out_folder   # the heroes in every state
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/item_pictures.gd -- out_folder   # the items in the shop, in the item bar and on the result screen
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/kill_feed_pictures.gd -- out_folder   # the kill feed and the top of the screen
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/face_pictures.gd -- out_folder kratt   # every face side by side, and Kratt's in a match
xvfb-run -s "-screen 0 1600x900x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/wardrobe_pictures.gd -- out_folder jacques_royal   # an outfit in the wardrobe, on the first screen and in a match
xvfb-run -s "-screen 0 1280x720x24" godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/hero_film.gd -- out_folder kratt side walk idle attack Q   # films how a hero moves, see the top of the file
xvfb-run -s "-screen 0 1280x720x24" godot --rendering-method gl_compatibility --resolution 1280x720 --write-movie out.avi --fixed-fps 30 -s tests/feel_film.gd -- augustine jacques   # a short fight with its sound
godot --headless -s tests/wits_test.gd       # how the computer judges fights and lanes
godot --headless -s tests/duel_test.gd -- /tmp/old.gd 6 8 30   # the computer players against an older bots.gd, copied without its class_name line
godot --headless -s tests/sim_test.gd -- 6 1 45 1    # heroes per side, matches, minutes, first seed
godot --headless -s tests/balance.gd -- play out.jsonl 0 20   # matches with the heroes dealt at random, then the same with read instead of play for how strong each one is
godot --headless --fixed-fps 30 -s tests/soak_test.gd -- kratt 45   # a whole match in the real game with random keys and clicks, which lists every error
```

## Export

`export_presets.cfg` has Web and Windows. Godot needs its export templates first (Editor, Manage Export Templates).
`python3 tools/web_page.py` turns the web export into `build/page`, for hosts that refuse `.pck` files.

Fonts: Alegreya Sans and IM Fell English, both under the SIL Open Font License (see `fonts/`).

Faces: `sculpt/face.json` is the canonical face model of Google's MediaPipe, copyright The MediaPipe Authors, under the Apache License 2.0 (https://www.apache.org/licenses/LICENSE-2.0). It was changed from its original form: only the places and triangles are kept. Keep this notice with the file.

Movement: parts of how Augustine, Jacques, Leshy, Condamne and Osman move are measured from the Carnegie Mellon University Graphics Lab Motion Capture Database, and the numbers taken from it are in `sculpt/human.json`.
Its terms at mocap.cs.cmu.edu (read on 2027-01-01) say: "This dataset of motions is free for all uses", and "You may include this data in commercially-sold products, but you may not resell this data directly, even in converted form."
So it can go into a game that is sold, but never sell `human.json` or the recordings by themselves. The files were read from Bruce Hahne's BVH conversion, which adds no restrictions of its own.
If the game is released, put this in its credits, as they ask: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
