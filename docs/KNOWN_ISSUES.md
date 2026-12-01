# Questões em aberto

- Um executável Linux exploratório com patch ATRAC alcançou o menu e avançou com entradas programadas offscreen; a fidelidade visual, áudio real e controles humanos não foram validados. Existe NRO experimental com configurações Ben10 e componentes de interpretação; não é instalável como port e não há build final sem interpretação.
- A base de carregamento e o entry point foram observados no PPSSPP; resta validar casos de relocação e cobertura além da inicialização.
- Existe manifesto experimental do Shrek e o runtime desktop inicializa; sua cobertura e compatibilidade Switch ainda exigem validação.
- Compatibilidade entre o gerador upstream e o runtime Switch do Ben 10 não foi validada.
- O código upstream contém componentes de interpretação; auditar o caminho final de execução para excluir interpretação e JIT.
- As unidades geradas contêm chamadas a `sr_vfpu_interp`. Verificar caminhos alcançados e implementar tradução AOT apropriada antes de considerar atendida a restrição de interpretação.
- Um frame ATRAC3+ foi recusado após cópia prematura do buffer; o protótipo lê o conteúdo atualizado e decodificou o frame equivalente ao PPSSPP. O patch e o áudio completo ainda exigem validação.
- Inspeção local em `work/phase2-ppsspp/ext/at3_standalone/atrac3plus.cpp` mostra a mesma recusa explícita para GHA amplitude mode 0 na implementação de referência copiada. Isso não prova que o PSP ou toda configuração do PPSSPP rejeite o stream; testar se o frame de entrada está íntegro e alinhado antes de concluir que falta apenas implementar esse modo.
- Testes no hardware Switch, renderização, áudio, persistência e desempenho ainda não foram realizados.

## Preview 2 — pendências físicas

A causa das piscadas, dos controles não entregues e da mensagem do sistema ao sair ainda não foi demonstrada. O encerramento das threads foi corrigido e testado com mocks; requer confirmação em hardware. Vídeo, desempenho, saves, estabilidade e strict-AOT seguem sem validação. Ver `HARDWARE_PHASE9.md`.
