# Planned heroes

Heroes that are designed but not in the game yet. How to build one is in [making-a-hero.md](making-a-hero.md), with the rules every hero follows.

Each has three parts. **From the design document** is the original text. **Decided since** is what the designer added later. **Still open** has to be answered before the hero is built, so ask rather than guess. Names of abilities are open for every one of them, and so is every number that is not under **Decided since**.

Osman is not on this page because he is already being added, in [pull request 17](https://github.com/fanhamram/Pike-and-Silver/pull/17).

| Hero | Fights | In short |
| --- | --- | --- |
| [The Green Man](#the-green-man) | Melee | slows with brambles, pulls himself in with vines and drains, revives a fallen ally |
| [Wolfe](#wolfe) | Both | blunderbuss, and a werewolf for a limited time |
| [Kalthoff](#kalthoff) | Ranged | fast gun at shorter range, builds turrets |
| [Jacinto](#jacinto) | Ranged | silences and weakens enemies, mages above all |
| [Swan](#swan) | Support | links his armor to allies, catches those who flee |

## The Green Man

**From the design document:** "A wild spirit of the forest, has interacted with humans for centuries, deploys large masses of bramble to slow his enemies down, latches onto them with his vines to pull him towards them and drain them of his health."

**Decided since**
- He is a human mass of vines, leaves and bark, in autumn colors. That sets him apart from Leshy, who is bone.
- The vines pull him to the enemy, not the enemy to him.
- The health he drains heals him.
- His third ability slams the ground and stuns every enemy it hits.
- His ultimate goes off by itself. When an ally falls within its radius, or he does, they are revived after 3 seconds with half their health. It revives one hero, then has a 90 second cooldown. Each rank widens the radius, and the last one shortens the cooldown to 80 seconds.
- His innate passive: he moves and attacks faster for 3 seconds after leaving brush.

**Still open**
- Nothing about what his abilities do, only their names and the remaining numbers.

## Wolfe

**From the design document:** "Johann Von Wolfe is a grizzled veteran afflicted with Lycanthropy, armed with a blunderbuss, he can turn into his Werewolf form to leap at his foes, mauling them."

**Decided since**
- As a man he has a wolf's left arm and wears a hunting outfit. The werewolf wears the same outfit, and runs on all fours, but in a human way.
- The werewolf form is his ultimate. It lasts 12 seconds at the first rank and 22 at the last, then goes on cooldown. He can end it early.
- While it lasts, it replaces his abilities with others.
- As a man, his normal attack is a shotgun blast.
- He senses enemies below 25% health, and deals more damage to them.
- As a werewolf he leaps, mauls an enemy, which silences them, and howls, which stuns for 0.2 seconds.

**Still open**
- What are his three basic abilities as a man?
- Is sensing the wounded his innate passive, and does it also work as a werewolf?

**To plan for:** he needs two models, two sets of animations and two sets of abilities. No hero in the game changes form yet.

## Kalthoff

**From the design document:** "Coming from the Kalthoff family of gunsmiths, he is here to test out his newest invention, a high capacity musket"

**Decided since**
- He wears a dirty apron, covered in grease.
- He does his damage at shorter range than Jacques.
- He builds turrets to support him. They have low health, and enemies can target them.
- His gun never reloads, because nothing in the game does.

**Still open**
- How many turrets can stand at once, and for how long?
- Do they shoot whatever is near, or what he shoots?
- What are his other abilities, his ultimate and his innate passive?

**To plan for:** the name `Turret` is taken in the code. `scripts/turret.gd` is the part of a tower that turns toward its target.

## Jacinto

**From the design document:** "A Spanish inquisitor specialised in disarming mages, armed with two flintlock pistols, specialized in silencing abilities and debuffing enemies."

**Decided since**
- He blends the look of a friar with Cromwell from the film.
- Whoever is silenced cannot use any ability, magic or not. Wolfe's werewolf silences too.

**Still open**
- How long does a silence last, and does it also switch off passives or stop an ability that is already winding up?
- Which debuffs does he give, besides silence?
- What is his ultimate, and his innate passive?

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
