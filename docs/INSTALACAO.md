# Instalação desktop — V34.0.0

## Instalador disponível neste ZIP (Windows 10/11 x64)

1. Instale Python 3.10+ com Tcl/Tk (opção padrão do instalador oficial), launcher `py` ou PATH. Site: https://www.python.org/downloads/windows/.
2. Extraia o ZIP; execute `downloads/FabricaReceitas-Setup-Python.exe`. Confira antes `Get-FileHash .\downloads\FabricaReceitas-Setup-Python.exe -Algorithm SHA256` com `downloads/SHA256SUMS.txt`.
3. Confirme a instalação. Ela grava em `%LOCALAPPDATA%\FabricaDeReceitas\app-34.0.0`, cria o atalho no menu Iniciar e abre a janela Tk desktop. Se não criar o atalho, abra `FabricaReceitas.exe` na pasta instalada. Não abre navegador nem servidor HTTP. A tela inicial é Criar receita, com Como funciona? e Modo aula opcionais no topo. Feche a janela para sair.
4. O arquivo disponível é um instalador PE x64 compilado em Linux, sem assinatura. Requer Python/Tk instalado e não foi executado no Windows nesta entrega. Não contorne bloqueios de segurança. Para remover, feche e exclua somente a pasta `app-34.0.0` e o atalho; preserve `dados`. Esta modalidade não inclui desinstalador registrado.

## Instalador autônomo (sem Python pré-instalado)

**Não está incluído como binário nesta entrega.** Após a rotina Windows no GitHub ser aprovada, a release `v34.0.0` disponibiliza `FabricaReceitas-Setup.exe`. O build PyInstaller `--windowed` cria o executável desktop com Python/Tcl/Tk e ícone; Inno Setup fornece instalador, atalhos e desinstalador. Consulte [GITHUB.md](GITHUB.md). O código e as configurações estão no ZIP, mas dependem de execução em Windows.

## Atualização da V32

Feche a versão antiga, inclusive terminal e aba antiga. Instale V34. Use o novo atalho. O catálogo compartilhado é `%LOCALAPPDATA%\FabricaDeReceitas\dados\catalogo.sqlite3`. Faça backup antes de atualizar. Se você usava um catálogo em outro diretório, copie apenas se o destino estiver vazio; jamais sobrescreva um catálogo existente. Pode remover a pasta `app-32.0.1` após conferir a nova versão. `FABRICA_DADOS` permite diretório alternativo na execução por código-fonte/autônoma.

## Código-fonte (alternativa)

Com Python/Tk instalado, execute `INICIAR_WINDOWS.bat` ou `python src/desktop.py`. A interface abre em janela própria. O servidor `src/app.py` e `src/index.html` foram preservados exclusivamente como opção legada/API de desenvolvimento; **não são o modo normal de execução da V34**.

## Primeira utilização

Clique **Como funciona?**, siga a aula 01 e avance pelas 12 aulas. Consulte [GUIA_BETA.md](GUIA_BETA.md). O JSON só é necessário para edição avançada dos demais motores, não para o laboratório.

## Problemas

Python não encontrado: confira `py -3 -c "import tkinter, sqlite3"`. Janela antiga de navegador: confira se o atalho aponta para `app-34.0.0`, não para V32. Ícone/pin incorreto: remova o atalho fixado da versão anterior, abra o novo e confira o ícone; homologação Windows ainda pendente. Não desative antivírus. Envie erro, versão e passos para douglas.cavasso@opet.edu.br.
