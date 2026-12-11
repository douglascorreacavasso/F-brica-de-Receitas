# Validação V34.0.0 — área operacional prioritária

## Executado nesta revisão (Linux)

- Pytest: 42/42 aprovados (motores e cenários preservados).
- Smoke gráfico com Tk/Xvfb: abertura direta em Criar receita, geração sem tutorial, dois botões superiores, retorno do manual e laboratório, 12 aulas, previsões certas e erradas, preservação do rascunho, motor e resultado, retorno ao catálogo, estado de salvamento e invalidação de resultado após edição. Catálogo isolado das aulas. Janela 900 × 650 e 1360 × 820.
- Capturas reais de Tk em `capturas/`, incluindo tela inicial operacional, resultado, manual e modo aula. Não são capturas de Windows.
- Instalador com Python: reconstruído a partir da V34 e verificado por estrutura PE e integridade SHA-256. Nenhuma execução em Windows foi realizada nesta revisão.

A sessão de trabalho é preservada em memória durante a navegação. Fechar o aplicativo não salva rascunhos automaticamente; salve os candidatos ou exporte-os antes de sair. O progresso de aulas é por sessão.

## Pendências Windows

O instalador incluído é x64, sem assinatura digital e requer Python 3.10+ com Tcl/Tk. O instalador autônomo com runtime embarcado depende da workflow Windows já configurada; não foi compilado nesta revisão. Homologação de instalação, atalho, ícone da barra de tarefas e DPI do Windows permanece pendente. O programa desktop não inicia navegador ou servidor. Os 11 motores avançados ainda usam JSON para dados personalizados; as aulas não exigem JSON. Não houve publicação direta no GitHub.

Os resultados anteriores estão preservados em `historico/VALIDACAO_V33.md`. Não houve nova bancada de 100 mil ciclos nesta revisão de interface.
