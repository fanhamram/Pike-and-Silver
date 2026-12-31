# Sculpted models go here

Drop a `.glb` file in this folder with one of the names below and the game uses it instead of the plain stand-in.
No code needs to change. Godot imports it the next time the project is opened.

| File | What it is |
| --- | --- |
| `jacques.glb`, `augustine.glb` | the heroes |
| `pike_0.glb`, `shot_0.glb`, `cannon_0.glb` | The Pantheon's troops |
| `pike_1.glb`, `shot_1.glb`, `cannon_1.glb` | The Balance's troops |
| `tower1_0.glb`, `tower2_0.glb`, `guardian_0.glb`, `circle_0.glb`, `throne_0.glb` | The Pantheon's structures (`_1` for The Balance) |
| `sprite.glb`, `stump.glb` | neutral creatures |

**Size and direction.** Any size works, because the game scales each model to the right height. The model should stand
upright and face forward the usual glTF way (+Z). In Blender that means facing the front view (Numpad 1).

A mesh whose name begins with `Weapon` is left out of that measurement, so a long weapon does not shrink its owner.

**Animations.** Name them `idle`, `walk`, `attack`, `ability_q`, `ability_w`, `ability_e`, `ability_r` and `stun`.
Any that are missing fall back to `attack` or `idle`, and a model with no animations simply stands still.

**Budget.** For a low poly look at this camera height, about 2,000 to 4,000 triangles for a hero and 500 to 1,000 for a
troop is plenty. For comparison, Valve's limits for the far-away version of Dota 2's Axe add up to about 4,400
(https://dota2.com/workshop/requirements/axe). One 1024 or 2048 colour texture per model is enough.
