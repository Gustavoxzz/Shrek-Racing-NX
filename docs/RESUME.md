# Atualização prioritária — Preview 3 / Hardware Test #003

O Module ID do relatório de crash corresponde à variante Quad AOT experimental de 03/12/2026, apesar do cabeçalho herdado identificar Preview 2. A simbolização pelo ELF correspondente localizou a interrupção em `Queue::flush` (deko3d), com `DkResult_Fail`; a condição inicial da falha ainda não foi determinada. O Preview 3 foi preparado localmente com três variantes diagnósticas, callback gráfico (`deko-error.txt`) e registro de mudanças analógicas independente dos botões. Onze testes públicos e regressões locais passaram, segundo o relatório de desenvolvimento; nenhum dos novos NROs foi validado fisicamente. Próximo passo: Hardware Test #003, preservando logs e relatório de crash.

Esta identificação corrige as referências históricas ao Preview 2 como build do teste #002. O checkpoint local relatado é `e233ab3`; sua sincronização remota deve ser verificada sem operações destrutivas. Os registros abaixo são históricos.

# Atualização prioritária — Hardware Test #002 (04/12/2026)

## Hardware Test #002 — 04/12/2026

A variante Quad AOT experimental de 03/12 (runtime -O2, guest -O0, GE síncrono, clocks originais) foi executada em Nintendo Switch físico. Segundo relato do responsável, log e captura privados, o menu respondeu aos comandos digitais, a seleção e o carregamento da pista funcionaram e a corrida chegou à volta 1/3 com cronômetro em 00:06.13. A captura demonstra renderização do cenário 3D, personagens, adversários e HUD; não demonstra fidelidade integral nem FPS.

- Controles digitais funcionais; o analógico esquerdo é detectado pelo HID, mas não respondeu perceptivelmente no jogo. O logger sceCtrl atual só emite registros quando a máscara digital muda, portanto não permite estimar a frequência de entrega de eixos.
- Piscadas e desempenho muito baixo durante a corrida, sem medição de FPS real.
- O jogo sofreu interrupção durante o gameplay. O relatório do Atmosphère identifica o módulo do port, erro 2359-0001 e User Break. A simbolização do ELF correspondente identificou `Queue::flush` e `DkResult_Fail`; a causa inicial permanece pendente.
- O experimento guest -O2 é separado e não foi testado neste ensaio; a variante VFPU quad AOT foi usada neste teste. A variante quad elimina 5670 ocorrências estáticas de fallback identificadas nas fontes, mas conserva cinco símbolos de interpretação no ELF. Ver [Phase 10](PHASE10.md).
- Próximas prioridades: simbolizar o crash, corrigir os defeitos comprovados, validar o caminho analógico, medir gargalos reais, investigar piscadas e testar os perfis otimizados isoladamente. Preservar os Previews 1 e 2 e os dados privados; não distribuir NROs derivados nem capturas.

**Marcos físicos 35% (inicialização) e 40% (menu funcional) alcançados individualmente.** Primeira corrida completa desktop (30%) e corrida completa Switch com strict-AOT (50%) continuam pendentes. A pontuação editorial acumulativa permanece 25%. Não há release jogável ou strict-AOT.

O snapshot e os registros históricos abaixo descrevem sessões anteriores. Reconcilie processos e artefatos locais antes de repetir builds; a última comparação desktop pareada foi relatada como concluída com dois frames idênticos, mas confirme os logs privados. A investigação usou o ELF Quad AOT confirmado pelo Module ID; as evidências originais foram copiadas para a área privada.

# Build para teste físico — 03/12/2026

Pacote completo privado `dist/Shrek-Racing-NX-Hardware-Quad-AOT-20261203/` preparado; leia seu LEIA-ME. É experimental, inclui VFPU quad AOT, ainda contém interpretadores e não foi testado no console. Faça primeiro o teste comparativo do Preview 2 e salve os logs de cada execução. O Preview 2 e seus 22 arquivos verificados continuam íntegros. Ver `PHASE10.md` para o build e limitações.

# Phase 10 — comparação pareada

Baseline desktop e quad AOT usam 210 objetos de runtime idênticos; os 13209 corpos gerados diferem somente nas 5670 linhas quad normalizadas. Smoke determinístico offscreen: packfile e vídeo abertos, saída 0 em 1800 vblanks e dois frames iguais nos mesmos pontos. Isso não prova execução de uma quad nem gameplay; ver `PHASE10.md`. O teste físico #002 segue usando Preview 2.

