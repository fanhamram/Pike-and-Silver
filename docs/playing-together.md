# Playing together

How a match with friends works, and what new code has to do so that it works for them too.

One player hosts. Only their computer plays the match (`scripts/game.gd`), 30 steps a second. After every step it tells each side what changed, and only what that side can see. The other computers rebuild a `Game` from that, and everything that draws (`world.gd`, `hud.gd` and the effects) reads it as if it were their own.
It uses Godot's own multiplayer: `@rpc` functions over ENet, UDP port 16220.

| Script | What it does |
| --- | --- |
| `scripts/net.gd` | Hosting, joining, the lobby, and every `@rpc` function |
| `scripts/friends.gd` | The screens for it |
| `scripts/feed.gd` | At the host: finds what changed and who may know |
| `scripts/mirror.gd` | At the others': rebuilds the match, and moves things on between two messages |
| `scripts/wire.gd` | Packs it small. Its `version()` keeps different versions of the game from playing together |
| `scripts/press.gd` | Ability presses that come a little too early, for every player |

## Rules for new abilities and effects

Nothing has to be registered. State is sent by itself if it follows these:

- Keep all state in the fields of `Unit`, in `g.projs`, in `g.zones`, or in an event sent with `g.emit`. Only numbers, text, true or false, `Vector2`, lists, dictionaries and units may be in there, never nodes or functions.
- Fields only heroes have go below `bot` in `scripts/unit.gd`.
- A new variable of `Game` itself that is drawn from goes in `SHARED` in `scripts/feed.gd`.
- Drawing code works from state and events alone. It never changes a unit or the match, and never calls a function of `Game` that does.
- Every zone has its own `id` (`uid += 1`) and all its keys from the start. Keys that drawing adds later stay where they are.
- The notes `hit`, `cast` and `trampled` inside an ability's dictionary stay at the host (`NOTES` in `scripts/feed.gd`).
- Events carry ids, not units. An event about a hero carries `id`, `pos` and `team`, so that the other side only hears of what it can see.
- Never use `heroes[0]` or `team == 0` for "the player". Who the player is, is `me`, and only `main.gd`, `world.gd` and `hud.gd` know it.
- A shot flies by its `vel`, or toward `homing`, `lock` or `hop` at the speed `sp`. Anything that moves another way needs a line in `_fly` in `scripts/mirror.gd`.
- A new key or order goes through `give` in `scripts/main.gd`, and has to be listed in `ORDERS` and handled in `order` in `scripts/net.gd`, which checks it: never trust what another computer sends. Q, W, E and R already work.

Then run `tests/net_test.gd`. It names every field that differs between the host and the others.

## Numbers

Measured with six a side, for each player who joins: about 12 kilobytes a second. A step costs the host about 2 ms for the match and 2 ms for each side that somebody joined.
On a line with 60 ms delay, 25 ms of unevenness and 4% of packets lost, matches stayed complete and about 5 steps (a sixth of a second) behind.
