# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def patches_for(mask,old):
 assert mask in (1,3)
 code={
  0x8928a4:'cmp r3,#0; beq #0x89247c; cmp r3,#2; bne #0x892450; ands r7,r7,#1; beq #0x892450; b #0x89247c',
  0x8936e8:'tst r3,#0xfd',
  0x893770:'tst r5,#0xfd',
  0x893784:'b #0x893798',
  # In RAW+JPG, parent summary reflects the currently active JPEG border only.
  0x893798:'ldrb r5,[r4,#0x71]; cmp r5,#2; bne #0x8937b4; movw r5,#0x5000; movt r5,#0x89; ldr r4,[r5]; and r4,r4,#1; b #0x893c58; movw r5,#0x5000; b #0x893c4c',
 }
 # correct branch target: normal path begins at 0x8937b8
 code[0x893798]=code[0x893798].replace('#0x8937b4','#0x8937b8')
 if mask==3:
  # Date row is not actionable for mixed RAW+JPEG; the stored date bit
  # remains unchanged and is restored when the user returns to pure JPEG.
  code.update({
   0x893a44:'b #0x893a94',
   0x893a94:'cmp r5,#1; bne #0x893ab0; movw r6,#0x3f79; movt r6,#0x1c9; ldrb r6,[r6]; cmp r6,#2; beq #0x893a88; movw r6,#0x5000; b #0x893a48',
   0x893c68:'b #0x8937c0',
   0x8937c0:'movw r4,#0x3f79; movt r4,#0x1c9; ldrb r4,[r4]; cmp r4,#2; movweq r5,#0x3ac0; movwne r5,#0x4820; movt r5,#0x89; movw r4,#0x1244; movt r4,#0x89; str r5,[r4]; movw r5,#0x4800; movt r5,#0x89; b #0x893c70',
  })
 p={addr:bytes(k.asm(s,addr)[0]) for addr,s in code.items()}
 if mask==3:p[0x893ac0]=('日期 不可用\0').encode('utf-16le').ljust(16,b'\0')
 for addr,b in p.items():
  if addr in (0x893798,0x8937c0,0x893a94,0x893ac0):assert not any(old[addr:addr+len(b)]),(hex(addr),len(b))
 assert old[0x8928ac:0x8928c0]==bytes(20)
 return p
def apply(mask,old):
 p=patches_for(mask,old);new=bytearray(old)
 for a,b in p.items():new[a:a+len(b)]=b
 # only private settings/capture and explicit label addresses
 return new,p
