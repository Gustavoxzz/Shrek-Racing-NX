#!/usr/bin/env python3
"""Verify the synthetic LLE selftest contains exactly the current emitted quads."""
import argparse
import pathlib
import sys

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('checkout',type=pathlib.Path,help='isolated Nakagawa checkout with VFPU patches')
parser.add_argument('--aot-vfpu-quad',action='store_true',help='check opt-in quad lowering in the phase 10 generator')
args=parser.parse_args()
root=args.checkout.resolve()
sys.path.insert(0,str(root/'tools'))
import codegen
source=(root/'tests/native/cpu_lle_selftest.c').read_text(encoding='utf-8')
for store in (False,True):
    for delay in (False,True):
        pc=0x08810004 if delay else 0x08810000
        branch=0x08810000 if delay else None
        word=((0x3e if store else 0x36)<<26)|(13<<21)
        name='phase7_'+('store' if store else 'load')+('_delay' if delay else '_plain')
        opts=codegen.CodegenOptions(aot_vfpu_quad=True) if args.aot_vfpu_quad else None
        line=codegen.normal_line(pc,word,lle_cpu=True,delay_branch_pc=branch,options=opts)
        expected='static void '+name+'(CpuState *s) {\n'+line+'\n}'
        if source.count(expected)!=1:
            raise SystemExit('Fixture divergente do gerador: '+name)
print('PASS: four synthetic LLE wrappers match codegen')
