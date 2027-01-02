# Planned heroes

Heroes that are designed but not in the game yet. How to build one is in [making-a-hero.md](making-a-hero.md), with the rules every hero follows.

Each has three parts. **From the design document** is the original text. **Decided since** is what the designer added later. **Still open** has to be answered before the hero is built, so ask rather than guess. Names of abilities are open for every one of them, and so is every number that is not under **Decided since**.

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
- As a man he has a wolf's left arm and wears a hunting outfit. The werewolf wears the same outfit, and runs on all fours, but in a human way.
- The werewolf form is his ultimate. It lasts 12 seconds at the first rank and 22 at the last, then goes on cooldown. He can end it early.
- While it lasts, it replaces his abilities with others.
- As a man, his normal attack is a shotgun blast.
- His three basic abilities as a man:
  - He throws a net that slows everyone where it lands.
  - He fires a heavy blast whose recoil throws him backward.
  - He claws everyone close in front of him with the wolf arm, and knocks them back.
- He senses enemies below 25% health, and deals more damage to them.
- As a werewolf he leaps, mauls an enemy, which silences them, and howls, which stuns for 0.2 seconds.

**Still open**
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
- Whoever is silenced cannot use any ability, magic or not.

- His silence lasts 1 second at the first rank and 2 at the last. It stops an ability that is winding up, but not passives.
- One shot makes an enemy deal less damage, and another burns their mana.
- His ultimate is a circle where no enemy can use abilities.
- His innate passive: he does more damage to anyone who just used an ability.

**Still open**
- Nothing about what his abilities do, only their names and the remaining numbers.

**To plan for:** nothing in the game silences yet, and the werewolf's maul needs it too, so the rule has to be made, along with a sign that shows who is silenced.

## The twelfth hero

The design document names eleven heroes, and a match has six on each side. So even with everyone built, one hero has to appear twice unless a twelfth is added. Whether there will be one is not decided.
