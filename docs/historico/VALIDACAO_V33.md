# Validação V33.0.0 — Desktop e laboratório

## Executado nesta entrega (Linux)

| Teste | Resultado |
|---|---|
| Pytest (22 regressões históricas + 20 novos testes) | 42/42 aprovados |
| Cenários do auto-teste | 12/12 aprovados |
| Variações adicionais | 6/6 aprovadas |
| Janela Tk real em Xvfb | 5 telas, 12 aulas guiadas, previsões certas/incorretas, oficina, catálogo isolado, 900 × 650 |
| API legada | 12/12, catálogo 12 registros, token ausente rejeitado |
| Bancada de regressão V32, sementes 310000–310999 | 1.000 ciclos, 10.000 verificações, zero falhas registradas |
| Compilação cruzada do instalador com pré-requisito | PE32+ x64, subsistema GUI, ícone incorporado |

Os motores históricos foram preservados. As capturas em `capturas/` são da interface real executada sob Xvfb em Linux; não são capturas de Windows. O teste do laboratório usa oráculos explícitos para casos controlados, não simula agentes LLM independentes. A bateria não cobre todas as entradas possíveis.

## Pendências obrigatórias para aprovação Windows

O instalador disponível foi compilado em Linux e requer Python 3.10+ com Tcl/Tk. Não foi executado em Windows, nem a barra de tarefas e o atalho foram homologados visualmente no Windows. O código define ícone da janela e AppUserModelID; o instalador autônomo define o mesmo ID no atalho. O executável autônomo (sem Python instalado) não foi compilado aqui: não há runtime Windows ou acesso de rede para obtê-lo. A workflow Windows inclui build PyInstaller sem console, instalação, auto-teste de 12 cenários, verificação de janela/ícone e desinstalação, mas ainda não foi executada. O instalador não é assinado digitalmente. Não houve publicação no GitHub. O progresso/relatório de aula é por sessão; receitas salvas persistem. Os 11 modos avançados ainda usam entrada estruturada JSON personalizada; as 12 aulas não exigem JSON.

## Referências

- https://www.pyinstaller.org/en/stable/usage.html — modo windowed e recursos.
- https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-setcurrentprocessexplicitappusermodelid — identificação do processo na barra de tarefas.
- https://jrsoftware.org/inno-setup/documentation/topic_iconssection.htm — identidade dos atalhos.

Use `docs/GUIA_BETA.md` como lista de aceitação humana, inclusive a conferência real da barra de tarefas, escalas de tela e catálogo entre versões.
