# Planned heroes

Everyone in the design document is in the game now. A hero who is designed but not built yet goes here, with what the designer decided, what is still open, and what was chosen for them in the meantime. How to build one is in [making-a-hero.md](making-a-hero.md), with the rules every hero follows.

## Kalthoff's abilities are only a suggestion

Kalthoff can be played, but the designer never said what he should do beyond this:

- "Coming from the Kalthoff family of gunsmiths, he is here to test out his newest invention, a high capacity musket." (the design document)
- He does his damage at shorter range than Jacques.
- He builds turrets to support him. They have low health, and enemies can target them.
- His gun never reloads, because nothing in the game does.
- He wears a dirty apron, covered in grease, over the clothes of a burgher of the time.

The rest was **chosen by Claude**, every name and number included, so it changes as soon as the designer says otherwise:

| Key | Name | What it does |
| --- | --- | --- |
| innate | Never Reloads | he shoots while walking, for a part of his damage that grows with his level |
| Q | Rapid Fire | a quick burst of shots at one enemy |
| W | Clockwork Turret | a turret for 30 seconds. One can stand at the first rank and three at the last. They shoot his target first, otherwise the nearest enemy |
| E | Powder Keg | a keg that he throws. It blows up and throws enemies back |
| R | Overwound | he and his turrets shoot twice as fast for a few seconds |

All of it is in his entry in `HEROES` in `scripts/data.gd`, with `KALTHOFF` and `TURRET` there for what does not grow.

## Ruthven, and what the designer decided about him

The designer asked for "a British naval officer who is a vampire as a duelist, ult swaps health bars (up to a point)", and "Passive is lifesteal". The rest was **chosen by Claude** and changes as soon as the designer says otherwise, his name too:

| Key | Name | What it does |
| --- | --- | --- |
| innate | The Thirst | a part of the damage he does comes back to him as health |
| Q | Lunge | across a gap in no time, through foot soldiers, up to the first hero. A hit gives half of the recharge back |
| W | Riposte | turns aside everything from the front for a moment, and stuns whoever struck him from close by |
| E | Satisfaction | throws his glove at somebody. For a few seconds he hurts them more, and everyone else hurts him less |
| R | A Fair Exchange | trades health bars with an enemy. "Up to a point" was taken to mean that only so much of a bar can change hands |

## How many there are

The design document names eleven heroes. Corvino, Golem and Ruthven, whom the designer added later, make fourteen, and a match of six on each side has room for twelve. So everybody in it is somebody else, and two heroes sit out.
