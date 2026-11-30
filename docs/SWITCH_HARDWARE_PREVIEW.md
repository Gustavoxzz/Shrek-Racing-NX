# Prévia de hardware Switch — fase 7

O pacote local `dist/Shrek-Racing-NX-Hardware-Preview/` contém `switch/shrek-racing-nx/` com o NRO diagnóstico, ISO local, imagem guest e as 16 tabelas/arquivos de proveniência em `assets/vfpu/`. A ISO, imagem e NRO copiados foram comparados por SHA-256 aos respectivos originais; as 16 tabelas também coincidem com as da base. O pacote inteiro é ignorado pelo Git e não deve ser publicado. `LEIA-ME.txt` fornece instruções e localização do log.

A cópia isolada `/var/tmp/shrek-nx-toolchain/bundle/rootfs/tmp/shrek-phase7-switch/ben10` recebeu `patches/switch-hardware-preview-phase7.patch` depois do patch diagnóstico Switch e `patches/switch-atrac-phase7-experimental.patch`. A checagem reversa de ambos os patches retornou 0. A regressão sintética ATRAC com sanitizers retornou 0; não demonstra sincronização em hardware. O patch novo remove a opção herdada `boost.txt`: não há chamada a boost nas fontes do runtime Switch deste build. Há um símbolo libnx `appletSetCpuBoostMode` no ELF, cujo único chamador inspecionado é a limpeza do applet, passando modo normal (0); isso não demonstra os clocks configurados externamente no console.

O bootstrap usa base `0x08804000`, entrada `0x08804678`, ISO `game.iso` e `shrek_image.bin`. O registro recompilado inclui a entrada. GP do módulo medido no PPSSPP: `0x08A6EA80`. O driver deste build inicializa os registradores sem trace inicial e portanto começa com GP zero; o log registra PC/GP/SP/RA antes da entrada. A equivalência desse estado ao bootstrap original não foi comprovada no Switch; não se deve interpretar o GP do módulo como uma captura do registrador CPU sem evidência adicional. A configuração gerada tem perfis opcionais de outro título desabilitados. Ainda pode haver diferenças de comportamento herdadas da base Ben 10.

O log `log.txt` é substituído em cada início e limitado a 2 MiB; dois streams usam um sink comum com mutex e flush por gravação. Depois do limite, mensagens são descartadas; assim, eventos tardios podem faltar. `python3 tools/test_switch_preview_log.py <checkout>/src/rt/switch/switch_main.c` passou em Linux com o callback efetivo, incluindo limite e marcador de truncamento. Isso não valida stdio, sincronização, persistência após falha ou encerramento em libnx. O controle + e - solicita parada cooperativa; seu efeito no console e o fechamento seguro ainda não foram testados.

Build incremental com a toolchain existente:

```sh
chroot /var/tmp/shrek-nx-toolchain/bundle/rootfs /usr/bin/env \
 DEVKITPRO=/opt/devkitpro DEVKITA64=/opt/devkitpro/devkitA64 \
 PATH=/opt/devkitpro/tools/bin:/usr/bin:/bin \
 make -C /tmp/shrek-phase7-switch/ben10 -f Makefile.switch -j2 \
 PACKAGE_DIR=/tmp/shrek-phase7-switch/generated OPT_RT=-O0 OPT_GEN=-O0
```

O build e uma verificação incremental terminaram 0. `readelf` identifica ELF64 AArch64; o NRO contém cabeçalho NRO0, ASET e NACP de 16384 bytes com título diagnóstico. O ELF contém `f_08804678`, `sr_register_all`, `sr_guest_interp_run` e `sr_vfpu_interp`: é transitório, não strict-AOT. ELF, mapa, NACP e log incremental estão em `original/private/phase7-hardware-preview/`. Não há teste físico, nem comprovação de renderização, áudio, controle, saves ou recuperação após travamento.
