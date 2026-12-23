; Hidden items (object type $11, handler bank 4 $BB8C). One 5-byte far call replaces original code:
;  SPARKSITE ($BB8C, 8 bytes): "LDA #$49 / STA $0522,X / JSR $F346" (invisible while waiting)
;      -> FK id 9 does that, or shows a sparkle (SPARKLES = ON)
; v0.6.0: the old FOUNDSITE hook ($BBB9, found tracking) and READYSITE hook ($C9E2, READY list) are gone;
; those bytes are the original game code again.
.include "fk.inc"
.segment "SPARKSITE"
        ldy #FKID_SPARK
        jsr FAR
        nop
        nop
        nop
