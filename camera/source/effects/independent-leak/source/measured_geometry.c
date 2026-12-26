/* GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build. */
typedef unsigned U; typedef struct {unsigned short width,height; U active_base;} Geometry;
const Geometry native_geometry[] = {
 {0x2040,0x1830,0x20000000}, /* off */
 {0x2040,0x1580,0x20570200}, /* L32 */
 {0x2040,0x1220,0x20c44600}, /* L169 */
 {0x1830,0x1830,0x20000840}, /* L11 */
 {0x2040,0xbe8,0x218d9b00}, /* L65 */
 {0x1e40,0x1830,0x20000240}, /* L54 */
 {0x1c40,0x1830,0x20000420}, /* L76 */
 {0xfa0,0xbb8,0x20000000}, /* S43 */
 {0xfa0,0xa68,0x202a7e00}, /* S32 */
 {0xfa0,0x8c8,0x205f1a00}, /* S169 */
 {0xbb0,0xbb0,0x20000420}, /* S11 */
 {0xfa0,0x5c8,0x20c03a00}, /* S65 */
 {0xea0,0xbb8,0x20000120}, /* S54 */
 {0xdb0,0xbb8,0x20000240}, /* S76 */
};
const U native_geometry_count=sizeof(native_geometry)/sizeof(native_geometry[0]);
