; colours_tables.inc  (ca65)  -- Fair Knight NES, COLOURS: ARCADE hand-tuned palette tables (Tier A).
; Generated 2026-12-15 by colours-work/palette-tables/tools/emit.py from final.py. Headless emulator (cynes) render verified only; NOT Mesen, NOT a CRT.
; Each BG table is 16 bytes = 4 BG palettes x (backdrop $0F + 3 colours), read via the pointer table $801C (banks 1,2,3).
; The game re-queues the whole BG palette from ROM every 12 frames ($D323 -> $D871), so only these table contents matter.
; Sprite tables: $CB26 (all play) and $CB36 (final room). Only change vs original: SP1 slot 1 $20 -> $32 (Arthur armour silver-blue).
; Bank / CPU address / file offset of each original table are in the comment next to orig_bg_tN. Replace those 16 bytes with colours_bg_tN.

; ---- T0: 1A graveyard (sec 0). HAND-TUNED (kept from prototype)
;      BG0 dirt/trunks/ladder 07 17 19 | BG1 grass 0A 19 28 | BG2 tombstones/fence/mountains 2D 00 10 | BG3 grass+fence mix 10 00 19
colours_bg_t0:
    .byte $0F, $07, $17, $19, $0F, $0A, $19, $28, $0F, $2D, $00, $10, $0F, $10, $00, $19

; ---- T1: 1B forest/water (sec 1). HAND-TUNED (kept)
;      BG0 trees/ground 07 17 19 | BG1 grass+canopy 0A 19 28 | BG2 water/stones 02 1C 2C | BG3 trees/ground 07 17 27
colours_bg_t1:
    .byte $0F, $07, $17, $19, $0F, $0A, $19, $28, $0F, $02, $1C, $2C, $0F, $07, $17, $27

; ---- T2: 1C forest + house (sec 2). house decided here
;      BG0/BG1/BG3 as 1B | BG2 = the green house -> grey stone 00 10 2D (no arcade equivalent; arcade-like grey stone)
colours_bg_t2:
    .byte $0F, $07, $17, $19, $0F, $0A, $19, $28, $0F, $00, $10, $2D, $0F, $07, $17, $27

; ---- T3: 2A ice towers (sec 3)
;      BG0 bottom strip -> water-blue 02 11 2C (arcade has water there) | BG1 ice ledges/tower light 1C 2C 30 | BG2 tower bricks 02 1C 2C | BG3 small details 17 19 29
colours_bg_t3:
    .byte $0F, $02, $11, $2C, $0F, $1C, $2C, $30, $0F, $02, $1C, $2C, $0F, $17, $19, $29

; ---- T4: 2B/2C town (sec 4, 5)
;      BG0 grey/brown building + stone floor: 07 10 00 (brown-grey like arcade 2C walls; ramp dark->light kept) | BG1 roof+windows 07 0B 10 (arcade teal roof) | BG2 water 02 11 2C | BG3 orange brick 07 17 27 (darker than proto, arcade brick 884400)
colours_bg_t4:
    .byte $0F, $07, $10, $00, $0F, $07, $0B, $10, $0F, $02, $11, $2C, $0F, $07, $17, $27

; ---- T5: 2D mountain gate (sec 6). NO ARCADE FRAME: chosen from the 2B/2C town family
;      BG0 ground edge 07 10 00 | BG1 hill 07 00 10 (brown-grey stone, was olive) | BG2 door 00 10 10 (kept: grey metal) | BG3 brick 07 17 27 (unused here, same as T4)
colours_bg_t5:
    .byte $0F, $07, $10, $00, $0F, $07, $00, $10, $0F, $00, $10, $10, $0F, $07, $17, $27

; ---- T6: 3A/3B caves (sec 7, 8)
;      BG0 stalactites/back wall 07 17 10 | BG1 07 17 10 | BG2 blue rock -> dark teal 0B 0C 1C | BG3 floor/ladder 07 17 27
colours_bg_t6:
    .byte $0F, $07, $17, $10, $0F, $07, $17, $10, $0F, $0B, $0C, $1C, $0F, $07, $17, $27

; ---- T7: 4A cave (sec 9)
;      BG0 07 17 27 | BG1 brown column 17 09 07 | BG2 blue rock -> dark teal 0B 0C 1C | BG3 07 17 27
colours_bg_t7:
    .byte $0F, $07, $17, $27, $0F, $17, $09, $07, $0F, $0B, $0C, $1C, $0F, $07, $17, $27

; ---- T8: 4B lava cave (sec 10)
;      BG0 ceiling/gate 07 17 10 | BG1 lava fill dark red 16, flames 27 | BG2 back wall 07 27 17 | BG3 floor 07 17 10
colours_bg_t8:
    .byte $0F, $07, $17, $10, $0F, $16, $27, $07, $0F, $07, $27, $17, $0F, $07, $17, $10

