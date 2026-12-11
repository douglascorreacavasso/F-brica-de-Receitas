# Fábrica de Receitas V32.0
Continuação da V31 operacional. Rodar INICIAR_WINDOWS.bat ou `python PROGRAMA/app.py`. Python 3; pytest somente para testes históricos. Sem serviço externo obrigatório. O acervo original volumoso permanece no ZIP completo V29.

## Pesquisa e adaptação
- PI-SAM/EPI-SAM: https://mlanthology.org/aaai/2024/le2024aaai-learning/ — distinção entre conhecido e desconhecido.
- OffLAM: https://www.sciencedirect.com/science/article/pii/S0004370224001929 — modelos levantados de traços parciais.
- SAM lifted: https://arxiv.org/abs/2107.04169 — generalização de objetos.
- Conditional-SAM: https://arxiv.org/abs/2403.15251 — condições de efeitos.
- Differentiable lifted schemas: https://arxiv.org/abs/2605.13282 — referência para futuro aprendizado de esquemas.
- Stitch: https://dspace.mit.edu/entities/publication/06f180cd-a015-4102-b5bc-27bbe13d3823 — abstrações reutilizáveis.
- DreamCoder: https://simons.berkeley.edu/talks/dreamcoder-bootstrapping-inductive-program-synthesis-wake-sleep-library-learning — bibliotecas aprendidas.
- IPyHOP: https://hierarchical-task.net/software/plan-repair — reparo de planos.
- Unified Planning: https://github.com/aiplan4eu/unified-planning — representação de modelos e planejadores.
- POWL: https://ijcai.org/proceedings/2024/935 e https://link.springer.com/article/10.1007/s44311-026-00046-8 — ordens parciais.
- NetworkX: https://networkx.org/documentation/stable/reference/algorithms/dag.html — DAG e redução transitiva.
- Partial-order planning: https://www.cs.ubc.ca/~poole/aibook/3e/html/ArtInt3e.Ch6.S5.html — ordem e dependências.
- Hypothesis: https://hypothesis.readthedocs.io/en/latest/stateful.html — testes por propriedades.
- Mutmut: https://mutmut.readthedocs.io/en/latest/ — referência para futuro teste de mutação.

Implementações próprias e simplificadas, sem importar os projetos externos nem reivindicar suas garantias teóricas. Não foi realizado benchmark direto com esses projetos, teste de mutação completo ou aprendizado neural.

## Novas rotas e contratos
- `/api/parametricas`: `papeis`, `treino` e `validacao` com IDs únicos, `vinculos` papel→objeto distinto, `passos` de `{acao,args}`. Sequência de formato fixo; literais estáveis e papéis variáveis; abstenção em ambiguidades; sem tipos inferidos ou aliases. Treino e validação separados por tupla de vínculos.
- `/api/guardas_compostas`: `fatos` até 16, treino e validação com `id,contexto,passos`; desconhecidos podem ser omitidos ou null; conjunções de até 2 literais. Guarda é rejeitada se compatível com rótulo contrário no treino; na previsão, alternativa compatível de rótulo diferente causa abstenção. Não prova causalidade. Contextos distintos podem ser correlacionados.
- `/api/grafo`: `nos` únicos até 64; `arestas` pares origem/destino. DAG declarado, camadas e redução transitiva, rejeição de ciclos. Camadas não comprovam paralelismo nem causalidade; sem mineração de grafo NERAEL bruto.
- `/api/replanejar`: `fatos`, `atual` completo booleano, `objetivo` booleano parcial, `acoes` com nomes únicos, `requer`, `impede`, `acrescenta`, `remove`, custo inteiro positivo, `bloqueadas`, `max_expansoes` até 10000. Dijkstra sobre estados; limita estados distintos a 50000. Estados de saída: plano_encontrado, busca_incompleta, sem_plano_no_modelo. Simulação somente, não execução ou recuperação de efeitos físicos. Ótimo no modelo finito quando encontrado dentro dos limites; sem garantia sobre ambiente real.

A interface inclui exemplos para as 12 rotas, exportação e catálogo. As 8 rotas antigas e respectivos motores foram preservados. A UI foi verificada por sintaxe JS e chamadas HTTP; não houve homologação visual Windows.

## Testes reproduzíveis
`cd PROGRAMA`, `python -m pytest -q`, depois `python bancada_v32.py 25000 180000` e repetir com sementes 205000, 230000, 255000. São 100000 ciclos sintéticos, 10 verificadores/ciclo, com oráculo exaustivo para pequenos planos e fechamento transitivo para DAGs. Não são agentes LLM autônomos. A rodada final não disparou alterações entre ciclos. A triagem de código antes da rodada reforçou a abstenção diante de alternativas parcialmente compatíveis e o limite de estados do planejador. Não é prova de ausência de defeitos gerais. Sem execução de todos os 160000 ciclos históricos nesta rodada; 22 testes históricos e verificações selecionadas foram repetidos.

Pendências: integração multimodal, aquisição automática de papéis, inferência causal, descoberta de grafos não anotados, concorrência segura e recursão, benchmark externo, interface visual real Windows, GPU, integração NERAEL e GitHub.
