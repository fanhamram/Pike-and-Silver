# Planned heroes

Heroes that are designed but not in the game yet. How to build one is in [making-a-hero.md](making-a-hero.md), with the rules every hero follows.

Each has three parts. **From the design document** is the original text. **Decided since** is what the designer added later. **Still open** has to be answered before the hero is built, so ask rather than guess. Names of abilities and all numbers are open for every one of them.

Osman is not on this page because he is already being added, in [pull request 17](https://github.com/fanhamram/Pike-and-Silver/pull/17).

| Hero | Fights | In short |
| --- | --- | --- |
| [The Green Man](#the-green-man) | Melee | slows with brambles, pulls himself in with vines and drains |
| [Wolfe](#wolfe) | Both | blunderbuss, and a werewolf for a limited time |
| [Kalthoff](#kalthoff) | Ranged | fast gun at shorter range, builds turrets |
| [Jacinto](#jacinto) | Ranged | silences and weakens enemies, mages above all |
| [Swan](#swan) | Support | links his armor to allies, catches those who flee |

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
- He does his damage at shorter range than Jacques.
- He builds turrets to support him. They have low health, and enemies can target them.
- His gun never reloads, because nothing in the game does.

**Still open**
- How many turrets can stand at once, and for how long?
- Do they shoot whatever is near, or what he shoots?
- What are his other abilities, and his ultimate?

**To plan for:** the name `Turret` is taken in the code. `scripts/turret.gd` is the part of a tower that turns toward its target.

## Jacinto

**From the design document:** "A Spanish inquisitor specialised in disarming mages, armed with two flintlock pistols, specialized in silencing abilities and debuffing enemies."

**Decided since**
- Whoever is silenced cannot use any ability, magic or not.
- He blends the look of a friar with that of Cromwell in the 1970 film.
- His model is finished: `models/jacinto.glb`, made by `sculpt/jacinto.py` and `jacinto_moves.py`. He stands, walks, shoots, is stunned and dies. The ball leaves the barrel 0.2 seconds into `attack` (his right hand) and `attack_left` (his left), so the game can let the two take turns. What is left is his abilities with their animations, and his line in `HEROES`.

**Still open**
- How long does a silence last, and does it also switch off passives or stop an ability that is already winding up?
- Which debuffs does he give, besides silence?
- What is his ultimate?

**To plan for:** nothing in the game silences yet, so the rule has to be made, along with a sign that shows who is silenced.

## Swan

**From the design document:** "A believer in the old hussite faith, Swan links his armor to his allies, making use of his large tower shield to sustain him from blows and making use of his flail to catch enemies on the retreat."

**Decided since**
- The link gives allies his armor. It does not share damage.
- Each rank shares more of his armor and lets more allies receive it.

**Still open**
- How many allies does it reach at the first rank and at the last, and does he lose the armor he shares?
- Does the shield block from the front only?
- Does the flail pull, slow or hold whoever it catches?
- What is his ultimate?

**To plan for:** he would be the second support. `line_up` in `scripts/game.gd` only ever gives a side the first one it finds, so it has to learn to choose.

## The twelfth hero

The design document names eleven heroes, and a match has six on each side. So even with everyone built, one hero has to appear twice unless a twelfth is added. Whether there will be one is not decided.
