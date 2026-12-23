# crude static scan of the clean ROM: every abs / abs,X / abs,Y operand in $0300-$07FF (byte scan, may include data false positives)
import sys, collections
rom=open('../gng.nes','rb').read()[16:]
ABS={0xAD:'LDA',0x8D:'STA',0xAE:'LDX',0x8E:'STX',0xAC:'LDY',0x8C:'STY',0xEE:'INC',0xCE:'DEC',0x0D:'ORA',0x2D:'AND',0x4D:'EOR',0x6D:'ADC',0xED:'SBC',0xCD:'CMP',0xEC:'CPX',0xCC:'CPY',0x2C:'BIT',0x0E:'ASL',0x4E:'LSR',0x2E:'ROL',0x6E:'ROR'}
ABX={0xBD:'LDA',0x9D:'STA',0xBC:'LDY',0xFE:'INC',0xDE:'DEC',0x1D:'ORA',0x3D:'AND',0x5D:'EOR',0x7D:'ADC',0xFD:'SBC',0xDD:'CMP',0x1E:'ASL',0x5E:'LSR',0x3E:'ROL',0x7E:'ROR'}
ABY={0xB9:'LDA',0x99:'STA',0xBE:'LDX',0x19:'ORA',0x39:'AND',0x59:'EOR',0x79:'ADC',0xF9:'SBC',0xD9:'CMP'}
R=collections.defaultdict(set)
for i in range(len(rom)-2):
    op=rom[i]; a=rom[i+1]|rom[i+2]<<8
    if not 0x300<=a<0x800: continue
    for T,m in ((ABS,''),(ABX,',X'),(ABY,',Y')):
        if op in T: R[a].add(T[op]+m)
cands=[int(l,16) for l in open(sys.argv[1]) if l.strip()]
for c in cands:
    direct=sorted(R.get(c,()))
    idx=[(b,sorted(x for x in R[b] if ',' in x)) for b in range(c-0x30,c) if any(',' in x for x in R.get(b,()))]
    print(f'${c:04X} direct {direct}  indexed bases<=48 below: {["$%04X %s"%(b,"/".join(m)) for b,m in idx[-4:]]}')
