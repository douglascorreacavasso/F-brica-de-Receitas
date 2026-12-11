# 5 – fabrica de receitas

*Pasta criada pelo Claude em 13/11/2026. Texto do Douglas copiado do documento "LISTA DESENVOLVER DOMINGO" (v5) sem mudar palavras; o resto é organização e sugestão.*

**Estado:** já existe (desenho atual abaixo)

## Regras
- Vale o processo geral: ver `00 - LEIA-ME.md` na pasta de cima.

## Desenho atual (o que existe hoje)

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\FABRICA_REGRAS_V1\MOTORES_MCR_V28\motores_v28_1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 25 arquivos, 2.0 MB
- Tipos: .py 10, .json 9, .txt 6

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `RESULTADOS/` | pasta (15 arq.) |  |
| `estresse_10mil.py` | arquivo | 10 mil casos inéditos por programa, com oráculo (Claude, 11/11/2026). |
| `estresse_governanca.py` | arquivo | 10 mil ataques de governança (famílias da auditoria V28.1 da outra IA) contra os motores V28.2 do Claude. |
| `estresse_meta.py` | arquivo | 10 mil tarefas em sequência para o motor de metacognição (Claude, 11/11/2026). |
| `mcr_melhorias.py` | arquivo | MCR-META 3.1 — melhorias sobre o MCR-META V3 de outra IA (Claude, 11/11/2026). O original fica intocado em original_mcr. |
| `meta.py` | arquivo | MMC-28.1 — Motor de Metacognição (Claude, 11/11/2026). O 4º motor: aprende COMO os outros três devem aprender. |
| `mfo.py` | arquivo | MFO-28.1 — Motor de Fórmulas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mrc.py` | arquivo | MRC-28.1 — Motor de Receitas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mre.py` | arquivo | MRE-28.1 — Motor de Regras (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `test_motores_v28_1.py` | arquivo | Os 16 testes do protótipo V28 portados para a V28.1 (mesmo comportamento) + testes das partes novas. |
| `teste_cuda.py` | arquivo | Versão CUDA: 10 mil comparações GPU (float32) x CPU (float64) da correlação por janela do MCR, e medida de velocidade. |

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\RECEITAS_DESAFIOS_V1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 5 arquivos, 1.0 MB
- Tipos: .py 5

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `instalar.py` | arquivo | Instala no Nerael A o conserto "acervo de receitas de desafios (114 receitas, 93 peças)" (linha 304). Claude, 05/11. |
| `montar.py` | arquivo | Liga o ACERVO DE RECEITAS DE DESAFIOS ao raciocinador por mesa (linha 304) como operador 'receita' (Claude, 05/11). |
| `raciocinador_rowid304_ANTES_receitas.py` | arquivo | RACIOCINADOR EXECUTOR LÓGICO POR MESA (pedido do Douglas: 29/10 04h20 "um programa de raciocínio lógico para cada uma das mesas, |
| `receitas_v1.py` | arquivo | RECEITAS DE RESOLUÇÃO DE DESAFIOS COMPLEXOS (Claude, 05/11; pedido do Douglas: "fórmulas de resolução de desafios bem complexos, |
| `testar.py` | arquivo | Teste do operador de receitas (Claude, 05/11): 3 variações de pedido por domínio devem achar a receita certa; nenhum item das |

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\CURRICULO_RECEITAS_V1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 2 arquivos, 0.0 MB
- Tipos: .py 2

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `montar_receitas_curriculo.py` | arquivo | Fecha o buraco das receitas do currículo (Claude, 08/11/2026, pedido do Douglas: "o que faltar, crie e preencha esses buracos"). |
| `simular_fontes_08nov.py` | arquivo | Simula (sem gravar) a troca das bibliotecas embutidas no raciocinador (linha 304): fórmulas (+5 do V27) e receitas (+77). |

## Fábrica: MRC-28.1 — Motor de Receitas
Arquivo principal: `mrc.py` (cópia em `COPIA_13NOV2026\motores_v28_1`).

![fluxo atual](fluxo_atual.png)

### Como funciona hoje
1. Exemplos entrada → saída
2. Lista fechada de operações (DSL)
3. Separa treino e holdout
4. Síntese: sequência mais curta de operações
5. Poda por equivalência observacional
6. Planejador de custo mínimo (Dijkstra) em estados simulados
7. Valida no holdout; devolve exemplos que contrariam
8. Nada é executado fora da simulação

### Pesquisa de melhorias (13/11/2026)
- **[DreamCoder (aprendizado de biblioteca)](https://github.com/mxbi/dreamcoder-arc)** — aprende sub-receitas reutilizáveis a partir das receitas já achadas e passa a buscar com elas (a lista de operações cresce sozinha).
- **Ideia de melhoria:** as receitas de vários passos foram o ponto fraco medido (3/112 confirmadas no holdout): guardar pedaços de receitas validadas como operações novas e buscar em camadas.
- **Ideia de melhoria 2:** aprender receitas por demonstração: o Observador de Tela (item 3) grava a sequência real e o MRC generaliza.

## Descrição do Douglas

*[+] Ainda sem descrição. Espaço para você acrescentar o contexto.*

## Próximos passos (processo geral)
1. Pesquisa completa (net + GitHub) e mimetismo das ferramentas.
2. Desenho da arquitetura detalhada nesta pasta.
3. Bancadas de ataque (50 mil/15 agentes; 1 milhão de cenários; 100 mil/30 agentes) ou as do projeto.
4. Revisão final e entrega para teste do Douglas.