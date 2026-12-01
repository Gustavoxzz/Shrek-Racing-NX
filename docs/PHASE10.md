# Phase 10 — ARM64 e strict-AOT

Os pacotes completo e incremental do Preview 2 foram verificados e comparados; seus hashes individuais estão em `original/private/phase10/preview2-integrity.json`. Não foram alterados. A compilação experimental ocorre em cópia separada, com um job e timeout, preservando objetos e artefatos anteriores. Log privado: `original/private/phase10/arm64-o2-build.log`.

A auditoria conservadora sobre a geração Switch atual e o ELF Preview 2 encontrou 23 fontes, 5670 chamadas conhecidas e cinco símbolos proibidos. A classificação estática das chamadas: 2845 `lv.q` (opcode primário 0x36) e 2825 `sv.q` (0x3e), em 4988 PCs distintos e 762 funções. São caminhos condicionais de fallback, não frequência de execução; Preview 1 não tinha contador VFPU e Preview 2 ainda não foi testado fisicamente. Contadores MIPS e VFPU são independentes no Preview 2; o resultado do contador VFPU depende do próximo teste. A lista por função e PCs permanece privada. A ferramenta é parcial e não comprova cobertura AOT ou ausência de outros caminhos.

## Gerador VFPU experimental

`patches/vfpu-quad-optin-phase10.patch` acrescenta `--aot-vfpu-quad` ao gerador Nakagawa fixado. Sem a opção, a emissão foi comparada à revisão original em 366 encodings quad distintos encontrados no corpus privado: idêntica. Com ela, esses 366 encodings geram C sem chamada ao interpretador para `lv.q`/`sv.q` em HLE e LLE. A opção é experimental, limitada ao backend C e rejeita LLVM; não elimina outros fallbacks nem comprova strict-AOT. O jogo ainda não foi regenerado nem executado com ela.

Em acesso inválido, o runtime Switch antigo retorna `OTHER` e sua geração interrompe como instrução não suportada; o Nakagawa fixado distingue `ACCESS_REFUSED` e interrompe com diagnóstico de acesso inválido. Portanto, ambos interrompem, mas diagnósticos e semântica entre revisões precisam ser considerados antes de misturar runtime e geração. Nenhuma mudança especulativa de continuação foi aplicada.

O teste `tools/test_vfpu_quad_refusal.py` verifica a seleção por CLI, default, rejeição LLVM, recusa, limites e estado em C sintético a -O0 e -O2. `patches/vfpu-quad-differential-phase10.patch` amplia o selftest real: oito casos HLE válidos, incluindo desalinhados, contra `vfpu_interp.c`; 12 exceções LLE e matriz de 256 combinações alinhadas com controles de prefixo não nulos. O `cpu-lle-selftest` passou a -O0 e -O2, assim como 33 testes do gerador. `tools/test_vfpu_quad_arm64.py` compilou 128 funções sintéticas ARM64 -O2 sem símbolo de interpretação, mas não as executou. Não há teste ARM64 ou PSP físico nem prova de equivalência integral do jogo.

Para reproduzir em checkout limpo Nakagawa fixado, aplicar `vfpu-quad-optin-phase10.patch`, depois `vfpu-lle-differential-phase7.patch` e `vfpu-quad-differential-phase10.patch`, cada um com `git apply --unidiff-zero --check` e `git apply --unidiff-zero`; são patches com contexto zero para aquela revisão. Executar `python3 tools/check_vfpu_lle_fixture.py <checkout> --aot-vfpu-quad`, `python3 tools/test_vfpu_quad_refusal.py <checkout>` e `make -j1 CC=gcc PYTHON=python3 GAME_NAME=ci RUNTIME_OPT=-O2 BUILD_DIR=build/phase10 cpu-lle-selftest`. A opção C é ativada com `--aot-vfpu-quad` na geração, depois das validações de ABI e dados do título. `tools/inventory_vfpu_fallbacks.py` grava inventário em arquivo explicitamente fornecido; a saída do jogo deve ficar privada.

