# Making a hero

How a hero gets from an idea to a match, in the order that works. The [main readme](../README.md) says where each number and file lives, and the [models readme](../models/README.md) lists the file and animation names the game expects.
Who is still to be made is in [planned-heroes.md](planned-heroes.md).

## The rules

These come from the game's designer and apply to every hero.

**Abilities**
- Three basic abilities and an ultimate. A passive with ranks takes the place of a basic.
- Besides those four, every hero has one innate passive. It works from the start, has no key, and cannot be upgraded with points.
- Abilities cost mana. How much mana a hero has, and how fast it returns, grows with magic.
- There is no reloading.
- Landing skillshots should be rewarded.
- Every ability has five ranks, the ultimate and learned passives included.
- Pressing an ability shows where it will land and a click casts it. One that needs no aiming goes off straight away. One with a wind-up fills a bar.

**Looks**
- Sculpt the model and give it real textures. Do not put it together from simple blocks in game code.
- Look up references before sculpting, for every hero and every rework, and lots of them.
- Take facts from a reference, not its design. Osman's first version was sent back for following one picture too closely.
- Keep the backstory out of the costume unless it is meant to show. Jacques lost his antlers because his forest pact should not be visible, and Condamne's burnt clothes were dropped.

**Movement**
- Every hero moves in a way that fits who they are. Go over each hero's animations one by one.
- Anything an ordinary person does, such as walking, running, aiming or standing, starts from a reference, real or animated.
- Exaggerate, but keep it watchable. Kratt's first jittery walk was too much and had to be calmed down.

## 1. Settle the hero

Write down the four abilities and the innate passive, what makes the hero different from those already in the game, and one sentence on how they move. Ask about anything the plan leaves open before building it.

Then look up references: dress and equipment of about 1622, the weapon, the face or creature, and how such a person moves. Put what you learned at the top of the hero's script, as `sculpt/jacques.py` and `sculpt/condamne.py` do, so the next person knows why it looks that way.

## 2. Sculpt

The method follows a guide to League of Legends style characters, adapted to this game. Each piece of a hero is a solid described by a distance formula. It is meshed densely, slimmed down, and the detail of the dense version is painted onto the slim one.

Make `sculpt/<hero>.py`, starting from the finished hero closest to yours:

| Start from | For |
| --- | --- |
| `jacques.py` | a person in layered clothes with a long gun |
| `augustine.py` | a person in puffed clothes and plate with a long weapon |
| `condamne.py` | a person whose face matters, a long skirt, something hanging from a weapon |
| `leshy.py` | layers of bone, moss, and mushrooms of two kinds |
| `greenman.py` | vines, bark and leaves. Its tools are in `foliage.py` |
| `kratt.py` | a body made of objects |
| `werewolf.py` | a beast with a person's body, fur, a pose that is not upright, going on all fours |

- `S` at the top holds the proportions: hands, head, leg length, shoulder width, and `tris`, which scales the triangle count.
- `kit(S, ...)` in `common.py` gives the skeleton, the painters for cloth and metal, a head and gloved hands. Its second argument adds the hero's own bones, such as a cape.
- `add(name, formula, low corner, high corner, triangles, bones, paint)` adds a piece. The shapes to build formulas from are in `clay.py`.
- A human face starts from the measured one in `face.py`. Condamne's first head was rejected and redone this way, so begin there.

What makes it read from the game's camera:

- **Silhouette first.** Exaggerate what defines the hero. Hands, boots and shoulders are larger than life and the waist is drawn in.
- **Few, big folds.** Round on top, sharp in the valley, deeper toward the hem, and never evenly spaced.
- **Real shape for what matters.** Augustine's scar looked like a drawn line until it was sculpted into his face.
- **Keep bone names.** The game looks for `Head` to frame the portrait and for `Weapon` to leave it out when measuring height.

Heroes have about 25,000 triangles and one 2048 colour texture.

## 3. Paint

Light is painted into the texture: one key light from above and in front, dark creases, bright edges, and brighter toward the head. `value` in `common.py` works that out, and a ramp turns it into colour.

- Ramps are in `RAMPS` in `common.py`, seven colours from dark to light. Shift the hue as well as the brightness: shade goes toward violet, light toward warm. Never just add black or white.
- `surface.py` adds the marks of the material, such as twill, leather grain or scratched metal, and says how rough and metallic it is. A new colour needs an entry in `MATERIAL` there.
- Let one colour lead, and keep forearms and calves plain so the eye goes to the chest and head.
- `glow` marks the spots that light up when the hero uses magic.

Build it, inside `sculpt/`:

```
python jacques.py out.pkl              # a quick draft
REPAINT=1 python jacques.py out.pkl    # only the paint again, when no shape changed
python jacques.py out.pkl final        # full quality
python rig.py out.pkl ../models/jacques.glb
```

The last step needs the animations from the next section. Fix proportions before spending time on paint.

## 4. Animate

