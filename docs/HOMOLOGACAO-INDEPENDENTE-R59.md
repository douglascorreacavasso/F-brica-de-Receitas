# Homologação independente: prior de replanejamento 7623bfaa
Somente testes/relatório; não modifica código de execução, main ou instalador.

Foram executados 44 testes nativos em Linux, incluindo HTTP/catálogo local e
guardas. Não foram localizadas execuções GitHub Actions de push/PR no SHA fonte.
Windows, interface visual física e instalador não foram homologados nesta rodada.

Banco sintético independente: quatro casos de treino em cadeia simples, 72 em
quatro famílias distintas (reaproveitamento, troca da função de ações previamente
úteis, nomes novos e contingência com ações bloqueadas). Mesmos cenários,
orçamentos e guardas; terceiro comparador computa relevância causal diretamente
dos fatos/efeitos declarados, sem consultar resultados da reserva, e fornece
prior determinístico no mesmo desempate. Um Dijkstra independente e replay
verificam custo, pré-condições, proibições e estado final de todo plano encontrado.

Com 8 expansões: nativo 50/72, aprendido 41/72, regra estrutural 64/72.
No reaproveitamento de nomes, aprendido 15/18 contra 8/18 nativo; na troca
de função, 7/18 contra 18/18 nativo. Com 8192 expansões, todos encontraram
os mesmos 66 casos viáveis e rejeitaram corretamente os 6 inviáveis, sem erro
de custo ou guarda. Com 24 expansões foram 66 encontrados e 6 inconclusivos
em cada alternativa sob este fixture. Não promover por falta de robustez
em troca de contexto e desempenho inferior ao comparador forte.

Reprodução: `PYTHONPATH=src python tests/independent_replanejamento_r59.py`,
`python -m pytest -q` na raiz. A regressão não mede fabricação, ações reais
ou generalização a outros domínios.
