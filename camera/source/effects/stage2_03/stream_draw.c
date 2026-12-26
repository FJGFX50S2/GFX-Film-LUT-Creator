/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
/* Menu-isolated GFX50S II virtual-only experiment. Render spans directly;
   no external rectangle list, no heap, no global state or frame allocation.
   Caller validates the frame ownership and size before calling. */
typedef unsigned U;
typedef unsigned char B;
static const B glyph[][7]={
 {4,12,4,4,4,4,14},{14,17,1,2,4,8,31},{14,17,19,21,25,17,14},
 {6,8,16,30,17,17,14},{0,17,10,4,10,17,0},{2,6,10,18,31,2,2},
 {0,0,0,0,0,6,6},{31,16,30,1,1,17,14}, {0}, {14,17,16,23,17,17,14},{31,16,16,30,16,16,16},{17,17,10,4,10,17,17},{15,16,16,14,1,1,30},{14,4,4,4,4,4,14}};
static const B labels[]={0,1,2,8,2,0,3,4,5,6,7,9,10,11,8,7,2,12,8,13,13};
static const B digits[]={63,6,91,79,102,109,125,7,127,111};
#include "date_mask.h"
static const B days[]={31,28,31,30,31,30,31,31,30,31,30,31};
__attribute__((noinline,section(".draw_box"))) static void box(volatile U *p,U x,U y,U w,U h,U color,U ori){
 if(ori==2){U old=x;x=y;y=6192-old-w;U tmp=w;w=h;h=tmp;}
 else if(ori==4){U old=x;x=8256-y-h;y=old;U tmp=w;w=h;h=tmp;}
 else if(ori==3){x=8256-x-w;y=6192-y-h;}
 if((x|w)&1u || x>=8256 || y>=6192 || !w || !h || w>8256-x || h>6192-y)return;
 p+=y*4144+x/2;
 for(U j=0;j<h;j++){
  volatile U *q=p;
  for(U k=0;k<w/2;k++)*q++=color;
  p+=4144;
 }
}
#define BOX(x,y,w,h,c) do {box(p,x,y,w,h,c,ori);count++;}while(0)
static U pair(const B *q){
 U a=(U)q[0]-48u,b=(U)q[1]-48u;
 return a<=9 && b<=9 ? a*10+b:100;
}
/* Date mask is a compact per-pixel segment ID (3 bits) plus alpha (5 bits).
   The 10x interpolation keeps rounded, oblique strokes and warm soft edges.
   YCbCr 4:2:2: each luma channel gets its own alpha, chroma uses their mean.
   No extra buffer, only the bounded date region is changed. */
static inline U datum(const B *tab,U w,U h,U x,U y,U mask){
 if(x>=w||y>=h)return 0;
 U v=tab[y*w+x];return (mask&(1u<<(v>>5))) ? (v&31):0;
}
__attribute__((noinline)) static U cov(const B *tab,U w,U h,U x,U y,U mask){
 U ix=x/10,iy=y/10,fx=x%10,fy=y%10;
 U a=datum(tab,w,h,ix,iy,mask)*(10-fx)+datum(tab,w,h,ix+1,iy,mask)*fx;
 U b=datum(tab,w,h,ix,iy+1,mask)*(10-fx)+datum(tab,w,h,ix+1,iy+1,mask)*fx;
 return ((a*(10-fy)+b*fy)*255+1550)/3100;
}
static inline U blend(U n,U t,U a){return (n*(255-a)+t*a+127)/255;}
__attribute__((noinline)) static void stamp(volatile U *p,U x,U y,const B *tab,U w,U h,U mask,U ori){
 U W=w*10,H=h*10;
 if(ori==2){U old=x;x=y;y=6192-old-W;U tmp=W;W=H;H=tmp;}
 else if(ori==4){U old=x;x=8256-y-H;y=old;U tmp=W;W=H;H=tmp;}
 else if(ori==3){x=8256-x-W;y=6192-y-H;}
 if((x|W)&1u || x>=8256 || y>=6192 || W>8256-x||H>6192-y)return;
 p+=y*4144+x/2;
 for(U j=0;j<H;j++){
  volatile U *q=p;
  for(U i=0;i<W;i+=2,q++){
   U a,b;
   if(ori==2){a=cov(tab,w,h,H-1-j,i,mask);b=cov(tab,w,h,H-1-j,i+1,mask);}
   else if(ori==4){a=cov(tab,w,h,j,W-1-i,mask);b=cov(tab,w,h,j,W-2-i,mask);}
   else if(ori==3){a=cov(tab,w,h,W-1-i,H-1-j,mask);b=cov(tab,w,h,W-2-i,H-1-j,mask);}
   else {a=cov(tab,w,h,i,j,mask);b=cov(tab,w,h,i+1,j,mask);}
   if(!(a|b))continue;
   U v=*q,c=(a+b+1)>>1;
   *q=blend(v&255,162,a)|(blend((v>>8)&255,162,b)<<8)|
      (blend((v>>16)&255,78,c)<<16)|(blend(v>>24,187,c)<<24);
  }
  p+=4144;
 }
}
__attribute__((used,retain)) U stream(volatile U *p,U flags,const B *date,U ori){
 if(!p||!flags||flags>3)return 0;
 U count=0,year=100,month=0,day=0,valid=0;
 /* Read only when date enabled. Date source is the existing simulated shot-context field. */
 if((flags&2)&&date&&date[0]=='2'&&date[1]=='0'&&date[4]==':'&&date[7]==':'&&date[10]==' '){
  year=pair(date+2);month=pair(date+5);day=pair(date+8);
  valid=year<100&&month&&month<=12&&day&&day<=days[month-1]+(month==2&&!(year&3));
 }
 U W=(ori==2||ori==4)?6192:8256,H=(ori==2||ori==4)?8256:6192;
 U top=(H*6/100)&~1u,side=(W*24/1000)&~1u,margin=(W*47/1000)&~1u;
 if(flags&1){
  U c=0x817f0808;
  BOX(0,0,W,top,c);BOX(0,H-top,W,top,c);
  BOX(0,top,side,H-2*top,c);BOX(W-side,top,side,H-2*top,c);
  for(U i=0;i<21;i++){
   U g=labels[i];if(g==8)continue;
   U start=i<6?margin+i*84:i<11?W-margin-406+(i-6)*84:((W-826)/2&~1u)+(i-11)*84;
   U yy=((top-98)/2)&~1u;if(i>=11)yy+=H-top;
   for(U y=0;y<7;y++)for(U x=0;x<5;x++)if(glyph[g][y]&(16>>x))
    BOX(start+x*14,yy+y*14,14,14,0xa038b0b0);
  }
 }
 if((flags&2)&&valid){
  U x=(W-((flags&1)?side:0)-(W*35/1000)-1000)&~1u;
  U y=(H-((flags&1)?top:0)-(H*43/1000)-200)&~1u;
  stamp(p,x,y,apost_mask,4,7,1,ori);count++;x+=50;
  for(U i=0;i<6;i++){
   U v=i<2?year:i<4?month:day;U mask=digits[(i&1)?v%10:v/10];
   stamp(p,x,y,date_mask,14,20,mask,ori);count++;
   x+=(i&1)?190:130;
  }
 }
 return count;
}
