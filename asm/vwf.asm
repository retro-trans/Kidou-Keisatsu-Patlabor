; Variable-width text renderer. Runs from bank $B0. Works one 16-pixel window cell at a time, like the original engine.
; State in unused WRAM: PEN (signed x of the next glyph inside the current cell), TBK (dialogue text bank index).
; Text pointers with bit15 set are the game's own: the 3 bytes there are a redirect (bank index, address&$7FFF).
; Text codes: $20-$7F glyphs, $FB end, $FC new line, $FD next page, $F7 nn colour (cutscenes only).
dlg_loop:                 ; entered from $80:8D28 with m8 x16, DB=$83/$84
.m8
.x16
  LDY $1818
  BPL dlg_new
  LDA $0000,Y
  CMP #$FB
  BEQ dlg_end
  STA.l TBK
  REP #$20
  LDA $0001,Y
  STA $1818
  SEP #$20
dlg_new:
  LDA $181B
  BNE dlg_fetch
  LDA #$00
  STA.l PEN
dlg_fetch:
  JSR set_ptr
  LDA [$04]
  CMP #$FB
  BCC dlg_text
  BEQ dlg_end
  CMP #$FC
  BEQ dlg_nl
dlg_page:
  REP #$20
  INC $1818
  SEP #$20
  LDA #$04
  BRA dlg_flag
dlg_end:
  LDA #$20
dlg_flag:
  TSB $181F
  JML $808F0D
dlg_nl:
  REP #$20
  INC $1818
  SEP #$20
  LDA #$00
  STA.l PEN
  LDA $181B
  BEQ dlg_fetch
  LDA #$00
dlg_nl1:
  CLC
  ADC $1810
  CMP $181B
  BCC dlg_nl1
  STA $181B
  STA $181C
  BRA dlg_fetch
dlg_text:
  REP #$20
  LDA $180F
  AND #$0007
  ASL
  ASL
  ASL
  ASL
  ASL
  ADC #$15FF
  TAX
  PHX                     ; the engine pulls this back as the buffer address
  LDY #$0008
dlg_clr:
  STZ $0000,X
  STZ $0010,X
  STZ $0100,X
  STZ $0110,X
  INX
  INX
  DEY
  BNE dlg_clr
dlg_gl:
  SEP #$20
  JSR next_glyph
  BCS dlg_done
  REP #$20
  LDA $01,S
  TAX
  SEP #$20
  LDY #$0000
dlg_or1:
  LDA [$08],Y
  ORA $0000,X
  STA $0000,X
  INX
  INX
  INY
  CPY #$0010
  BNE dlg_or1
  REP #$20
  TXA
  CLC
  ADC #$00E0
  TAX
  SEP #$20
dlg_or2:
  LDA [$08],Y
  ORA $0000,X
  STA $0000,X
  INX
  INX
  INY
  CPY #$0020
  BNE dlg_or2
  JSR advance
  BCC dlg_gl
dlg_done:
  REP #$20
  LDA $04
  AND #$7FFF
  STA $1818
  JML $808E37

dlg_post:                 ; from $80:8EDF, after a cell was queued
  SEP #$20
  LDA $181B
  CMP $02
  BCC dlg_more
  JSR set_ptr
  LDA [$04]
  CMP #$FB
  BEQ dlg_full_end
  BCC dlg_full
  REP #$20
  INC $1818
  SEP #$20
dlg_full:
  LDA #$04
  TSB $181F
  JML $808F0D
dlg_full_end:
  JMP dlg_end
dlg_more:
  DEC $0C
  BEQ dlg_quit
  JMP dlg_loop
dlg_quit:
  JML $808F0D

set_ptr:                  ; [$04] = dialogue text
.m8
  REP #$20
  LDA $1818
  ORA #$8000
  STA $04
  SEP #$20
  LDA.l TBK
  CLC
  ADC #TEXTBANK
  STA $06
  RTS

next_glyph:               ; C=1 cell finished, else [$08] = pre-shifted glyph. m8 x16
.m8
  LDA [$04]
  CMP #$FB
  BCS ng_end              ; control code ends the cell
  LDA.l PEN
  BMI ng_ok
  CMP #$10
  BCC ng_ok
  SBC #$10
  STA.l PEN
  SEC
ng_end:
  RTS
ng_ok:
  CLC
  ADC #$0C                ; shift index 0-27
  REP #$20
  AND #$00FF
  STA $08
  ASL
  ADC $08
  TAX
  LDA.l shift_tab,X
  STA $08
  LDA.l shift_tab+1,X
  STA $09
  LDA [$04]
  AND #$00FF
  SEC
  SBC #$0020
  ASL
  ASL
  ASL
  ASL
  ASL
  ADC $08
  STA $08
  SEP #$20
  CLC
  RTS

