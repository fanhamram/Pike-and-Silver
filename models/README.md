# Sculpted models go here

Drop a `.glb` file in this folder with one of the names below and the game uses it instead of the plain stand-in.
No code needs to change. Godot imports it the next time the project is opened.
Then run `python3 tools/graphics_card.py` once: it has Godot store the model's pictures the way graphics cards read them, which saves memory and loading time.

| File | What it is |
| --- | --- |
| `jacques.glb`, `augustine.glb`, `leshy.glb`, `kratt.glb`, `condamne.glb`, `osman.glb`, `corvino.glb`, `swan.glb`, `greenman.glb`, `jacinto.glb`, `wolfe.glb`, `kalthoff.glb`, `golem.glb`, `ruthven.glb` | the heroes |
| `jacques_royal.glb` and other names made of a hero and an outfit | what a hero wears instead of the usual look, listed in `scripts/skins.gd`. These have no animations: they borrow their hero's, along with the size |
| `golem_boulder_stove.glb`, `kalthoff_turret_jack.glb` and the like | what a hero throws or builds, to go with an outfit. Without one the usual model is used. `GEAR` in `scripts/skins.gd` says which heroes have them |
| `greenman_bramble.glb`, `greenman_vine.glb`, `greenman_spring.glb` | what the Green Man's abilities grow, drawn by `scripts/thickets.gd`. The vine lies along X from 0 to 1, so that lengths of it join end to end |
| `werewolf.glb` | what Wolfe turns into |
| `wolfe_net.glb` | the net he throws, drawn by `scripts/hunt.gd` |
| `golem_boulder.glb` | the boulder the Golem throws, its middle at 0. `scripts/tremors.gd` puts it in his hands and rolls it |
| `ruthven_glove.glb` | the glove Ruthven throws, its fingers toward +Z. `scripts/crimson.gd` throws it and lays it at the feet of whoever it hit |
| `isis_ship.glb`, `isis_sail.glb` | the ship of Isis, which brings an offering along the river, and its sail, which the game colors after what it brings. Drawn by `scripts/wonders.gd` |
| `serpent.glb` | the great serpent in the middle of the river, with `idle`, `rise` (it comes up), `attack` (it bites), `spit`, `wave` and `die`. Only its neck turns in the game, about the bone `Hips`. Its water and venom are drawn by `scripts/brine.gd` |
| `swan_wagon.glb` | one war wagon of Swan's fort, drawn by `scripts/bulwark.gd` |
| `jacinto_candle.glb` | one candle of the ring round Jacinto's Interdict, drawn by `scripts/edicts.gd`, which also lights it |
| `kalthoff_turret.glb` | the turret Kalthoff builds. It has `plant` (0.9 seconds, as long as `setup` in `KALTHOFF` in `scripts/data.gd`), `idle`, `aim`, `attack` and `die` |
| `risen.glb`, `archer.glb`, `banner.glb` | the swordsmen Osman raises, the archers who shoot with him, and his banner |
| `leshy_roots.glb`, `leshy_shrooms.glb` | the roots and mushrooms that Leshy's abilities grow, drawn by `scripts/growths.gd` |
| `pike_0.glb`, `shot_0.glb`, `cannon_0.glb` | The Pantheon's troops |
| `pike_1.glb`, `shot_1.glb`, `cannon_1.glb` | The Balance's troops |
| `tower1_0.glb`, `tower2_0.glb`, `guardian_0.glb`, `circle_0.glb`, `throne_0.glb` | The Pantheon's structures (`_1` for The Balance) |
| `rubble_0.glb`, `rubble_1.glb` | what is left of a fallen tower or guardian |
| `circle_ruin_0.glb`, `circle_ruin_1.glb` | what is left of a broken summoning circle. Any structure can have a ruin of its own this way: one unit of the model is 100 in the game |
| `spring_0.glb`, `spring_1.glb` | the kerb and lamps of each side's healing spring, at 100 game units to one unit of the model. The water is drawn by `scripts/springs.gd`, which also lights the lamps |
| `perch_0.glb`, `lamp_0.glb`, `mast_0.glb` | what stands on the walls of a base: a bird of its god, a fire bowl and a flagpole, at 100 game units to one unit of the model (`_1` for The Balance). `scripts/ramparts.gd` places them and hangs the flags |
| `temple_0.glb`, `temple_1.glb` | the temple behind each base, at 200 game units to one unit of the model |
| `draugr.glb`, `dwarf.glb` | the neutral camps beside the first lane, Norse: one big, two small |
| `boar.glb`, `reborn.glb` | beside the second lane, Celtic |
| `idol.glb`, `domovoi.glb` | beside the third lane, Slavic |
| `basajaun.glb`, `lamia.glb` | beside the fourth lane, Basque. Which creature stands where is `CAMPS` in `scripts/figures.gd` |

