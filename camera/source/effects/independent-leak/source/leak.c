/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
/* Independent GFX light leak implementation. No adopted upstream code.
   Packed Y0,Y1,Cb,Cr; one photo; draw only verified active geometry.
   Caller supplies non-persistent per-shot seed, strength 0..2, palette 0..2.
   This module is a standalone candidate, not yet a camera patch. */
typedef unsigned U;
typedef int I;
typedef unsigned char B;
typedef struct {I y,cb,cr;} Color;
static const B palette[][3]={{255,205,70},{255,125,25},{235,35,35},{220,40,150},{110,50,225},{40,170,225},{255,90,40},{235,30,30},{165,15,35}};
static inline U next(U *s){U q=*s;q^=q<<13;q^=q>>17;q^=q<<5;return *s=q;}
static inline I clip(I v){return v<0?0:v>255?255:v;}
static inline Color ycc(const B *p){Color q;I R=p[0],G=p[1],Bv=p[2];
 q.y=(19595*R+38470*G+7471*Bv+32768)>>16;
 q.cb=(-11058*R-21710*G+32768*Bv+32768)>>16;
 q.cr=(32768*R-27439*G-5329*Bv+32768)>>16;
 return q;}
static inline I mulq(I a,I b){return (a*b+2048)>>12;}
static inline I interp(I a,I b,I c,I t,I q,I tt,I qq,I qt){return (a*qq+b*qt+c*tt+2048)>>12;}
static U boxpairs(U W,U H,I cx,I cy,U rx,U ry){
 I x0=(cx-(I)rx)*(I)W/4096,x1=(cx+(I)rx)*(I)W/4096+1;
 I y0=(cy-(I)ry)*(I)H/4096,y1=(cy+(I)ry)*(I)H/4096+1;
 if(x0<0)x0=0;if(y0<0)y0=0;if(x1>(I)W)x1=W;if(y1>(I)H)y1=H;
 x0&=~1;x1=(x1+1)&~1;if(x1>(I)W)x1=W;
 if(x0>=x1||y0>=y1)return 0;
 return ((U)(x1-x0)/2)*(U)(y1-y0);
}
/* Center normalized to Q12; inverse radius distribution measured in X70.
   Input headroom is the proposed protection derived from actual gray tests. */
