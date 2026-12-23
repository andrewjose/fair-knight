; v0.6.3 AIR LANCE (integrated from the prototype in quickstand-work/airlance-fix/src-proto/al_site.s).
; Hook: bank-4 sprite engine, right after the display list is built ($803C, 8 bytes, file 0x1004C).
; Was: LDA #$80 / STA $29 / LDA #$04 / STA $2A (list pointer = $0480). Now: LDY #FKID_ALANCE / JSR FAR / NOP x3;
; the handler (bank 2, alance) sets $29/$2A itself and returns X = 0 (the FPS build's $8044 STX $2B needs X = 0).
.include "fk.inc"
.segment "ALSITE"
        ldy #FKID_ALANCE
        jsr FAR
        nop
        nop
        nop

; ---- handler: bank 2, appended to the BANK2B segment after fairspawn.s (nothing else moves) ----
.segment "BANK2B"
.export alance
; FK id 10, from the bank-4 sprite engine at $803C, once per tick (the sprite task $F34F), after the display list
; $0480 [Y, sprite, attr, X per drawn object] is built. Arthur's arrays are swapped into slot 3 at that point ($8089):
; flags $04F3, pose $0525. Render-only: touches one display-list entry, never $0509/$0599/$0522 (logic/hitbox/lance).
; Applies only when Arthur is airborne (his jump loop ran an air step since the last sprite tick: AL_ST bit 7) and in an
; air-throw pose (8/9/10/11 armour, 40/41/42/43 no armour).
; v0.6.3 = the 3-value row: ALIGN (0) and TUCKED (3). The prototype's HALF (1) and EASE (2) and EASE's phase state are not
; built (1/2 act as ORIGINAL here); ALIGN only needs throw vs follow-through, which the pose id tells.
; Scratch: $23 (engine scratch, dead at $803C, as in the prototype). No pushes.
alance: lda #$80             ; replaced instructions: list pointer $29/$2A = $0480
        sta $29
        lda #$04
        sta $2A
        asl AL_ST            ; carry = air flag (bit 7, set by al_a12/al_a6 on every airborne jump tick); consumed here
        bcc @out             ;   once per sprite tick (bits 6-0 are always 0, so AL_ST is 0 afterwards)
        lda AL_MODE
        and #7
        beq @m               ; 0 = ALIGN
        cmp #AL_TUCKED
        bne @out             ; 1, 2 (HALF, EASE: not built) and 4-7 (ORIGINAL): no change
@m:     sta $23              ; $23 = mode (0 or 3)
        lda $04F3
        bpl @out             ; Arthur not drawn this tick (mercy flicker): no list entry
        lda $0525
        ldy #7
@find:  cmp al_pose,y
        beq @hit
        dey
        bpl @find
@out:   ldx #0               ; X = 0 for the engine ($8044)
        rts
@hit:   ldx #0               ; Y = class 0-7: bit0 follow-through, bit1 facing left, bit2 no armour
        bit $04F0            ; list index of Arthur = drawn objects among slots 0-2 (swapped)
        bpl :+
        inx
:       bit $04F1
        bpl :+
        inx
:       bit $04F2
        bpl :+
        inx
:       txa
        asl a
        asl a
        tax                  ; X = 4n = Arthur's entry
        lda $23
        beq @dy
        tya                  ; TUCKED: draw the tucked jump pose instead (same Y)
        lsr a
        tay
        lda al_tuck,y
        sta $0481,x
        bne @out             ; always (ids are non-zero)
@dy:    tya                  ; ALIGN: Y index = armour*2 + follow-through (class bit2 -> 2, bit0 -> 1)
        and #5
        cmp #4
        bcc :+
        sbc #2               ; (carry set) 4 -> 2, 5 -> 3
:       tay
        lda $0480,x
        clc
        adc al_dy,y          ; negative offset: carry clear = would wrap past the top of the screen
        bcc @out             ; keep the original Y then
        sta $0480,x
        bcs @out             ; always
al_pose: .byte 8,9,10,11,40,41,42,43
al_tuck: .byte 18,19,50,51    ; armour R, armour L, no armour R, no armour L
; ALIGN Y offsets (px, applied to the display-list Y): armour throw, armour follow-through, no-armour throw, no-armour follow
al_dy:   .byte <-10,<-9,  <-6,<-8   ; feet on the tucked line, head within 1 px (no armour: within 2); = prototype ALIGN row
; FK ids 5/6 (jump loop air-step sites $DE40/$DE86/$DEC9) enter here: mark "airborne this tick", then the
; unchanged air-control handler. Only the two FAR-table bytes change; air12/air6 stay where they are. No extra stack.
.import air12, air6
.export al_a12, al_a6
al_a12: lda AL_ST
        ora #$80
        sta AL_ST
        ; ---- v0.6.4 JUMP HEIGHT (VARIABLE): releasing A while Arthur is still rising cuts the rest of the rise ----
        ; Runs at the rise ($DE40) and peak ($DE86) air steps, once per game tick (20 Hz: A is sampled once per tick, $CC).
        ; $061D,x bit 2 = rising (set at $DE2D-$DE32 each rise tick, cleared at $DE56), $0607,x = rise counter 6..1 (also the index
        ; of the rise step table $DEFD: 7,7,6,5,4,3 px; the original arc is 32 px). The step after this hook ($DF04) reads $0607,x.
        ; Capping the counter to 2 leaves only the 4 px and 3 px steps: release on tick 2 -> 14 px, tick 3 -> 21, tick 4 -> 27, later = 32.
        ; Tick 1 (counter 6) is never cut. A held ($CC bit 7) on every rise tick = the original arc, frame for frame. Not during the attract demo ($94).
        lda $061D,x
        and #$04
        beq @go              ; peak / fall: nothing
        lda $0607,x
        cmp #6
        bcs @go              ; first rise tick: never cut
        cmp #3
        bcc @go              ; counter 2 or 1: already the tail
        lda AL_MODE
        and #AL_JHMASK
        bne @go              ; ORIGINAL
        lda $94
        bne @go              ; attract demo: original
        lda $CC
        bmi @go              ; A still held
        lda #2
        sta $0607,x
@go:    jmp air12
al_a6:  lda AL_ST
        ora #$80
        sta AL_ST
        jmp air6