Make `sculpt/<hero>_moves.py`. It ends in `CLIPS`, which gives each animation its length, frames a second and a function that returns the pose at a moment. The names are in the [models readme](../models/README.md).

- `human.py` holds real runs, walks, stances, an aim and a chop, measured from motion capture, and fits them to the hero's build. Start from those for people, then make them bigger.
- `PACE` is the hero's speed in the game divided by the size they are drawn at, so that feet do not slide. That size is the hero's `HEIGHT` in `scripts/figures.gd` divided by the model's height in metres, without the weapon. `STRIDE` in `scripts/figure.gd` must be the same speed.
- A blow or shot in `attack` must land at the hero's `wind` in `scripts/data.gd`, and in an ability at its `cast`.
- Every hero has a `streak`, the pose they strike in their portrait on a killstreak. Its last two seconds (`ROUND` in `rig.py`) are repeated for as long as the pose is held, so the end has to run into the place two seconds before it: let everything in them swing once, or a whole number of times, in two seconds. `rounded` in `rig.py` does this for what only hangs or trails, such as a cape or a flail. Only the head and chest are seen, so keep the hands and the weapon near the face, and have them look at the viewer.
- After changing only movement, run `python move.py ../models/<hero>.glb`. It takes seconds.

## 5. Put the hero in the game

| What | Where |
| --- | --- |
| Name, role, numbers and abilities | `HEROES` in `scripts/data.gd`. A number that grows is a list of five. `range`, `w` and `cast` must stay plain numbers |
| A label for each new kind of number that grows | `RANKED` in `scripts/data.gd` |
| The order the computer learns in, and what it buys | `LEARN` and `BUILD` in `scripts/data.gd` |
| The innate passive | `innate` in their `HEROES` entry, next to `abilities`. Read its numbers with `gift` in `scripts/game.gd`. A list in it has three entries, for hero levels 1, 7 and 13 |
| What each ability does | `_release` in `scripts/game.gd`, one case for each, named hero plus key, such as `"jacquesQ"` |
| How the computer plays them | `_cast` in `scripts/bots.gd`, and `think` for using abilities on troops or while fleeing |
| The marker while aiming | `aim` on the ability, drawn by `_aim` in `scripts/main.gd` |
| Height, and the colour of their magic | `HEIGHT` and `MAGIC` in `scripts/figures.gd` |
| How long an ability's animation runs on | `REST` in `scripts/figure.gd`. Every hero needs an entry |
| How they take a hit | `TAKES` in `scripts/quirks.gd` |
| What their shots look like | `shot` in their `HEROES` entry, drawn by `shot` in `scripts/figures.gd` |
| What their weapon sounds like where it lands | `LANDS` in `scripts/main.gd` |
| Effects | a script of their own, as `scripts/winds.gd` is for Kratt. Their colours come from `Sides`, see below |
| Ability icons | `sculpt/icons/abilities/<hero>_q.glsl`, `_w`, `_e`, `_r` and `_innate`, all five, painted like the others. See "The abilities' pictures" in the README |
| The face in a match, if the usual framing misses | `FACES` in `scripts/hud.gd`, and `LOW` in `scripts/lane_select.gd` for the lane screen |
| The killstreak pose, if the usual framing misses, and what flies round them then | `POSES` in `scripts/portrait.gd`, and `FLIES` in `scripts/halo.gd`. Every hero and every shape needs an entry in `FLIES` |

The hero and lane screens pick up a new hero from `HEROES`. Each side gets one hero who has `support = true`, and the two sides never the same one (`line_up` in `scripts/game.gd`).

**Red for the enemy.** An ability shows in the hero's own colours when your side used it and in red when the enemy did, whoever the hero is. So never draw it in a fixed colour. `Sides.of(team, colour)` gives the colour back for your side, and for the enemy's a red as light or dark as it, so an effect keeps its dark edge and bright heart. `Sides.mark(team, colour)` gives the plain red instead, for the rings and edges of an effect. `team` is the side of whoever used it, so an event in `scripts/game.gd` that shows an effect has to carry `team`. A model that an ability makes goes through `Figures.dye`. Earth, smoke, wood and steel keep their own colours, and so does the hero. The markers on the ground that show where an ability lands or reaches take `Sides.area(team, id of the hero)`: blue for the player's own, white for a teammate's, red for an enemy's.

To knock somebody back use `shove` in `scripts/game.gd`, and to throw the hero himself, as Wolfe's recoil and leap do, give `h.dash` a speed `v` and a time `t`.

Anything new that hurts or stops someone has to respect Swan's shield and wagons: say where a blow comes from with `from` in `damage`, or give it `over` when it comes from above or out of the ground, and skip its other effects when `guards` or `walled` says it was stopped.

