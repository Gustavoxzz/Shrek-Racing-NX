#!/usr/bin/env python3
"""Inventory static VFPU fallback calls in generated C; write private output only."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

FUNCTION = re.compile(r'^\s*void\s+(f_[0-9a-fA-F]+)\s*\(\s*CpuState\s*\*\s*\w+\s*\)')
CALL = re.compile(r'\bsr_vfpu_interp\s*\(\s*\w+\s*,\s*(0x[0-9a-fA-F]+)u?\s*\)')
ANY_CALL = re.compile(r'\bsr_vfpu_interp\s*\(')
PC = re.compile(r'\bsr_begin\s*\(\s*\w+\s*,\s*(0x[0-9a-fA-F]+)u?')
FAMILIES = {0x36: 'lv.q', 0x3E: 'sv.q', 0x35: 'lvl.q/lvr.q', 0x3D: 'svl.q/svr.q'}

def inventory(root):
    files=sorted(root.rglob('*.c'))
    if not files: raise ValueError('Nenhuma fonte C encontrada')
    calls=Counter(); functions=Counter(); pcs=set(); unknown=0
    for path in files:
        function='unknown'
        with path.open(encoding='utf-8') as stream:
            for line in stream:
                found=FUNCTION.search(line)
                if found: function=found.group(1)
                words=CALL.findall(line)
                unknown += max(0,len(ANY_CALL.findall(line))-len(words))
                for word in words:
                    opcode=int(word,16)>>26
                    calls[FAMILIES.get(opcode, f'unknown-0x{opcode:02x}')]+=1
                    functions[function]+=1
                    site=PC.search(line)
                    if site: pcs.add(int(site.group(1),16))
    return {'source_files':len(files),'calls_by_family':dict(sorted(calls.items())),
            'unparsed_calls':unknown,'unique_pcs':len(pcs),
            'calls_by_function':dict(sorted(functions.items())),
            'dynamic_frequency':'not measured'}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True,help='private JSON file, never commit game-derived data')
    args=parser.parse_args()
    result=inventory(args.source)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.output.exists(): raise SystemExit('output already exists; preserved')
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Static calls:',sum(result['calls_by_family'].values()),'; unparsed:',result['unparsed_calls'], '; dynamic frequency not measured')
    return 1 if result['unparsed_calls'] else 0
if __name__=='__main__': raise SystemExit(main())
