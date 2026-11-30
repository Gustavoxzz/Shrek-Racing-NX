# Strict-AOT — fase 7: verificação conservadora

`tools/check_strict_aot.py` examina arquivos C gerados e símbolos definidos em um executável não stripped, recusando chamadas ou símbolos conhecidos dos caminhos `sr_vfpu_interp`, `sr_guest_interp_*` e famílias `sr_jit_*`/`sr_mips_jit_*`. Um executável sem símbolos não é aceito como evidência. Use o `nm` apropriado à arquitetura:

```sh
python3 tools/check_strict_aot.py --nm <nm-do-alvo> --binary <elf-com-simbolos> --source <diretorio-de-c-gerado>
```

Os códigos são 0 para nenhum dos padrões conhecidos encontrados, 1 para padrões encontrados e 2 para erro ou ausência de evidência. A busca textual é conservadora: comentários ou código inativo podem produzir alertas. A ferramenta é somente um bloqueio parcial: não prova ausência de outros interpretadores ou JIT, cobertura de destinos indiretos, comportamento em runtime ou fidelidade VFPU. A validação final ainda requer mapa de linkagem, revisão dos caminhos, contadores dinâmicos e testes diferenciais.

Na aplicação ao código gerado privado do Shrek e ao ELF Switch experimental da fase 7, a ferramenta retornou 1: encontrou 5670 linhas com chamadas conhecidas nas oito unidades C e cinco símbolos proibidos no ELF. Esse é o resultado esperado e impede tratar o NRO experimental como strict-AOT. As ocorrências são estáticas e não medem frequência de execução. O relatório completo permanece em `original/private/phase7-switch/strict-aot-audit.txt`.

`python3 -m unittest discover -s tests` retornou 0: nove testes públicos, incluindo casos de fonte com fallback, símbolo ligado e executável stripped. O protótipo VFPU `lv.q`/`sv.q` e suas limitações continuam descritos em `VFPU_AOT_PHASE4.md`; a guarda sintética não comprova equivalência COP0, delay slot ou hardware.
