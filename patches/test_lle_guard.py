import pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path('work/phase4-vfpu/nakagawa/tools').resolve()))
import codegen

for store in (False, True):
    word = ((0x3e if store else 0x36) << 26) | (4 << 21)
    for delay in (None, 0x1220):
        line = codegen.normal_line(0x1234, word, lle_cpu=True, delay_branch_pc=delay)
        assert 'sr_vfpu_interp' not in line
        c = r'''#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {uint32_t pc,r[32],vi[128];} CpuState;
static unsigned char mem[64]; static int guard_calls,ends,err;
static void sr_begin(CpuState*s,uint32_t p,uint32_t w){(void)s;(void)p;(void)w;}
static void sr_end(CpuState*s,uint32_t a,uint32_t n){(void)s;(void)a;(void)n;ends++;}
static int sr_guest_span_readable(uint32_t a,uint32_t n){return a<=64&&n<=64-a;}
static int sr_guest_span_writable(uint32_t a,uint32_t n){return sr_guest_span_readable(a,n);}
static uint32_t MEM_R32(uint32_t a){uint32_t v;memcpy(&v,mem+a,4);return v;}
static void MEM_W32_PC(uint32_t a,uint32_t v,uint32_t p){(void)p;memcpy(mem+a,&v,4);}
static void sr_oor(uint32_t a,uint32_t v,int w){(void)a;(void)v;(void)w;err++;}
static void sr_unimplemented(uint32_t p,const char*m){(void)p;(void)m;err++;}
static int sr_cpu_guard_access(CpuState*s,uint32_t a,unsigned width,int store,uint32_t pc,uint32_t branch,unsigned delay){
  guard_calls++; if(width!=16 || store!=STORE || pc!=0x1234 || branch!=BRANCH || delay!=DELAY)err++;
  if((a&15) || a>=0x80000000u){s->pc=0x80000180;return 1;} return 0;}
static void generated(CpuState*s){ LINE }
int main(void){for(unsigned k=0;k<70;k++){unsigned a=k<66?k:(0xfffffffcu+k-66);CpuState s;memset(&s,0,sizeof(s));for(int i=0;i<64;i++)mem[i]=(unsigned char)(i+1);for(int i=0;i<4;i++)s.vi[i]=0x12345678+i;unsigned char old[64];memcpy(old,mem,64);s.r[4]=a;s.pc=0x9999;ends=guard_calls=err=0;generated(&s);if(guard_calls!=1)return 1;if((a&15)||a>=0x80000000u){if(err||ends!=1||s.pc!=0x80000180||memcmp(old,mem,64))return 2;for(int i=0;i<4;i++)if(s.vi[i]!=0x12345678u+(unsigned)i)return 3;}else if(a>48){if(err!=2||ends!=1||s.pc!=0x1234||memcmp(old,mem,64))return 7;for(int i=0;i<4;i++)if(s.vi[i]!=0x12345678u+(unsigned)i)return 8;}else{if(err||s.pc!=0x9999)return 4;for(int i=0;i<4;i++){uint32_t expected;memcpy(&expected,old+a+4*i,4);if(STORE){uint32_t v;memcpy(&v,mem+a+4*i,4);if(v!=0x12345678u+(unsigned)i)return 5;}else if(s.vi[i]!=expected)return 6;}}}return 0;}
'''.replace('LINE',line).replace('STORE',str(int(store))).replace('BRANCH',hex(delay or 0)).replace('DELAY',str(int(delay is not None)))
        with tempfile.TemporaryDirectory() as d:
            src=pathlib.Path(d)/'test.c'; exe=pathlib.Path(d)/'test'; src.write_text(c)
            subprocess.run(['cc','-std=c11',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
        print(('sv.q' if store else 'lv.q'), 'delay=',delay,'PASS')
