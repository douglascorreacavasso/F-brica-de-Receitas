# Publicação no GitHub

1. Crie ou selecione seu repositório. Extraia o ZIP e coloque **o conteúdo da raiz** (inclusive `.github` e `.gitignore`) na pasta de trabalho do GitHub Desktop; não envie o ZIP como único arquivo.
2. Revise `AUTHORS.md`, `NOTICE.md`, e-mail e a licença. Não existe licença de redistribuição escolhida. Não envie catálogos pessoais, segredos, ambientes virtuais ou o RAR original de 296 MB via Git comum. Consulte `ACERVO.md`.
3. Commit e push para `main`. Para publicar a página, Settings → Pages → Deploy from a branch → `main` e `/(root)`. Se houver domínio personalizado ou repositório de usuário, ajuste o link de Releases em `index.html` (variável `REPO_URL`). Em Pages padrão de projeto, o link é inferido do host e primeiro segmento da URL, sem hardcode de nome de repositório.
4. Em Actions, execute `Windows - testes e instalador` manualmente. O job Windows instala dependências, testa, compila com PyInstaller, gera instalador Inno Setup e testa instalação silenciosa, 12 cenários, janela desktop, ícone e desinstalação; baixa o artefato se aprovado. Antes de liberar, teste manualmente em Windows 10/11 x64, verifique ícones, UI, abertura, persistência e remoção. Assinatura de código não configurada.
5. Publique tag `v34.0.0` apontando ao commit validado (GitHub Desktop/terminal: `git tag v34.0.0` e `git push origin v34.0.0`). A workflow cria uma release com `FabricaReceitas-Setup.exe` e `SHA256SUMS.txt` apenas após sucesso. Se a release já existir, a criação falhará; faça upload manual dos artefatos aprovados ou publique nova tag após revisão. O link de download da página aponta a `releases/latest/download/FabricaReceitas-Setup.exe`.
6. Verifique o download em navegador anônimo e confirme que a versão autônoma está publicada. O site é uma página institucional, não hospeda o motor nem recebe dados de entrada.

## Build local Windows

Instale Python 3.12 x64 com Tcl/Tk, Inno Setup 6. Execute `powershell -File windows/build.ps1` (se a política bloquear scripts, peça ao administrador autorização ou execute comandos manualmente; não desative proteção). Depois `powershell -File windows/smoke.ps1`. O executável e instalador são gerados em `dist/`. Para regenerar o instalador com pré-requisito, instale Go 1.23+ e rode `python scripts/build_bootstrap.py`; dentro de `windows/bootstrap`, rode `go build -trimpath -ldflags="-H windowsgui" -o ../../downloads/FabricaReceitas-Setup-Python.exe .` em Windows amd64, ou com `GOOS=windows GOARCH=amd64 CGO_ENABLED=0` em Linux. Atualize SHA256SUMS depois.

## Referências de distribuição

- https://www.pyinstaller.org/en/stable/ — empacotamento específico do sistema operacional.
- https://jrsoftware.org/ishelp/ — Inno Setup.
- https://docs.github.com/en/repositories/releasing-projects-on-github/linking-to-releases — link de assets da release mais recente.
