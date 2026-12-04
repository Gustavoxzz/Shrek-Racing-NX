# Progresso — atualizado em 2026-12-04

## Phase 11 — Hardware Preview 3

O Module ID do relatório de crash corresponde à variante Quad AOT experimental de 03/12/2026, apesar do cabeçalho herdado identificar Preview 2. A simbolização pelo ELF correspondente localizou a interrupção em `Queue::flush` (deko3d), com `DkResult_Fail`; a condição inicial da falha ainda não foi determinada. O Preview 3 foi preparado localmente com três variantes diagnósticas, callback gráfico (`deko-error.txt`) e registro de mudanças analógicas independente dos botões. Onze testes públicos e regressões locais passaram, segundo o relatório de desenvolvimento; nenhum dos novos NROs foi validado fisicamente. Próximo passo: Hardware Test #003, preservando logs e relatório de crash.

## Hardware Test #002 — 04/12/2026

A variante Quad AOT experimental de 03/12/2026, inicialmente identificada incorretamente como Preview 2 pelo cabeçalho herdado do log, foi executada em Nintendo Switch físico. Segundo relato do responsável, log e captura privados, o menu respondeu aos comandos digitais, a seleção e o carregamento da pista funcionaram e a corrida chegou à volta 1/3 com cronômetro em 00:06.13. A captura demonstra renderização do cenário 3D, personagens, adversários e HUD; não demonstra fidelidade integral nem FPS.

- Controles digitais funcionais; o analógico esquerdo é detectado pelo HID, mas não respondeu perceptivelmente no jogo. O logger sceCtrl atual só emite registros quando a máscara digital muda, portanto não permite estimar a frequência de entrega de eixos.
- Piscadas e desempenho muito baixo durante a corrida, sem medição de FPS real.
- O jogo sofreu interrupção durante o gameplay. O relatório do Atmosphère identifica o módulo do port, erro 2359-0001 e User Break. A simbolização com o ELF correspondente localizou a interrupção em `Queue::flush` (deko3d), com `DkResult_Fail`; a condição inicial ainda não foi determinada.
- A variante Quad AOT foi utilizada neste ensaio; o perfil guest -O2 separado permanece sem validação física. A variante quad elimina 5670 ocorrências estáticas de fallback identificadas nas fontes, mas conserva cinco símbolos de interpretação no ELF. Ver [Phase 10](PHASE10.md).
- Próximas prioridades: coletar o erro gráfico detalhado no Preview 3, corrigir os defeitos comprovados, validar o caminho analógico, medir gargalos reais, investigar piscadas e testar os perfis otimizados isoladamente. Preservar os Previews 1 e 2 e os dados privados; não distribuir NROs derivados nem capturas.

**Marcos físicos 35% (inicialização) e 40% (menu funcional) alcançados individualmente.** Primeira corrida completa desktop (30%) e corrida completa Switch com strict-AOT (50%) continuam pendentes. A pontuação editorial acumulativa permanece 25%. Não há release jogável ou strict-AOT.


## Fase 7 — ensaio de aceleração recuperado

- VFPU: teste diferencial isolado passou em 12 casos de exceção LLE e quatro acessos alinhados de `lv.q`/`sv.q`, com código emitido conferido contra o gerador e referência real. Cobertura de ISA, ARM64 e strict-AOT continuam pendentes; ver `STRICT_AOT_PHASE7.md`.

- Segundo ensaio com Cross e direção programados terminou em 50000 vblanks; 65 capturas mostram trajetória visual diferente, mas o jogador permaneceu na volta 1/3 perto de obstáculos. Nenhuma tela de resultados foi observada. Capturas e log privados em `original/private/phase7-live-steer/` e `original/private/phase6-trace/run-phase7-steer.log`.

- Verificação conservadora de strict-AOT rejeitou corretamente o ELF Switch experimental: cinco símbolos conhecidos de interpretação e 5670 linhas de fallback no código gerado. Nove testes públicos passaram; a ferramenta não prova cobertura dinâmica nem ausência de caminhos desconhecidos. Ver `STRICT_AOT_PHASE7.md`.

- Windows: linkagem incremental separada com os dois patches e script reproduzível; smoke com janela Vulkan e áudio padrão WASAPI terminou código 0 aos 900 vblanks. Houve underruns; áudio audível, corrida e controles humanos não foram validados. Ver `RUNTIME_PHASE7.md`.

- As correções ATRAC foram adaptadas à base Switch isolada; regressão sintética passou e o ELF/NRO diagnóstico ligou. O ELF contém interpretadores e não foi testado em hardware; ver `SWITCH_PHASE7.md`.