**Size and direction.** Any size works, because the game scales each model to the right height. The model should stand
upright and face forward the usual glTF way (+Z). In Blender that means facing the front view (Numpad 1).

A mesh whose name begins with `Weapon` is left out of that measurement, so a long weapon does not shrink its owner.

**Animations.** Name them `idle`, `walk`, `attack`, `ability_q`, `ability_w`, `ability_e`, `ability_r`, `stun` and `die`.
Jacques, Augustine, Condamne, Osman, Corvino, Swan, the Green Man, Jacinto, Wolfe, the werewolf, Kalthoff, the Golem and Ruthven also have `ready`, how they stand while there is a fight on. Augustine has `charge`, his run with the halberd levelled. Swan has `guard`, how he kneels behind his planted shield, and `lift`, taking it up again. Jacinto has `attack_left`, the same shot with his other pistol: a hero who has one uses it for every second attack. Kalthoff has `walk_aim`, the same walk with the gun levelled, for shooting on the move. Kratt has `stalk`, his walk while unseen, and `whirl`, one turn of his storm.
Kratt's wheel is turned by the game, not by the animations, except in `whirl` and `die`. Condamne's fires are lit by the game at the `Basket` bone and in her left hand. Troops can have `aim`, played while they take aim.
Towers and guardians have `idle`, `aim` and `attack`, and the second tower has `beam` instead of `attack`. The game turns every bone directly under `Root` to face the target, so weight whatever should stand still to `Root` itself. Kalthoff's turret turns in the same way, all but its `Stand` bone, which carries the legs.
Thrones have `idle` (a statue), `wake` (1.7 seconds), `ready` (alive), `attack` (1.9 seconds, the blow lands at 1.05) and `die`, whose last pose is what stays lying there. The game turns `Chest` and `Head` toward whom the god looks at, and lightning leaves from `Muzzle`, which shrinks away with whatever hangs on it while the hand is empty. This is in `scripts/idols.gd`.
A bone called `Mirror` is also tipped down at the target, and shots leave from a bone called `Muzzle`. A bone called `Sun` is the shot itself: it vanishes when it is thrown and grows back.
Any that are missing fall back to `attack` or `idle`, and a model with no animations simply stands still.

What each of the Green Man's animations shows. The times have to match `cast` and `wind` in `HEROES` in `scripts/data.gd`:

| Animation | What he does | When it lands |
| --- | --- | --- |
| `attack` | a swing of the fist with his whole body behind it | 0.24 s |
| `ability_q` | digs his hand into the ground and hauls the brambles up | 0.34 s |
| `ability_w` | throws the vines from both wrists | 0.25 s |
| `charge` | is drawn through the air along his vines. It repeats for as long as that takes | |
| `ability_e` | both fists over his head, and down on the ground | 0.40 s |
| `ability_r` | sinks down, then opens his arms while a wind goes up through his leaves. When his ultimate revives an ally while he stands still and is not fighting | 0.55 s |
| `rise` | gets up again from the last pose of `die`, in 1.6 seconds, when his ultimate revives him. Anyone else goes through their `die` backwards | |

Osman's swordsmen also have `aim`, `rise` (0.6 seconds, as long as `rise` in `OSMAN` in `scripts/data.gd`) and `die`. His archers have one clip, `volley`, in which they shoot at 0.4 seconds, when Osman does. His banner has `plant`, `idle` and `die`.

What each of Wolfe's animations shows, as a man and as a werewolf. The times have to match `cast` and `wind` in `HEROES` and `FORMS` in `scripts/data.gd`, and the ones in `WOLFE` there:

| Model | Animation | What he does | When it lands |
| --- | --- | --- | --- |
| `wolfe.glb` | `attack` | puts the stock to his shoulder and shoots, and the gun kicks | 0.20 s |
| `wolfe.glb` | `ability_q` | takes the rolled-up net from his back and throws it. At 0.27 s it leaves his hand, and `wolfe_net.glb` takes its place. Another is on his back at the end | 0.27 s |
| `wolfe.glb` | `ability_w` | the heavy blast. The recoil lifts him off his feet: the game moves him backward from 0.20 s until he comes down at 0.46 s, and he skids on a little | 0.20 s |
| `wolfe.glb` | `ability_e` | the swipe: the wolf's arm sweeps from his left to his right, and the claws are straight ahead at 0.20 s | 0.20 s |
| `wolfe.glb` | `ability_r` | drops the gun, grips his wolf's arm and doubles over. At 0.55 s `werewolf.glb` takes his place | 0.55 s |
| `werewolf.glb` | `rise` | what follows: straightens up out of the same crouch and roars. Lasts 0.75 seconds | |
| `werewolf.glb` | `attack` | rakes with his left claws | 0.22 s |
| `werewolf.glb` | `ability_q` | the leap. He leaves the ground at 0.14 s | 0.46 s |
| `werewolf.glb` | `ability_w` | the maul. His jaws shut, and then he shakes what is in them | 0.24 s |
| `werewolf.glb` | `ability_e` | the howl | 0.28 s |

