"""Native-style badge derived from original AREA LCD output. Pure offline asset generator."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import struct,hashlib,json
p=Path(__file__).resolve().parents[1]
im=Image.open(p/'evidence/stock-area-reference.png').convert('RGB')
ref=im.crop((980,160,1006,190)).convert('L')
ref.save(p/'evidence/stock-hand-reference.png')
N=4;W,H=54,108
canvas=Image.new('RGBA',(W*N,H*N));d=ImageDraw.Draw(canvas)
d.rounded_rectangle((0,0,(W+8)*N-1,H*N-1),radius=4*N,fill=(255,255,255,255))
d.rounded_rectangle((N,N,(W+8)*N-1,H*N-N-1),radius=3*N,fill=(51,51,51,255))
badge=canvas.resize((W,H),Image.Resampling.LANCZOS)
# Actual stock pupil/hand pixels, including antialiased dark outline, on same #333 fill.
badge.paste(ref.convert('RGBA'),((W-ref.width)//2,19))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf',26)
mask=Image.new('L',(W,35));dd=ImageDraw.Draw(mask);bb=dd.textbbox((0,0),'LUT',font=font)
dd.text(((W-(bb[2]-bb[0]))//2-bb[0],-bb[1]+2),'LUT',fill=255,font=font)
badge.paste((255,255,255,255),(0,57,W,92),mask)
# Quantize 8-bit luminance and alpha only; reduce native draw calls by merging rectangles.
colors=[];rows={};rects=[]
for y in range(H):
 x=0;row={}
 while x<W:
  def quant(xx):
   r,g,b,a=badge.getpixel((xx,y));return (round(r/17)*17,round(a/51)*51)
  c=quant(x);z=x+1
  while z<W and quant(z)==c:z+=1
  if c[1]:
   if c not in colors:colors.append(c)
   k=(x,z-x,colors.index(c))
   if k in rows:rec=rows[k];rec[3]+=1
   else:rec=[x,y,z-x,1,k[2]];rects.append(rec)
   row[k]=rec
  x=z
 rows=row
rects.sort(key=lambda r:r[4])
asm="""push {r4-r8,lr}
ldr r4,=rects
ldr r5,=endrects
mvn r6,#0
loop:
cmp r4,r5
bhs done
ldrb r7,[r4,#4]
cmp r7,r6
beq same
mov r6,r7
ldr r2,=colors
add r2,r2,r7,lsl #4
movw r0,#0x1121
mov r1,#4
bl #0x136d390
same:
ldrb r0,[r4]
movw r8,#970
add r0,r0,r8
ldrb r1,[r4,#1]
add r1,r1,#660
ldrb r2,[r4,#2]
ldrb r3,[r4,#3]
rsb r1,r1,#768
sub r1,r1,r3
bl #0x136e2a8
add r4,r4,#5
b loop
done:
pop {r4-r8,pc}
.ltorg
.align 4
colors:
"""
for c,a in colors:
 asm+='.word '+','.join(hex(v) for v in struct.unpack('<4I',struct.pack('<4f',c/255,c/255,c/255,a/255)))+'\n'
asm+='rects:\n'
for r in rects:asm+='.byte '+','.join(map(str,r))+'\n'
asm+='endrects:\n'
(p/'source/small_edge.s').write_text(asm)
badge.save(p/'evidence/badge.png')
print('rectangles',len(rects),'colors',len(colors),'data bytes',5*len(rects)+16*len(colors))