advance:                  ; C=1 cell finished
.m8
  LDA [$04]
  REP #$20
  AND #$00FF
  TAX
  SEP #$20
  LDA.l PEN
  CLC
  ADC.l widths-32,X
  STA $07
  SEC
  SBC #$02
  BMI adv_next
  CMP #$11
  BCS adv_split
adv_next:
  LDA $07
  STA.l PEN
  REP #$20
  INC $04
  SEP #$20
  CLC
  RTS
adv_split:                ; ink continues in the next cell: keep the glyph, move left 16
  LDA.l PEN
  SEC
  SBC #$10
  STA.l PEN
  SEC
  RTS

cut_loop:                 ; from $82:C2C7, x16; accumulator width varies after a line break
  SEP #$20
  PHB
  PLA
  CMP #$7E
  BNE cut_new
  LDY #$E000              ; strings built in RAM keep the original decoder
  LDX $1FA7
  STX $00
  LDA ($00)
  JML $82C2CD
cut_new:
  LDY $1FA7
  BPL cut_ptr
  REP #$20
  LDA $0000,Y
  STA $1FA7
  SEP #$20
cut_ptr:
  REP #$20
  LDA $1FA7
  ORA #$8000
  STA $04
  SEP #$20
  LDA #CUTBANK
  STA $06
  LDA $1FB7
  BNE cut_fetch
  LDA #$00
  STA.l CPN
cut_fetch:
  LDA [$04]
  CMP #$F7
  BCC cut_text
  BEQ cut_col
  CMP #$FC
  BEQ cut_nl
  STZ $1FB6               ; end of text
  LDY #$0000
  JML $82C32D
cut_col:
  LDY #$0001
  LDA [$04],Y
  STA $1FB5
  REP #$20
  INC $1FA7
  INC $1FA7
  SEP #$20
  BRA cut_ptr
cut_nl:
  REP #$20
  INC $1FA7
  SEP #$20
  LDA #$00
  STA.l CPN
  PHK
  PEA cut_nl_ret-1
  PEA $800B
  JML $82C3D2
cut_nl_ret:
  SEP #$20
  REP #$10
  BRA cut_ptr
cut_text:
  LDA.l PEN               ; borrow PEN for the shared glyph routines
  PHA
  LDA.l CPN
  STA.l PEN
  REP #$20
  LDX #$001E
cut_clr:
  STZ $15FF,X
  DEX
  DEX
  BPL cut_clr
  SEP #$20
cut_gl:
  JSR next_glyph
  BCS cut_done
  LDY #$0000
  LDX #$0000
cut_or:
  LDA [$08],Y
  ORA $15FF,X
  STA $15FF,X
  INX
  INY
  CPY #$0020
  BNE cut_or
  JSR advance
  BCC cut_gl
cut_done:
  LDA.l PEN
  STA.l CPN
  PLA
  STA.l PEN
  REP #$20
  LDA $04
  DEC
  AND #$7FFF
  STA $1FA7               ; the engine increments it once per cell
  SEP #$20
  PHB
  LDA #$86
  PHA
  PLB
  LDA $1FB5
  LDX $1FAB
  LDY #$15FF
  PHK
  PEA cut_draw_ret-1
  PEA $800B
  JML $82C4B0
cut_draw_ret:
  SEP #$20
  PLB
  JML $82C2E1

ui_dma:                   ; from $80:856A: after a scene-load transfer of the button tiles, put the English ones on top
.m8
  LDA #$01
  STA $420B
  CPX #$ECB1              ; Sound Room tile transfer (list entry at $81:ECB1)
  BNE ui_notsnd
  PHX
  LDA #LOGOBANK
  STA $4304
  LDX #$0100              ; tile $10
  LDY #SNDSRC0
  JSR snd_put
  LDX #$0260              ; tiles $26-$2F
  LDY #SNDSRC1
  JSR snd_put
  LDX #$0360              ; tiles $36-$3F
  LDY #SNDSRC2
  JSR snd_put
  LDX #$0A90              ; tiles $A9-$C2
  LDY #SNDSRC3
  JSR snd_put
  PLX
  RTL
snd_put:
  STX $2116
  STY $4302
  LDY #$0020              ; 1 tile
  CPX #$0100
  BEQ snd_len
  LDY #$0140              ; 10 tiles
  CPX #$0A90
  BNE snd_len
  LDY #$0340              ; 26 tiles
snd_len:
  STY $4305
  LDA #$01
  STA $4300
  STA $420B
  RTS
