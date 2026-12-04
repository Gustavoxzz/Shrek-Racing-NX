#!/usr/bin/env python3
"""Compare one simple generated quad function on ARM64 QEMU using private inputs.

Input C and the temporary test binary may contain game-derived code; do not publish them.
The memory model and VFPU fallback below are synthetic, not the Switch runtime.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('aot',type=Path);p.add_argument('function');p.add_argument('rootfs',type=Path);p.add_argument('qemu',type=Path);a=p.parse_args()
if not re.fullmatch(r'f_[0-9a-fA-F]{8}',a.function):p.error('function must be a generated f_<8 hex> name')
def find_function(root):
    pattern=re.compile(r'(?ms)^void '+re.escape(a.function)+r'\(CpuState \*s\) \{.*?^\}')
    found=[]
    for path in root.glob('*.c'):
        found+=pattern.findall(path.read_text(encoding='utf-8'))
    if len(found)!=1:raise ValueError('expected exactly one generated function')
    return found[0]
old=find_function(a.baseline);new=find_function(a.aot)
if 'sr_vfpu_interp' not in old or 'sr_vfpu_interp' in new:raise ValueError('expected a removed fallback in this function')
old=old.replace('void '+a.function+'(', 'void baseline(',1);new=new.replace('void '+a.function+'(', 'void optimized(',1)
pre=r'''
#include <stdint.h>
#define SR_VFPU_OTHER 0
#define SR_VFPU_COMPUTE 1
#define SR_VFPU_STATE 2
#define SR_HOST_STACK_CHECK(pc) ((void)(pc))
#define SR_YIELD(s,pc) ((void)(s),(void)(pc))
#define SR_AOT_RETURN_CAPTURE(s,pc) ((void)(s),(void)(pc))
typedef struct {uint32_t pc,r[32],vi[128];} CpuState;
void *memset(void *p,int c,unsigned long n){unsigned char *q=p;while(n--)*q++=(unsigned char)c;return p;}
static unsigned char mem[64];static unsigned oor,unimpl;static void *stderr;
static void sr_begin(CpuState*s,uint32_t p,uint32_t w){(void)s;(void)p;(void)w;}
static void sr_end(CpuState*s,uint32_t a,uint32_t n){(void)s;(void)a;(void)n;}
static int sr_guest_span_readable(uint32_t a,uint32_t n){return a<=64&&n<=64-a;}
static int sr_guest_span_writable(uint32_t a,uint32_t n){return sr_guest_span_readable(a,n);}
static uint32_t MEM_R32(uint32_t a){return (uint32_t)mem[a]|((uint32_t)mem[a+1]<<8)|((uint32_t)mem[a+2]<<16)|((uint32_t)mem[a+3]<<24);}
static void MEM_W32_PC(uint32_t a,uint32_t v,uint32_t p){(void)p;for(unsigned i=0;i<4;i++)mem[a+i]=(unsigned char)(v>>(i*8));}
static void sr_oor(uint32_t a,uint32_t v,int w){(void)a;(void)v;(void)w;oor++;}
static void sr_unimplemented(uint32_t p,const char*m){(void)p;(void)m;unimpl++;}
static int fprintf(void*p,const char*fmt,...){(void)p;(void)fmt;return 0;}
static int sr_vfpu_interp(CpuState*s,uint32_t w){
 unsigned op=w>>26,vt=((w>>16)&31)|((w&1)<<5),store=(op==0x3e);uint32_t a=s->r[(w>>21)&31];
 if(vt!=0 || (op!=0x36 && op!=0x3e))return SR_VFPU_OTHER;
 if(!sr_guest_span_readable(a,16)){sr_oor(a,0,store);return SR_VFPU_OTHER;}
 for(unsigned i=0;i<4;i++)if(store)MEM_W32_PC(a+i*4,s->vi[i],s->pc);else s->vi[i]=MEM_R32(a+i*4);
 return store?SR_VFPU_STATE:SR_VFPU_COMPUTE;
}
'''
post=r'''
static int test(void){const uint32_t addr[]={0,1,4,15,16,47,48,49,64,0xfffffffcu};
 for(unsigned x=0;x<10;x++)for(unsigned y=0;y<10;y++){
  CpuState a={0},b={0};a.pc=b.pc=0x9999;a.r[4]=b.r[4]=addr[x];a.r[5]=b.r[5]=addr[y];a.r[31]=b.r[31]=0x12345678;
  for(unsigned i=0;i<128;i++)a.vi[i]=b.vi[i]=0x12340000+i;
  for(unsigned i=0;i<64;i++)mem[i]=(unsigned char)(i+1);oor=unimpl=0;baseline(&a);unsigned ao=oor,au=unimpl;unsigned char saved[64];for(unsigned i=0;i<64;i++)saved[i]=mem[i];
  for(unsigned i=0;i<64;i++)mem[i]=(unsigned char)(i+1);oor=unimpl=0;optimized(&b);
  if(a.pc!=b.pc||oor!=ao||unimpl!=au)return 1;
  for(unsigned i=0;i<32;i++)if(a.r[i]!=b.r[i])return 2;
  for(unsigned i=0;i<128;i++)if(a.vi[i]!=b.vi[i])return 3;
  for(unsigned i=0;i<64;i++)if(saved[i]!=mem[i])return 4;
 }return 0;}
void _start(void){register long x0 __asm__("x0")=test();register long x8 __asm__("x8")=93;__asm__ volatile("svc 0" : : "r"(x0),"r"(x8) : "memory");__builtin_unreachable();}
'''
root=a.rootfs.resolve()
with tempfile.TemporaryDirectory(prefix='shrek-private-quad-',dir=root/'tmp') as tmp:
    d=Path(tmp);(d/'test.c').write_text(pre+old+'\n'+new+'\n'+post,encoding='utf-8')
    src='/'+str((d/'test.c').relative_to(root));out='/'+str((d/'test').relative_to(root))
    for opt in ('-O0','-O2'):
        subprocess.run(['chroot',str(root),'/opt/devkitpro/devkitA64/bin/aarch64-none-elf-gcc','-march=armv8-a','-ffreestanding','-fno-builtin','-nostdlib','-static','-Wl,-e,_start','-fno-strict-aliasing','-ffp-contract=off',opt,src,'-o',out],check=True,timeout=120)
        subprocess.run([str(a.qemu.resolve()),str(d/'test')],check=True,timeout=60)
print('PASS: one generated function compared on ARM64 QEMU, 100 synthetic address pairs, O0/O2; simulated memory/interpreter')
