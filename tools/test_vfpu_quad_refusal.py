#!/usr/bin/env python3
"""Regression for generated quad access refusal and continued execution in HLE mode."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('--sanitize',action='store_true');a=p.parse_args()
sys.path.insert(0,str(a.checkout.resolve()/'tools'))
import codegen
cli=codegen._command_line_parser().parse_args(["--aot-vfpu-quad"])
options=codegen.CodegenOptions()
codegen._apply_options(cli,codegen._validated_options(cli),options)
assert options.aot_vfpu_quad
llvm=codegen._command_line_parser().parse_args(["--aot-vfpu-quad","--backend=llvm"])
try:
    codegen._validated_options(llvm)
except codegen._Refusal:
    pass
else:
    raise AssertionError("LLVM backend must be rejected for this experimental option")
assert "sr_vfpu_interp" in codegen.normal_line(0x1234,(0x35<<26)|(4<<21),options=options)
for store in (False, True):
    word=((0x3e if store else 0x36)<<26)|(4<<21)
    assert "sr_vfpu_interp" in codegen.normal_line(0x1234,word,lle_cpu=False)
    line=codegen.normal_line(0x1234,word,lle_cpu=False,options=codegen.CodegenOptions(aot_vfpu_quad=True))
    assert 'sr_vfpu_interp' not in line
    source=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {uint32_t pc,r[32],vi[128];} CpuState;
static unsigned char mem[64]; static int oor,unimpl;
static void sr_begin(CpuState*s,uint32_t p,uint32_t w){(void)s;(void)p;(void)w;}
static void sr_end(CpuState*s,uint32_t a,uint32_t n){(void)s;(void)a;(void)n;}
static int sr_guest_span_readable(uint32_t a,uint32_t n){return a<=64&&n<=64-a;}
static int sr_guest_span_writable(uint32_t a,uint32_t n){return sr_guest_span_readable(a,n);}
static uint32_t MEM_R32(uint32_t a){uint32_t v;memcpy(&v,mem+a,4);return v;}
static void MEM_W32_PC(uint32_t a,uint32_t v,uint32_t p){(void)p;memcpy(mem+a,&v,4);}
static void sr_oor(uint32_t a,uint32_t v,int w){(void)a;(void)v;(void)w;oor++;}
static void sr_unimplemented(uint32_t p,const char*m){(void)p;(void)m;unimpl++;}
static void generated(CpuState*s){ LINE s->r[1]=0xabcdef01u; }
int main(void){
 const uint32_t addrs[]={0,1,4,15,16,47,48,49,64,65,0xfffffffcu,0xffffffffu};
 for(unsigned k=0;k<sizeof(addrs)/sizeof(addrs[0]);k++){
  uint32_t a=addrs[k]; CpuState s;memset(&s,0,sizeof(s));s.pc=0x9999;s.r[4]=a;
  for(unsigned i=0;i<128;i++)s.vi[i]=0x12345678u+i;
  for(unsigned i=0;i<64;i++)mem[i]=(unsigned char)(i+1);unsigned char old[64];memcpy(old,mem,64);oor=unimpl=0;
  generated(&s);
  if(a>48){if(oor!=1||unimpl!=1||s.r[1]!=0||s.pc!=0x1234||memcmp(old,mem,64))return 2;for(unsigned i=0;i<128;i++)if(s.vi[i]!=0x12345678u+i)return 3;continue;}
  if(oor||unimpl||s.r[1]!=0xabcdef01u||s.pc!=((a&15)?0x1234u:0x9999u))return 4;
  for(unsigned i=0;i<4;i++){uint32_t value;memcpy(&value,(STORE?mem:old)+a+4*i,4);if(STORE){if(value!=0x12345678u+i)return 5;}else if(s.vi[i]!=value)return 6;}
 }
 return 0;
}'''.replace('LINE',line).replace('STORE','1' if store else '0')
    with tempfile.TemporaryDirectory(prefix='shrek-vfpu-refusal-') as d:
        c=Path(d)/'fixture.c'; exe=Path(d)/'fixture';c.write_text(source)
        for opt in ('-O0','-O2'):
            flags=['-fsanitize=address,undefined','-fno-omit-frame-pointer'] if a.sanitize else []
            subprocess.run(['cc','-std=c11',opt,*flags,str(c),'-o',str(exe)],check=True)
            result=subprocess.run([str(exe)],capture_output=True,text=True)
            if result.returncode: raise SystemExit(('sv.q' if store else 'lv.q')+' '+opt+' failed exit '+str(result.returncode))
print('PASS: emitted HLE quad memory bounds, refusal and state at O0 and O2')
