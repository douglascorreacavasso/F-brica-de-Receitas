# Manual consolidado — Fábrica de Receitas

**Idealização e desenvolvimento: Douglas Corrêa Cavasso**, com apoio de ferramentas de IA. Contato: douglas.cavasso@opet.edu.br.

## Estado e finalidade

V35, candidato de desenvolvimento em homologação. **Distribuição bloqueada**. O aplicativo independente, local e simbólico organiza exemplos, demonstrações, condições, ações e dependências em receitas candidatas para a futura memória procedural do NERAEL. Não executa comandos aprendidos, não interpreta mídia bruta e não exige conexão permanente para os motores.

![Captura real da oficina em Linux](../docs/capturas/inicio.png)

A oficina abre primeiro; a ajuda e as aulas são opcionais. Passe o cursor sobre os controles para ler a ajuda; use F1 no controle focado. Português do Brasil é o idioma do programa nesta etapa. A tradução integral ainda requer implementação e homologação.

## Instalação, atualização e suporte

Não utilizar instaladores legados para uso final. O pipeline interno produz candidatos Windows x64 (EXE e portátil), Linux x64 (DEB) e macOS Intel/Apple Silicon (PKG), com runtime e bibliotecas incorporados sempre que possível. A compatibilidade efetiva depende dos testes nativos, incluindo sistema limpo, bibliotecas do sistema, instalação, execução, reinstalação, recuperação, desinstalação, ícones e preservação de dados. Nunca instalar compiladores ou ferramentas de desenvolvimento no computador do usuário final como pré-requisito. Requisitos mínimos definitivos dependem de homologação de desempenho.

- [Estado e evidências de homologação](../docs/VALIDACAO.md)
- [Protocolo de publicação e CI](../docs/GITHUB.md)
- [Instaladores históricos, somente auditoria](../INSTALL.md)
- [Histórico único de versões](../CHANGELOG.md)
- [Direitos, atribuições e licença pendente](../NOTICE.md)
- [English overview](../README.en.md)

## Arquivos de trabalho e recuperação

O catálogo é SQLite e fica fora do diretório do programa; não apagar a pasta dados ao reparar ou reinstalar. Consulte o manual técnico de instalação para os caminhos legados. Backups, rollback de atualização interrompida e migrações devem passar por testes nativos antes de liberação. Se ocorrer erro, preserve os dados e o log; não desative a segurança do sistema.

## Arquitetura da distribuição

- `index.html` e `index.js` (raiz): apresentação estática, documentação, downloads e autor; GitHub Pages sem servidor.
- `src/desktop.py`: interface Tk desktop com identidade Windows, navegação, aulas, oficina, relatório, catálogo e processamento em thread.
- `src/desktop_core.py`: roteador direto dos 12 motores e oráculos de aula; `cenarios_base.json` contém os dados.
- `src/index.html` (legado): interface local, 12 modos, exemplos, importação/exportação JSON e catálogo. O token é substituído pelo servidor; não abra diretamente o arquivo HTML para processar dados.
- `src/app.py` (legado, não iniciado pelo desktop): servidor HTTP local, valida Host/token e despacha rotas para motores. Serve `/` e `/index.html`, favicon e catálogo; seleciona porta disponível por padrão.
- `src/fabrica.py`: envelope de síntese/planejamento, identidade SHA-256 e persistência SQLite.
- `src/mrc.py`: motor de receitas original; `receitas_v30.py`, `receitas_v31.py`, `receitas_v32.py`: extensões especializadas. Motores auxiliares `mre`, `mfo`, `meta`, `mcr_melhorias` e `mcrmeta` preservados, não expostos como novas rotas.
- `windows/bootstrap/`: instalador Windows de provisionamento automático Python/Tk, compilável de fonte Go e payload gerado a partir de `src/`.
- `windows/build.ps1`, `installer.iss`, `smoke.ps1`: build autônomo, instalador/desinstalador e teste de integração Windows.
- `packaging/`: instaladores de provisionamento Linux/macOS, scripts de builds nativos.
- `.github/workflows/distribuicao.yml`: automação de testes e geração de candidatos; sem publicação automática.
- `tests/`, `scripts/`, `docs/historico/`: regressões, bancadas e evidências históricas. Scripts escrevem em `resultados_locais/`.

Fluxo principal: interface desktop → validação de dados → motor simbólico → candidato + evidências → verificação do cenário ou salvamento explícito no catálogo SQLite → exportação. API antiga preservada separadamente. Os motores não executam ações do mundo real. Nenhum runtime de IA externo é necessário para os 12 modos.

Para futuras integrações, mantenha o catálogo fora da pasta de instalação, versões de contratos explícitas e testes de equivalência. Não trate a camada de grafos como inferência causal e preserve a distinção entre condições falsas e desconhecidas.


## Manual técnico dos 12 motores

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


## Guia de 5 minutos — beta tester

**Não é necessário programar.** Abra a Fábrica de Receitas pelo menu Iniciar (Windows), menu de aplicativos (Linux) ou Applications (macOS). A versão desktop usa uma janela própria; não abre Opera, Chrome ou Edge.

### Seu primeiro teste