O teste sintético de limites e recusa também passou com ASan/UBSan em x86-64; os sanitizers não cobrem o runtime Switch, corrotinas ou o jogo. O comportamento inicial dos dois NROs do Preview 2 continua idêntico aos hashes privados registrados antes dos experimentos.

## Perfil ARM64 -O2 isolado

O build separado terminou com código 0 após 22m03s e 637240 KiB de pico reportado por GNU time (medida do processo/filhos, não pico agregado do sistema). Confirmadas as 23 unidades geradas com -O2, `-fno-strict-aliasing` e `-ffp-contract=off`, sem `-ffast-math`; runtime -O2 foi reutilizado do Preview 2, com regra `ge.c` herdada em -O3 e H.264 em -O2. O0 anterior não teve tempo/memória medidos de modo equivalente. NRO Preview 2: 38035512 bytes; experimento -O2: 31252536 bytes (17,83% menor). `size` ELF text/data/bss: Preview 2 37841333/169232/13992144; -O2 31060085/169232/13992144 bytes. `nm` conta 23143 e 22423 linhas de símbolos definidos, respectivamente, incluindo símbolos locais. Menor tamanho não prova velocidade nem equivalência. Não há benchmark ARM64 ou execução física do experimento.

NRO isolado com NACP `Shrek Racing NX - AOT O2 Experiment` está em `dist/Shrek-Racing-NX-ARM64-O2-Experimental/`; ele NÃO inclui o gerador quad AOT e não substitui o Preview 2 no teste físico #002. A auditoria continua apontando 5670 chamadas e cinco símbolos proibidos. ELF, mapa e comparação em `original/private/phase10/`.

## Gerador da base compatível com Switch

Em cópia exportada da revisão `70b1d3f83bd2ac445d1a76d6fb05b0bbbbdc5bfa`, `patches/vfpu-quad-switchbase-phase10.patch` acrescenta a mesma opção experimental `--aot-vfpu-quad`, preservando o diagnóstico de memória inválida dessa revisão. O teste sintético compara os dois emissores para 128 funções e 12 endereços, em -O0 e -O2; usa oráculo sintético, não o runtime real. Uma regeneração privada do jogo com a opção produziu 23 unidades e 13209 funções chamáveis: após normalizar as 5670 linhas quad, os corpos das 13209 funções coincidem com a geração anterior; houve realocação de limites de chunk. A nova fonte não contém chamadas conhecidas `sr_vfpu_interp`; isso não prova que o ELF final não contenha interpretadores nem cobertura de destinos indiretos. A árvore e o build quad estão isolados, com teste e link em andamento; não há evidência de execução do jogo com essa mudança.

O build ARM64 quad AOT foi concluído com código 0 em 172,84 s, com 23 unidades regeneradas em -O0 e runtime -O2. O NRO privado `original/private/phase10/shrek-racing-nx-quad-aot.nro` tem NACP `Shrek Racing NX - Quad AOT Experiment`; o ELF e mapa ficam no mesmo diretório. A auditoria das fontes encontrou zero chamadas conhecidas, mas o ELF resultante continua contendo cinco símbolos de interpretação: falha o gate strict-AOT como esperado. Não foi executado no console.

`tools/test_vfpu_quad_arm64_execute.py` compilou e executou em user-mode ARM64 via QEMU (ambiente Linux isolado, não PSP nem Switch) 128 funções sintéticas da revisão Switch-base em 12 endereços a -O0 e -O2, comparando emissão padrão e quad AOT com oráculo sintético; passou. O teste não comprova semântica do runtime real ou desempenho físico. `tools/test_vfpu_quad_switchbase.py --sanitize` também passou com ASan/UBSan x86-64. O pacote `qemu-user` foi baixado e extraído sem instalação no sistema em `/var/tmp/shrek-phase10-qemu`; é usado apenas como ambiente de teste.

Um build desktop separado da revisão Nakagawa fixada, com ambos patches ATRAC e `--aot-vfpu-quad`, está em andamento para testar o código gerado em execução. Log privado `original/private/phase10/desktop-aot-build.log`; confirmar o resultado antes de usar o executável.