- O ensaio privado `run-live-drive.log` usou os dois patches ATRAC, encerrou normalmente aos 50000 vblanks e registrou 2048 amostras no frame antes recusado. Com Cross mantido, 33 capturas mostram deslocamento da posição inicial até próximo de uma parede; o relógio avançou e o indicador permaneceu na volta 1/3. Há alterações no placar e um efeito visual sobre o personagem, mas não se validaram adversários, física, colisão, direção, corrida completa ou tela de resultados. Imagens e roteiro estão em `original/private/phase6-live-drive/` e `original/private/phase6-trace/`. O progresso continua 25%.

## Fase 6 — menu desktop experimental

- A execução experimental com entradas programadas carregou uma corrida: capturas privadas `original/private/phase6-live-race/frame_v30321.ppm` e `frame_v35951.ppm` mostram pista, personagem, posição e volta 1/3, com relógio avançando. A posição do jogador permanece semelhante nas capturas; movimento controlado e corrida completa não foram demonstrados. O progresso permanece em 25%.

- O binário Linux isolado com o protótipo ATRAC apresentou o menu principal offscreen e aceitou entrada programada, avançando à seleção do tipo de jogo. Capturas privadas `original/private/phase6-live-long/frame_v17121.ppm` e `frame_v18955.ppm`; log `original/private/phase6-trace/run-live-long.log`. A execução abriu o vídeo seguinte e terminou no limite de 24000 vblanks. Áudio real, controles humanos, fidelidade e corrida permanecem pendentes. O indicador editorial passa a 25%; o patch ainda é experimental.
- O frame ATRAC antes recusado foi comparado com o PPSSPP e decodificado no protótipo; ver `ATRAC_PHASE5.md`. `hle-thread-selftest` com o patch no checkout isolado retornou 0, com testes negativos e desvios conhecidos documentados no log privado.

## Fase 5 — em andamento

- Referências públicas fixadas e script de preparação idempotente testado; os três checkouts locais coincidem com os SHAs. Ver MIGRATION.md.
- O patch Switch diagnóstico foi compilado isoladamente com código 0 e preservado em `patches/`; continua contendo interpretadores e não é recomendado para instalação. Ver SWITCH_PHASE5.md.
- Execução desktop com pulsos de Start percorreu vídeos e encerrou no limite configurado; não há evidência de menu.
- Captura diagnóstica ATRAC obteve pacote recusado de 1120 bytes. O endereço guest registrado estava alinhado a 16 bytes, mas o decoder recebeu bytes da FIFO host, então esse endereço não prova a origem do pacote. Busca literal na ISO não encontrou a sequência; o jogo pode transformar os dados, e isso não comprova corrupção. Metadados, bytes e hash são privados; equivalência com o pacote PPSSPP e causa da falha permanecem não comprovadas.
- Ensaio offline reproduziu a recusa em decoder estéreo e registrou bitreader em 8912/8960 após o bit de modo. Inspeção estática identificou retornos distintos de falha entre Nakagawa e PPSSPP; falta captura PPSSPP correspondente. Ver ATRAC_PHASE5.md.

## Fase 4 — evidências parciais

- Primeiro framebuffer do jogo capturado offscreen: 480x272, logotipo Activision escuro; correção e comparação PPSSPP ainda pendentes. AVC e ATRAC são reportados como decodificados; sem validação visual da sequência ou áudio real. Ver VIDEO_PHASE4.md.
- Teste isolado `psmf-media-focused-selftest` e `native-core-tests` retornaram código 0 em checkout no filesystem Linux com TMPDIR fora do tmpfs de 1,9 GiB. Houve casos ignorados específicos do host; log privado em logs/native-phase4.log. O teste separado videorec também passou, incluindo FFV1/mux.
- Build Windows x86-64 experimental ligado com símbolos DWARF parciais; smoke headless chegou ao flip de display e terminou normalmente em VBlank, com áudio dummy. Não demonstra janela interativa ou port final.
- Link ARM64 experimental com código gerado pela revisão base do Ben10 produziu ELF/NRO, mas inclui interpretação e configuração Ben10; não instalar. Ver SWITCH_PHASE4.md.
- Protótipo isolado de AOT para `lv.q`/`sv.q` e testes iniciais estão em VFPU_AOT_PHASE4.md e patches; não está integrado ou validado como strict-AOT.

## Fase 3 — 2026-11-27

- PPSSPP v1.20.4 carregou a cópia local na base 0x08804000, entry 0x08804678 e GP 0x08a6ea80. Não é medição de hardware; SP/RA não foram capturados. Evidência e relatório privados em original/private.
- A suíte nativa da fase 2 terminou com falha no teste de gravação de vídeo: a verificação de espaço informou 1651 MiB, abaixo dos 4096 MiB exigidos. `psmf_media_selftest` passou 76995 verificações antes da falha. O teste de texturas passou anteriormente no filesystem Linux. Não afirmar aprovação global.
- M3.1–M3.5: build exploratório em WSL pelo Make oficial terminou com código 0, e execução headless carregou memória, registrou funções, entrou em 0x08804678, chamou HLE e leu PACKFILE.DAT. Linux não é rota oficialmente suportada pelo upstream para jogos comerciais; binário inclui caminhos de interpretação VFPU. Evidência e limites em RUNTIME_PHASE3.md e logs privados. Não foi validado frame ou estabilidade.
- M3.10: sete unidades e registro compilaram separadamente para ARM64, usando headers upstream e compatibilidade Switch; objeto verificado ELF64/AArch64. Isso não valida a ABI completa nem a linkagem com Ben10. Ver SWITCH_PHASE3.md; os objetos permanecem privados.

