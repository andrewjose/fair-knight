# Fair Knight (NES) v0.6.3 - AIR LANCE, in plain language

Draft written with T3 (2026-12-17). On promotion this becomes the AIR LANCE section of `docs/FPS60-COLOURS-plain.md`.

## What was wrong
When Arthur throws his lance in the middle of a jump, the original game shows him dropping down for a moment, about the
height of his head, and then popping back up. He does not really move: where he lands, where the lance flies and what
can hit him are all the same. It only looks like a hiccup in the jump.

## The new option: AIR LANCE (OPTIONS, the row under QUICKSTAND)
- **ALIGN** (KNIGHT and LEGEND): Arthur stays at the height of his jump while he throws. Only his arm moves.
- **TUCKED**: Arthur keeps his curled-up jump pose while the lance flies. No throwing pose in the air at all.
- **ORIGINAL** (ORIGINAL preset): the original look, with the dip.

It only changes how the throw looks. The game plays exactly the same in all three settings. Throws while standing or
crouching on the ground look the same as before.

## What to look at when you play
1. Jump straight up and throw at the top of the jump: with ALIGN his feet stay level, with ORIGINAL they drop.
2. The same while running left and right, with and without armour.
3. Throw from the ground and from a crouch: no change in any setting.
4. Change AIR LANCE on the OPTIONS screen: the preset name turns to CUSTOM; SELECT puts it back.

Picture strips (each AIR LANCE setting, the no-fire jump above the jump with a throw): `quickstand-work/tests-v063/strips/`.