`wolfe_net.glb` is the open net, 2.3 metres across at the size of `wolfe.glb`, with its middle at 0 and +Z the way it flies. The game moves it. `fly` (0.40 s) opens it out of a bundle. `land` lays it flat on the ground, where it slows everyone. `caught` drops it over the head and shoulders of somebody of a hero's height instead, with `struggle` to repeat while it is on them.

What each of Kalthoff's animations shows. The times have to match `cast` and `wind` in `HEROES` in `scripts/data.gd`, and `gap` in `KALTHOFF` there:

| Animation | What he does | When it lands |
| --- | --- | --- |
| `attack` | shoots, and throws the lever round for the next ball | 0.14 s |
| `ability_q` | leans in and hammers the lever, eight shots one after the other. The game breaks it off after his last ball | every 0.10 s from 0.15 s on |
| `ability_w` | swings a folded turret up from behind his hip and lets it go. The game puts it in his left hand, and then through the air | 0.30 s |
| `ability_e` | throws the powder keg from his shoulder. That too is put in his left hand by the game | 0.25 s |
| `ability_r` | winds the lever round and round, further than it should go, and holds the gun up | 0.35 s |

The Golem's. His times have to match `cast` and `wind` in `HEROES` and `beat` in `GOLEM` in `scripts/data.gd`:

| Clip | What it shows | The moment that counts |
| --- | --- | --- |
| `attack`, `attack_left` | a swing with his right fist, and one with his left | 0.28 s |
| `ability_q` | the leap. He is in the air from 0.18 s to 0.68 s, and comes down with both fists | 0.18 s |
| `ability_w` | his right hand goes out and closes | 0.22 s |
| `hold`, `carry` | stands and walks with somebody hanging from that hand | |
| `throw` | throws them overarm | 0.22 s |
| `ability_e` | digs both hands in at 0.16 s, has the boulder out of the ground at 0.31 s and over his head at 0.42 s | 0.52 s |
| `ability_r` | both fists up and down again, the first blow | 0.36 s |
| `pound` | one more blow. It begins and ends with his fists in the ground, so it repeats | 0.60 s, its whole length |

Ruthven's. His times have to match `cast` and `wind` in `HEROES` in `scripts/data.gd`:

| Animation | What he does | When it lands |
| --- | --- | --- |
| `attack` | a thrust out of nothing | 0.18 s |
| `ability_q` | the lunge. He leaves the ground at 0.10 s, and the game moves him | 0.10 s |
| `guard` | stands with his blade upright before him. It repeats for as long as his guard is up | |
| `riposte` | turns his wrist and stabs whoever struck him | |
| `lift` | nobody struck him, and he lets the point fall | |
| `ability_e` | takes the glove out of his sash and throws it from the back of his hand, and then salutes. At 0.22 s it leaves his hand, and `ruthven_glove.glb` takes its place | 0.22 s |
| `ability_r` | his bare hand goes out as if it had somebody by the throat, and back to his own heart | 0.45 s |

**Budget.** Heroes here have about 25,000 triangles (Condamne, with the most detailed face, has 28,000, Osman, with the most layers, has 28,000, Swan, with a shield and a flail to carry, has 28,600, Jacinto, with a pistol in each hand, has 28,500, Corvino, with his musket's two locks and his cape, has 30,800, Kalthoff, with everything that hangs from his belt, has 27,500, Wolfe has 29,500 as a man and 27,600 as a werewolf, the Golem, who wears no clothes, has 19,100, and Ruthven has 26,200) and one 2048 colour texture. That is about twice what
fan-made League of Legends skins use (around 11,000 to 13,000). Troops come in crowds, so they have about 3,400 to 5,500 triangles and one 1024 colour texture each.
Towers have 5,500 to 9,000 triangles and guardians 12,500 to 16,600, with one 2048 colour texture each, because they stand twice as tall as a hero. Their rubble has a 1024 one.
Summoning circles have 2,400 to 7,200 triangles and one 1536 by 1536 colour texture. Their `idle` turns the disc round once in 40 seconds, and whatever is painted to glow brightens by itself before the troops arrive (`scripts/bases.gd`).

Corvino's `attack` lasts 0.95 seconds, with its two shots at 0.20 and 0.36. The second follows `gap` in `CORVINO` in `scripts/data.gd`, so change both together.