## Fase 2 — 2026-11-27

- O teste `texrepl-selftest`, que falhou em `/mnt/c` por limitações do sistema de arquivos, passou em checkout no filesystem Linux. A repetição de `native-core-tests` está em andamento; não há resultado global neste registro. Log em `logs/native-phase2.log` (ignorado).
- `EBOOT.BIN` decriptado localmente pela API do Nakagawa é idêntico byte a byte ao `BOOT.BIN` segundo `cmp`. Não há validação independente da autenticidade da cópia. Relatório e scripts privados em `original/private/report.md` e no mesmo diretório.
- Exemplos oficiais Switch `application` e `deko_basic` compilaram com sucesso, incluindo shaders, ELF AArch64 e NRO; sem teste em hardware. Ver `SWITCH_PHASE2.md` para ambiente isolado e reprodução.
- `sh tools/compile-generated.sh` terminou com status 0 em WSL/GCC 15.2: compilou o registro e as sete unidades anteriores para objetos com `-O0 -g1`. Não houve ligação, executável ou execução. O script e os objetos pressupõem os dados privados locais; objetos são ignorados.
- A inspeção do GP aponta relocação para `0x08a6ea80` com base `0x08804000`; a equivalência BOOT/EBOOT foi confirmada localmente, e a base posteriormente observada no PPSSPP. O hardware PSP não foi inspecionado.
- O relatório CFG indica 780 chamadas e 90 saltos computados sem destino estático; não representam necessariamente falhas em execução. Ver COVERAGE_PHASE2.md para divergência de contagens e limites.

O projeto está em pesquisa inicial. Não existe port jogável, NRO ou teste em Switch. Os marcos permanecem pendentes.

- M00 parcial: WSL2 Ubuntu disponível. Ferramentas básicas instaladas; Switch SDK e validação completa pendentes. Detalhes em ENVIRONMENT.md.
- M01 parcial: referências Ben 10 NX e Nakagawa obtidas e comparação inicial registrada em REFERENCE_ANALYSIS.md. A auditoria integral e compatibilidade ainda não foram concluídas.
- M02 parcial: ISO local identifica ULUS10194, DISC_VERSION 1.01, firmware 2.82. Hash e catálogo local estão em original/private, ignorado pelo Git; o hash identifica esta cópia, não comprova autenticidade ou integridade contra fonte independente. Manifesto de título ainda depende de configuração validada.
- M03 parcial: BOOT.BIN é ELF MIPS PSP relocável, entry relativa 0x678; EBOOT.BIN é contêiner ~PSP. O loader upstream aplicou 59.801 relocações com base candidata 0x08804000 e entrada resultante 0x08804678; essa escolha não foi confirmada no hardware. Foram identificadas 23 bibliotecas de imports e assinatura PAK no PACKFILE.DAT. Relatório privado em original/private.
- M04 parcial: ensaio do gerador com a base candidata produziu sete unidades C e mensagem de conclusão. O wrapper perdeu o status real de saída; não alegar exit code válido. Relatório do gerador: 13.221 funções traduzidas, 1.160 palavras não atribuídas, 16.120 palavras com conflito de posse e 870 arestas indiretas não resolvidas. Não houve compilação ou execução; métricas não comprovam correção. Saídas privadas em generated/shrek-attempt.
- Testes públicos: em WSL, Python 3.14.4, `tools/test-public-wsl.ps1` validou manifesto e plano sintéticos e executou 64 testes com sucesso, sem skips, após instalar `python-is-python3`. Uma tentativa intermediária havia falhado pela ausência do comando `python`. Isto não valida execução do jogo.
- `native-core-tests`: tentativa falhou na ligação por ausência de SDL3 e Vulkan; NKSTATE passou 1.212 verificações antes da falha. A suíte completa não está validada.

Referências e ambientes locais são ignorados pelo Git; ver REFERENCES.md e BUILD.md para reconstrução. Não versionar saídas derivadas do jogo.

## Hardware Test #001 — marco separado

Segundo relato do responsável e log local, o Preview 1 inicializou em Switch físico, reproduziu vídeos e áudio e apresentou a tela inicial. Navegação, corrida e saída sem erro não foram confirmadas. Preview 2 preparado para teste; ver `HARDWARE_PHASE9.md`. O progresso permanece 25% conforme a regra anterior de corrida desktop.
