# BETTER ARMOR - engineer level

## The game's data model
Arthur is one record in RAM. Three bytes matter:

| Byte | Meaning |
|---|---|
| tier | 0 old man (a magician's curse), 1 boxers, 2 steel, 3 gold |
| spare hits | 1 in steel **and** in gold, 0 in boxers |
| form | 1 normal, 2 gold |

Enemy contact subtracts 1 from "spare hits". If the result is negative Arthur dies, otherwise the hit handler runs. That handler does not look at the tier when it chooses the result: it always writes "boxers". So gold was never worth more than one hit.

## The change
Two small detours in the hit handler, both active only when the option is on and the tier is gold:

1. **Result.** Write tier = steel and form = normal, and give the spare hit back. The next hit then follows the untouched steel -> boxers code, and the one after that is the untouched death.
2. **Picture.** The original shows Arthur in boxers while he is thrown back. For a gold hit it now uses a leap pose in steel armor instead.

## Why there is no graphics reload
A console sprite normally needs its picture ("tiles") and colours ("palette") loaded into video memory. This game streams Arthur's current picture there from an animation frame number, and all tiers share one set of colours. Frames are laid out as `tier * 22 + pose`, and that offset is recomputed from the tier byte every frame. Setting the right tier and frame number is therefore enough.

## Gold magic
The charge is a small state machine behind an "enabled" flag. The original handler clears the flag and hides the meter. The step-down also clears the charge level, phase and flags, so nothing is left over while Arthur is in steel. Picking up gold again runs the game's own setup.

## What was left alone
Knockback, mercy time, weapon drop, respawning and stage starts. They run after or outside the two detours. The stage-start code already keeps gold as gold and sets everything else to steel.

## Trade-offs
- The recoil pose in steel is a borrowed leap frame; the game has no "thrown back in armor" drawing.
- The flying armor pieces are still gold, because the pieces are created before the tier changes. That suits a gold armor breaking.

## Testing
`tools/t_armor.py` lets real enemies hit Arthur in stage 1. It checks each step with the option on and off, and compares ORIGINAL with the unmodified game byte for byte in RAM, starting in gold armor. Gold is given by setting the tier while the stage loads, not by opening a chest.
