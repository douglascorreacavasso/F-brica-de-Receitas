# Fábrica de Receitas V30.0

Base: pacote operacional V29, preservado integralmente em funcionalidade. Execute INICIAR_WINDOWS.bat ou `python PROGRAMA/app.py`. A interface acrescenta dois modos: Refinar com contraexemplos e Descobrir por demonstrações. Não há instalação de dependências para a interface; pytest é necessário para a suíte histórica.

## Pesquisa e integração própria
- Microsoft PROSE: https://www.microsoft.com/en-us/research/project/prose-framework/usage/ — espaço limitado de hipóteses a partir de exemplos; sete novas operações textuais, seleção por treino e sondas para distinguir candidatos.
- CEGIS: https://people.csail.mit.edu/asolar/SynthesisCourse2020/Lecture10.htm — contraexemplos fornecidos explicitamente; falhas de validação ficam expostas para revisão; não há verificador formal universal nem implementação integral de CEGIS.
- SyGuS: https://www.microsoft.com/en-us/research/publication/syntax-guided-synthesis-2/ — gramática de operações permitidas, busca limitada; não integra solver SMT.
- DreamCoder: https://dspace.mit.edu/entities/publication/86d768ab-558f-4fb1-b92e-9288de643ccb — mineração de fragmentos contíguos de 2–4 passos, contagem por demonstração; não implementa wake-sleep ou aprendizagem neural.
- PM4Py: https://processintelligence.solutions/app/pm4py/api/api/pm4py.discovery.html — grafo de sucessão, frequências e variantes, autômato de prefixos exato; não integra Inductive Miner nem PM4Py.
- PUMICE: https://par.nsf.gov/biblio/10160125-interactive-task-concept-learning-from-natural-language-instructions-gui-demonstrations — entrada estruturada de demonstrações e indicação de ambiguidade; não interpreta mídia bruta nem captura GUI.
- Fast Downward: https://www.fast-downward.org/latest/documentation/planner-usage/ — referência de planejamento; Dijkstra original preservado, não integra o executável.
- Hypothesis: https://hypothesis.readthedocs.io/en/latest/stateful.html — inspiração para verificadores por propriedades, implementados com biblioteca padrão.

## Correções
Fechamento explícito das conexões SQLite (o context manager anterior apenas geria transações); rejeição de números JSON não finitos; isolamento explícito de validação no novo modo; evidência contraditória rejeitada; limites de dados e candidatos; variantes observadas não confundidas com causalidade.

## Testes
`cd PROGRAMA`; `python bancada_50mil.py 50000 30000`; `python -m pytest -q test_motores_v28_1.py`.
Resultado efetivo: 50.000 ciclos, 400.000 verificações, 0 falhas na bancada final; 500 ciclos com round-trip SQLite real; 22 testes históricos aprovados. API testada em processo local temporário com quatro POST e GET do catálogo. Sementes 30000–79999. Pré-bancada de 100 ciclos também passou. O relatório JSON contém contagens e sementes. Não foram agentes LLM independentes nem houve alteração automática de código a cada ciclo; a bancada verifica propriedades sobre famílias sintéticas. Não é prova de ausência de defeitos, nem homologação visual Windows. Não foi repetida a comparação textual de 10 mil casos V29/V28; motor legado mrc.py está inalterado. Os novos modos são adicionais.

## Limites
Receitas novas são candidatos para simulação; mineração de fragmentos ainda não executa macros. Autômato aceita somente variantes observadas. Não infere guardas, concorrência ou causalidade. Imagem, áudio, vídeo e grafo precisam de extrator externo de eventos; nenhum foi integrado. Sem integração real com NERAEL. O pacote é operacional, sem o acervo original de 283 MiB, que permanece no ZIP completo V29. Nenhum código ou dataset externo foi copiado ou instalado.
