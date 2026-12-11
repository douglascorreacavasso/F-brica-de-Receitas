# Manual técnico dos 12 motores

A interface inclui um exemplo funcional de cada rota. O POST recebe JSON, exige `X-Fabrica-Token` obtido da página local e retorna JSON. Utilize a própria interface em vez de expor o token. Os resultados de simulação catalogáveis possuem `estado_publicacao: candidato`, `politica: somente_simulacao` e hash de evidências. Não se deve confundir candidato com publicação validada.

| Rota | Entrada principal | Resultado e limites |
|---|---|---|
| `/api/sintetizar` | Array de 3–10.000 pares de strings | Transformação em DSL fechada, treino/holdout, possíveis contraexemplos |
| `/api/planejar` | `inicio`, `objetivo`, `acoes` com requer/acrescenta/remove/impede/custo | Caminho simbólico, custo e estado previsto; orçamento finito |
| `/api/refinar` | `treino`, `validacao`, `contraexemplos`, `operacoes`, `max_passos` | Hipóteses refinadas; ambiguidade e busca incompleta explícitas |
| `/api/descobrir` | `origem`, `demonstracoes` com id/passos | Variantes observadas, autômato, fragmentos e frequência; não prova causalidade |
| `/api/acoes` | `fatos`, `treino`/`validacao` com id, ação, antes/depois e sucesso | Precondições e efeitos candidatos; evidência insuficiente permite abstenção |
| `/api/condicionais` | fatos, grupos com contexto/passos | Guardas simples para escolher variantes |
| `/api/conformidade` | `variantes`, `observado` | Distância e alinhamento de desvio |
| `/api/decompor` | `passos`, `sub_receitas` | Representação compacta usando biblioteca declarada; rejeita ciclos |
| `/api/parametricas` | `papeis`, grupos com vínculos e passos ação/args | Modelo generalizado para papéis anotados; sem inferência de tipos |
| `/api/guardas_compostas` | fatos (até 16), grupos contexto/passos | Conjunção de até 2 literais; desconhecido não equivale a falso |
| `/api/grafo` | `nos` únicos (até 64), `arestas` | Ordenação, camadas, redução transitiva; não descobre causalidade |
| `/api/replanejar` | fatos, atual booleano completo, objetivo parcial, bloqueadas, ações | Plano alternativo por custo; ausência de solução distinta de orçamento esgotado |

`GET /api/catalogo` recupera até 200 candidatos mais recentes. A persistência usa SQLite e identidade SHA-256. Exportar gera JSON local. Para integração futura com NERAEL, normalize observações em contratos acima, mantenha IDs e procedência, separe treino e validação por entidades e período, execute simulação e revisão independente antes de incorporar receitas. Não existe conector NERAEL implementado nesta distribuição.

Documentação original por versão: [V29](historico/LEIA-ME_V29.md), [V30](historico/LEIA-ME_V30.md), [V31](historico/LEIA-ME_V31.md), [V32](historico/LEIA-ME_V32.md). Os caminhos originais mencionados nesses documentos são históricos; atualmente `PROGRAMA/` corresponde a `src/`, testes a `tests/`, bancadas a `scripts/`, resultados a `docs/historico/RESULTADOS/`.
