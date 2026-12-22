# Fábrica de Receitas: aprendizado contextual de desempates

No painel web local, **Aprender desempate de planos** ajusta um prior de
sequências a partir de 2–32 simulações concluídas pelo replanejador V32
original. Use o objeto `modelo` da resposta como `prior_navegacao` de um
novo cenário **Replanejar após falha** com o mesmo `contexto`. A API
local usa `/api/aprender_prior` e `/api/replanejar`; o catálogo SQLite
grava o prior como candidato de simulação. O V32 padrão é preservado
quando não há prior.

Cada simulação incrementa por uma unidade o peso das ações que aparecem
na sequência ótima. O prior só ordena empates de custo acumulado:
as guardas, fatos booleanos, ações bloqueadas, custos e limites do
replanejador original continuam sendo avaliados. Se encontrar solução
dentro do orçamento, a busca mantém menor custo. Sob orçamento reduzido,
a nova ordem pode ainda mudar a conclusão; não ativa automaticamente.
O modelo é versionado, limitado a 32 cenários e 128 ações e verifica
integridade e contexto. Não é rede neural, não executa ações e não
altera o UCB/biblioteca de estratégias existentes.

## Evidência

Quatro cenários de ajuste, doze reservados com estados diferentes (seis
cadeias de distratores e seis distribuições paralelas maiores). Com o
mesmo custo 2 e os mesmos passos nos 12, o prior reduziu **344 → 81
expansões** somadas (76,45%). O caso possui muitos empates e reutiliza
nomes de ações funcionais; não é prova de ganho em outros domínios.
Também foram verificadas a manutenção das guardas, ação bloqueada,
preferência por custo menor, rejeição de cenário repetido/alteração de
pesos e a operação HTTP/catálogo real.
