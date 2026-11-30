# Retomada

Leia `AGENTS.md`, `PROGRESS.md` e `EXECUTION_STATE.json`. Reconcilie o snapshot com `git status`, o log Git, processos e logs antes de agir. Preserve modificações locais existentes, inclusive diferenças de fim de linha; não execute operações destrutivas no Git. Histórico e evidências detalhadas estão em `ATRAC_PHASE5.md` e nos relatórios anteriores.

## Estado verificado

O objetivo é um port Nintendo Switch jogável e strict-AOT, sem interpretação MIPS/VFPU nem JIT, validado fisicamente. O progresso editorial é **25%**: um executável Linux experimental, com o patch ATRAC de refill e áudio dummy, mostrou o menu principal offscreen e uma entrada programada avançou à seleção de tipo de jogo. Capturas privadas: `original/private/phase6-live-long/frame_v17121.ppm` e `frame_v18955.ppm`; log: `original/private/phase6-trace/run-live-long.log`. Não foram validados áudio real, controles humanos, corrida ou hardware Switch. O NRO antigo contém acoplamentos Ben 10 e interpretação; não é port instalável.

A base guest 0x08804000, entrada 0x08804678 e GP 0x08a6ea80 foram observados no PPSSPP. Dependências fixadas: Nakagawa `adba2471bb9963f24533b7422a5e9119bd4c7116`; Ben 10 `a2a30be95d7cfc7cdf66e906093a24efe1f992de`, base `70b1d3f83bd2ac445d1a76d6fb05b0bbbbdc5bfa`. Referência PPSSPP instrumentada `abf6cb8b15fdb99ddd396d1c0dfaf5a67c53fb6d`, com FFmpeg integrado em `/var/tmp/shrek-oracle-fresh`. Não misture headers ou estruturas dessas revisões.

## ATRAC e testes

O pacote recusado tinha 1120 bytes; bitreader parou em 8912/8960. O frame correspondente no PPSSPP, no offset lógico 19204, era o bloco contíguo da cópia original e decodificou 2048 amostras. A captura Nakagawa divergia no byte 456. Em ambos os runtimes, os 9788 bytes no buffer ainda eram antigos no `AddStreamData`; o Nakagawa os copiava à FIFO imediatamente, enquanto PPSSPP os lia ao decodificar, após atualização por outra thread. O protótipo de leitura guest no consumo recebeu exatamente o frame PPSSPP e decodificou 2048 amostras. As posições de amostra registradas diferem por 2048 e não devem ser igualadas sem normalização. Não substitua dados diretamente nem conclua sobre hardware real.

- `patches/atrac-live-refill-experimental.patch` é o protótipo da FIFO; não está integrado automaticamente ao checkout original. `tools/test_atrac_live_refill.py <fonte-patcheada> --sanitize` passou em fixture sintética de refill tardio, wrap, capacidade, reuso e contextos; a fonte anterior falhou. ASan/UBSan cobrem o harness, não corrotinas.
- `patches/atrac-add-stream-arity.patch` corrige separadamente uma escrita indevida no terceiro registrador de uma chamada de dois argumentos e inclui regressão nativa. A sentinela falhou antes e passou depois; o A2 da falha específica do Shrek não era gravável. O build que alcançou o menu usou só o patch de refill.
- `hle-thread-selftest` do Nakagawa, em `/var/tmp/shrek-atrac-validation`, retornou 0 com os dois patches. Comando: `TMPDIR=/var/tmp SDL_AUDIODRIVER=dummy timeout 600 make -j2 BUILD_DIR=build/atrac-validation hle-thread-selftest`. Logs privados incluem testes negativos e desvios conhecidos. A suíte nativa anterior teve skips; ver `RUNTIME_PHASE4.md`.
- Para reproduzir, prepare uma **cópia isolada** da revisão fixada, aplique os patches com `git apply --check` seguido de `git apply`, compile pelo fluxo oficial e execute os testes. Os binários de diagnóstico locais e código gerado dependem da cópia própria do jogo e não são distribuídos. `tools/setup_references.py` e `MIGRATION.md` preparam referências sem sobrescrever modificações.

## Trabalho em andamento

`original/private/phase6-trace/run-live-race.sh <ISO local no WSL>` iniciou uma execução até 36000 vblanks, com entradas programadas e limite de 700 segundos. O binário isolado está em `../../work/phase6-atrac-live/shrek_live`; log em `original/private/phase6-trace/run-live-race.log` e screenshots em `original/private/phase6-live-race/`. Confira processo e resultado antes de repetir. Identifique visualmente seleção, corrida e resultados; não infira gameplay pela duração. Em seguida, teste áudio real e controles humanos, valide conjuntamente os patches no jogo e amplie testes para sobrescrita e sincronização antes de integrar.

A ferramenta PPSSPP headless usada dispõe de `--press` e `--screenshot-at`; o roteiro e capturas são privados. O ensaio sem FFmpeg foi descartado como comparação audiovisual. `tools/compare_packets.py` compara capturas locais; seus hashes e saídas devem permanecer privados.

Continue VFPU AOT, dispatcher e compatibilidade Switch pelas evidências em `VFPU_AOT_PHASE4.md`, `SWITCH_PHASE4.md` e `COMPATIBILITY_MATRIX.md`. `tools/build-windows.ps1`, `tools/smoke-windows.ps1 -Iso <ISO>` e `tools/smoke-wsl.ps1 -Iso <ISO>` são fluxos experimentais com dependências locais. Preservar ISO, executáveis originais, assets, código gerado, NROs derivados, capturas, logs e dados pessoais fora do Git. Não apresentar compilação ou execução offscreen como validação física ou strict-AOT.
