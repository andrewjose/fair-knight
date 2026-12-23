; screens_tables.inc - arcade-matched palettes for the NON-PLAY screens (COLOURS = ARCADE). ca65 syntax.
; Made 2026-12-15 (NES\colours-work, non-play-screens worker). NOT built into any ROM yet. Do not touch the in-play tables here.
; Colours: CIEDE2000 fit against the arcade (Makaimura Recomp, palette RAM dumps) using the cynes NES master palette.
; No $0D/$1D/$xE/$xF; black is always $0F. orig_* = the original bytes (use them for COLOURS = ORIGINAL).
;
; Where each table is loaded (clean ROM, bank 7, fixed bank):
;   title_map  $C80C  32 bytes (BG+sprites) by $C7ED, called from the title init $C62C->$C63E. $C62C is also the
;              "blank the screen" step before READY, message and STAGE screens, so $C80C is loaded (screen empty) at every
;              screen change; only the title and the Fair Knight OPTIONS screen draw with it.
;   ready      $CB46  via $CB8B from the READY screen routine ($C976/$C97F).   -> "PLAYER 1 / READY", lives, (v0.5.3: HIDDEN ITEMS list)
;   gameover   $CB46  via $CB8B from $CB96/$CB9F (game over).                  -> "PLAYER 1 / GAME OVER"
;              !! READY and GAME OVER share the same loader $CB8B (LDA #$46/#$CB, JMP $EEBA). To give them different colours,
;              give the $CB9F caller its own copy of the 9-byte loader (or a table index). If you do not split them, use
;              colours_ready for both (cyan GAME OVER is acceptable, the arcade's CONTINUE PLAY? is cyan too).
;   stage      $CB16  loaded at $D02D (section start, every section change). Draws "STAGE 1 B" etc. text only when the section
;              changes (not at game start, not after a death, nothing in the attract demo: the screen is empty there).
;   message    bank 1 $87FD loaded by $87E5, called from $8459 (THIS ROOM IS AN ILLUSION, end of loop 1), $84E4 ("THIS WEAPON HAS NOT
;              EFFECT..." stage 6 without the cross) and $854E (ending, 2 pages). All three share $87E5.
;   $CB56 (0F 22 22 22 x4): unreferenced in code, left alone.
; The NES has NO map picture. Nothing to match there (the arcade's READY+map screen = the NES READY screen without a map).

; ---- title (and the 32-byte load): BG 4 x 4 then sprites 4 x 4 ----------------------------------------------------------
; changes: BG1 c1 $25->$26 (logo frame, red-salmon), BG1 c2 $22->$21 (logo outline AND the OPTIONS labels: kept sky-blue so
; they stay readable), BG1 c3 $31->$11 (logo letter tops, arcade blue), BG3 c2 $35->$26 (TOP label + copyright, salmon).
; Unchanged on purpose: BG0 c2 $3C (menu text, already the best NES cyan), BG2 c2 $38 (1UP/2UP, best yellow available).
; Sprite half unchanged: only the cursor torch uses it (SP1). If the in-play agent changes SP1, mirror it here.
; Original quirk kept: SP3 = 16 10 2B until the next sprite load ($D124); nothing on a non-play screen draws with SP3.
colours_title_map:
        .byte $0F,$00,$3C,$00,  $0F,$26,$21,$11,  $0F,$00,$38,$00,  $0F,$00,$26,$00   ; BG
        .byte $0F,$16,$20,$12,  $0F,$20,$16,$0F,  $0F,$18,$36,$16,  $0F,$16,$10,$2B   ; sprites (original)
orig_title_map:
        .byte $0F,$00,$3C,$00,  $0F,$25,$22,$31,  $0F,$00,$38,$00,  $0F,$00,$35,$00
        .byte $0F,$16,$20,$12,  $0F,$20,$16,$0F,  $0F,$18,$36,$16,  $0F,$16,$10,$2B

; ---- READY (BG only, 16 bytes at $3F00). All 12 colour entries equal, as in the original. Arcade "PLAYER ONE READY !" is cyan.
colours_ready:
        .byte $0F,$3C,$3C,$3C,  $0F,$3C,$3C,$3C,  $0F,$3C,$3C,$3C,  $0F,$3C,$3C,$3C
; ---- GAME OVER (needs its own loader call, see above). Arcade "GAME OVER PLAYER ONE" is yellow.
colours_gameover:
        .byte $0F,$38,$38,$38,  $0F,$38,$38,$38,  $0F,$38,$38,$38,  $0F,$38,$38,$38
orig_ready:                          ; = orig_gameover, the same table $CB46
orig_gameover:
        .byte $0F,$16,$16,$16,  $0F,$16,$16,$16,  $0F,$16,$16,$16,  $0F,$16,$16,$16

; ---- STAGE n X screen ($CB16): only BG1 c2 draws (the text). NO arcade equivalent (extrapolated: arcade status text is cyan).
; Optional: orig_stage is a fine fallback if you prefer to leave NES-only screens alone.
colours_stage:
        .byte $0F,$1B,$10,$18,  $0F,$22,$3C,$18,  $0F,$16,$10,$17,  $0F,$14,$10,$18
orig_stage:
        .byte $0F,$1B,$10,$18,  $0F,$22,$10,$18,  $0F,$16,$10,$17,  $0F,$14,$10,$18

; ---- message screens (bank 1 $87FD). Only BG0 c2 draws text; BG3 (16 16 16) is not used by any of the three messages.
; colours_message = ILLUSION and the "THIS WEAPON HAS NOT EFFECT" message: arcade text is pink/lavender/white, pink most.
colours_message:
        .byte $0F,$26,$26,$26,  $0F,$26,$26,$26,  $0F,$26,$26,$26,  $0F,$16,$16,$16
; colours_message_ending = the ending (2 pages): arcade page 2/3 are cyan, page 1 salmon+yellow; the best single NES colour is the
; original $3C, so this is UNCHANGED (needs no code, but is listed so the ILLUSION call can use a different table than the ending call).
colours_message_ending:
        .byte $0F,$3C,$3C,$3C,  $0F,$3C,$3C,$3C,  $0F,$3C,$3C,$3C,  $0F,$16,$16,$16
orig_message:                        ; same bytes for all three call sites
        .byte $0F,$3C,$3C,$3C,  $0F,$3C,$3C,$3C,  $0F,$3C,$3C,$3C,  $0F,$16,$16,$16
; If $87E5 is NOT split per call site, use colours_message_ending (= orig_message) everywhere: cyan reads well on all three.
