; v0.6.2 QUICKSTAND: crouch loop stay/stand decision (bank 7 $DD36, 10 bytes, file 0x1DD46).
; Was: LDA $CC / AND #$0F / BEQ $DD40 (stand) / AND #$08 / BEQ $DD46 (stay) / (falls into $DD40: stand)
; Now: LDY #8 / JSR FAR (qstand in bank 2) / BCS $DD40 / BCC $DD46 / NOP
.include "fk.inc"
.segment "QSTAND"
        ldy #FKID_QSTAND
        jsr FAR
        bcs *+3+2            ; carry set -> $DD40 (stand): skips the BCC
        bcc *+2+7            ; carry clear -> $DD46 (stay crouched)
        nop
