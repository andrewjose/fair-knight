# JUMP HEIGHT (Fair Knight NES v0.6.4) - for players

In the original game every jump is the same: once Arthur leaves the ground he always climbs the same distance, even if you only tapped the button.

With **JUMP HEIGHT: VARIABLE** the jump button decides how high you go:
- **Hold the button** the whole way up: the normal full jump, exactly like the original game.
- **Tap the button**: a short hop, a bit under half the height of a full jump (14 pixels instead of 32), and Arthur is back on the ground in less than half the time.
- **Let go partway up**: Arthur stops climbing soon after, so the longer you hold, the higher you go (about 14, 21, 27 or 32 pixels).

That lets you hop over small things and step under enemies without flying into them, and you can always get the full jump by holding the button.

With **JUMP HEIGHT: ORIGINAL** every jump is the full original jump, whatever you do with the button.

The KNIGHT and LEGEND presets use VARIABLE; the ORIGINAL preset uses ORIGINAL. You can change it any time: on the title screen open FAIR KNIGHT OPTIONS (the row is called JUMP HEIGHT, right under AIR LANCE). Changing it by hand shows the preset as CUSTOM; SELECT goes back to the preset.

Good to know:
- The game only reads the button 20 times a second, so a tap shorter than a blink can still give the hop, and the shortest hop is always the 14-pixel one (a jump never gets smaller than that).
- It works the same on the ground, while walking and in the 60 FPS builds.
- The OPTIONS page now has one more row. With every option on the playtest build (FPS 60 and COLOURS too) it has 15 rows, and the one-line explanation moved one row down so nothing overlaps.
