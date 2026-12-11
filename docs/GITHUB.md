# Publicação e builds — controle de homologação

Repositório existente: https://github.com/douglascorreacavasso/F-brica-de-Receitas. A branch main contém o código de desenvolvimento e os candidatos de QA. GitHub Pages apresenta a finalidade do programa; não executa os motores. A página detecta a plataforma, mas não oferece os instaladores antigos.

## Pipeline de desenvolvimento

O workflow `.github/workflows/distribuicao.yml` é acionado por alterações na branch main, pull requests ou execução manual. Ele testa a fonte e constrói candidatos autônomos com runtime integrado:

- Windows x64: PyInstaller, Inno Setup e ZIP portátil com executável na raiz. Teste dos 12 motores, oficina e 12 aulas no binário instalado, janela/ícone, reinstalação, catálogo SQLite preservado e desinstalação.
- Linux x64: PyInstaller e DEB; testes de instalação, oficina/aulas, reinstalação, dados e remoção.
- macOS Intel e Apple Silicon: PyInstaller e PKG por arquitetura; testes de instalação, interface, reinstalação, dados e assinatura ad hoc.

Os binários e relatórios gerados são artefatos internos da execução de CI, não releases homologadas. Não executar o bootstrap legado durante o build nativo. Os scripts de compilação são para desenvolvedores e nunca para o usuário final.

## Portão de publicação

**A publicação automática está desativada.** Uma tag não libera mais uma versão. Após comprovar todos os requisitos aplicáveis do protocolo, inclusive máquinas limpas sem ferramentas de desenvolvimento, recuperação de falha, assinatura quando necessária e aprovação do autor, será possível publicar os instaladores em GitHub Releases e atualizar os links para os arquivos reais. Não promover os artefatos de CI diretamente a release. Não remover dados nem desativar proteções do sistema para forçar instalação.

Os três instaladores de provisionamento na raiz são históricos e bloqueados. A auditoria estrutural de seus hashes não comprova correspondência com a fonte atual. Preserve o histórico do projeto; não publique novos binários grandes no Git.

## Referências técnicas

- https://pyinstaller.org/en/stable/
- https://docs.github.com/en/actions/
- https://docs.github.com/en/repositories/releasing-projects-on-github/
- https://jrsoftware.org/isinfo.php

Autor: Douglas Corrêa Cavasso — douglas.cavasso@opet.edu.br.
