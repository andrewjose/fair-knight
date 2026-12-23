; COLOURS option: open design decisions as single flippable constants (COLOURS-DESIGN.md section 8).
; Defaults are the recommended answers; the maintainer has not answered A1-A4 yet.
; A1: 1 = toggling COLOURS (or FPS 60) by hand does NOT mark the preset CUSTOM; 0 = every row marks CUSTOM (as in v0.5.3 / FPS prototype 3)
COL_A1_NOCUSTOM = 1
; A2: 1 = in ARCADE the sprite half of the $C80C title/blank load equals the play sprite set (Arthur's armour colour survives deaths);
;     0 = use the sprite half given in screens_tables.inc (original quirk: SP3 = 16 10 2B after the first screen init)
COL_A2_SPR_EQ_PLAY = 1
; A3: one shared ARCADE table (COL_TMAP_BG) serves title/OPTIONS (there is no map screen on the NES). Table-level choice only,
;     no code switch: edit colours_title_map in screens_tables.inc (or point COL_USE_SCREENS in build.py at 'orig' for title).
; A4: OPTIONS row text: label l_col, values v_arc / p_or ("ORIGINAL"), descriptions d_co0 / d_co1 live in colours.s (search "A4").
