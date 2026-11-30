# Runtime desktop — fase 7

O executável Windows experimental foi ligado a partir dos objetos existentes do build oficial `build/shrek-win4`, substituindo apenas a unidade ATRAC por uma cópia compilada com os patches de refill e assinatura. A revisão Nakagawa e o header compartilhado coincidem com a base validada. É uma linkagem incremental diagnóstica: não é uma reconstrução integral nem prova que todos os objetos existentes estejam atualizados.

`tools/build-windows-phase7.ps1` reproduz essa linkagem: exige a revisão fixada, o build oficial e sua lista `link-objects.rsp`, MSYS2 UCRT64 e dependências já preparados. Cria uma cópia isolada dos arquivos alterados, verifica e aplica os dois patches, compila a unidade e gera executável e mapa em diretório novo dentro de `original/private/`. Não sobrescreve uma saída existente. Exemplo:

```powershell
pwsh -NoProfile -File tools/build-windows-phase7.ps1 -OutputDirectory "CAMINHO_LOCAL_NOVO"
```

O script foi executado com êxito usando sua saída privada padrão. Outra linkagem equivalente produziu `original/private/phase7-windows/shrek.exe` e `shrek.map`; a fonte diagnóstica com instrumentação é privada.

Um smoke Windows com essa segunda linkagem, ISO local, `--gui`, limite controlado de 900 vblanks e **sem** forçar drivers SDL dummy abriu a janela com presenter Vulkan, inicializou áudio SDL3 pelo dispositivo padrão WASAPI em 44100 Hz estéreo/16 bits, registrou `display_flip` e terminou com código 0. O log relatou underruns no mixer. Isso confirma inicialização do dispositivo, não que música e efeitos tenham sido ouvidos corretamente, nem menu, corrida, controles humanos ou fidelidade audiovisual no Windows. Logs privados em `original/private/phase7-windows/`.

A execução Linux offscreen com os dois patches carregou uma corrida e mostrou deslocamento com Cross mantido, parando perto de uma parede; não concluiu a primeira volta. Um segundo roteiro acrescentou direção e está em análise. Telas privadas e logs estão listados em `PROGRESS.md` e `RESUME.md`. O progresso editorial permanece 25% até uma corrida completa e controlável no desktop.

Um ensaio Windows posterior, com memstick e filesystem isolados e roteiro apenas para as telas iniciais, abriu a janela Vulkan e inicializou WASAPI. A abertura foi observada visualmente. O log registrou `quit_requested` após leituras até o vblank 13471, seguido de saída normal via `sceKernelExitGame`; não identifica a origem do pedido. A execução terminou antes da corrida e não valida controles humanos, menu no Windows ou áudio ouvido. Logs em `original/private/phase7-windows-interactive/`.

No ensaio offscreen com controle ajustável e ambos os patches ATRAC, o registro mostra Cross a partir do vblank 31101, direção direita em 32022/32897/34729/36212 e esquerda em 37798, com intervalos de aceleração. Capturas privadas entre 30275 e 38096 mostram mudança de posição e orientação, aviso de sentido errado e contato visual com obstáculos. Isso demonstra resposta observável às entradas sintéticas, não fidelidade das colisões ou física. A volta permaneceu 1/3 e não se viu resultados. Log e capturas: `original/private/phase6-trace/run-phase7-live-control.log` e `original/private/phase7-live-control/`. Máscara retornada a zero em 38745.