Com a revisão Switch-base `70b1d3f83bd2ac445d1a76d6fb05b0bbbbdc5bfa` exportada em diretório novo, aplique somente `vfpu-quad-switchbase-phase10.patch` usando `git apply --unidiff-zero --check` e depois `git apply --unidiff-zero`. Para conferir o oráculo sintético: `python3 tools/test_vfpu_quad_switchbase.py <checkout> --sanitize`. A geração privada efetiva usou:

```sh
python3 <checkout-70b1>/tools/codegen.py <BOOT.BIN-local> <diretorio-privado-novo>/shrek_recomp.c \
  --base=0x08804000 --funcs-per-chunk=2000 --target-chunk-bytes=4000000 --aot-vfpu-quad
```

A pasta de geração foi provida com `sr_title_config.h` genérico idêntico ao usado pelo Preview 2. O Makefile Switch foi executado em cópia isolada da árvore fase 9 com `PACKAGE_DIR=/tmp/shrek-phase10-generated-aot OPT_RT=-O2 OPT_GEN=-O0 -j1`. A geração e a compilação não modificam o Preview 2; não adicionar código gerado ao Git. Logs e comparação normalizada ficam em `original/private/phase10/`.

## Execução desktop exploratória e medidas sintéticas

O build desktop Nakagawa isolado com `--aot-vfpu-quad` e as duas correções ATRAC terminou com código 0. A auditoria das oito fontes geradas encontrou zero chamadas conhecidas, mas o ELF ainda contém seis símbolos de interpretação e falha no gate strict-AOT. Em ensaios offscreen separados com saída controlada aos 1800 vblanks e áudio dummy, tanto esse executável quanto uma referência anterior leram `PACKFILE.DAT` e `activisn.pmf`, apresentaram conteúdo e terminaram com código 0; não houve diagnóstico de acesso VFPU recusado ou alvo ausente no trecho. As capturas mostram a mesma sequência inicial, com diferenças temporais e de pixels; os dois executáveis não são builds pareados idênticos, e a referência tem instrumentação adicional. Isso não comprova equivalência de gameplay nem que uma quad AOT tenha sido efetivamente executada. Logs, imagens e comparação ficam em `original/private/phase10/desktop-smoke-*`; não publicar.

Três medições do teste sintético ARM64 sob QEMU user-mode, repetindo 100 vezes os 128 x 12 casos que comparam caminhos padrão e AOT, produziram medianas de 2,6231 s para C -O0 e 0,9674 s para C -O2. Elas incluem tradução QEMU, ambos os caminhos e concorrência com a compilação desktop; não são tempos do jogo nem previsão de desempenho no Switch. Dados brutos em `original/private/phase10/qemu-synthetic-timings.json`.

Uma segunda referência desktop está sendo construída em cópia isolada do mesmo runtime, com geração padrão e os mesmos patches ATRAC, para comparar a mudança AOT sem a instrumentação adicional da referência anterior. Consultar `original/private/phase10/desktop-baseline-paired-build.log` e o processo antes de repetir.

O baseline desktop pareado foi concluído na mesma revisão e com os mesmos patches ATRAC. Os 210 objetos do runtime dos dois builds são idênticos; após normalizar as 5670 linhas quad, os corpos das 13209 funções geradas coincidem. Em ensaios separados com `SR_DETERMINISTIC_CLOCK=1`, ambos abriram packfile e vídeo, saíram com código 0 em 1800 vblanks e produziram dois frames nos mesmos pontos que coincidiram byte a byte. A comparação cobre somente essa curta abertura offscreen com áudio dummy; não prova que as operações quad foram alcançadas, nem valida jogo completo ou Switch. Os dados e capturas permanecem privados.

`tools/test_generated_quad_arm64.py` também comparou uma função gerada específica do título, extraída localmente das duas gerações, em ARM64 QEMU com memória e interpretador simulados: 100 pares de endereços, -O0 e -O2 passaram. O código e binário temporários são locais, não fazem parte do Git. O teste não é execução do runtime real nem do hardware.