# Phase 10 — smoke desktop quad AOT

O build desktop Nakagawa quad AOT ligou e alcançou vídeo inicial offscreen com áudio dummy, encerrando controladamente em 1800 vblanks. Uma referência anterior alcançou os mesmos marcos; as capturas não são equivalentes pixel a pixel e sua instrumentação difere. Um segundo baseline pareado está sendo compilado em cópia isolada; verificar processo e log antes de repetir. Ver `PHASE10.md`. Nenhuma prova de gameplay ou strict-AOT.

# Phase 10 — execução sintética ARM64

O NRO experimental quad AOT ligado está em `original/private/phase10/`; o ELF ainda contém cinco símbolos proibidos e não é strict-AOT. Em Linux/QEMU ARM64, comparação sintética da emissão padrão e quad passou em -O0/-O2; não equivale ao Switch. O build desktop quad com dois patches ATRAC está em andamento, log `original/private/phase10/desktop-aot-build.log`; verificar processo antes de repetir. Ver `PHASE10.md`.

# Phase 10 — builds ARM64 isolados

O perfil runtime/código gerado -O2 ligou um NRO separado em `dist/Shrek-Racing-NX-ARM64-O2-Experimental/`; o Preview 2 continua reservado ao teste #002. O gerador da base Switch foi adaptado opcionalmente para quad VFPU e regenerou as fontes privadas; build ARM64 quad está em andamento. Verificar o processo e `original/private/phase10/arm64-quad-aot-build.log` antes de repetir. Nenhum novo build foi executado no Switch; strict-AOT não está comprovado. Detalhes em `PHASE10.md`.

# Phase 10 — atualização VFPU

O gerador Nakagawa isolado tem opção experimental `--aot-vfpu-quad`, default preservado e restrita ao backend C. Testes diferenciais e patches reproduzíveis estão em `PHASE10.md`; não integrar ao runtime Switch sem validar as diferenças de ABI/semântica, e não considerar strict-AOT final. A compilação ARM64 O2 separada ainda deve ser verificada no log/processo antes de retomada.

# Atualização Phase 10

Preview 2 foi preservado e verificado; hashes privados em `original/private/phase10/preview2-integrity.json`. A compilação ARM64 `OPT_RT=-O2 OPT_GEN=-O2` foi iniciada em árvore isolada; verificar processo e log antes de repetir. A auditoria atual encontrou 5670 fallbacks VFPU em 23 fontes; detalhes em `PHASE10.md`. O teste físico permanece previsto para 17h30 de Brasília e não foi executado para Preview 2.

# Atualização prioritária — Hardware Test #001 / Preview 2

O responsável confirmou execução física até a tela inicial, vídeos e áudio no Preview 1, sem controle funcional e com erro ao sair. O log original está privado em `original/private/hardware-test-001/log.txt`; o vídeo não está disponível. Preview 2 e instruções completas/incrementais estão prontos em `dist/`; GE síncrono é padrão e `asyncge.txt` seleciona o assíncrono. Veja `HARDWARE_PHASE9.md` para alterações, testes, GP, perfil -O2/-O0 e limitações. O Preview 2 ainda não foi testado fisicamente. O progresso segue 25%. Os históricos abaixo preservam o estado anterior ao teste físico e devem ser lidos como históricos.

# Retomada

Leia `AGENTS.md`, `PROGRESS.md` e `EXECUTION_STATE.json`. Reconcilie o snapshot com `git status`, o log Git, processos e logs antes de agir. Preserve modificações locais existentes, inclusive diferenças de fim de linha; não execute operações destrutivas no Git. Histórico e evidências detalhadas estão em `ATRAC_PHASE5.md` e nos relatórios anteriores.

## Estado verificado

O objetivo é um port Nintendo Switch jogável e strict-AOT, sem interpretação MIPS/VFPU nem JIT, validado fisicamente. O progresso editorial é **25%**: um executável Linux experimental, com o patch ATRAC de refill e áudio dummy, mostrou o menu principal offscreen e uma entrada programada avançou à seleção de tipo de jogo. Capturas privadas: `original/private/phase6-live-long/frame_v17121.ppm` e `frame_v18955.ppm`; log: `original/private/phase6-trace/run-live-long.log`. A corrida foi carregada offscreen; Cross mantido produziu deslocamento até próximo de uma parede, mas direção, volta completa e conclusão não foram demonstradas. Áudio real, controles humanos e hardware Switch permanecem sem validação. O NRO diagnóstico da fase 7 contém as correções ATRAC, mas ainda inclui interpretação e acoplamentos herdados; não está validado para instalação nem teste físico.

