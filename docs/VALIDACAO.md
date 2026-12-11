# Homologação consolidada — Fábrica de Receitas

**Revisão de desenvolvimento: 11/12/2026. V35 permanece bloqueada para distribuição final.**

## Evidências da revisão do protocolo universal

| Requisito | Estado | Evidência / limite |
|---|---|---|
| Regressão dos motores e testes de fonte | APROVADO no ambiente Linux disponível | 42/42 pytest; os 12 resultados de `--self-test` retornaram true. |
| Oficina, ajuda, aulas e catálogo | APROVADO no ambiente gráfico Linux disponível | `--ui-self-test`: 12 aulas, abertura direta, retorno preservando rascunho e resultado, separação do catálogo, invalidação após edição e janela compacta. |
| Ajuda contextual | APROVADO quanto à presença dos tooltips nos controles percorridos | 26 descrições de botões; seletor, editor, opções, listas, barras e notas possuem ajuda. F1 no controle focado. Aparência no Windows/macOS NÃO TESTADA. |
| Catálogo isolado de QA | APROVADO em teste local | Criação de receita SQLite, conferência de conteúdo e SHA-256, rejeição após corrupção deliberada. Não equivale a atualização nativa concluída. |
| INDEX PT-BR e EN | APROVADO quanto aos destinos locais e lógica verificada | 17 destinos locais distintos consultados no GitHub, todos presentes. JavaScript remoto executado em 10 combinações de idioma/plataforma (desktop, mobile e desconhecido); 12 cards e ausência de download legado em cada uma. Revisão visual em navegadores e GitHub Pages ainda NÃO TESTADA nesta revisão. |
| UTF-8 | APROVADO nas leituras corrigidas e dados exercitados | UTF-8 explícito na auditoria HTML/hash e JSON; CI configura PYTHONUTF8/PYTHONIOENCODING. Windows real NÃO TESTADO. |
| Código e publicação no GitHub | APROVADO para atualização da fonte | Commits realizados diretamente em main e arquivos relidos. Sem release de usuário final. |
| Instalador Windows autônomo, portátil | NÃO TESTADO | Build e smoke nativos configurados; não há prova de instalação limpa desta revisão. |
| Linux DEB autônomo | NÃO TESTADO | Build e teste de reinstalação/remoção e dados configurados; ambiente Linux anterior usava instalador legado. |
| macOS Intel e Apple Silicon | NÃO TESTADO | Builds PKG e execução/reinstalação configurados. Sem homologação Finder/Dock, assinatura Developer ID e notarização. |
| Recuperação após atualização interrompida, reparo e rollback nativo | NÃO TESTADO | Ainda falta implementação e evidência abrangente nos pacotes autônomos. |
| Instalação em máquina limpa sem ferramentas de desenvolvimento | NÃO TESTADO | Runner de build não equivale à máquina limpa de usuário. |
| Tradução integral do aplicativo e documentação | REPROVADO como requisito final | INDEX e apresentação README em inglês e seleção de idioma do instalador Inno configurados. Interface, mensagens, aulas, manuais e demais instaladores ainda não traduzidos integralmente. |
| Licença de redistribuição, assinatura e requisitos mínimos de desempenho | NÃO TESTADO / não definidos | Não atribuir licença sem decisão do autor; faltam medições e credenciais de assinatura. |
| Homologação final | REPROVADO | Nenhuma release aprovada; downloads e publicação automática bloqueados. |

Os testes locais foram executados sobre cópias da fonte com os mesmos SHA de blobs GitHub para `src/desktop.py` (eafb1d8561ad5cd6f2f0cd2a2ab53e110c54f4d5), `src/desktop_smoke.py` (5d369e50a906609634b1406b1b23e81de7967ade), `src/tooltips.py` (ad358f1edb75f9b4a8b96d7ab8ea910573671a7a) e `scripts/qa_catalog.py` (0dce319232748aeb39217afdcfb3ead80a0bf076). A fonte do núcleo não foi substituída.

A auditoria estrutural local verificou os hashes dos três instaladores V35 históricos e os 17 links locais da edição portuguesa anterior à inclusão do seletor de idioma. A auditoria atual dos dois INDEX está incorporada ao pipeline, não equivale a instalação real. Não há nova contagem de ciclos adversariais nesta revisão. Consulte a aba Actions para os resultados do pipeline da revisão atual.

## Histórico anterior (mantido para rastreabilidade)

### V35.0.0 — registro anterior

### Resultados reais nesta revisão

- 42/42 testes pytest aprovados.
- Smoke gráfico Linux/Tk: 12 aulas, abertura operacional direta, dois botões superiores, retorno com rascunho/resultado preservados, catálogo isolado e janela compacta.
- 10 detecções de sistema + 3 destinos reais no index.js.
- Instalação Linux em HOME temporário de usuário normal, com dependências existentes: 12/12 autoteste inicial, 12/12 verificação pós-instalação, 12/12 por lançador instalado; reinstalação preservou uma receita salva. Atalho `.desktop` criado. Não testou obtenção de dependências em sistema limpo.
- Windows: compilação cruzada Go x64 real, cabeçalho PE32+ GUI e recursos de ícone. Código de provisionamento HTTPS/validação hash e autoteste. Não executado em Windows; não testou download/instalação de Python em ambiente sem runtime.
- macOS: integridade ZIP, bits de execução, hash de payload, código-fonte, ícone ICNS, plist e sintaxe de shell. Não executado no macOS; não testou download/instalação de Python, Gatekeeper ou Dock.
- Integridade dos três instaladores e correspondência com a fonte verificada. Consulte `validacao/` para os registros de execução.

### Pendências

As versões nativas PyInstaller/Inno Setup/.deb/.pkg estão configuradas em workflow, mas não foram compiladas/homologadas nesta sessão. Não há certificados de assinatura. O ambiente Linux não conseguiu resolver DNS externo para baixar runtimes de terceiros; por isso os fluxos de download não foram exercitados de ponta a ponta. Não houve rodada de 100 mil ciclos nesta revisão de distribuição. Os resultados históricos são registros anteriores, não reexecuções desta versão. Nenhum motor novo foi anunciado.

