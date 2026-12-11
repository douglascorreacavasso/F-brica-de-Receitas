# Publicação e builds no GitHub

## Primeira publicação

Extraia o ZIP: os arquivos já estão no primeiro nível, sem uma pasta intermediária. Copie **inclusive `.github`, `.gitignore` e `.nojekyll`** para a raiz do repositório; não copie o ZIP para dentro do repositório. Faça commit e push. Em Settings → Pages, configure Deploy from a branch, a branch principal e `/(root)`. A URL publicada serve `index.html`, que usa `index.js` e links relativos aos três instaladores reais da raiz. Não há dependência de nome de repositório para esses downloads. Em GitHub Pages padrão, o link opcional de releases é descoberto pelo hostname e caminho.

## Instalação automática e publicação nativa

A workflow `.github/workflows/distribuicao.yml` roda testes e builds em Windows, Ubuntu e macOS Intel/Apple Silicon. A execução manual gera artefatos quando os jobs terminam. Ao criar e enviar a tag `v35.0.0`, a workflow publica os artefatos de release **somente após sucesso de todos os jobs**. A versão deve corresponder ao arquivo `VERSION`.

- Windows: PyInstaller empacota runtime e Tk; Inno Setup gera `FabricaReceitas-Setup.exe`. O smoke instala, testa, verifica janela/ícone e desinstala. O instalador de provisionamento da raiz também é testado.
- Linux: PyInstaller + `.deb` x64 em Ubuntu 22.04; apt resolve bibliotecas de sistema declaradas, instala, executa autoteste e remove no runner. Distribuições diferentes podem usar o `.sh` da raiz.
- macOS: PyInstaller e productbuild geram `.pkg` para a arquitetura do runner; instala e testa o executável e a assinatura ad hoc do `.app`. Sem Apple Developer ID e notarização, não é uma distribuição Apple confiável para o público. Não há certificados nesta entrega.

Os scripts nativos não foram executados neste ambiente. Não anuncie releases como homologadas até os jobs e testes em máquinas reais passarem. O instalador da raiz usa runtime externo quando necessário; a release nativa terá runtime embutido.

## Reconstrução dos instaladores da raiz

Em máquina de desenvolvimento, instale Python 3.10+, Pillow e Go 1.23+. Execute `python packaging/build_unix.py` e `python scripts/build_bootstrap.py`. Em `windows/bootstrap`, compile com `CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -trimpath -ldflags='-s -w -H=windowsgui' -o ../../FabricaReceitas-Setup-Windows-x64.exe .` (sintaxe de shell Unix). Gere novamente `SHA256SUMS.txt` para os três arquivos e execute `python scripts/verify_distribution.py`. Não altere o hash do runtime oficial sem conferir o site de lançamento. `windows/bootstrap/payload.zip` e `icon.syso` são gerados, não precisam entrar no Git. `index.html`, `index.js`, os três instaladores e hashes entram no Git.

## Fontes técnicas

- Python 3.13.13, instaladores oficiais e hashes: https://www.python.org/downloads/release/python-31313/
- Opções de instalação Windows: https://docs.python.org/3/using/windows.html
- PyInstaller e limitação de compilação cruzada: https://pyinstaller.org/en/stable/
- Links de releases: https://docs.github.com/en/repositories/releasing-projects-on-github/linking-to-releases
- Runners: https://docs.github.com/en/actions/reference/runners/github-hosted-runners

O nome/e-mail do desenvolvedor foram preservados. Não foi feita publicação direta pelo assistente. Confirme a licença antes de distribuir publicamente.
