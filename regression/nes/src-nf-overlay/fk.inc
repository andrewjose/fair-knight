; Fair Knight shared definitions (NES, Ghosts'n Goblins USA)
; ---- RAM
; v0.6.2b (F1 fix): the two option bytes moved from $07FA/$07FB to $06D4/$06D5. The original game's vertical-scroll
; column buffer (bank 7 $E79B-$E848, STA $07D8,X) writes $07D8-$07FC in stage 2 towers / stage 3 cave climb and
; overwrote every option. $06D4/$06D5: never written in a sentinel sweep (A5/5A/FF, 73 scenarios x 3 ROMs, all 14
; sections, ~660k frames per sentinel) and not read by the game (lockstep vs reference: 0 RAM differences); they sit
; between the demo-playback bytes $06D0-$06D3 and the $06D6-$06FD block copied by $D17F, above the $0680-$06CF clear
; at $ED76. Cold RESET clears $0300-$07FF (= KNIGHT, QUICKSTAND ON, FPS 60 ON, ARCADE); warm reset keeps them.
; FK_SET and FK_SET2 must stay adjacent (options code indexes FK_SET,x with x = opt_reg 0/1).
FK_SET   = $06D4   ; settings byte 1. A SET bit means ORIGINAL behaviour, so power-on (RAM = 0) = Knight defaults
  FKS_KNOCKBACK = $80   ; bit7: 1 = original knockback, 0 = no knockback
  FKS_MERCY     = $40   ; bit6: 1 = original mercy time (30 ticks), 0 = long (60 ticks)
FK_SET2  = FK_SET+1 ; settings byte 2 = FK_PRESET ($06D5; was $07FB before v0.6.2b)
; FK_TMP/FK_RET/FK_CUR/FK_JOB: title + OPTIONS screen scratch only (re-initialised there; the column buffer can
; still write $07FC = FK_TMP during play, which only affects the first title edge after play). Not options storage.
FK_TMP   = $07FC
FK_RET   = $07FD
; ---- game routines (bank 7, fixed)
YIELD      = $DB90   ; per-tick update + yield to scheduler
HOP_UP     = $DF04
HOP_PEAK   = $DF33
HOP_DOWN   = $DF3C
WALLCHK    = $DF62   ; carry set = blocked in move direction
ADDVEL     = $F03E   ; A = speed index, adds velocity to X
POSFIX     = $DBFB
LANDCHK    = $E3E3   ; carry set = landed
LANDED     = $E166
  FKS_WDROP     = $20   ; bit5: 1 = original weapon pickup (no drop), 0 = old weapon drops behind Arthur
; ---- far-call plumbing (fixed bank -> FK code in bank 2)
FAR        = $FFE8   ; LDY #id / JSR FAR   (A clobbered, X kept, carry returned)
FAR_TAIL   = $DA6A
FK_BANK    = 2
CUR_BANK   = $C7     ; game's current-bank shadow (NMI restores it)
; handler ids
FKID_WPICK = 0
FKID_TITLE = 1
FK_PRESET  = FK_SET2  ; preset index: 0 KNIGHT, 1 LEGEND, 2 ORIGINAL
PPU_PRINT  = $EECF    ; queue a nametable write: $25:$24 addr, $23 len, $22 rows, ($26) src
PAD        = $42      ; buttons held: A $80 B $40 Sel $20 Start $10 Up $08 Down $04 Left $02 Right $01
FKID_TCUR  = 2
FKID_OPT   = 3
FK_CUR     = $07FE   ; options screen: cursor row (title tick resets it)
FK_JOB     = $07FF   ; options screen: round-robin draw job (title tick resets it)
  FKP_CUSTOM = $04   ; FK_PRESET bit 2: settings were changed by hand (bits 0-1 keep the base preset)
; ---- v0.3 ----------------------------------------------------------------
  FKS_LADDER    = $10   ; bit4: 1 = original (no ladder-top safety), 0 = brief invincibility stepping off a ladder top
  FKS_AIR       = $0C   ; bits3-2: 00 FULL, 01 ASSIST, 11 OFF (original fixed arc)  [swapped in v0.5.2]
  FKS_AIR_ASSIST = $04
  FKS_SECRETS   = $02   ; bit1: 0 SPARKLES ON, 1 OFF (v0.6.2: was bits1-0 $03; bit 0 moved to QUICKSTAND)
  FKS_QSTAND    = $01   ; bit0 (v0.6.2): 1 = original crouch (Left/Right keep Arthur down), 0 = QUICKSTAND (Left/Right do not)
  FKP_ENDGAME   = $80   ; FK_PRESET bit7: 1 = original (no endgame aid), 0 = cross guaranteed in stage 6
FKID_LADDER = 4
FKID_AIR12  = 5
FKID_AIR6   = 6
FKID_SEC    = 7
FAR_SEC     = $FFF5   ; JSR here = far call with Y = FKID_SEC (5-byte stub after FAR)
; extra Fair Knight RAM (never written / never non-zero in a 14-section stage-select survey, ramsurvey2.py)
FK_SPD   = $04C0      ; air: speed for this step
FK_WANT  = $04C1      ; air: wanted direction ($04 right / $0C left)
FK_AIRH  = $04C2      ; air FULL: 1 = next step at half speed (acceleration)
FK_EGCD  = $04C3      ; endgame aid: seconds before another cross may appear
; game routines used by v0.3 handlers
SNAPY      = $E166    ; snap object Y to the 16-px grid (landing)
LADTOP_ANIM= $DC5B
STAND      = $DB65    ; Arthur standing/walking state
JUMPWALL   = $DF5D    ; jump: $065D moving? then wall check (carry set = no move)
FREESLOT   = $DA18    ; Y = free object slot 1..16, carry set = none
; ---- v0.4 ----------------------------------------------------------------
FKID_QSTAND = 8       ; v0.6.2: QUICKSTAND crouch check (was the unused READY-list slot)
FKID_SPARK  = 9       ; hidden item waiting tick: sparkle (bank 4 $BB8C)
FKID_SFOUND = 10      ; v0.6.0: unused slot (was found-item tracking); v0.6.3: id 10 = FKID_ALANCE (AIR LANCE), this name is unused
; $04C4-$04C8 (found bits + signature) freed in v0.6.0
  FKS_SECRETS_SPARK = $00  ; FKS_SECRETS value for SPARKLES ON (the default)
EG_X        = 214     ; endgame aid cross: stage 6, floor below the boss floor (world X 214, Y $1BA)
; ---- v0.5 FAIR SPAWNS ------------------------------------------------------
  FKP_FAIRSP  = $40   ; FK_PRESET bit6: 1 = original spawns, 0 = fair spawns
FKID_FSHIT  = 11      ; Arthur hit check ($E014): cancel touches from enemies still in their spawn telegraph
FK_AGE      = $04C9   ; 8 bytes: one nibble per object slot 1-16 (slot&15). 0 unseen, 2-14 telegraph ticks left, 15 settled
FK_HFL      = $04D1   ; hit-check scratch: bit0 telegraph object near Arthur, bit1 other object near
FS_TEL      = 8       ; telegraph length: 7 spawn ticks of 3 frames (about 21 frames)
FS_ZCAP     = 3       ; zombie waves start only while fewer than this many zombies are out (wave = up to 3 more)
FK_OCUR     = FK_HFL  ; options screen only: row where the cursor heart is drawn ($FF = none); gameplay reuses it as hit-check scratch
; ---- COLOURS (--colours, src/colours.s) -------------------------------------
  FKP_COLORIG = $10   ; FK_PRESET bit 4: 1 = ORIGINAL NES colours, 0 = ARCADE colours (power-on 0 = ARCADE = KNIGHT default)
  FKP_ENDFLAG = $08   ; FK_PRESET bit 3: one-shot flag set by the ending's blank-screen call (colours.s CEND), consumed and cleared by col_tmap
  FKP_DISPLAY = $30   ; FK_PRESET bits 5+4: display settings (FPS 60, COLOURS); decision A1 = they do not mark CUSTOM
FKID_COLBASE = 12 + FPS60   ; first COLOURS FAR id: +0 SPR (life start), +1 SPRF (intro), +2 TMAP, +3 STAGE, +4 READY, +5 GOVR
COLPTR     = $BF70  ; per-bank pointer list (14 x 16-bit, index = section $C2) in stage-data banks 1, 2, 3
; ---- v0.6.3 AIR LANCE (src/al_site.s; prototype quickstand-work/airlance-fix) -------------------------------
; Render-only: Arthur's display-list entry ($0480+4n) is adjusted once per sprite tick while he throws in the air.
FKID_ALANCE = 10      ; sprite engine hook bank 4 $803C (reuses the dead FAR id 10, old found tracking / FKID_SFOUND)
AL_MODE  = $071E      ; OPTIONS field, bits 2-0 (bits 7-3 unused, 0). Free since v0.6.1 (FPS landing state), reserved for AIR LANCE in T1;
                      ; cleared by cold RESET (0 = ALIGN = KNIGHT default), kept by warm reset like FK_SET/FK_PRESET.
                      ; Reached by the OPTIONS code as FK_SET,x with opt_reg = AL_MODE-FK_SET ($4A).
  AL_ALIGN  = 0       ; throw pose drawn ~10 px higher (feet on the tucked-jump line). KNIGHT and LEGEND default
  ; 1 = HALF, 2 = EASE: reserved (prototype only, not built in v0.6.3); the handler treats them as ORIGINAL
  AL_TUCKED = 3       ; keep drawing the tucked jump pose while throwing in the air
  AL_ORIG   = 7       ; ORIGINAL (4-7 = original look). Set bits = original, like FK_SET
AL_ST    = $071F      ; bit 7 = "airborne this tick": set by al_a12/al_a6 (FK ids 5/6, jump loop air steps), consumed by alance.
                      ; Bits 6-0 unused (0). Not $04F0 bit 3 (stays set after a hit hop) and not $04C0-$04D3 (display list).
; ---- v0.6.4 JUMP HEIGHT (src/al_site.s al_a12; hook = the existing jump rise/peak air-step site FK id 5) ------------------
; Option field: AL_MODE ($071E) bit 3 (the OPTIONS row JUMP HEIGHT, mask AL_JHMASK; 0 = VARIABLE = KNIGHT default, 1 = ORIGINAL). Bits 2-0 stay AIR LANCE.
AL_JHORIG = $08
AL_JHMASK = $08
