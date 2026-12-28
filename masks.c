#include "lvgl.h"
#include "src/draw/lv_draw_buf_private.h"
#include <stdio.h>
#include <assert.h>
#include <string.h>
int main(void) {
 lv_init();
 lv_draw_buf_interface_t other=lv_draw_buf_cpu_interface;
 for(int ch=33;ch<127;ch++) for(int pad=0;pad<2;pad++) for(int alt=0;alt<2;alt++){
   lv_font_glyph_dsc_t g={0};
   assert(lv_font_get_glyph_dsc(&lv_font_montserrat_14,&g,ch,0));
   unsigned char mem[1024];
   memset(mem,0xa5,sizeof(mem));
   unsigned stride=g.box_w+pad*3;
   assert(stride*g.box_h<sizeof(mem)-16);
   lv_draw_buf_cpu_t b={0};
   lv_draw_buf_cpu_init(&b,g.box_w,g.box_h,LV_COLOR_FORMAT_A8,stride,mem+8,sizeof(mem)-16);
   b.base.ifc=alt?&other:&lv_draw_buf_cpu_interface;
   unsigned writes=b.base.write_count;
   assert(lv_font_get_glyph_bitmap(&g,&b.base,b.base.ifc));
   assert(!b.base.map_count && !b.base.write_map_count && b.base.write_count==writes+1);
   fwrite(mem,1,sizeof(mem),stdout);
   lv_font_glyph_release_draw_data(&g);
 }
}
