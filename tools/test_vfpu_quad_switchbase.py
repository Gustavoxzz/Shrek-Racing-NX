#!/usr/bin/env python3
"""Compare baseline and opt-in Switch-base quad emission using a synthetic VFPU oracle."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('--sanitize',action='store_true');a=p.parse_args()
sys.path.insert(0,str(a.checkout.resolve()/'tools'));import codegen
cli=codegen._command_line_parser().parse_args(['--aot-vfpu-quad'])
with codegen.options_scope():
    codegen._apply_options(cli,codegen._validated_options(cli));assert codegen.OPTIONS.aot_vfpu_quad
    bad=codegen._command_line_parser().parse_args(['--aot-vfpu-quad','--backend=llvm'])
    try:codegen._validated_options(bad)
    except codegen._Refusal:pass
    else:raise AssertionError('LLVM must be rejected')
rows=[codegen.vreg_indices(i,4) for i in range(64)]
pre=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define SR_VFPU_OTHER 0
#define SR_VFPU_COMPUTE 1
#define SR_VFPU_STATE 2
typedef struct {uint32_t pc,r[32],vi[128];} CpuState;
static unsigned char mem[64];static unsigned oor,unimpl;
static const unsigned char map[64][4]={MAP};
static void sr_begin(CpuState*s,uint32_t p,uint32_t w){(void)s;(void)p;(void)w;}
static void sr_end(CpuState*s,uint32_t a,uint32_t n){(void)s;(void)a;(void)n;}
static int sr_guest_span_readable(uint32_t a,uint32_t n){return a<=64&&n<=64-a;}
static int sr_guest_span_writable(uint32_t a,uint32_t n){return sr_guest_span_readable(a,n);}
static uint32_t MEM_R32(uint32_t a){uint32_t v;memcpy(&v,mem+a,4);return v;}
static void MEM_W32_PC(uint32_t a,uint32_t v,uint32_t p){(void)p;memcpy(mem+a,&v,4);}
static void sr_oor(uint32_t a,uint32_t v,int w){(void)a;(void)v;(void)w;oor++;}
static void sr_unimplemented(uint32_t p,const char*m){(void)p;(void)m;unimpl++;}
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
int main(void){const uint32_t addr[]={0,1,4,15,16,47,48,49,64,65,0xfffffffcu,0xffffffffu};
 for(unsigned f=0;f<128;f++)for(unsigned k=0;k<12;k++){
  CpuState a,b;memset(&a,0,sizeof a);a.pc=0x9999;a.r[4]=addr[k];for(unsigned i=0;i<128;i++)a.vi[i]=0x12345678u+i;b=a;
  for(unsigned i=0;i<64;i++)mem[i]=(unsigned char)(i+1);oor=unimpl=0;ops0[f](&a);unsigned ao=oor,au=unimpl;unsigned char saved[64];memcpy(saved,mem,64);
  for(unsigned i=0;i<64;i++)mem[i]=(unsigned char)(i+1);oor=unimpl=0;ops1[f](&b);
  if(memcmp(&a,&b,sizeof a)||memcmp(saved,mem,64)||oor!=ao||unimpl!=au)return 1;
 }return 0;}
''')
with tempfile.TemporaryDirectory(prefix='shrek-switchbase-quad-') as d:
 src=Path(d)/'fixture.c';exe=Path(d)/'fixture';src.write_text(''.join(lines),encoding='utf-8')
 for opt in ('-O0','-O2'):
  flags=['-fsanitize=address,undefined','-fno-omit-frame-pointer'] if a.sanitize else []
  subprocess.run(['cc','-std=c11',opt,*flags,str(src),'-o',str(exe)],check=True,timeout=120)
  p=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60)
  if p.returncode:raise SystemExit('comparison failed '+opt+' exit='+str(p.returncode)+' '+p.stderr[-300:])
print('PASS: Switch-base baseline vs opt-in; 128 functions, 12 address cases, O0/O2; synthetic oracle')
