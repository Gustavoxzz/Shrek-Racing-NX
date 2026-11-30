#!/usr/bin/env python3
"""Conservative static gate for known guest interpretation paths, not an AOT proof."""
import argparse
import pathlib
import re
import subprocess
import sys

CALL = re.compile(r'\b(sr_vfpu_interp|sr_guest_interp_[A-Za-z0-9_]+|sr_(?:mips_)?jit_[A-Za-z0-9_]+)\s*\(')
SYMBOL = re.compile(r'^_?(?:sr_vfpu_interp(?:[.$].*)?|sr_guest_interp_[A-Za-z0-9_.$]+|sr_(?:mips_)?jit_[A-Za-z0-9_.$]+)$')


def audit(binary, paths, nm):
    files = []
    for path in paths:
        if path.is_file() and path.suffix == '.c':
            files.append(path)
        elif path.is_dir():
            files.extend(sorted(path.rglob('*.c')))
        else:
            raise ValueError(f'Fonte C inexistente ou inválida: {path}')
    if not files:
        raise ValueError('Nenhuma fonte C encontrada')
    calls = []
    for path in files:
        with path.open(encoding='utf-8') as f:
            for number, line in enumerate(f, 1):
                if CALL.search(line):
                    calls.append((str(path), number))
    result = subprocess.run([nm, '-a', '--defined-only', str(binary)], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f'nm falhou ({result.returncode}): {result.stderr.strip()}')
    symbols = [line.split()[-1] for line in result.stdout.splitlines() if line.split()]
    if not symbols:
        raise ValueError('ELF sem símbolos definidos: use um executável não stripped')
    forbidden = sorted(set(s for s in symbols if SYMBOL.match(s)))
    return len(files), calls, forbidden


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=pathlib.Path, required=True, help='ELF ou executável não stripped')
    parser.add_argument('--source', type=pathlib.Path, action='append', required=True, help='arquivo C ou diretório gerado; pode repetir')
    parser.add_argument('--nm', default='nm', help='nm compatível com o alvo')
    args = parser.parse_args()
    try:
        count, calls, forbidden = audit(args.binary, args.source, args.nm)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f'ERRO: {exc}', file=sys.stderr)
        return 2
    print(f'Fontes: {count}; chamadas conhecidas: {len(calls)}; símbolos proibidos: {len(forbidden)}')
    for path, line in calls[:10]:
        print(f'  chamada: {path}:{line}')
    for name in forbidden:
        print(f'  símbolo: {name}')
    print('Esta verificação parcial não prova ausência de outros interpretadores/JIT nem cobertura dinâmica.')
    return 1 if calls or forbidden else 0


if __name__ == '__main__':
    sys.exit(main())
