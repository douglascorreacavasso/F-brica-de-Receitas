# Fábrica de Receitas — V35.0.0

![Ícone](assets/icone.png)

**Aplicativo desktop de conhecimento procedural para Windows, Linux e macOS.**

Idealização, direção técnica e desenvolvimento assistido por IA: **Douglas Corrêa Cavasso**. Contato: [douglas.cavasso@opet.edu.br](mailto:douglas.cavasso@opet.edu.br).

## Para que serve

A Fábrica de Receitas transforma exemplos, demonstrações, condições e dependências estruturadas em candidatos a procedimentos reutilizáveis. Seu objetivo é organizar memória procedural para sistemas de IA, em especial o futuro uso pelo NERAEL. É um programa independente: não exige o NERAEL, modelos LLM, serviços de IA, Java, C#, compiladores ou conexão permanente.

A aplicação abre diretamente na oficina, em uma janela própria, com entrada de dados, seleção de motor, análise, evidências e catálogo. Os dois botões superiores **Como funciona?** e **Modo aula** são opcionais, e voltar preserva o trabalho em andamento. A página `index.html` é apenas o site público de apresentação e distribuição; não é a interface operacional.

## Instale no seu computador

Abra a [página de apresentação](index.html) no GitHub Pages, que identifica Windows, Linux ou macOS. Ou escolha diretamente o arquivo na **raiz deste repositório** (no GitHub, use o botão Download raw file para arquivos binários):

| Sistema | Instalador disponível na raiz | Como abrir |
|---|---|---|
| Windows 10/11 x64 | [FabricaReceitas-Setup-Windows-x64.exe](FabricaReceitas-Setup-Windows-x64.exe) | Clique duas vezes; autorize a instalação. |
| Linux desktop | [FabricaReceitas-Setup-Linux.sh](FabricaReceitas-Setup-Linux.sh) | Abra um terminal na pasta e execute `sh FabricaReceitas-Setup-Linux.sh`. |
| macOS Intel / Apple Silicon | [FabricaReceitas-Setup-macOS.zip](FabricaReceitas-Setup-macOS.zip) | Extraia e abra `Instalar Fabrica de Receitas.command`. |

Os instaladores verificam Python ≥3.10, Tcl/Tk, SQLite e JSON. Se faltarem, provisionam o runtime via fonte oficial (Windows/macOS, com SHA-256 fixado) ou gerenciador da distribuição (Linux). A primeira instalação pode precisar de conexão e autorização administrativa. JSON é parte da biblioteca padrão, não um programa a instalar. Os 12 motores operacionais não precisam de NumPy; o acervo experimental preservado e testes têm dependências próprias. Após a instalação o uso é offline. Não há assinatura digital do projeto nesta entrega.

A automação em `.github/workflows/distribuicao.yml` está preparada para gerar, testar e publicar instaladores nativos com Python/Tk incorporados (Windows `.exe`, Linux `.deb`, macOS `.pkg` por arquitetura). Esses pacotes ainda não foram produzidos nesta sessão; as três opções acima são instaladores de provisionamento já incluídos, não builds autônomos homologados.

Consulte [INSTALL.md](INSTALL.md), [hashes SHA-256](SHA256SUMS.txt) e [validação](docs/VALIDACAO.md).

## Os 12 motores

| # | Motor | Função |
|---|---|---|
| 1 | Síntese | Aprende transformações textuais por exemplos. |
| 2 | Planejamento | Busca ações para atingir objetivos simbólicos. |
| 3 | Refinamento | Compara hipóteses e contraexemplos. |
| 4 | Demonstrações | Descobre variantes de sequências observadas. |
| 5 | Ações | Aprende candidatos a precondições e efeitos. |
| 6 | Condicionais | Seleciona variantes por fatos conhecidos. |
| 7 | Conformidade | Diagnostica divergências de sequência. |
| 8 | Decomposição | Reutiliza sub-receitas declaradas. |
| 9 | Paramétricas | Generaliza argumentos com papéis anotados. |
| 10 | Guardas compostas | Combina condições e distingue desconhecido de falso. |
| 11 | Grafos | Organiza precedências e remove redundâncias transitivas. |
| 12 | Replanejamento | Procura alternativas quando ações estão bloqueadas. |

Todos usam dados estruturados. Os modos avançados ainda exigem JSON para dados próprios; as 12 aulas são guiadas em linguagem comum. A fábrica não interpreta mídia bruta, não executa comandos externos nem comprova causalidade ou integração direta com NERAEL. A validação por exemplos é limitada aos cenários cobertos.

## Comece a testar

1. Instale pelo arquivo de seu sistema.
2. Abra o aplicativo e escolha um dos motores. Para o primeiro, experimente `banana => ANANAB`, `cadeira => ARIEDAC` e mais pares distintos.
3. Clique em **Gerar receita**, verifique evidências e salve apenas se desejar. Use o botão **Como funciona?** para instruções.
4. Use **Modo aula** para executar os 12 cenários reais e exportar relatório de beta tester. As aulas não gravam automaticamente no catálogo.

[Guia do beta tester](docs/GUIA_BETA.md) · [Motores](docs/MOTORES.md) · [Arquitetura](docs/ARQUITETURA.md) · [Segurança](SECURITY.md) · [Publicação no GitHub](docs/GITHUB.md)

## Estrutura e desenvolvimento

- Raiz: `index.html`, `index.js`, `README.md`, `INSTALL.md`, `AUTHORS.md`, `NOTICE.md`, `SECURITY.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `VERSION`, instaladores e verificadores, `SHA256SUMS.txt`, manifestos de dependências.
- `src/`: aplicação desktop, motores, cenários e interface HTTP legada opcional (não inicia com o desktop).
- `assets/`: identidade visual; `docs/`: manuais, histórico e validações; `tests/`, `scripts/`: testes e ferramentas.
- `packaging/`, `windows/`: fontes de instaladores e builds por plataforma.
- `.github/`: workflows, templates e publicação.

Para desenvolvimento com Python 3.10+ e Tcl/Tk: `python -m pip install -r requirements-dev.txt`, `python -m pytest -q`, `python src/desktop.py`. O usuário final não precisa rodar esses comandos. Para reproduzir os instaladores de provisionamento, veja [docs/GITHUB.md](docs/GITHUB.md).

## Autoria e direitos

Douglas Corrêa Cavasso — idealizador e desenvolvedor do projeto com auxílio de IA. E-mail: douglas.cavasso@opet.edu.br. A licença de redistribuição ainda não foi definida pelo autor; consulte [NOTICE.md](NOTICE.md). O acervo histórico volumoso é separado e não é necessário para os 12 motores. Veja [docs/ACERVO.md](docs/ACERVO.md).