ui_notsnd:
  LDY $0002,X
  CPY #$4D00
  BEQ ui_main
  CPY #$5D00
  BEQ ui_brief2
  CPY #$4000              ; title screen: last tile transfer (source $7F:4200)
  BNE ui_out1
  LDY $0004,X
  CPY #$4200
  BNE ui_out1
  LDY #$0040              ; Mode 7 tiles 1.. go to the high bytes
  STY $2116
  LDY #LOGOLEN
  STY $4305
  LDY #LOGOSRC
  STY $4302
  LDA #LOGOBANK
  STA $4304
  STZ $4300
  LDA #$19
  STA $4301
  LDA #$01
  STA $420B
  LDA #$18
  STA $4301
ui_out1:
  RTL
ui_brief2:
  LDY $0004,X
  CPY #$4000              ; briefing set, buttons 32-34 (source $7F:4000)
  BNE ui_out
  LDY #$5D00
  STY $2116
  LDY #UILEN2
  STY $4305
  LDY #UISRC2
  BRA ui_go
ui_main:
  LDY $0000,X
  CPY #$2000              ; briefing set
  BEQ ui_put
  CPY #$2200              ; battle set
  BEQ ui_put
  CPY #$0C00              ; headquarters map menu
  BNE ui_out
  LDY #$4D00
  STY $2116
  LDY #UILEN3
  STY $4305
  LDY #UISRC3
  BRA ui_go
ui_put:
  LDY #$4D00
  STY $2116
  LDY #UILEN
  STY $4305
  LDY #UISRC
ui_go:
  STY $4302
  LDA #UIBANK
  STA $4304
  LDA #$01
  STA $4300
  STA $420B
ui_out:
  RTL
map_dma:                  ; from $82:B969: after a Mode 7 tile load. For the Tokyo map (list entry $81:EC20) blank the painted label, load the sprite one
.m8
.x16
  LDA #$01
  STA $420B
  LDA #$00
  STA.l MAPFLAG
  CPX #$EC20
  BNE map_out
  LDY #LBLVRAM            ; high bytes; $4300/$4301 are still set for $2119
  STY $2116
  LDY #LBLSRC
  STY $4302
  LDA #LBLBANK
  STA $4304
  LDY #$0180
  STY $4305
  LDA #$01
  STA $420B
  STA $4300               ; words to $2118: sprite tiles $130-$133, $140-$143
  LDA #$18
  STA $4301
  LDY #$7300
  STY $2116
  LDY #$0080
  STY $4305
  LDA #$01
  STA $420B
  LDY #$7400
  STY $2116
  LDY #$0080
  STY $4305
  STA $420B
  STZ $4300
  LDA #$19
  STA $4301
  LDA #$5A
  STA.l MAPFLAG
map_out:
  RTL

spr_end:                  ; from $80:9345, end of the per-frame sprite pass: add the base label while the Tokyo map is shown at its normal scale
  REP #$30
  LDA.l MAPFLAG
  AND #$00FF
  CMP #$005A
  BNE spr_out
  LDA.l $7E057D           ; Mode 7 in use, matrix from the HDMA tables
  AND #$00FF
  CMP #$0080
  BNE spr_out
  LDA.l $7E057E
  BNE spr_out
  LDA.l $7E29B6           ; horizontal scale in the HDMA table; changes when the map zooms
  CMP #$00AA
  BNE spr_out
  LDA #$0224              ; x = 116 + 1.6 * ($1C4 - map centre x), as ((d + 96) * 51 >> 5) - 153 + 116
  SEC
  SBC.l $7E0586
  CMP #$00C0
  BCS spr_out
  STA $22
  ASL
  ADC $22
  STA $22
  ASL
  ASL
  ASL
  ASL
  ADC $22
  LSR
  LSR
  LSR
  LSR
  LSR
  SEC
  SBC #$0025
  STA $22
  LDA #$01E8              ; line from the table
  SEC
  SBC.l $7E0588
  CMP #$0087
  BCS spr_out
  TAX
  LDA.l lbl_y,X
  AND #$00FF
  CMP #$00FF
  BEQ spr_out
  STA $20
  STZ $24
  PHB
  PHK
  PLB
  LDY #lbl_list
  CLC
  PHK
  PEA spr_ret-1
  PEA $93CD               ; RTS -> RTL at $80:93CE
  JML $809081             ; the game's own sprite-list routine
spr_ret:
  PLB
spr_out:
  REP #$30
  LDA $4F
  PHK
  PEA spr_ret2-1
  PEA $93CD
  JML $809357             ; replaced code: hide the sprites left over from the last frame
spr_ret2:
  JML $80934A
lbl_list:
.db $01,$00,$00,$00,$00,$30,$21,$01,$00,$00,$10,$00,$32,$21,$FF
shift_tab:
