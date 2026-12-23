# Fábrica de Receitas × MOTRIZ APRENDIZ — revisão de sequências observadas
Autor: Douglas Corrêa Cavasso. Base Fábrica d25484713caf4b005b4d3e4d54b9ff20ecefd679; APRENDIZ 0.1.0 próprio MOTRIZ b7d5206a0f1d61c960220101b72b2efe4ba90fc2. Contrato: exemplos de antes/depois booleanos, conferência, atual, objetivo. Fonte do motor blob 3a560ff0f73d1ad6bc56332243b1724a4718d43f; p_ver 1930e3c419b5b218fe23863d4861d90a6b0f6e0c, p_plano 54b2b7c39f137c858484c0a2e127c960eca0d99a, p_base 6db8453fa454d625d036c9e806d459b0058498e5. Os quatro arquivos autorais foram preservados, alterando somente imports relativos para isolamento. Hashes originais/reempacotados em experiments/aprendiz/source-manifest.json.

**Não é motor cognitivo independente:** o APRENDIZ deriva partes das próprias Receitas v31/v32. O avanço é o consumidor de revisão, com testemunhos e política de abstenção, não recriar esses algoritmos.

## Fluxo e limite
A ação opcional `desktop_core.processar('aprendiz_observado', payload)` é a mesma entrada lógica da oficina desktop, sem abrir Tk nem mudar os 12 motores/aulas existentes. CLI opcional `python -B src/aprendiz_review.py` recebe exclusivamente JSON artificial via stdin, não arquivos externos. Não executa plano, ação humana, GUI, shell, programa, hardware, código gerado, rede ou alteração persistente. Não acessa catálogo, memória, NERAEL ou banco. `salvar=True` é recusado; resultados não catalogáveis. Default e versões anteriores preservados.

- `schema` deve ser `receitas.aprendiz.observado/1`, `origem` deve ser `artificial`. Fatos e ações são rótulos simbólicos simples. Estados antes/depois devem declarar todos os fatos como booleanos; desconhecido não é falso. Falhas têm depois=null. Listas `treino` e `validacao` com IDs únicos e pares ação/estado disjuntos.
- APRENDIZ bruto aprende e propõe. Uma limitação observada e reproduzida: APRENDIZ filtra impedimentos que não estão no efeito acrescentado, podendo perder uma trava negativa.
- Revisão exige modelo consistente, ao menos dois estados de sucesso distintos no treino, ao menos um caso correto na validação e zero contraexemplos para cada ação usada. Se a sequência bruta não tiver testemunho positivo exato para cada transição, usa grafo de transições observadas para procurar uma alternativa. Não inventa etapas; devolve estado antes/depois e ID de cada testemunho. Ausência de evidência, contradição ou objetivo fora do grafo implicam abstenção, não afirmação de impossibilidade real.

## Protocolo experimental fixo
SHA-256 fdd1ead8ce83f351781020446f480d2591b6157fb8d171578d53d237acf0f064. Duas famílias dev (8 cenários), sete famílias holdout (28 cenários, 4 estados iniciais por família, não 28 famílias independentes). Transições sintéticas de estados booleanos enumerados, sem executar ações. Famílias holdout sustentadas: fork/join, remoção de token e trava negativa. Famílias que devem abster: estado sem testemunho, par ambíguo, conflito na validação e objetivo inalcançável dentro do modelo. Um simulador artificial independente confere requisitos, efeitos e objetivo, separado do consumidor. Sem ajuste após holdout.

| Método | Corretos/12 sustentados | Propostas inválidas | Propostas sem evidência/16 |
|---|---:|---:|---:|
| A: modelo manual parcial, primeira demonstração por ação | 0 | 0 | 1 |
| C: APRENDIZ bruto | 8 | 4 | 8 |
| C2: Fábrica nativa com modelo integral | 12 | 0 | 5 |
| B: revisão opcional com testemunhos exatos | 12 | 0 | 0 |

B: 16/16 abstenções nos cenários sem suporte e 12/12 testemunhos verificados, 5/5 gates pré-fixados. Nos contextos ambíguos, guard aborta antes de rodar A/C; não são reprovações inventadas dos controles. As propostas sem evidência dos controles não são necessariamente falsas no mundo artificial: indicam que o plano não possui o testemunho exigido por este protocolo. B **não melhora cobertura do modelo nativo completo** (12/12 ambos); melhora revisão, elimina 4 propostas inválidas do APRENDIZ bruto nos casos de trava negativa e evita 5 propostas sem testemunho do controle nativo. A parcial é baseline deliberadamente limitada, não comparação com todos os recursos da Fábrica.

## Evidências
- experiments/aprendiz/protocol.json, benchmark.py, dev-result.json, holdout-result.json e source-manifest.json.
- tests/test_aprendiz_review.py: 7/7 grupos unittest, inclusive 12/12 motores existentes nos cenários padrão; revisão/negações, causa da trava, ausência, conflito, vazamento, API real processar/CLI, modo default e fonte. Teste bloqueia catálogo/SQLite.
- Reproduzir com biblioteca padrão e checkout: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python tests/test_aprendiz_review.py`. Benchmark pré-fixado disponível para reprodução do resultado registrado. Nenhuma instalação realizada.
- Status: **candidato restrito, não promovido**, sem homologação gráfica/Windows e sem execução das ações observadas.
