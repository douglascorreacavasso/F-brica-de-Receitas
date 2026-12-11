# Validação V35.0.0

## Resultados reais nesta revisão

- 42/42 testes pytest aprovados.
- Smoke gráfico Linux/Tk: 12 aulas, abertura operacional direta, dois botões superiores, retorno com rascunho/resultado preservados, catálogo isolado e janela compacta.
- 10 detecções de sistema + 3 destinos reais no index.js.
- Instalação Linux em HOME temporário de usuário normal, com dependências existentes: 12/12 autoteste inicial, 12/12 verificação pós-instalação, 12/12 por lançador instalado; reinstalação preservou uma receita salva. Atalho `.desktop` criado. Não testou obtenção de dependências em sistema limpo.
- Windows: compilação cruzada Go x64 real, cabeçalho PE32+ GUI e recursos de ícone. Código de provisionamento HTTPS/validação hash e autoteste. Não executado em Windows; não testou download/instalação de Python em ambiente sem runtime.
- macOS: integridade ZIP, bits de execução, hash de payload, código-fonte, ícone ICNS, plist e sintaxe de shell. Não executado no macOS; não testou download/instalação de Python, Gatekeeper ou Dock.
- Integridade dos três instaladores e correspondência com a fonte verificada. Consulte `validacao/` para os registros de execução.

## Pendências

As versões nativas PyInstaller/Inno Setup/.deb/.pkg estão configuradas em workflow, mas não foram compiladas/homologadas nesta sessão. Não há certificados de assinatura. O ambiente Linux não conseguiu resolver DNS externo para baixar runtimes de terceiros; por isso os fluxos de download não foram exercitados de ponta a ponta. Não houve rodada de 100 mil ciclos nesta revisão de distribuição. Os resultados históricos são registros anteriores, não reexecuções desta versão. Nenhum motor novo foi anunciado.