; ---- T9: 5 castle (sec 11)
;      BG0 pink platforms -> mauve-grey 05 10 15 | BG1 stone+ladders 2D 00 10 | BG2 olive rock tower -> warm grey 07 00 10 | BG3 platform/ladder tops 05 10 15
colours_bg_t9:
    .byte $0F, $05, $10, $15, $0F, $2D, $00, $10, $0F, $07, $00, $10, $0F, $05, $10, $15

; ---- T10: 6 castle (sec 12). Same as T9
;      same roles as T9
colours_bg_t10:
    .byte $0F, $05, $10, $15, $0F, $2D, $00, $10, $0F, $07, $00, $10, $0F, $05, $10, $15

; ---- T11: Final room (sec 13)
;      BG0 00 10 2D | BG1 stone wall 2D 00 10 | BG2 throne/pillars 06 10 00 | BG3 curtain 00 2D 06
colours_bg_t11:
    .byte $0F, $00, $10, $2D, $0F, $2D, $00, $10, $0F, $06, $10, $00, $0F, $00, $2D, $06

; ======== sprites
; SP0 zombie hoods/lances/score, SP1 Arthur armour/zombie bodies/money bag, SP2 skin, SP3 plant + HUD TIME/1UP (unchanged, stays readable)
colours_spr_normal:   ; $CB26 (file 0x1CB36)
    .byte $0F, $16, $20, $12, $0F, $32, $16, $0F, $0F, $18, $36, $16, $0F, $16, $20, $2B

colours_spr_final:    ; $CB36 (file 0x1CB46) final room
    .byte $0F, $16, $20, $13, $0F, $32, $16, $0F, $0F, $18, $36, $16, $0F, $0F, $20, $13

; ======== originals (unchanged ROM bytes) so the build can emit both sets
orig_bg_t0:   ; bank 1 $83E8 file 0x043F8
    .byte $0F, $07, $18, $1A, $0F, $18, $1A, $2A, $0F, $01, $00, $10, $0F, $10, $00, $1A
orig_bg_t1:   ; bank 1 $83F8 file 0x04408
    .byte $0F, $07, $18, $1A, $0F, $18, $1A, $2A, $0F, $01, $00, $10, $0F, $07, $18, $28
orig_bg_t2:   ; bank 1 $8408 file 0x04418
    .byte $0F, $07, $18, $1A, $0F, $18, $1A, $2A, $0F, $00, $10, $2A, $0F, $07, $18, $28
orig_bg_t3:   ; bank 1 $8418 file 0x04428
    .byte $0F, $18, $10, $20, $0F, $22, $31, $30, $0F, $01, $22, $31, $0F, $07, $27, $29
orig_bg_t4:   ; bank 1 $8428 file 0x04438
    .byte $0F, $08, $10, $20, $0F, $08, $1C, $10, $0F, $01, $22, $31, $0F, $07, $27, $37
orig_bg_t5:   ; bank 1 $8438 file 0x04448
    .byte $0F, $18, $10, $20, $0F, $07, $18, $10, $0F, $00, $10, $10, $0F, $07, $27, $37
orig_bg_t6:   ; bank 2 $8340 file 0x08350
    .byte $0F, $07, $18, $10, $0F, $00, $10, $28, $0F, $01, $11, $21, $0F, $18, $28, $10
orig_bg_t7:   ; bank 2 $8350 file 0x08360
    .byte $0F, $07, $18, $28, $0F, $27, $15, $00, $0F, $01, $11, $21, $0F, $18, $28, $20
orig_bg_t8:   ; bank 2 $8360 file 0x08370
    .byte $0F, $07, $18, $28, $0F, $26, $15, $00, $0F, $00, $10, $21, $0F, $18, $28, $20
orig_bg_t9:   ; bank 3 $8258 file 0x0C268
    .byte $0F, $04, $34, $00, $0F, $00, $10, $20, $0F, $04, $18, $28, $0F, $04, $34, $20
orig_bg_t10:   ; bank 3 $8268 file 0x0C278
    .byte $0F, $04, $34, $00, $0F, $00, $10, $20, $0F, $04, $18, $28, $0F, $04, $34, $20
orig_bg_t11:   ; bank 3 $8278 file 0x0C288
    .byte $0F, $00, $34, $15, $0F, $00, $10, $20, $0F, $00, $10, $1A, $0F, $00, $10, $15
orig_spr_normal:
    .byte $0F, $16, $20, $12, $0F, $20, $16, $0F, $0F, $18, $36, $16, $0F, $16, $20, $2B
orig_spr_final:
    .byte $0F, $16, $20, $13, $0F, $20, $16, $0F, $0F, $18, $36, $16, $0F, $0F, $20, $13
