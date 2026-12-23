; FPS60 render interpolation, PROTOTYPE 6 (2026-12-15; see NES/FPS-P5-P6-PROGRESS.md, FPS-INTERPOLATION-SPIKE.md,
; FPS-REVIEW-P4/REPORT.md). Only assembled with `build.py CLEAN OUT --fps` / `--fps-extrap` (FPS60=1); in every
; other build this file emits nothing.
; FPSMODE: 1 (--fps, primary) = camera and objects shown one tick late and interpolated (no overshoot);
;          0 (--fps-extrap)   = camera interpolated, objects extrapolated in world space (less latency).
;
; Game logic still ticks every 3rd frame ($CD=3). After each tick the idle handler (bank 1) shows the 3 frames of
; that tick at k = 0, 1, 2 thirds of the motion:
;   - sprites: in-place offsets on the two OAM pages, per object, using the object -> OAM range map that a 16-byte
;     hook in the bank-4 sprite engine leaves in the display list; page 3 (reversed order) is rebuilt here
;   - scroll X/Y and the nametable bit: the NMI takes them from 4-entry tables indexed by $4E&3 while FPS_ON bit 7
;     is set (in play, FPS 60 ON); otherwise it runs the game's own scroll code ($3D/$3E/$38, original timing)
;   - OAM page per NMI steered through $B1: k0 alternates page 2/3 per tick, k1 = page 2, k2 = page 3
;
; Prototype 5 (fixes for the P4 review):
;   - P1/P2: no FPS state in zero page any more. P4 used $9B (a loop counter of the true ending) and $B3-$B9 (the
;     title score-digit buffer). New homes, each with zero static references in all 8 banks and zero game writes/reads
;     in the canary fuzz (see FPS-P5-P6-PROGRESS.md A1): $071A-$071F (cleared by RESET) and task-stack bottoms.
;   - NMI hook now switches to bank 1 (8 bytes at $C209); outside play / FPS 60 OFF it runs the original scroll
;     code, so no table is involved there at all (P2 robustness, and the original scroll timing with FPS 60 OFF).
;   - P3: all object slots 0-21 are interpolated again (incl. 14-16 busy scenes and 18 = Arthur's thrown lance).
; Prototype 6:
;   - FPS 60 OFF runs the original display path: the scheduler idle hook ($C399) skips the handler when OFF and waits in
;     the original loop ($C39C); the bank-4 engine does its original page 2 -> page 3 reverse copy whenever FPS_ON bit 7
;     is clear (OFF, outside play); the NMI runs the original scroll code then (since prototype 5). Not cycle-identical
;     (bank-2 layout, mercy far call, hooks), so frames where the original races the NMI can still differ: see
;     builds/FPS-spike-prototype-6/NOTE.md.
;   - Landing pose hold (FPSMODE 1): REMOVED in v0.6.1 (maintainer, 2026-12-16), together with the P3-P5 landing clamp. Arthur's
;     pose and position on landing are whatever the normal interpolation / extrapolation of the game's per-tick state gives.
;     The freed code space stays as padding ($FF), see the .res lines below; the freed RAM is listed in the RAM section.
.include "fk.inc"
.if FPS60
.ifndef FPSMODE
FPSMODE = 1
.endif
FKP_FPSOFF = $20     ; FK_PRESET bit 5: 1 = FPS 60 off (original 20 fps display)
FKID_MERCY = 12

; ---- RAM ---------------------------------------------------------------------------------------------------
; Persistent, cleared by RESET ($0300-$07FF are cleared at power-on/reset), never touched by the game:
; v0.6.1 padding (bytes freed by the removal; keeps every routine outside fps_scan at its v0.6.0 address, bank 1):
.if FPSMODE = 1
PAD_IDLE = 8         ; fps_idle: the removed `lda FPS_LAND / beq / jsr fps_hold` (8 bytes)
PAD_SCAN = 301       ; rest of fps_scan (detector, 13 bytes shifted) + fps_hold
.else
PAD_IDLE = 0
PAD_SCAN = 79
.endif
PAD_RESET = 11       ; fps_reset: removed `lda $0522 / sta FPS_PP / lda #0 / sta FPS_PDY`
FPS_ON  = $071A      ; bit 7 = interpolating (in play, FPS 60 ON): NMI uses the tables. 0 = original scroll path
FPS_PAR = $071B      ; tick parity: page of the k0 frame
FPS_PS0 = $071C      ; previous camera X low ($64)
FPS_PSY = $071D      ; previous scroll Y ($3E)
; $071E, $071F: free since v0.6.1 (were FPS_PP / FPS_PDY, landing detector state; cleared by RESET, unused by the game)
; Persistent, task-stack bottoms (page 1 is not cleared by RESET; every byte is written before it is read):
; each sits >= 6 bytes below the lowest NMI write at the deepest task S ever measured (S-5), see progress A1.
FPS_SX  = $0100      ; 4: scroll X low byte for the NMI that sees $4E&3 = index
FPS_SY  = $0104      ; 4: scroll Y
FPS_NT  = $0120      ; 4: nametable bit (bit 0)
; previous screen X/Y of slots 0-21 at $0100+pxo[slot] / $0100+pyo[slot] (tables below):
;   X: 0-13 $0140-$014D, 14-19 $0160-$0165, 20 $0109, 21 $0180 (P6: slot 20 moved from $0166 for a 6-byte margin)    Y: 0-13 $01C0-$01CD, 14-15 $0124-$0125, 16-20 $0181-$0185, 21 $01A0 (P6: 14-15 moved, deepest S $01D9 seen)
FPS_PYA = $01C0      ; Arthur's previous Y (slot 0)
; $0108: free since v0.6.1 (was FPS_PA)
; Idle-only temporaries: below each task's deepest measured S, dead while the scheduler idles.
FPS_DS  = $010A      ; camera X delta of the last tick (signed, 0 if |d| > 15)
FPS_DSY = $010B      ; scroll Y delta
FPS_E0  = $010C      ; $4E when the handler had seen NMI #1
FPS_N   = $010D      ; display-list length in bytes (4 per drawn object)
FPS_T0  = $010E
FPS_T1  = $010F
FPS_T3  = $0110
FPS_T2  = $0111      ; scroll Y value from fps_tabk
; $0112: free since v0.6.1 (was FPS_LAND)
FP_ST   = $0113
FP_EN   = $0114
FP_LY   = $0115
V1X     = $0126
V1Y     = $0127
V2X     = $0128
V2Y     = $0129
V1S     = $012A
V2S     = $012B
FPS_D   = $012C
FP_W    = $012D
FP_C    = $012E
FP_O1   = $012F
FP_O2   = $0130
FP_SL   = $0131
FP_PASS = $014E
; $014F, $0150, $01A1-$01B1: free since v0.6.1 (were FPS_OP, FPS_OA, FPS_ZS: landing pose hold)

; ---- fixed bank: scheduler idle entry ($C399: LDX #$FF / TXS, then the wait loop $C39C) ----------------
; FPS 60 OFF: straight back to the original wait loop at $C39C (+15 cycles at idle entry, exit timing unchanged).
; Otherwise map bank 1 and run fps_idle, which returns to $C3A2 after the tick boundary.
.segment "IDLE6"
        jmp fps_t
.segment "MERCY"             ; appended after the 5-byte mercy far stub (mercy.s): 29 of 30 bytes
fps_t:  ldx #$FF
        txs
        lda FK_PRESET
        and #FKP_FPSOFF
        bne @off
        lda CUR_BANK
        pha                  ; caller's bank, restored by fps_ret through FAR_TAIL
        lda #1
        sta CUR_BANK
        sta $C001            ; bus-conflict table: $C001 holds 1
        jmp fps_idle
@off:   lsr FPS_ON           ; OFF: clear bit 7 (only matters if OFF was set while interpolating)
        jmp $C39C
; ---- fixed bank: NMI scroll write ($C209-$C215: LDA $2002 / LDA $3D / STA $2005 / LDA $3E / STA $2005) --
; Map bank 1 and continue there (no stack use). The NMI maps bank 3 for the sound driver at $C229 and restores
; the interrupted bank from $C7 at $C231; $C216-$C228 run in the fixed bank only, so leaving bank 1 mapped is safe.
.segment "NMISX"
        lda #1
        sta $C001            ; $C001 holds 1 (bus conflicts)
        jmp fps_nmi
        .byte $A5,$3E,$8D,$05,$20   ; $C211: original LDA $3E / STA $2005 (the OFF path returns here)
; ---- bank 4 sprite engine $8044-$806F (44 bytes) re-laid out to make room for a 9-byte copy switch ---------
; Cycle-identical except the copy prologue (+2 cycles when the copy runs): LDA #0/STA $2B -> STX $2B/NOP (X is 0 after
; the terminator loop at $8031), fill loop JMP -> BNE (Z is always 0 after JSR $81E4), LDA $26/AND #$FC/TAX -> LDX $26
; ($26 is a multiple of 4 here). FPS_ON bit 7 set (interpolating): skip the 6.5k-cycle reverse copy, fps_rev builds
; page 3 at idle time. Clear (FPS 60 OFF, outside play): the original copy at $8070.
.segment "RCOPY6"
.org $8044
        stx $2B
        nop
        lda #$02
        sta $2C
        jsr $80D0
        ldy #$00
        lda $2B
        sta $26
        lda $2C
        sta $27
@fill:  lda $27
        cmp #$03
        bcs @copy
        lda #$FF
        sta ($26),y
        jsr $81E4
        bne @fill
@copy:  bit FPS_ON
        bmi $8089            ; skip: swap objects 0/3 back and return
        ldx $26
        ldy #$FC             ; falls into the original copy loop at $8070
.assert * = $8070, error, "RCOPY6 must end at $8070"
.reloc
; ---- bank 1 $BFEB-$BFF1 / bank 4 $BFF2-$BFF9: free since v0.6.1 (were the fps_eng trampoline of the landing pose hold) ---
; ---- bank 4 sprite engine: end of one display-list entry ($81AD, 16 bytes) ---------------------
; Original: 16-bit add of 4 to the list pointer $29/$2A, JMP $80D0. $2A is always $04 (list $0480-$04D3).
; New: also store the OAM write offset ($2B) in byte 0 of the entry that was just drawn.
.segment "ENGEND"
        lda $2B
        ldy $29
        sta $0400,y
        tya
        clc
        adc #4
        sta $29
        jmp $80D0

; ---- bank 2: mercy tick (FK id 12), moved here from $E3B9 in the FPS build (identical code) -----
.segment "FPSB2C"
.export mercy_b2
mercy_b2:
        jsr $F2FB
        beq @ret
        inc $0647,x
        lda $0647,x
        bit FK_SET
        bvs @cmp
        lsr a
@cmp:   cmp #$1E
        bcc @flick
        jmp $F342
@flick: asl $04F0,x
        lda $0647,x
        lsr a
        ror $04F0,x
@ret:   rts

; ---- bank 1 (free run $8B0F-$97FF) ---------------------------------------------------------------
.segment "FPSB1"
; NMI part (entered from $C209 with bank 1 mapped, A/X/Y already saved by the NMI). No JSR, no pushes.
fps_nmi:
        lda $2002
        bit FPS_ON
        bpl @off             ; not interpolating: the game's own scroll values
        lda $4E
        and #3
        tay                  ; Y is restored by the NMI
        lda FPS_NT,y         ; $38 bit 0 = table bit 0, other bits untouched
        eor $38
        and #1
        eor $38
        sta $38              ; the later $2000 writes of the NMI use it
        lda FPS_SX,y
        sta $2005
        lda FPS_SY,y
        sta $2005
        jmp $C216
@off:   lda $3D
        sta $2005
        jmp $C211            ; LDA $3E / STA $2005 (original bytes)
; Return to the scheduler at $C3A2 with the caller's bank (pushed at $C39C) mapped again.
fps_ret:
        pla
        tay
        lda #>($C3A2-1)
        pha
        lda #<($C3A2-1)
        pha
        jmp FAR_TAIL         ; STY $C7 / TYA / STA $C000,Y / RTS
; Entered once after every tick (S = $FE), returns when the next tick is due.
fps_idle:
        lda $CD
        cmp #3
        bne @plain
        lda FK_PRESET
        and #FKP_FPSOFF
        beq @play
@plain: bit FPS_ON
        bpl @inv             ; already original: scroll from the game, page 3 from the engine's own copy
        jsr fps_rev          ; this tick's engine run skipped the copy (FPS_ON was set): make page 3
        lda #0
        sta FPS_ON           ; NMI: game's own $3D/$3E/$38 again
        lda $65              ; give $38 bit 0 back to the game's camera value
        and #1
        sta FPS_T0
        lda $38
        and #$FE
        ora FPS_T0
        sta $38
@inv:   jsr fps_reset        ; history = now (F4): the first FPS tick starts from fresh deltas
:       lda $4E
        cmp $CD
        bcc :-
        jmp fps_ret
@play:  bit FPS_ON
        bmi :+
        jsr fps_rev          ; first tick in play: page 3 must not show the previous screen at NMI #1
        jsr fps_reset        ; and no history from before (F1/F4)
:       lda $4E              ; NMI #1 shows the previous tick at k2 (page 3, table entry 0)
        beq :-
        sta FPS_E0
        jsr fps_scan         ; deltas
        lda #0
        jsr fps_tabk
        jsr fps_fill         ; all NMI entries = k0
        lda #$80
        sta FPS_ON           ; from the next NMI on: tables
        lda #0
        sta FP_PASS
        jsr fps_pages        ; page 2 += k0 offsets
        lda FPS_PAR
        eor #1
        sta FPS_PAR
        ora #2
        sta $B1              ; NMI #2 shows page 2 or 3 (alternates per tick: 1:1 flicker overall)
        lda FPS_E0
        cmp #2
        bcs @hold            ; tick ran into its 3rd frame: hold k0 this time
        lda FPS_PAR
        bne :+               ; NMI #2 shows page 2: page 3 can wait until after it
        jsr fps_rev          ; NMI #2 shows page 3 = reversed page 2 (k0)
:       lda $4E              ; wait for NMI #2 (k0 shown)
        cmp #2
        bcc :-
        cmp $CD
        bcs fps_wait
        lda FPS_PAR
        beq :+
        jsr fps_rev          ; page 3 = reversed page 2 (k0), now that NMI #2 has shown page 2
:       lda #1
        sta FP_PASS
        jsr fps_pages        ; page 2 += k1-k0, page 3 += k2-k0
        lda #2
        jsr fps_tabk
        jsr fps_fill         ; every entry k2 ...
        lda #1
        jsr fps_tabk
        lda FPS_T0           ; ... except entry 2 (the next NMI): k1
        sta FPS_SX+2
        lda FPS_T1
        sta FPS_NT+2
        lda FPS_T2
        sta FPS_SY+2
        lda #3
        sta $B1              ; next NMI -> page 2 (k1); the toggle then gives page 3 (k2)
        jmp fps_wait
@hold:  jsr fps_rev
fps_wait:
:       lda $4E
        cmp $CD
        bcc :-
        lda #2
        sta $B1              ; first NMI of the next tick -> page 3 (page 2 is being rebuilt)
        lda FPS_SX           ; entry 2 (k1, just shown) = entry 0 (k2): if the next tick runs past its
        sta FPS_SX+2         ; NMI #2 before the handler, that NMI holds k2 instead of stepping back (F5)
        lda FPS_SY
        sta FPS_SY+2
        lda FPS_NT
        sta FPS_NT+2
        jmp fps_ret
.if FPSMODE = 1
        .res PAD_IDLE, $FF   ; v0.6.1: the 8 bytes of the removed landing hold call (keeps everything below at its v0.6.0 address)
.endif

; forget all motion history: every tracked slot "not visible last tick", camera/Arthur history = now
fps_reset:
        lda #$FF
        ldx #21
:       ldy pyo,x
        sta $0100,y
        dex
        bpl :-
        lda $64
        sta FPS_PS0
        lda $3E
        sta FPS_PSY
        rts
        .res PAD_RESET, $FF  ; v0.6.1: freed bytes of the removed pose history reset
; all object slots 0-21 are tracked (22-24 are the HUD: static)
; pxo/pyo: low byte of the page-1 address holding the slot's previous X / Y (never 0)
pxo:    .byte $40,$41,$42,$43,$44,$45,$46,$47,$48,$49,$4A,$4B,$4C,$4D,$60,$61,$62,$63,$64,$65,$09,$80
pyo:    .byte $C0,$C1,$C2,$C3,$C4,$C5,$C6,$C7,$C8,$C9,$CA,$CB,$CC,$CD,$24,$25,$81,$82,$83,$84,$85,$A0
; page 3 = page 2 in reverse sprite order (what bank 4 $8069-$8088 did): byte i -> byte (i XOR $FC)
fps_rev:
        ldx #0
:       txa
        eor #$FC
        tay
        lda $0200,x
        sta $0300,y
        inx
        bne :-
        rts
; A = k: fill all 4 NMI table entries (call fps_tabk first)
fps_fill:
        ldx #3
:       lda FPS_T0
        sta FPS_SX,x
        lda FPS_T1
        sta FPS_NT,x
        lda FPS_T2
        sta FPS_SY,x
        dex
        bpl :-
        rts
; A = k -> FPS_T0/FPS_T1 = scroll X low / nametable bit of the displayed camera:
; camera one tick late, interpolated: ($65:$64) - dS + ofs(dS, k)  (never ahead of the real camera)
fps_tabk:
        tax
        lda FPS_DS
        jsr fps_ofs_x
        sec
        sbc FPS_DS
        ldy #0
        cmp #$80
        bcc :+
        dey
:       clc
        adc $64
        sta FPS_T0
        tya
        adc $65
        and #1
        sta FPS_T1
        lda FPS_DSY          ; Y: $3E - dSy + ofs(dSy,k), wrapping inside 0..239 like the game ($E6F4)
        jsr fps_ofs_x        ; (X still = k)
        sec
        sbc FPS_DSY
        sta FPS_T2           ; signed offset
        clc
        adc $3E
        bit FPS_T2
        bmi @neg
        bcs @up              ; carried past 255
        cmp #$F0
        bcc @ok
@up:    adc #15              ; (C=1) +16: 240.. -> 0..
        jmp @ok
@neg:   bcs @ok              ; no borrow
        sbc #15              ; (C=0) -16: wrapped below 0 -> 239..
@ok:    sta FPS_T2
        rts
; A = d (-15..15), X = k (0..2) -> A = round(k*d/3), symmetric. Leaf (clobbers Y).
; round(2d/3) = d - round(d/3) for integers.
fps_ofs_x:
        cpx #0
        beq @z
        sta FPS_D
        clc
        adc #15
        tay
        lda ofs1,y
        cpx #1
        beq @r
        eor #$FF
        sec
        adc FPS_D
@r:     rts
@z:     lda #0
        rts
ofs1:   .byte <-5,<-5,<-4,<-4,<-4,<-3,<-3,<-3,<-2,<-2,<-2,<-1,<-1,<-1,0,0,0,1,1,1,2,2,2,3,3,3,4,4,4,5,5
; signed A: keep if -15..15, else 0
fps_clamp:
        clc
        adc #15
        cmp #31
        bcs :+
        sbc #14              ; C=0: A - 15
        rts
:       lda #0
        rts

; Per tick: camera deltas, per-object screen deltas, previous positions. Object order replicates the
; display-list build at bank 4 $8000 (slots 0..24 with $04F0 bit 7, slots 0 and 3 swapped, max 20).
; Writes into the already-drawn display list: byte 1 = dx, byte 2 = dy, byte 3 = slot (byte 0 = OAM end).
fps_scan:
        lda $64
        sec
        sbc FPS_PS0
        jsr fps_clamp
        sta FPS_DS
        lda $64
        sta FPS_PS0
        lda $3E              ; scroll Y lives in 0..239: a step across the wrap differs by 16 more
        sec
        sbc FPS_PSY
        cmp #$80
        bcs @yneg
        cmp #16
        bcc @yok
        sbc #16              ; (C=1)
        jmp @yok
@yneg:  cmp #<-15
        bcs @yok
        adc #16              ; (C=0)
@yok:   jsr fps_clamp
        sta FPS_DSY
        lda $3E
        sta FPS_PSY
        ldy #0
        ldx #0
@lp:    stx FPS_T3
        txa
        beq @is0
        cmp #3
        bne @j
        lda #0
        beq @j
@is0:   lda #3
@j:     tax                  ; X = real slot
        sty FP_LY            ; Y = display-list offset (kept in FP_LY while Y addresses page 1)
        lda $04F0,x
        bpl @invis
        cpy #$50
        bcs @upd             ; not drawn (list full)
        lda #0
        sta $0481,y          ; default: no motion
        sta $0482,y
        txa
        sta $0483,y
        cpx #22
        bcs @nxt             ; HUD slots 22-24: static
        lda pyo,x
        beq @nxt             ; slot not tracked: no motion
        tay
        lda $0100,y          ; previous Y
        cmp #$FF
        beq @upd0            ; was not visible: no motion this tick
        lda $0509,x
        sec
        sbc $0100,y
        jsr fps_clamp
        ldy FP_LY
        sta $0482,y
        lda pxo,x
        tay
        lda $0554,x
        sec
        sbc $0100,y
        jsr fps_clamp
        ldy FP_LY
        sta $0481,y
@upd0:  ldy FP_LY
@nxt:   iny
        iny
        iny
        iny
        sty FP_LY
@upd:   cpx #22
        bcs @nx
        lda pyo,x
        beq @nx
        tay
        lda $0509,x
        sta $0100,y
        lda pxo,x
        tay
        lda $0554,x
        sta $0100,y
        jmp @nx
@invis: cpx #22
        bcs @nx
        lda pyo,x
        beq @nx
        tay
        lda #$FF
        sta $0100,y
@nx:    ldy FP_LY
        ldx FPS_T3
        inx
        cpx #25
        beq :+
        jmp @lp
:
        sty FPS_N
        rts

.res PAD_SCAN, $FF       ; v0.6.1: freed code of the landing detector (rest of fps_scan) and fps_hold; fps_pages keeps its v0.6.0 address
; Per-object offsets. For each axis: w = object world delta (screen delta + camera delta), c = camera delta.
; Displayed screen offset at step k = wo(k) - co(k), co(k) = ofs(c,k) - c (camera interpolated, one tick late),
; wo(k) = ofs(w,k) - w (FPSMODE 1, interpolated) or ofs(w,k) (FPSMODE 0, extrapolated).
; Pass 0 (before NMI #2) applies k0 to page 2; pass 1 (after NMI #2) applies k1-k0 to page 2 and k2-k0 to
; page 3 (page 3 was copied from page 2 after pass 0). HUD slots 22-24 never move. No special case for Arthur (v0.6.1).
; Sprites pushed past an edge are hidden (Y = $FF).
fps_pages:
        lda #0
        sta FP_ST
        tay
@e:     cpy FPS_N
        bcc :+
        rts
:       sty FP_LY
        lda $0480,y          ; OAM offset after this object's sprites
        sta FP_EN
        beq :+               ; 0 = page full (or no sprites when it is the first object)
        cmp FP_ST
        bcs :+
        rts                  ; went past 64 sprites: stop
:       lda #0
        sta V1X
        sta V1Y
        sta V2X
        sta V2Y
        lda $0483,y
        sta FP_SL
        cmp #22
        bcs @go              ; HUD: no offsets at all
        lda $0482,y          ; Y axis
        clc
        adc FPS_DSY
        jsr fps_clamp
        sta FP_W
        lda FPS_DSY
        sta FP_C
        jsr fps_pair
        lda FP_O1
        sta V1Y
        lda FP_O2
        sta V2Y
        ldy FP_LY            ; X axis
        lda $0481,y
        clc
        adc FPS_DS
        jsr fps_clamp
        sta FP_W
        lda FPS_DS
        sta FP_C
        jsr fps_pair
        lda FP_O1
        sta V1X
        lda FP_O2
        sta V2X
@go:    lda V1X              ; sign flags for the X wrap check
        asl a
        lda #0
        rol a
        sta V1S
        lda V2X
        asl a
        lda #0
        rol a
        sta V2S
        lda V1X
        ora V1Y
        ora V2X
        ora V2Y
        beq @next            ; nothing to move
        ldx FP_ST
@s:     cpx FP_EN
        beq @next
        txa
        eor #$FC
        tay                  ; Y = 252 - X: same sprite in page 3
        lda $0200,x          ; page 2
        cmp #$EF
        bcs @p3
        clc
        adc V1Y
        cmp #$EF
        bcs @h2
        sta $0200,x
        lda $0203,x
        clc
        adc V1X
        sta $0203,x
        lda #0
        rol a
        eor V1S
        beq @p3
@h2:    lda #$FF
        sta $0200,x
@p3:    lda FP_PASS
        beq @nsp             ; pass 0 touches page 2 only
        lda $0300,y          ; page 3
        cmp #$EF
        bcs @nsp
        clc
        adc V2Y
        cmp #$EF
        bcs @h3
        sta $0300,y
        lda $0303,y
        clc
        adc V2X
        sta $0303,y
        lda #0
        rol a
        eor V2S
        beq @nsp
@h3:    lda #$FF
        sta $0300,y
@nsp:   inx
        inx
        inx
        inx
        bne @s
@next:  lda FP_EN
        sta FP_ST
        ldy FP_LY
        iny
        iny
        iny
        iny
        jmp @e
        .res 12, $FF         ; v0.6.1: the removed Arthur landing exception of the Y axis (`ldx FP_SL / bne / ldx FPS_LAND / beq / lda #0`)
; FP_W = w, FP_C = c -> pass 0: FP_O1 = k0 offset; pass 1: FP_O1 = k1-k0, FP_O2 = k2-k0
fps_pair:
        lda FP_PASS
        bne @p1
.if FPSMODE = 0
        lda FP_C             ; 0 - (0 - c)
.else
        lda FP_C             ; -w - (0 - c) = c - w
        sec
        sbc FP_W
.endif
        sta FP_O1
        lda #0
        sta FP_O2
        rts
@p1:    lda FP_C             ; k1-k0 = ofs(w,1) - ofs(c,1) (the same in both modes)
        ldx #1
        jsr fps_ofs_x
        sta FP_O2
        lda FP_W
        ldx #1
        jsr fps_ofs_x
        sec
        sbc FP_O2
        sta FP_O1
        lda FP_C
        ldx #2
        jsr fps_ofs_x
        sta FP_O2
        lda FP_W
        ldx #2
        jsr fps_ofs_x
        sec
        sbc FP_O2
        sta FP_O2
        rts
.endif
