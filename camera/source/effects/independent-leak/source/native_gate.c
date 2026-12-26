/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
/* Simulation-only native integration candidate, exact Stage2-03 application.
 * No direct hardware deployment. Actual format gates copied from Stage2-03,
 * dynamic geometry matched against measured native JPEG descriptors.
 */
typedef unsigned U;typedef unsigned char B;
typedef struct {U ptr,width,height,pitch_words,first_line,last_line;} Region;
typedef struct {int x0,x1,y0,y1;} Rect;
extern U cache_plan(U,U,U,U,U,Rect*);
extern U match_region(const U*,Region*);
extern U leak_for_photo(volatile U*,U,U,U,U,U,U,U,U);
static inline void dsb(void){__asm__ volatile("dsb sy":::"memory");}
static inline void dmb(void){__asm__ volatile("dmb ish":::"memory");}
static inline U lock(volatile U*p){U v,status;__asm__ volatile("ldrex %0,[%2]\n cmp %0,#0\n bne 1f\n strex %1,%3,[%2]\n b 2f\n1: clrex\n mov %1,#1\n2:" :"=&r"(v),"=&r"(status):"r"(p),"r"(1):"cc","memory");dmb();return status==0;}
static void cache_region(const Region*r,const Rect*q,U clean){
 U pitch=r->pitch_words*4,bytes=(q->x1-q->x0)*2;
 dsb();
 for(U row=q->y0;row<(U)q->y1;row++){
  U p=r->ptr+row*pitch+q->x0*2,first=p&~63u,end=(p+bytes+63u)&~63u;
  if(clean){for(U a=first;a<end;a+=64)__asm__ volatile("mcr p15,0,%0,c7,c10,1"::"r"(a):"memory");}
  else{for(U a=first;a<end;a+=64)__asm__ volatile("mcr p15,0,%0,c7,c6,1"::"r"(a):"memory");}
 }
 dsb();
}
__attribute__((used,retain,section(".gate_entry"))) U native_leak_gate(U shot,const U*d,U mode){
 if(mode<1||mode>6||shot<0x04300000||shot>0x3fff8000||(shot&3)||d!=(const U*)(shot+0x128))return 0;
 if(shot>0x1fff8000&&shot<=0x261e23ff)return 0;
 const volatile B*s=(const volatile B*)shot;
 U film=s[0x8e0];if(film>0x16||film==4||s[0x906]||s[0x8ca]||(s[0xe7d]&4)||s[0x41db])return 0;
 U quality=s[0x8cc];if(quality!=0x1f&&(quality<0x21||quality>0x24))return 0;
 Region r;if(!match_region(d,&r))return 0;
 // Existing Stage2-03 mapping check, require all 98 entries before obtaining lock.
 const volatile U*map=(const volatile U*)0x120800;
 for(U offset=0;offset<=0x6100000;offset+=0x100000)
  if(*map++!=(0x20056c16|(offset&0x7000000)))return 0;
 volatile U*busy=(volatile U*)0x895004;
 if(!lock(busy))return 0;
 // Volatile counter + original shot time string, never alter original camera settings.
 volatile U*counter=(volatile U*)0x89500c;
 U seed=*counter+1;*counter=seed;
 for(U i=0;i<19;i++)seed=(seed^s[0x33c8+i])*16777619u;
#ifdef NATIVE_PROBE_FIXED
 seed=7933; // Deterministic smoke-test only, excluded from eventual package.
#endif
 Rect rects[3];U nr=cache_plan(r.width,r.height,1+((mode-1)&1),(mode-1)/2,seed,rects);
 if(!nr||nr>3){dmb();*busy=0;return 0;}
 for(U i=0;i<nr;i++){const Rect*q=&rects[i];if(q->x0<0||q->y0<0||q->x1<=q->x0||q->y1<=q->y0||(U)q->x1>r.width||(U)q->y1>r.height){dmb();*busy=0;return 0;}}
 for(U i=0;i<nr;i++)cache_region(&r,&rects[i],0);
 U n=leak_for_photo((volatile U*)r.ptr,r.width,r.height,r.pitch_words,1+((mode-1)&1),(mode-1)/2,seed,0,s[0x333c]);
 for(U i=0;i<nr;i++)cache_region(&r,&rects[i],1);
 dmb();*busy=0;return n;
}
