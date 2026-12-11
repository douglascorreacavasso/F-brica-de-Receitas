# Fábrica de Receitas V31.0
Base operacional V30; quatro modos existentes preservados, quatro novos modos adicionados. Execute INICIAR_WINDOWS.bat ou `python PROGRAMA/app.py`. Python 3.10+; interface usa biblioteca padrão, testes históricos requerem numpy/pytest.

## Novidades
- `receitas_v31.py`: aprendizado de modelos simbólicos de ações, com universo explícito de fatos booleanos completos, interseção de precondições e união de efeitos observados, rejeição de evidência contraditória por ação e abstenção fora das condições inferidas. Validação não escolhe modelo; cobertura e contraexemplos separados. Não garante causalidade ou segurança em mundo real; hipóteses conservadoras podem recusar ações válidas.
- Guardas condicionais de um literal: seleção de variantes conforme contexto, abstenção em conflito; mesmo contexto com receitas conflitantes exige fatos adicionais. Não implementa expressões condicionais arbitrárias.
- Conformidade: menor distância de edição entre observação e variantes fornecidas, script de edições reconstituível, número de empates. Não é alinhamento completo em rede de Petri.
- Composição hierárquica: biblioteca de macros fornecida, referências tipadas, rejeição de ciclos e expansão limitada a 128 passos, programação dinâmica para minimizar tokens sem mudar a sequência original. Não descobre automaticamente toda hierarquia, não executa ações.
- Correção V30: a busca truncada que não encontrou divergências não recebe mais `validado_amostra`, mas `busca_incompleta`. Guardas determinísticas rejeitam demonstrações incompatíveis para o mesmo contexto.
- Interface local em violeta/dourado: oito modos e exemplos JSON; catálogo mantém candidatos.

## Pesquisa
Referências externas, princípios implementados localmente, sem copiar código nem instalar os sistemas citados:
1. SAM: https://simons.berkeley.edu/talks/brendan-juba-washington-university-st-louis-2023-02-15 — precondições/efeitos conservadores, implementação simplificada para estados completos.
2. STRIPS+ 2026: https://proceedings.kr.org/2026/87/ — referência futura para estados parciais; ainda não implementada.
3. HTN demonstrações: https://proceedings.mlr.press/v155/chen21d.html — motivação para decomposição.
4. Stitch: https://dspace.mit.edu/entities/publication/06f180cd-a015-4102-b5bc-27bbe13d3823 — reutilização de componentes; macros fornecidas, não síntese top-down completa.
5. Metric synthesis: https://dspace.mit.edu/entities/publication/3b3ebb7a-1494-4bf3-8401-31f81c5788e0 — referência futura para busca; não incorporada nesta rodada.
6. GTPyhop: https://github.com/dananau/GTPyhop — inspiração de decomposição.
7. IPyHOP: https://github.com/YashBansod/IPyHOP — replanejamento futuro, não implementado integralmente.
8. Process Mining Handbook: https://link.springer.com/chapter/10.1007/978-3-031-08848-3_1 — diagnóstico de divergências por distância de edição.
9. PM4Py: https://github.com/process-intelligence-solutions/pm4py — referência de mineração e conformidade, não dependência.
10. Mini-BEHAVIOR: https://github.com/stanfordvl/mini_behavior — referência futura de benchmarks simulados, não instalado.
11. HTN method preconditions: https://ijcai.org/Abstract/09/300 — inspiração para guardas e condições.
12. IOALERGIA: https://link.springer.com/article/10.1007/s10703-019-00333-0 — referência futura para generalização probabilística, não implementada.

## Testes realizados
100.000 ciclos concluídos em seis lotes (sementes contínuas 80000–179999), 12 verificadores por ciclo = 1.200.000 verificações, zero falhas na rodada final. 1.000 rodadas reais de persistência SQLite; os demais ciclos verificam identidade de serialização. Relatórios em PROGRAMA/RESULTADOS/bancada_v31_consolidada.json e arquivos individuais. Reproduzir com `python bancada_100mil.py 100000 80000` dentro de PROGRAMA. Os dados são sintéticos, gerados por sementes; verificadores não são agentes LLM. Não houve reescrita automática por ciclo. Uma tentativa paralela foi interrompida pelo limite da ferramenta, apenas lotes concluídos contam, os faltantes foram reexecutados. 22 testes históricos passaram (`python -m pytest -q test_motores_v28_1.py`). Oito exemplos da interface testados via HTTP local, oito registros recuperados, token incorreto rejeitado 403; resultado em api_v31.json. Não é teste visual em Windows nem garantia de ausência de bugs.

## Limites e continuidade
Sem extração direta de mídia, aprendizado causal, estados parciais, guardas multiliterais, replanejamento automático, integração real com NERAEL ou homologação Windows/GPU. O motor é local e simula procedimentos, sem executar ações externas. O acervo volumoso original permanece no pacote completo V29; esta versão contém a base operacional V30, incluindo relatórios anteriores. Nenhum commit remoto foi realizado.
