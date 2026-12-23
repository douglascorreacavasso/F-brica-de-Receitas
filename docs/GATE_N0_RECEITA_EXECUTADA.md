# Nível 0 — Receita de extração ao catálogo: prova de execução real controlada

## Fonte e fronteira
- Fábrica de Receitas/MRC: revisão pública d25484713caf4b005b4d3e4d54b9ff20ecefd679. O planejador existente conserva a política somente_simulacao.
- MOTRIZ público: revisão b7d5206a0f1d61c960220101b72b2efe4ba90fc2 (commit/README 0.4.0; 0.5.0 teste-2 Windows não testado nesta prova). Nove arquivos necessários foram auditados e verificados por blob Git: extrator.py, automatico.py, design.py, glifos.json, contrato.py, provas.py, executor.py, banco.py, __init__.py. O executor local cria uma cópia isolada somente dos bytes pinados; não usa a árvore instalada e não importa .pyc preexistente. A guarda Python não é uma sandbox de sistema operacional completa: nenhum outro motor/arquivo desconhecido foi executado.
- Fixture matemática própria, não extraída de dados privados: `exemplos/gate_n0/motor_triangular.py`, MIT, SHA-256 6ec8c2833b64f35298fdab57c8227ea06e57814d492893cd51bf1e30306794f9. Licença SHA-256 b33dc0f958b9d47ca2da26cbd3b35cf1669b86d549f87c400c70db1aed842764. Entrada inteira 0..10000; soma triangular exata por fórmula fechada; referência independente soma iterativa.

## Simulação anterior × execução
Ambas as rotas originais do bundle foram reproduzidas no planejador real: sem módulo puro 9 passos, custo 19; com módulo puro 8 passos, custo 15; ambas estado simulada_nao_executada. O presente gate executou especificamente a rota de 8 passos, com fonte separada licenciada e proveniência fixada. O custo 15 é simbólico (não segundos, dinheiro ou medição operacional). Rota de 9 passos e download externo permanecem simulação.

| Etapa do plano original | Execução desta rodada |
|---|---|
| baixar para o disco E | aquisição/cópia local controlada da fixture, em diretório isolado cloud; sem download, nem uso do disco E |
| conferir SHA-256 | fonte e licença comparadas com pinos fixos independentes |
| rodar o MOTRIZ | varrer_programa/candidatos: 1 módulo, 1 candidato, função calcular_triangular, sem imports ou UI |
| ligar módulo automaticamente | extrair/gerar_adaptador reais; guarda=True; contrato explícito; adapter SHA-256 e86b3d2b9afe92f77484dd9bcd06a940e9dcfa8176fe2b96542ee2807d259dd9 |
| passar na prova do MOTRIZ | rodar_provas: 6/6, contrato, exemplos 100%, reprodutibilidade, inválidas, desempenho e estresse 300, sem falhas |
| medir contra referência | contrato.rodar real, lote independente; 103/103 resultados exatos por soma iterativa |
| documentar no padrão ESCRIBA | ficha técnica textual com origem, licença, contrato, limites e provas; ESCRIBA aplicativo/formato final não homologado |
| pôr na árvore | registro efetivo em Banco SQLite/MOTRIZ 0.4.0 isolado: 1 motor fixturen0-motor-triangular, versão 0.1.0 candidata, 1 prova aprovada, 2 nós/1 aresta; versao_ativa=NULL |

A última prova MOTRIZ registrou 0,08 ms por chamada e pico de memória de 0,3 MB de tracemalloc (medição nesta execução, não benchmark de todo sistema). Exemplo aprovado é fixture aritmética simples, não comprova motores complexos ou capacidade de executar toda receita externa.

## Integridade, falha, reexecução e reversão
- Recibo de execução local SHA-256 1846ae2a29344f570cf080e2f1c19b1b33f987209c2c13c0e4a7bfd2f63465f1, checado em processo independente read-only. Valida manifesto de artefatos, pinos fonte/licença, ordem das oito etapas, os 103 casos esperados, valores e prova registrada; confronta catálogo real sem ativação. O recibo está no ambiente de teste isolado; a publicação contém somente este agregado e o código reprodutível (não banco, árvore, bundle ou dataset).
- Reexecução retorna idempotente, mesmo recibo/prova, contagem de registros intacta. Não sobrescreve versão existente.
- Falhas injetadas nas nove fronteiras (inclusive após movimentar artefatos e após inserir linhas antes do commit) não registram motor, versão, prova ou grafo; somente staging criado pela execução é removido. Reexecução posterior funciona. Não há recuperação automática de encerramento abrupto do processo/power loss; transação lógica testada, crash recovery futura distinta.
- Rollback explícito arquiva artefatos, preserva recibo, prova e histórico; versão/estado no banco = revertida; aresta contém_motor_revertido; nenhuma versão ativa. Conferência posterior read-only devolve o mesmo recibo. Catálogo de teste permanece separado.
- 10/10 testes aprovados, incluindo 9 subcasos de falha, hash alterado, caminho irregular no catálogo, fonte MOTRIZ adulterada, recusa de pasta não vazia e verificação ausente sem criar arquivos. Teste inicial revelou diferença do slug real do extrator (fixturen0, não fixture-n0); correção confirmou que falha inicial deixou zero registros. Teste CLI separado revelou normalização de caminho relativo; corrigida e reexecutada. Restrições: avisos ResourceWarning em leitura/escrita sem context manager no extrator oficial, sem alterar seu código. Não houve execução em Windows, instalação ou atualização do usuário.

## Reproduzir somente em workspace novo
A partir da raiz da Fábrica de Receitas, com fonte pública MOTRIZ da revisão exata b7d5206... já presente localmente e revisada:
- `python src/executar_gate_n0.py simular`: somente plano, sem executar.
- `python src/executar_gate_n0.py executar --workspace <PASTA_NOVA_VAZIA> --motriz-source <CHECKOUT_MOTRIZ_PINADO>`: fixture fixa, não aceita outro código.
- `python src/executar_gate_n0.py verificar --workspace <MESMA_PASTA> --motriz-source <CHECKOUT_MOTRIZ_PINADO>`: leitura independente, sem criar catálogo ausente.
- `python src/executar_gate_n0.py executar ...` novamente: idempotente.
- `python src/executar_gate_n0.py rollback --workspace <MESMA_PASTA> --motriz-source <CHECKOUT_MOTRIZ_PINADO>`: reversão explícita, não altera catálogo produtivo.
- Testes: defina MOTRIZ_FONTE_PINADA para o checkout oficial revisado e execute `python -m unittest discover -s src -p test_executar_gate_n0.py -v`. Sem fonte pinada, a bateria sinaliza skip; não substitua dependências por versões desconhecidas.

Escopo: prova real de execução ponta a ponta de uma receita benigna com um módulo próprio, registro candidato e conferência do ciclo. Não constitui autorização para automatizar download, executar terceiros, publicar árvore real, ativar motor, tocar banco produtivo ou avançar níveis complexos sem revisão.
