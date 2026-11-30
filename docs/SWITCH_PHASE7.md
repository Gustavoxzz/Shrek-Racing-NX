# Switch — fase 7: diagnóstico ATRAC experimental

Em cópia isolada da base Switch da fase 5, `patches/switch-atrac-phase7-experimental.patch` adapta a fila ATRAC para ler a memória guest no consumo e remove a escrita no terceiro argumento de `sceAtracAddStreamData`. A regressão sintética `tools/test_atrac_live_refill.py` falhou com a fonte anterior e passou com a fonte adaptada, inclusive com ASan/UBSan e casos adicionais de escrita parcial, sobrescrita e reconfiguração. A revisão Switch difere da desktop; o patch da assinatura desktop, que inclui testes ausentes na cópia Switch, não se aplica diretamente. O teste sintético não comprova execução no console nem cobre todos os ciclos de reuso.

Build incremental no Ubuntu WSL, com toolchain já existente, em cópia separada da fase 5:

```sh
chroot /var/tmp/shrek-nx-toolchain/bundle/rootfs /usr/bin/env \
  DEVKITPRO=/opt/devkitpro DEVKITA64=/opt/devkitpro/devkitA64 \
  PATH=/opt/devkitpro/tools/bin:/usr/bin:/bin \
  make -C /tmp/shrek-phase7-switch/ben10 -f Makefile.switch -j2 \
  PACKAGE_DIR=/tmp/shrek-phase7-switch/generated OPT_RT=-O0 OPT_GEN=-O0
```

A cópia foi preparada a partir de `/tmp/shrek-phase5-switch` dentro do rootfs, preservando-a, e recebeu o patch da fase 7. O build terminou com código 0. Artefatos exclusivamente locais em `original/private/phase7-switch/`: ELF, NRO, NACP, mapa e log. O ELF é AArch64 e contém `f_08804678` e `sr_register_all`; o NRO tem cabeçalho `NRO0` e seção `ASET` com NACP de 16384 bytes dentro dos limites do arquivo. Os metadados indicam Shrek Racing NX (diagnostic), sem ícone ou RomFS. Isso verifica estrutura e linkagem, não funcionamento.

O ELF ainda contém `sr_guest_interp_run` e `sr_vfpu_interp`: é um build **transitório, não strict-AOT**. Não há teste físico e não se demonstraram inicialização, gráficos, controles, áudio, saves, estabilidade ou segurança do ciclo de vida no console. O logging atual abre `log.txt` no diretório de dados, registra e descarrega mensagens iniciais e informa o retorno do runtime, mas não há evidência de limite de tamanho nem validação de recuperação após falha. Não tratar o NRO como pronto para instalação ou teste físico até auditar esses pontos e os acoplamentos remanescentes ao Ben 10.

O bootstrap espera `sdmc:/switch/shrek-racing-nx/game.iso`, `shrek_image.bin` e `assets/` com as tabelas VFPU; cria `memstick/` e `fs/` e grava `log.txt` no mesmo diretório. Isso descreve o código, não uma instalação validada. ISO, imagem guest, assets proprietários e NRO permanecem locais e fora do Git. O usuário deve fornecer sua própria cópia autorizada. Antes de solicitar execução no console, validar os dados, logging limitado, encerramento e instruções de recuperação; não modificar firmware, NAND ou bootloader.

A prévia local para teste físico foi preparada posteriormente; veja `SWITCH_HARDWARE_PREVIEW.md` para os artefatos, auditoria e limitações atualizadas. O teste no console continua pendente.