__attribute__((noinline)) static U spot(volatile U *p,U W,U H,U stride,I cx,I cy,U rx,U ry,U amp,const Color *colors){
 I x0=(cx-(I)rx)*((I)W)/4096,x1=(cx+(I)rx)*((I)W)/4096+1;
 I y0=(cy-(I)ry)*((I)H)/4096,y1=(cy+(I)ry)*((I)H)/4096+1;
 if(x0<0)x0=0;if(y0<0)y0=0;if(x1>(I)W)x1=W;if(y1>(I)H)y1=H;
 x0&=~1;x1=(x1+1)&~1;if(x1>(I)W)x1=W;
 if(x0>=x1||y0>=y1)return 0;
 /* Q14 normalized distance of pair center. 64-bit only on setup;
    pair increments avoid per-pixel division. Bounding rectangle guards. */
 I stepx=(I)((134217728u+W*rx/2)/(W*rx));
 I stepy=(I)((67108864u+H*ry/2)/(H*ry));
 I dx0=(I)(((((x0+1)*4096+(I)W/2)/(I)W)-cx)*16384/(I)rx);
 I dy0=(I)(((((2*y0+1)*2048+(I)H/2)/(I)H)-cy)*16384/(I)ry);
 U lut[256];
 for(U k=0;k<256;k++){
  I t=(I)k*16,q=4096-t,tt=mulq(t,t),qq=mulq(q,q),qt=2*mulq(q,t);
  I fall=mulq(qq,4096+t),A=(I)((fall*amp+128)>>8);
  I Y=mulq(interp(colors[0].y,colors[1].y,colors[2].y,t,q,tt,qq,qt),A);
  I Cb=mulq(interp(colors[0].cb,colors[1].cb,colors[2].cb,t,q,tt,qq,qt),A);
  I Cr=mulq(interp(colors[0].cr,colors[1].cr,colors[2].cr,t,q,tt,qq,qt),A);
  lut[k]=(U)clip(Y)|((U)(B)Cb<<8)|((U)(B)Cr<<16);
 }
 U touched=0;
 for(I y=y0,dy=dy0;y<y1;y++,dy+=stepy){
  if(dy<=-16384||dy>=16384)continue;
  I yy=(dy*dy)>>16;volatile U *row=p+(U)y*stride;
  for(I x=x0,dx=dx0;x<x1;x+=2,dx+=stepx){
   if(dx<=-16384||dx>=16384)continue;
   I t=((dx*dx)>>16)+yy;if(t>=4096)continue;
   U vtab=lut[(U)t>>4];if(!vtab)continue;
   I dyc=vtab&255,dcb=(signed char)(vtab>>8),dcr=(signed char)(vtab>>16);
   U v=row[x/2];I y1v=v&255,y2v=(v>>8)&255,head1=255-y1v,head2=255-y2v;
   I head=(head1+head2+1)>>1;
   I n1=clip(y1v+((head1*dyc+128)>>8)),n2=clip(y2v+((head2*dyc+128)>>8));
   I cb=clip(((v>>16)&255)+((head*dcb+128)>>8));
   I cr=clip((v>>24)+((head*dcr+128)>>8));
   U n=(U)n1|((U)n2<<8)|((U)cb<<16)|((U)cr<<24);
   if(n!=v){row[x/2]=n;touched++;}
  }
 }return touched;
}
__attribute__((used,retain)) U leak(volatile U *p,U W,U H,U stride,U strength,U color,U seed){
 if(!p||W<2||H<2||W>16384||H>16384||(W&1)||stride<W/2||stride>8192||strength==0||strength>2||color>2)return 0;
 U s=seed?seed:0x6a09e667u;
 /* Seed diffusion so adjacent capture counters do not predict edge. */
 s^=s>>16;s*=0x7feb352du;s^=s>>15;s*=0x846ca68bu;s^=s>>16;s|=1u;
 if((next(&s)>>8)%6==0)return 0;
 U n=(next(&s)>>8)%100; n=strength==1?(n<70?1:2):(n<30?1:n<80?2:3);
 U changed=0,budget=(W*H)/8;if(budget>3000000u)budget=3000000u;
 for(U i=0;i<n;i++){
  U edge=(next(&s)>>8)&7;I outside=(I)((next(&s)>>8)%301);I along=300+(I)((next(&s)>>8)%3497);
  I cx=0,cy=0;U ix=560+(next(&s)>>8)%1541,iy=300+(next(&s)>>8)%1801;
  if(edge==0){cx=-outside;cy=along;}else if(edge==1){cx=4096+outside;cy=along;}
  else if(edge==2){cy=-outside;cx=along;U tmp=ix;ix=iy;iy=tmp;}else if(edge==3){cy=4096+outside;cx=along;U tmp=ix;ix=iy;iy=tmp;}
  else{cx=(edge&1)?4096+outside:-outside;cy=(edge&2)?4096+outside:-outside;ix=560+(next(&s)>>8)%741;iy=560+(next(&s)>>8)%741;}
  U amp=strength==1?85+(next(&s)>>8)%71:190+(next(&s)>>8)%67;
  U sel=(next(&s)>>8),indices[3];
  if(color==0){indices[0]=(sel%3==0)?1:0;indices[1]=indices[0]+1;indices[2]=indices[0]?8:2;}
  else if(color==1){indices[0]=6;indices[1]=7;indices[2]=8;}
  else {indices[0]=sel%4;indices[1]=indices[0]+1;indices[2]=indices[0]+2;}
  Color c[3];for(U k=0;k<3;k++)c[k]=ycc(palette[indices[k]]);
  U rx=1258291/ix,ry=1258291/iy;
  U area=boxpairs(W,H,cx,cy,rx,ry),share=budget/(n-i);
  // Shrink before rendering, never cut an existing gradient mid-image.
  for(U j=0;area>share && j<24;j++){rx=rx*7/8;ry=ry*7/8;if(!rx||!ry){area=0;break;}area=boxpairs(W,H,cx,cy,rx,ry);}
  if(area && area<=share){budget-=area;
#ifdef LEAK_PLAN_ONLY
   changed+=area;
#else
   changed+=spot(p,W,H,stride,cx,cy,rx,ry,amp,c);
#endif
  }

 }
 return changed;
}
/* Cortex-A9 has no integer divide instruction. These isolated setup helpers
   avoid an external runtime; no per-pixel variable divide. */
__attribute__((used,noinline)) U __aeabi_uidiv(U a,U b){
 if(!b)return 0;U q=0,bit=1;while(b<=a && !(b&0x80000000u)){b<<=1;bit<<=1;}
 while(bit){if(a>=b){a-=b;q|=bit;}b>>=1;bit>>=1;}return q;
}
__attribute__((used,noinline)) I __aeabi_idiv(I a,I b){
 U x=a<0?0u-(U)a:(U)a,y=b<0?0u-(U)b:(U)b;
 U q=__aeabi_uidiv(x,y);return (a<0)!=(b<0)?(I)(0u-q):(I)q;
}
/* Stage2-03 border geometry is applied only for the validated L4:3 case.
   Parameter effective_border reflects the capture gate (not saved menu state).
   The following draw is before the border; the already-defined photo region
   supplies the coordinate system so no light is lost behind the black frame. */
__attribute__((used,retain,section(".photo_entry"))) U leak_for_photo(volatile U *p,U W,U H,U stride,U strength,U color,U seed,U effective_border,U ori){
 if(!p||W<2||H<2||W>16384||H>16384||(W&1)||stride<W/2||stride>8192)return 0;
 if(effective_border&&W==8256&&H==6192){
  U x,y;if(ori==2||ori==4){x=(W*6/100)&~1u;y=(H*24/1000)&~1u;}
  else{x=(W*24/1000)&~1u;y=(H*6/100)&~1u;}
  p+=y*stride+x/2;W-=2*x;H-=2*y;
 }
 return leak(p,W,H,stride,strength,color,seed);
}