**A hero who changes shape.** What Wolfe turns into is an entry in `FORMS` in `scripts/data.gd`: whatever it names takes the place of the same thing in his `HEROES` entry, abilities included, and the rest stays. `h.form` says which one a hero is in, `change` in `scripts/game.gd` puts them in it and takes them out, and `h.shape()` is the name that models, icons, sounds and the cases in `_release` go by. So read a hero's numbers with `Data.of(h)`, never with `Data.HEROES[h.sub]`, which is always the shape they began in. The innate passive belongs to both.
**A hero who grows.** The Golem's `innate` has `grows`, `stout` and `heavy`. `Data.grown` works out from them what he is at each level: his ranges, widths, health, speed and size. `Data.of(h)` gives those numbers, so aiming, the rules, the computer and the bars all follow without knowing that he grows, as long as they ask it and not `HEROES`. The figure is drawn larger by `Data.size`.

**A key that does something else the second time.** While the Golem holds somebody, `Data.of(h)` puts `then` from his W in place of the ability itself. It costs nothing and does not wait for the recharging, and the aiming marker and the computer read its range from it.

**Aiming at one enemy.** An ability with `prey` in `HEROES` is cast on one enemy of any kind, whoever is nearest the cursor, heroes first. `use` finds them with `single_out`, and in `_release` they are `c.lock`. Kalthoff's Rapid Fire is made that way.

**Something a hero builds.** Kalthoff's turrets are units of the kind `troop` that are called `turret`, with `maker` for whose they are and `life` for how long they still run. So they can be attacked, healed and hurt like a troop, and they are sent to everyone by themselves. Nothing may move one: whatever pushes, pulls or carries units has to leave them out.

**Carrying someone.** `grip` on a hero is whom they hold and for how long, and `held` on that unit is who holds them. Use `let_go` in `scripts/game.gd` to end it, whatever the reason. Whoever is held can't walk, recall, leap or be pushed, and `_hurl` sends them flying. Anything new that moves a unit has to look at `held` first.

**Stopping someone. What one hero does to another is a rule for everyone in `scripts/game.gd`, with the sign that shows it already drawn: `slow`, `weaken` (they deal less damage), `silence` (they can't use abilities, and lose the one they are winding up), and `stun` on the unit. Use these before making a new one. Nothing in them belongs to one hero.

**Online.** On a friend's computer `Game` never runs: everything they see is rebuilt from the state and the events the host sends. New state is sent by itself as long as it follows the few rules in [playing-together.md](playing-together.md). Read them before writing an ability.

Then add the hero to both readmes, and take them off [planned-heroes.md](planned-heroes.md).

## 6. Check

Look at pictures after every step: front, side, back, face, moving, attacking, and from the game's own camera. Most mistakes only show from there. The full commands are under Test in the [main readme](../README.md).

1. `tests/hero_pictures.gd` for the model, `tests/hero_film.gd` for every animation, `tests/side_pictures.gd` for their abilities from your side and from the enemy (with `own`, from you instead of a teammate), `tests/face_pictures.gd` for the portrait, and `tests/streak_pictures.gd` for the killstreak pose.
2. Add a scene to `tests/drive.gd` that uses each ability in the real game.
3. Add the hero's rules to `tests/rules_test.gd` and run it. It already checks that every hero's numbers, labels and learning order are complete.
4. Run `tests/net_test.gd`. It compares what a friend's computer shows with the host's match.
5. `tests/sim_test.gd` plays the computer against itself. Compare the new hero with the others over several matches before calling them balanced.

## Outfits

An outfit is another thing to wear for a hero who is already in the game. It is the hero's own sculpt with some pieces left out, some dyed and new ones put on, so it takes a fraction of the work.

1. Choose something this hero would really put on: clothes of their own time, from the place or the story they come from. A different silhouette tells it apart from the game's camera, a different color alone does not. Players have to know the hero at a glance, so keep the face, the weapon and the way they move.
2. Write `sculpt/outfits/<hero>_<id>.py`. Its `build()` begins with `dress(hero, without=[...])`, and the top of `sculpt/outfit.py` explains the rest. Feathers, fur, straps and swords are there ready to use. Use only the bones the hero has, and keep their proportions: the animations were made for both. Keep hats modest, with a brim about twice as wide as the head and nothing much higher than one more head on top; `smaller()` shrinks one that came out too big.
3. Build it with `python outfit.py <hero>_<id>` in `sculpt/`. Look at it in the walk and in every attack before you bake the final one: new skirts and cloaks are where knees and hands come through. A hero who changes shape needs one file for each shape with the same id, as `wolfe_redhood.py` and `werewolf_redhood.py`; the wardrobe shows both.
4. Add a line to `LIST` in `scripts/skins.gd`. The wardrobe, the portraits, the accounts and the computer players follow from it. Never change an id afterwards.
5. What the hero throws or builds can match: `golem_boulder_stove.py` and `kalthoff_turret_jack.py` are examples, and `GEAR` in `scripts/skins.gd` has to name the usual model. It must be as large as that one, because players judge by it where it will hit.
6. Run `tests/skins_test.gd`, and look at `tests/wardrobe_pictures.gd`.
