# Planned heroes

Heroes that are designed but not in the game yet. How to build one is in [making-a-hero.md](making-a-hero.md), with the rules every hero follows.

Each has three parts. **From the design document** is the original text. **Decided since** is what the designer added later. **Still open** has to be answered before the hero is built, so ask rather than guess. Names of abilities and all numbers are open for every one of them.

| Hero | Fights | In short |
| --- | --- | --- |
| [The Green Man](#the-green-man) | Melee | slows with brambles, pulls himself in with vines and drains |
| [Wolfe](#wolfe) | Both | blunderbuss, and a werewolf for a limited time |
| [Kalthoff](#kalthoff) | Ranged | fast gun at shorter range, builds turrets |
| [Jacinto](#jacinto) | Ranged | silences and weakens enemies, mages above all |

## The Green Man

**From the design document:** "A wild spirit of the forest, has interacted with humans for centuries, deploys large masses of bramble to slow his enemies down, latches onto them with his vines to pull him towards them and drain them of his health."

**Decided since**
- The vines pull him to the enemy, not the enemy to him.

**Still open**
- Does the health he drains heal him?
- What is his ultimate?
- How does he look different from Leshy, who is already the game's forest spirit?

## Wolfe

**From the design document:** "Johann Von Wolfe is a grizzled veteran afflicted with Lycanthropy, armed with a blunderbuss, he can turn into his Werewolf form to leap at his foes, mauling them."

**Decided since**
- The werewolf form lasts a limited time, then goes on cooldown.
- While it lasts, it replaces his abilities with others.

**Still open**
- Is the form his ultimate, or a basic ability?
- How long does it last, and can he end it early?
- What are his abilities in each form, besides the leap?

**To plan for:** he needs two models, two sets of animations and two sets of abilities. No hero in the game changes form yet.

## Kalthoff

**From the design document:** "Coming from the Kalthoff family of gunsmiths, he is here to test out his newest invention, a high capacity musket"

**Decided since**
- He wears a dirty apron, covered in grease.
- He does his damage at shorter range than Jacques.
- He builds turrets to support him. They have low health, and enemies can target them.
- His gun never reloads, because nothing in the game does.
- He has a model: `models/kalthoff.glb`, made by `sculpt/kalthoff.py` and `kalthoff_moves.py`. He stands, walks, attacks (the ball leaves 0.14 seconds into `attack`), is stunned and dies. Jason chose what he looks like: a court gunmaker, tall and elegant, with a feathered hat, a lace collar and fine clothes that the filthy apron is ruining. His colors (ivory, mulberry and gold) and his face are suggestions.
- His turret has one too: `models/kalthoff_turret.glb`, made by `sculpt/kalthoff_turret.py` and `kalthoff_turret_moves.py`. A small clockwork gun on a wooden tripod. It was a suggestion, and Jason likes it. It can be set up (`plant`), shoot (as `attack` starts) and fall apart (`die`).

**Still open**
- How many turrets can stand at once, and for how long?
- Do they shoot whatever is near, or what he shoots?
- What are his other abilities, and his ultimate?

**To plan for:** the name `Turret` is taken in the code. `scripts/turret.gd` is the part of a tower that turns toward its target. It turns every bone directly under `Root`, and the tripod must stay put, so it has to skip the turret's `Stand` bone.

## Jacinto

**From the design document:** "A Spanish inquisitor specialised in disarming mages, armed with two flintlock pistols, specialized in silencing abilities and debuffing enemies."

**Decided since**
- Whoever is silenced cannot use any ability, magic or not.

**Still open**
- How long does a silence last, and does it also switch off passives or stop an ability that is already winding up?
- Which debuffs does he give, besides silence?
- What is his ultimate?

**To plan for:** nothing in the game silences yet, so the rule has to be made, along with a sign that shows who is silenced.

## The twelfth hero

The design document names eleven heroes, and a match has six on each side. So even with everyone built, one hero has to appear twice unless a twelfth is added. Whether there will be one is not decided.
