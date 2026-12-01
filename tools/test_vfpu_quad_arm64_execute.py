#!/usr/bin/env python3
"""Execute synthetic ARM64 quad emitter parity via qemu-user, not Switch hardware."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import time
p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('rootfs',type=Path);p.add_argument('qemu',type=Path);p.add_argument('--repeat',type=int,default=1);a=p.parse_args()
if not 1 <= a.repeat <= 10000: p.error('--repeat must be in 1..10000')
sys.path.insert(0,str(a.checkout.resolve()/'tools'));import codegen
root=a.rootfs.resolve();rows=[codegen.vreg_indices(i,4) for i in range(64)]
pre=r'''
#include <stdint.h>
#define SR_VFPU_OTHER 0
#define SR_VFPU_COMPUTE 1
#define SR_VFPU_STATE 2
typedef struct {uint32_t pc,r[32],vi[128];} CpuState;
void *memset(void *p,int c,unsigned long n){unsigned char *q=p;while(n--)*q++=(unsigned char)c;return p;}
static unsigned char mem[64];static unsigned oor,unimpl;static void *stderr;
static const unsigned char map[64][4]={MAP};
static void sr_begin(CpuState*s,uint32_t p,uint32_t w){(void)s;(void)p;(void)w;}
static void sr_end(CpuState*s,uint32_t a,uint32_t n){(void)s;(void)a;(void)n;}
static int sr_guest_span_readable(uint32_t a,uint32_t n){return a<=64&&n<=64-a;}
static int sr_guest_span_writable(uint32_t a,uint32_t n){return sr_guest_span_readable(a,n);}
static uint32_t MEM_R32(uint32_t a){return (uint32_t)mem[a]|((uint32_t)mem[a+1]<<8)|((uint32_t)mem[a+2]<<16)|((uint32_t)mem[a+3]<<24);}
static void MEM_W32_PC(uint32_t a,uint32_t v,uint32_t p){(void)p;for(unsigned i=0;i<4;i++)mem[a+i]=(unsigned char)(v>>(i*8));}
static void sr_oor(uint32_t a,uint32_t v,int w){(void)a;(void)v;(void)w;oor++;}
static void sr_unimplemented(uint32_t p,const char*m){(void)p;(void)m;unimpl++;}
static int fprintf(void *p,const char *fmt,...){(void)p;(void)fmt;return 0;}
static int sr_vfpu_interp(CpuState*s,uint32_t w){
 unsigned op=w>>26,vt=((w>>16)&31)|((w&1)<<5),store=(op==0x3e);uint32_t a=s->r[(w>>21)&31];
 if(!sr_guest_span_readable(a,16)){sr_oor(a,0,store);return SR_VFPU_OTHER;}
 for(unsigned i=0;i<4;i++)if(store)MEM_W32_PC(a+i*4,s->vi[map[vt][i]],s->pc);else s->vi[map[vt][i]]=MEM_R32(a+i*4);
 return store?SR_VFPU_STATE:SR_VFPU_COMPUTE;
}
'''.replace('MAP',','.join('{'+','.join(map(str,row))+'}' for row in rows))
lines=[pre];names=[[],[]]
for mode in (0,1):
 for store in (0,1):
  for vt in range(64):
   w=((0x3e if store else 0x36)<<26)|(4<<21)|((vt&31)<<16)|((vt>>5)&1)
   with codegen.options_scope(aot_vfpu_quad=bool(mode)):line=codegen.normal_line(0x1234,w)
   assert ('sr_vfpu_interp' in line) != bool(mode)
   name='f_%d_%d_%d'%(mode,store,vt);names[mode].append(name)
   lines.append('static void %s(CpuState*s){%s s->r[1]=0xabcdef01u;}\n'%(name,line))
for mode in (0,1):lines.append('static void (*ops%d[128])(CpuState*)={%s};\n'%(mode,','.join(names[mode])))
lines.append(r'''
static int test(void){const uint32_t addr[]={0,1,4,15,16,47,48,49,64,65,0xfffffffcu,0xffffffffu};
 for(unsigned rep=0;rep<REPEAT;rep++)for(unsigned f=0;f<128;f++)for(unsigned k=0;k<12;k++){
  CpuState a={0},b={0};a.pc=b.pc=0x9999;a.r[4]=b.r[4]=addr[k];for(unsigned i=0;i<128;i++)a.vi[i]=b.vi[i]=0x12345678u+i;
  for(unsigned i=0;i<64;i++)mem[i]=(unsigned char)(i+1);oor=unimpl=0;ops0[f](&a);unsigned ao=oor,au=unimpl;unsigned char saved[64];for(unsigned i=0;i<64;i++)saved[i]=mem[i];
  for(unsigned i=0;i<64;i++)mem[i]=(unsigned char)(i+1);oor=unimpl=0;ops1[f](&b);
  if(a.pc!=b.pc||oor!=ao||unimpl!=au)return 1;
  for(unsigned i=0;i<32;i++)if(a.r[i]!=b.r[i])return 2;
  for(unsigned i=0;i<128;i++)if(a.vi[i]!=b.vi[i])return 3;
  for(unsigned i=0;i<64;i++)if(saved[i]!=mem[i])return 4;
 }return 0;}
void _start(void){register long x0 __asm__("x0")=test();register long x8 __asm__("x8")=93;__asm__ volatile("svc 0" : : "r"(x0),"r"(x8) : "memory");__builtin_unreachable();}
'''.replace('REPEAT',str(a.repeat)))
with tempfile.TemporaryDirectory(prefix='shrek-arm64-exec-',dir=root/'tmp') as tmp:
 d=Path(tmp);(d/'quad.c').write_text(''.join(lines),encoding='utf-8')
 source='/'+str((d/'quad.c').relative_to(root));out='/'+str((d/'quad').relative_to(root))
 for opt in ('-O0','-O2'):
  subprocess.run(['chroot',str(root),'/opt/devkitpro/devkitA64/bin/aarch64-none-elf-gcc','-march=armv8-a','-ffreestanding','-fno-builtin','-nostdlib','-static','-Wl,-e,_start','-fno-strict-aliasing','-ffp-contract=off',opt,source,'-o',out],check=True,timeout=120)
  start=time.monotonic()
  subprocess.run([str(a.qemu.resolve()),str(d/'quad')],check=True,timeout=120)
  print(opt,'qemu_host_seconds=%.4f'%(time.monotonic()-start),flush=True)
print('PASS: ARM64 Linux user-mode via QEMU; 128 synthetic operations x 12 addresses, O0/O2; not Switch hardware')
