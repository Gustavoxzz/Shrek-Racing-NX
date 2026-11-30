# Strict-AOT — fase 7: verificação conservadora

`tools/check_strict_aot.py` examina arquivos C gerados e símbolos definidos em um executável não stripped, recusando chamadas ou símbolos conhecidos dos caminhos `sr_vfpu_interp`, `sr_guest_interp_*` e famílias `sr_jit_*`/`sr_mips_jit_*`. Um executável sem símbolos não é aceito como evidência. Use o `nm` apropriado à arquitetura:

```sh
python3 tools/check_strict_aot.py --nm <nm-do-alvo> --binary <elf-com-simbolos> --source <diretorio-de-c-gerado>
```

Os códigos são 0 para nenhum dos padrões conhecidos encontrados, 1 para padrões encontrados e 2 para erro ou ausência de evidência. A busca textual é conservadora: comentários ou código inativo podem produzir alertas. A ferramenta é somente um bloqueio parcial: não prova ausência de outros interpretadores ou JIT, cobertura de destinos indiretos, comportamento em runtime ou fidelidade VFPU. A validação final ainda requer mapa de linkagem, revisão dos caminhos, contadores dinâmicos e testes diferenciais.

Na aplicação ao código gerado privado do Shrek e ao ELF Switch experimental da fase 7, a ferramenta retornou 1: encontrou 5670 linhas com chamadas conhecidas nas oito unidades C e cinco símbolos proibidos no ELF. Esse é o resultado esperado e impede tratar o NRO experimental como strict-AOT. As ocorrências são estáticas e não medem frequência de execução. O relatório completo permanece em `original/private/phase7-switch/strict-aot-audit.txt`.

`python3 -m unittest discover -s tests` retornou 0: nove testes públicos, incluindo casos de fonte com fallback, símbolo ligado e executável stripped. O protótipo VFPU `lv.q`/`sv.q` e suas limitações continuam descritos em `VFPU_AOT_PHASE4.md`; a guarda sintética não comprova equivalência COP0, delay slot ou hardware.

## Diferencial `lv.q` e `sv.q` com LLE real

Em checkout isolado da revisão Nakagawa fixada, com `vfpu-quad-aot-experimental.patch`, `patches/vfpu-lle-differential-phase7.patch` acrescenta casos sintéticos ao `cpu-lle-selftest`. `tools/check_vfpu_lle_fixture.py` confirmou que os quatro corpos do teste coincidem exatamente com o código emitido pelo gerador do protótipo. O teste comparou 12 acessos desalinhados (4, 8 e 12 bytes; carga e gravação, com e sem delay slot) entre o código emitido e o caminho `sr_guest_interp_run`, usando o guard real e comparando PC, fluxo, COP0, lanes e memória. Também comparou quatro acessos alinhados com `vfpu_interp.c` real renomeado para o teste, cobrindo carga e gravação e os dois contextos de geração. O `cpu-lle-selftest` retornou 0 e confirmou a execução dos 16 casos. Log em `original/private/phase7-vfpu/cpu-lle-differential.log`.

Os testes alinhados chamam diretamente o corpo gerado com metadados de delay slot, não executam uma ramificação completa; nos casos desalinhados o interpretador guest rejeita o acesso antes do stub VFPU. Os casos usam uma seleção sintética de registrador/opcode em x86-64: não cobrem todas as codificações, execução ARM64, outros opcodes, todos os limites de memória ou hardware PSP. Não constituem validação strict-AOT integral.

Para reproduzir, em uma cópia limpa e isolada da revisão fixada, aplique primeiro `vfpu-quad-aot-experimental.patch` com `git apply --check` e depois `vfpu-lle-differential-phase7.patch` usando `git apply --unidiff-zero --check` seguido de `git apply --unidiff-zero`. O segundo patch tem contexto zero e deve ser usado somente na revisão fixada. Da raiz deste projeto, execute `python3 tools/check_vfpu_lle_fixture.py <checkout-isolado>`; então, no checkout, execute `TMPDIR=/var/tmp make -j2 CC=gcc PYTHON=python3 GAME_NAME=ci BUILD_DIR=build/phase7-repro cpu-lle-selftest`. A regra de teste liga uma segunda cópia do interpretador VFPU apenas como oráculo; isso não o torna aceitável no produto final.

A matriz adicional gerada pelo próprio `codegen.normal_line` comparou 256 casos alinhados sintéticos: 64 codificações do registrador, carga e gravação, com e sem metadados de delay slot. Foram comparados os 128 registradores, controles VFPU, memória e estado de execução contra o interpretador VFPU usado como oráculo; `cpu-lle-selftest` retornou 0. Log privado: `original/private/phase7-vfpu/cpu-lle-matrix.log`. Os prefixos partem do estado padrão; não há teste de branch real, ARM64 ou hardware.
