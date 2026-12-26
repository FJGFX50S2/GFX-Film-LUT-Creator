/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
typedef unsigned U;typedef int I;typedef struct {I x0,x1,y0,y1;} Rect;
static inline U next(U *s){U q=*s;q^=q<<13;q^=q>>17;q^=q<<5;return *s=q;}
static U boxpairs(U W,U H,I cx,I cy,U rx,U ry,Rect*r){
 I x0=(cx-(I)rx)*(I)W/4096,x1=(cx+(I)rx)*(I)W/4096+1;
 I y0=(cy-(I)ry)*(I)H/4096,y1=(cy+(I)ry)*(I)H/4096+1;
 if(x0<0)x0=0;if(y0<0)y0=0;if(x1>(I)W)x1=W;if(y1>(I)H)y1=H;
 x0&=~1;x1=(x1+1)&~1;if(x1>(I)W)x1=W;
 *r=(Rect){x0,x1,y0,y1};
 if(x0>=x1||y0>=y1)return 0;
 return ((U)(x1-x0)/2)*(U)(y1-y0);
}
__attribute__((used,retain,section(".plan_entry"))) U cache_plan(U W,U H,U strength,U color,U seed,Rect*rects){
 if(!rects||W<2||H<2||W>16384||H>16384||(W&1)||strength==0||strength>2||color>2)return 0;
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
  (void)next(&s); (void)next(&s);
  U rx=1258291/ix,ry=1258291/iy;
  Rect rect;U area=boxpairs(W,H,cx,cy,rx,ry,&rect),share=budget/(n-i);
  // Shrink before rendering, never cut an existing gradient mid-image.
  for(U j=0;area>share && j<24;j++){rx=rx*7/8;ry=ry*7/8;if(!rx||!ry){area=0;break;}area=boxpairs(W,H,cx,cy,rx,ry,&rect);}
  if(area && area<=share){budget-=area;
   rects[changed++]=rect;

  }

 }
 return changed;
}
__attribute__((used,noinline)) U __aeabi_uidiv(U a,U b){
 if(!b)return 0;U q=0,bit=1;while(b<=a && !(b&0x80000000u)){b<<=1;bit<<=1;}
 while(bit){if(a>=b){a-=b;q|=bit;}b>>=1;bit>>=1;}return q;
}
__attribute__((used,noinline)) I __aeabi_idiv(I a,I b){
 U x=a<0?0u-(U)a:(U)a,y=b<0?0u-(U)b:(U)b;
 U q=__aeabi_uidiv(x,y);return (a<0)!=(b<0)?(I)(0u-q):(I)q;
}