A base guest 0x08804000, entrada 0x08804678 e GP 0x08a6ea80 foram observados no PPSSPP. Dependências fixadas: Nakagawa `adba2471bb9963f24533b7422a5e9119bd4c7116`; Ben 10 `a2a30be95d7cfc7cdf66e906093a24efe1f992de`, base `70b1d3f83bd2ac445d1a76d6fb05b0bbbbdc5bfa`. Referência PPSSPP instrumentada `abf6cb8b15fdb99ddd396d1c0dfaf5a67c53fb6d`, com FFmpeg integrado em `/var/tmp/shrek-oracle-fresh`. Não misture headers ou estruturas dessas revisões.

## ATRAC e testes

O pacote recusado tinha 1120 bytes; bitreader parou em 8912/8960. O frame correspondente no PPSSPP, no offset lógico 19204, era o bloco contíguo da cópia original e decodificou 2048 amostras. A captura Nakagawa divergia no byte 456. Em ambos os runtimes, os 9788 bytes no buffer ainda eram antigos no `AddStreamData`; o Nakagawa os copiava à FIFO imediatamente, enquanto PPSSPP os lia ao decodificar, após atualização por outra thread. O protótipo de leitura guest no consumo recebeu exatamente o frame PPSSPP e decodificou 2048 amostras. As posições de amostra registradas diferem por 2048 e não devem ser igualadas sem normalização. Não substitua dados diretamente nem conclua sobre hardware real.

- `patches/atrac-live-refill-experimental.patch` é o protótipo da FIFO; não está integrado automaticamente ao checkout original. `tools/test_atrac_live_refill.py <fonte-patcheada> --sanitize` passou em fixture sintética de refill tardio e parcial, sobrescrita, wrap, capacidade, reconfiguração e contextos; a fonte anterior falhou. ASan/UBSan cobrem o harness, não corrotinas.
- `patches/atrac-add-stream-arity.patch` corrige separadamente uma escrita indevida no terceiro registrador de uma chamada de dois argumentos e inclui regressão nativa. A sentinela falhou antes e passou depois; o A2 da falha específica do Shrek não era gravável. O build que alcançou o menu usou só o patch de refill.
- `hle-thread-selftest` do Nakagawa, em `/var/tmp/shrek-atrac-validation`, retornou 0 com os dois patches. Comando: `TMPDIR=/var/tmp SDL_AUDIODRIVER=dummy timeout 600 make -j2 BUILD_DIR=build/atrac-validation hle-thread-selftest`. Logs privados incluem testes negativos e desvios conhecidos. A suíte nativa anterior teve skips; ver `RUNTIME_PHASE4.md`.
- Para reproduzir, prepare uma **cópia isolada** da revisão fixada, aplique os patches com `git apply --check` seguido de `git apply`, compile pelo fluxo oficial e execute os testes. Os binários de diagnóstico locais e código gerado dependem da cópia própria do jogo e não são distribuídos. `tools/setup_references.py` e `MIGRATION.md` preparam referências sem sobrescrever modificações.

Windows: `tools/build-windows-phase7.ps1` gera uma linkagem experimental usando os objetos existentes do build oficial e aplicando os dois patches a uma cópia da unidade ATRAC. O smoke abriu janela Vulkan, inicializou WASAPI e terminou aos 900 vblanks, com underruns; conteúdo audível e controle humano não foram validados. Ver `RUNTIME_PHASE7.md` e logs privados em `original/private/phase7-windows/`.

## Trabalho em andamento

A execução `run-live-race.sh` terminou normalmente aos 36000 vblanks e carregou uma corrida. `run-live-drive.sh` usou os dois patches, manteve Cross e terminou aos 50000 vblanks: as 33 capturas privadas em `original/private/phase6-live-drive/` mostram deslocamento inicial e parada perto de uma parede; a corrida permaneceu na volta 1/3. O relógio e alguns elementos visuais continuaram mudando, sem demonstrar direção ou conclusão. O frame antes recusado decodificou 2048 amostras. Nenhum processo desse ensaio permanecia ativo quando inspecionado. Próximo passo: executar roteiro limitado com aceleração e direção antes da parede, verificar mudança de trajetória, colisões e progressão e comparar com PPSSPP. Não marcar corrida completa sem tela de resultados.

