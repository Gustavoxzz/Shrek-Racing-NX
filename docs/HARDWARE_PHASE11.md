# Phase 11 — Hardware Test #002 e Preview 3

O relato e a captura física confirmam menu, botões digitais, seleção de corrida e cenário 3D inicial, HUD, personagens e adversários. A captura mostra volta 1/3; não prova corrida completa, FPS ou controles analógicos. O usuário relata FPS muito baixo, piscadas e ausência de resposta analógica perceptível. Progresso editorial permanece 25%; menu no Switch é marco fora da ordem, sem alterar o critério de 30%. As seis evidências originais foram copiadas e verificadas em `original/private/hardware-test-002/`; não publicar.

## Identificação e crash

A descrição inicial chamou o NRO de Preview 2, mas o Module ID do relatório (CEDF6924...) corresponde byte a byte ao build ID do ELF e cabeçalho NRO do Quad AOT de 03/12, e NÃO ao Preview 2 original (038814d9...). O log manteve a etiqueta `hardware-preview-2` herdada: não identifica de forma confiável essa variante. O ELF correto e o mapa são os da árvore isolada `/tmp/shrek-hardware-quad-rebuild-20261203/ben10/build_switch/`; os do Preview 2 dariam símbolos falsos. O ELF DYN possui primeiro PT_LOAD executável em endereço virtual zero; portanto os offsets do relatório são diretamente endereços ELF nesse segmento.

| Offset | Símbolo no ELF correspondente |
|---|---|
| 228812c, 2288130 | svcBreak |
| 2285a4c | diagAbortWithResult |
| 2277518 | dk::detail::RaiseError(DkResult) |
| 2273a68 | dk::detail::Queue::flush() |
| 22763f4 | dkQueuePresentImage |
| da78, 759c | ge_dk_present, gui_present |
| 55b18, 58154 | display_present_active, sr_vblank_tick |
| c08e8, c0e38 | deliver_vblank, scheduler_service_pending.part.0 |
| c51c4, e9d64, 62d8, 6040 | sched_run, sr_driver_main, main, exit |

A repetição dos quatro últimos endereços no relatório não demonstra overflow: stacks alternadas e unwinding podem confundir o rastreio. Desmontagem mostra que o caminho de erro em 2273a60 é compartilhado: fila já em estado de erro OU kickoff falho seguido de `checkError` sem diagnóstico. Não é possível escolher uma condição apenas pelo endereço de retorno. Em deko3d v0.5.0, `RaiseError` release chama `diagAbortWithResult(MAKERESULT(359, result))`; 0x367 corresponde a módulo 359 e DkResult_Fail = 1. É User Break intencional, não instrução ARM inválida. Ver fontes oficiais [dk_queue.cpp](https://github.com/devkitPro/deko3d/blob/v0.5.0/source/dk_queue.cpp) e [dk_device.cpp](https://github.com/devkitPro/deko3d/blob/v0.5.0/source/dk_device.cpp). Mipmaps observados perto do frame 5807 são pista temporal, não causa provada. Os relatórios de hbloader (0x2a8) e qlaunch (0) são outros processos; relação causal não estabelecida.

## Analógico e diagnóstico

O log HID registra extremos e o próprio `SHREK_NX_CTRL` já mostra, em algumas amostras, eixos não centrais gravados no buffer entregue ao guest. O logging anterior só emitia quando botões mudavam. `patches/switch-hardware-preview3-debug.patch` registra mudanças de pelo menos 24 unidades de cada eixo independentemente de botões e inclui modo, ciclo e ponteiro guest; não altera a semântica de sampling nem força modo analógico. Ainda falta comprovar comportamento do jogo original no PPSSPP e resposta em hardware.

A variante principal liga `libdeko3dd` e fornece `DkDebugFunc`: primeiro erro não-sucesso escreve contexto, resultado, mensagem, contador de apresentações concluídas, número/lista da última submissão, slot e imagem para `deko-error.txt`, com `fsync`, sem usar o mutex do logger principal nem consultar o estado da GPU dentro do callback. Não há garantia de persistência em toda falha nem de ausência de bloqueio na própria camada de arquivos. A biblioteca mantém seu tratamento fatal. O arquivo é substituído ao abrir o renderer; guardar após cada teste. A instrumentação não identifica automaticamente a display list guest, nem prova vida útil de recursos. `debug.txt` ativa o medidor pré-existente e profiling GE; o contador de FPS é baseado nas chamadas de apresentação do runtime, não uma medição independente de scanout. Não há percentis nem medição completa de todas as categorias solicitadas.

## Builds e testes

Duas árvores isoladas -j1 recompilaram somente `ge_dk.c`, `switch_main.c` e `hle_input.c`, ligando os objetos existentes e `-ldeko3dd` (saída 0): principal runtime -O2, guest -O0 com quad AOT; variante runtime -O2, guest -O2 sem quad AOT. Os objetos gerados O2 conferem byte a byte com os da fase 10. Também foi ligado um terceiro perfil baseado no Preview 2, guest -O0 sem quad AOT e runtime -O2, com o mesmo diagnóstico e libdeko3dd; objetos gerados são idênticos ao Preview 2. Não há ainda perfil C O2+quad. Nenhum perfil possui correção comprovada de estabilidade. Ambas contêm interpretação e não são strict-AOT. O2 não teve comparativo de desempenho físico.

Comando (trocar diretório, pacote e OPT_GEN para variante): `chroot /var/tmp/shrek-nx-toolchain/bundle/rootfs /usr/bin/env DEVKITPRO=/opt/devkitpro DEVKITA64=/opt/devkitpro/devkitA64 PATH=/opt/devkitpro/tools/bin:/usr/bin:/bin make -C /tmp/shrek-phase11-debug/ben10 -f Makefile.switch -j1 PACKAGE_DIR=/tmp/shrek-phase10-generated-aot OPT_RT=-O2 OPT_GEN=-O0`. Patch com contexto zero aplicável à árvore quad anterior com `git apply --unidiff-zero --check` antes de `git apply --unidiff-zero`.

Passaram 11 testes em `tests`, teste sintético do callback, regressão de eixos e botões, logger limitado, dez ciclos GE e dois ciclos áudio com mocks, teste sintético ATRAC ASan/UBSan; não simulam GPU/libnx físicos. Uma tentativa genérica de `unittest discover -s tools` falhou porque ferramentas existentes são scripts CLI e processam argumentos na importação; a suíte correta `-s tests` passou. `readelf` confirma AArch64 e IDs ELF/NRO correspondentes; estrutura NRO/ASET/NACP, cópia incremental, ISO/imagem/assets e 22 arquivos Preview 2 verificados. Hashes, ELFs e mapas privados em `original/private/hardware-test-002/`.

Pacotes: `dist/Shrek-Racing-NX-Hardware-Preview-3/` completo e `dist/Shrek-Racing-NX-Hardware-Preview-3-Atualizacao/` incremental; siga o LEIA-ME. Preview 1 e 2 não foram sobrescritos. Nenhum novo NRO foi testado no console, não houve teste de desktop gameplay nesta fase e não se comprovou correção do crash, analógico, flicker ou desempenho. Primeiro teste a variante principal, salve `log.txt`, `deko-error.txt` e crash report; só então compare a variante O2.

A auditoria strict-AOT recusou ambos ELFs avaliados: cinco símbolos de interpretação em cada; fontes quad com zero chamadas conhecidas, O2 de geração anterior com 5670. O teste é conservador e não mede frequência dinâmica. O perfil baseline adicional não foi auditado nesta etapa.