1. O programa abre em **Criar receita**, pronto para uso. Para testar de forma guiada, clique no botão superior **Modo aula** e abra o primeiro cenário. O botão **Como funciona?** abre apenas o guia de uso. Leia a situação e os dados: por exemplo, `banana → ANANAB`.
2. Escolha a resposta que acredita ser correta. Clique **Continuar para o teste**.
3. Clique **Testar a fábrica**. O programa executa o motor de verdade, usando os exemplos da aula. Nada é enviado à internet.
4. Compare dois resultados: a sua previsão e o resultado do motor. Se a sua previsão estiver errada, isso não quer dizer que o motor falhou. Se o motor divergir da resposta esperada, registre a divergência.
5. Leia a explicação, deixe um comentário no campo do beta tester e avance. Use **Exportar teste** para guardar o relatório JSON desta sessão. O relatório contém dados de entrada, saída real, previsão, verificação e comentários. Nenhuma aula é gravada no catálogo.

### Os 12 cenários

| Aula | O que ensina | Resultado esperado |
|---|---|---|
| 01 | Aprender um padrão | Inverter letras e converter em maiúsculas |
| 02 | Planejar | Observar, mover; custo 3 |
| 03 | Refinar | Remover espaços e converter em maiúsculas |
| 04 | Aprender observando | Duas variantes, uma com revisão |
| 05 | Aprender requisitos | Pronto é necessário, feito impede, feito é produzido |
| 06 | Escolher caminhos | Risco: revisar; sem risco: salvar |
| 07 | Encontrar desvios | Inserir validar |
| 08 | Reusar pequenas receitas | Revisão, revisão, salvar |
| 09 | Generalizar objetos | Processar objeto variável, método manual fixo |
| 10 | Combinar condições | a e b verdadeiros: executar |
| 11 | Organizar dependências | Retirar vínculo redundante observar → salvar |
| 12 | Recuperar de falha | Escolher alternativa disponível |

As aulas 1, 9 e 12 oferecem duas variações adicionais por meio do botão **Gerar outra variação deste cenário**. Ao todo são 18 conjuntos de dados distintos. Os cenários são pequenos e controlados, para demonstrar o comportamento; não constituem validação universal.

### Seus próprios exemplos

Abra **Criar receita** na barra lateral ou use **Voltar ao programa**. Selecione o motor 01 no menu e digite pelo menos três pares distintos, um por linha, como `banana => ANANAB`. Prefira oito exemplos para uma avaliação mais informativa. Clique **Gerar receita**. A fábrica mostra o procedimento, resultado da validação e aviso. Você pode abrir o JSON, exportar ou salvar no catálogo. Os outros 11 modos incluem exemplos estruturados editáveis e uma aula correspondente no Modo aula; eles ainda exigem JSON para dados personalizados.

### O que conferir antes de aprovar

- O instalador abre uma janela desktop própria diretamente em Criar receita; não existe aba nova de navegador nem tutorial obrigatório.
- Clique nos dois botões superiores e retorne: os dados e o resultado da área de trabalho devem permanecer intactos.
- O ícone violeta e dourado aparece na janela e na barra de tarefas.
- A tela inicial é legível em 100%, 125% e 150% de escala do Windows. Teste também 900 × 650.
- Os 12 cenários funcionam e o progresso muda somente após a verificação.
- Uma previsão errada sua não marca um motor correto como falha.
- Um erro de entrada mostra mensagem compreensível; exportação e catálogo funcionam; fechar a janela encerra a aplicação.
- Exporte o relatório antes de fechar; o progresso das aulas é por sessão. As receitas salvas persistem entre sessões.

Envie versão, cenário, previsão, captura e relatório (sem dados pessoais) para **douglas.cavasso@opet.edu.br**. Não envie dados confidenciais.


## Segurança e limites

O desktop não inicia servidor, navegador ou serviço externo. O laboratório não grava candidatos no catálogo automaticamente; o salvamento na Oficina é explícito. O servidor legado opcional vincula somente `127.0.0.1`, verifica Host e token aleatório de sessão nas operações de API, limita JSON a 2 MB e usa uma lista fechada de rotas. Não executa código fornecido pelo usuário, nem comandos aprendidos. Os resultados são candidatos de simulação; evidências SHA-256 identificam dados, não certificam a correção. O catálogo SQLite não é criptografado. Não envie dados sensíveis sem anonimizar. Não exponha a aplicação por túnel, proxy ou rede. Não há autenticação multiusuário, auditoria de segurança independente ou assinatura Authenticode. Os instaladores V35 podem baixar Python oficial por HTTPS com hash fixado ou usar o gerenciador de pacotes Linux; macOS e Linux podem pedir autorização administrativa quando necessário. O aplicativo não requer rede. A futura release autônoma usa runtime empacotado. Para incidentes, contate douglas.cavasso@opet.edu.br com detalhes mínimos, versão e passos reproduzíveis.


O servidor HTTP descrito nos contratos é legado e opcional. A edição desktop chama diretamente os motores. Os testes e valores históricos de versões anteriores não equivalem a reexecuções ou garantias de ausência de defeitos.
