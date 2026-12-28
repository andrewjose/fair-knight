| Fair Knight (Genesis) - shared constants. GNU as, m68k MIT/Motorola mix, --register-prefix-optional.
| Settings live in RAM the game never touches after boot ($FF5A00 block; boot clears it to 0 = KNIGHT).
        .equ FK_RAM,     0xFF5A00
        .equ FK_SET,     FK_RAM+0     | byte: inverted option bits, 0 = Fair Knight behaviour
        .equ FK_PRESET,  FK_RAM+1     | byte: 0 KNIGHT, 1 LEGEND, 2 ORIGINAL, 3 CUSTOM
        .equ FK_SET2,    FK_RAM+2     | byte: more option bits (same scheme)
        .equ FK_CUR,     FK_RAM+3     | byte: FAIR KNIGHT page cursor
        .equ FK_DROPOBJ,FK_RAM+6     | long: item object relaunched by WEAPON DROP (keeps its weapon on landing)
        .equ FK_TMP,     FK_RAM+4     | byte scratch (weapon drop)
| FK_SET bits (1 = original game behaviour); bits 4-7 are unused (no secrets feature, no endgame aid on Genesis)
        .equ FKB_KNOCK,  0            | 0: no knockback on a hit
        .equ FKB_MERCY,  1            | 0: long mercy (240 frames)
        .equ FKB_WDROP,  2            | 0: old weapon dropped toward the stage start
        .equ FKB_AIR,    3            | 0: full air control
| FK_SET2 bits
        .equ FKB_LADDER, 0            | 0: ladder safety
        .equ FKB_JUMP,   1            | 0: JUMP HEIGHT VARIABLE (release the jump button to cut the jump), 1: ORIGINAL
        .equ FKB_ARMOR,  2            | 0: BETTER ARMOR ON (gold armour steps down to steel, not to boxers), 1: original
        .equ FK_JACT,    FK_RAM+10    | byte: 1 while a player jump is rising (set on its first airborne frame, cleared at the apex)
| Arthur's armour tier (+$12 of his record): 0 old man (magician curse), 1 boxers, 2 steel, 3 gold
        .equ TIER_BOXER, 1
        .equ TIER_STEEL, 2
        .equ TIER_GOLD,  3
        .equ FR_STEELHOP, 2*22+6      | animation frame 50: steel armour, leap pose (frames = 22 per tier + pose)
| JUMP HEIGHT tuning (8.8 fixed point px/frame, vertical speed, up is positive)
        .equ JMIN,       4*56         | the first 4 frames of a jump can never be cut (gravity is 56/frame)
        .equ JCAP,       0x0180       | after a cut the rise speed is capped at 1.5 px/frame (about 5 px more climb)
