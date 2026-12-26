/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
/* Research-only descriptor matcher for the Stage2-03 primary JPEG hook.
 * Caller must validate shot pointer, exact owner/call path, format and lock.
 * Whitelist entries are compiled ONLY from measured native descriptors,
 * not from predicted crop dimensions. This module does not write images.
 */
typedef unsigned U;
typedef struct {unsigned short width,height; U active_base;} Geometry;
extern const Geometry native_geometry[];
extern const U native_geometry_count;
typedef struct {U ptr,width,height,pitch_words,first_line,last_line;} Region;
U match_region(const U *d,Region *o){
 if(!d||!o||d[0]!=1||d[1]!=0x20000000||d[3]||d[4]!=0x20000000||d[5]||d[7]!=16576||d[10]!=0x01000002||d[11])return 0;
 U width=d[8]/2,height=d[9];if(d[8]&1||width&1||!width||!height||height>6192||d[6]!=height*16576u)return 0;
 for(U i=0;i<native_geometry_count;i++){
  const Geometry *g=native_geometry+i;
  if(width!=g->width||height!=g->height||d[2]!=g->active_base)continue;
  if(d[7]&3||d[7]<d[8]||d[2]&3||d[7]>16576||height>6192)return 0;
  /* Do not use active + pitch*height when crop shifts x. Verify last active
   * byte, then align cache maintenance to cache line boundaries. */
  U first=d[2]&~63u,last=(d[2]+(height-1)*d[7]+d[8]+63u)&~63u;
  if(first<0x20000000u||last<=first||last>0x261e2400u)return 0;
  *o=(Region){d[2],width,height,d[7]/4,first,last};
  return 1;
 }
 return 0;
}