A base Switch isolada recebeu `patches/switch-atrac-phase7-experimental.patch`; a regressão sintética passou e o ELF/NRO ARM64 foi ligado. Os artefatos privados estão em `original/private/phase7-switch/`; há interpretadores no ELF, logging sem limite comprovado e nenhuma validação física. Instruções, build e limites em `SWITCH_PHASE7.md`.

Ensaio `run-phase7-steer.sh` terminou com código 0 aos 50000 vblanks: 65 capturas mostram trajetória visual distinta com direção programada, mas o jogador continua na volta 1/3 próximo de obstáculos. Nenhuma corrida completa ou tela de resultados foi observada. Ver `original/private/phase7-live-steer/` e `original/private/phase6-trace/run-phase7-steer.log`; não aumentar o progresso além de 25%.

O ensaio Windows com os dois patches, Vulkan, WASAPI e memstick/fs isolados terminou normalmente após `quit_requested`, com leituras até vblank 13471; a origem do pedido de saída não foi determinada. A abertura foi observada, mas não menu, corrida ou controles humanos no Windows. Ver `original/private/phase7-windows-interactive/stderr.log` e `RUNTIME_PHASE7.md`; conferir processos antes de repetir.

Novo ensaio offscreen ativo usa runtime diagnóstico isolado que acrescenta uma máscara de controle lida de `original/private/phase6-trace/live-pad.txt`, atualizado atomicamente; as entradas programadas só cobrem a preparação. Log `run-phase7-live-control.log`, imagens em `original/private/phase7-live-control/`, limite 85000 vblanks/1600 s. O arquivo começa em `0`; máscaras PSP relevantes são `4000` Cross, `4080` Cross+esquerda, `4020` Cross+direita. Isso é instrumentação local opt-in, não funcionalidade final. Ao retomar, verificar processo e capturas antes de escrever no arquivo; restaurar `0` ao terminar.

A ferramenta PPSSPP headless usada dispõe de `--press` e `--screenshot-at`; o roteiro e capturas são privados. O ensaio sem FFmpeg foi descartado como comparação audiovisual. `tools/compare_packets.py` compara capturas locais; seus hashes e saídas devem permanecer privados.

`patches/vfpu-lle-differential-phase7.patch` passou em 12 casos de exceção LLE e quatro acessos alinhados, comparando código emitido com referências reais x86-64; não cobre toda a ISA nem ARM64. Ver `STRICT_AOT_PHASE7.md`. `tools/check_strict_aot.py` é um bloqueio parcial para caminhos conhecidos; rejeitou o ELF Switch experimental e não prova strict-AOT. Ver `STRICT_AOT_PHASE7.md`. Continue VFPU AOT, dispatcher e compatibilidade Switch pelas evidências em `VFPU_AOT_PHASE4.md`, `SWITCH_PHASE4.md` e `COMPATIBILITY_MATRIX.md`. `tools/build-windows.ps1`, `tools/smoke-windows.ps1 -Iso <ISO>` e `tools/smoke-wsl.ps1 -Iso <ISO>` são fluxos experimentais com dependências locais. Preservar ISO, executáveis originais, assets, código gerado, NROs derivados, capturas, logs e dados pessoais fora do Git. Não apresentar compilação ou execução offscreen como validação física ou strict-AOT.

A matriz VFPU sintética ampliada passou em 256 combinações alinhadas no x86-64; veja `STRICT_AOT_PHASE7.md`. A corrida com controle ajustável continuava executando na abertura na última verificação; confirmar processo e último vblank antes de atuar.

Ensaio offscreen ajustável: corrida e resposta visual a aceleração e direção sintética observadas, com obstáculos e volta 1/3; máscara restaurada a zero no vblank 38745. O processo continuava ativo ao registrar; verificar seu estado antes de continuar. Não há corrida concluída. Ver `RUNTIME_PHASE7.md`.

Pacote de primeiro teste físico preparado em `dist/Shrek-Racing-NX-Hardware-Preview/`; veja `SWITCH_HARDWARE_PREVIEW.md` e o LEIA-ME local. Build transitório com interpretação; GP CPU inicial zero registrado para investigação, sem validação física. Não publicar o pacote.
