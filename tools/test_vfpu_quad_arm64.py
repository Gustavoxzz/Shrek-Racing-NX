#!/usr/bin/env python3
"""Cross-compile synthetic opt-in quad instructions; this does not execute ARM64."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('rootfs',type=Path);a=p.parse_args()
sys.path.insert(0,str(a.checkout.resolve()/'tools'));import codegen
root=a.rootfs.resolve()
pre='''#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {uint32_t pc,r[32],vi[128];} CpuState;
static unsigned char mem[64];
static void sr_begin(CpuState*s,uint32_t p,uint32_t w){(void)s;(void)p;(void)w;}
static void sr_end(CpuState*s,uint32_t a,uint32_t n){(void)s;(void)a;(void)n;}
static int sr_guest_span_readable(uint32_t a,uint32_t n){return a<=64&&n<=64-a;}
static int sr_guest_span_writable(uint32_t a,uint32_t n){return sr_guest_span_readable(a,n);}
static uint32_t MEM_R32(uint32_t a){uint32_t v;memcpy(&v,mem+a,4);return v;}
static void MEM_W32_PC(uint32_t a,uint32_t v,uint32_t p){(void)p;memcpy(mem+a,&v,4);}
static void sr_oor(uint32_t a,uint32_t v,int w){(void)a;(void)v;(void)w;}
static void sr_unimplemented(uint32_t p,const char*m){(void)p;(void)m;}
'''
lines=[pre]
for store in (0,1):
    for vt in range(64):
        w=((0x3e if store else 0x36)<<26)|(4<<21)|((vt&31)<<16)|((vt>>5)&1)
        line=codegen.normal_line(0x08810000,w,options=codegen.CodegenOptions(aot_vfpu_quad=True))
        assert 'sr_vfpu_interp' not in line
        lines.append('__attribute__((used,noinline)) void test_%d_%d(CpuState*s){%s}\n'%(store,vt,line))
with tempfile.TemporaryDirectory(prefix='shrek-quad-',dir=root/'tmp') as tmp:
    d=Path(tmp);(d/'quad.c').write_text(''.join(lines),encoding='utf-8')
    inside='/'+str((d/'quad.c').relative_to(root)); output='/'+str((d/'quad.o').relative_to(root))
    subprocess.run(['chroot',str(root),'/opt/devkitpro/devkitA64/bin/aarch64-none-elf-gcc','-march=armv8-a+crc+crypto','-O2','-fno-strict-aliasing','-ffp-contract=off','-c',inside,'-o',output],check=True,timeout=120)
    nm=root/'opt/devkitpro/devkitA64/bin/aarch64-none-elf-nm'
    symbols=subprocess.check_output([str(nm),'-u',str(d/'quad.o')],text=True)
    if 'sr_vfpu_interp' in symbols:raise SystemExit('unexpected VFPU interpreter dependency')
print('PASS: 128 synthetic quad functions cross-compiled ARM64 O2; execution not tested')
