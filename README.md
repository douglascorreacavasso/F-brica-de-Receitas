# Fábrica de Receitas

![Identidade visual](assets/icone.png)

**Versão 34.0.0 — distribuição local Windows | Autor: Douglas Corrêa Cavasso**

Uma fábrica de conhecimento procedural: transforma exemplos estruturados, demonstrações, estados, ações, dependências e objetivos em receitas simbólicas candidatas, com evidências e validação. Criada como componente independente para futura integração à memória procedural do NERAEL. “Receita” significa sequência ou modelo de operações, não receita culinária.

[Apresentação e download](index.html) · [Instalação](docs/INSTALACAO.md) · [Manual dos motores](docs/MOTORES.md) · [Publicação GitHub](docs/GITHUB.md) · [Segurança](docs/SEGURANCA.md) · [Histórico](docs/historico/ESTADO.md)

## Download e instalação

- **Instalador executável com pré-requisito Python 3.10+ com Tcl/Tk (Windows x64):** [FabricaReceitas-Setup-Python.exe](downloads/FabricaReceitas-Setup-Python.exe). Compilado por cross-compilation; a execução em Windows precisa de homologação. Sem download automático de dependências.
- **Instalador autônomo Windows x64:** será publicado em Releases como `FabricaReceitas-Setup.exe` depois que a rotina de build, instalação e smoke test no Windows for aprovada. Inclui runtime Python; não exige Python previamente instalado.
- **Código-fonte:** instalar Python 3.10+ com Tcl/Tk, executar `INICIAR_WINDOWS.bat` ou `python src/desktop.py`. Abre uma janela desktop nativa, sem navegador, servidor HTTP ou terminal adicional pelo instalador. O antigo servidor de loopback é apenas compatibilidade opcional.

## O que faz

| Modo | Finalidade |
|---|---|
| Síntese | Descobrir transformação textual por pares entrada/saída |
| Planejamento | Ordenar ações simbólicas de custo mínimo sob orçamento |
| Refinamento | Testar hipóteses por contraexemplos |
| Demonstrações | Descobrir variantes e sub-sequências recorrentes |
| Ações | Aprender precondições e efeitos observados |
| Condicionais | Aprender escolhas simples dependentes do contexto |
| Conformidade | Diagnosticar diferenças entre procedimentos |
| Decomposição | Compactar com biblioteca de sub-receitas |
| Paramétricas | Generalizar argumentos anotados por papéis |
| Guardas compostas | Avaliar conjunções e estados desconhecidos |
| Grafo | Organizar DAG declarado e eliminar arestas redundantes |
| Replanejamento | Buscar alternativas simbólicas após bloqueios |

## Como usar

O programa abre diretamente em **Criar receita**, sem tutorial obrigatório. Use os botões superiores **Como funciona?** (manual) ou **Modo aula** (laboratório opcional). Voltar ao programa preserva o rascunho e resultado em memória durante a sessão. O laboratório ensina os 12 motores com situações reais simplificadas, pergunta de previsão, teste do motor, verificação independente, explicação e relatório da sessão. Três aulas geram duas variações extras cada (18 conjuntos). Em Criar receita, use seus próprios pares de texto sem JSON ou edite exemplos estruturados dos outros modos. O catálogo só recebe candidatos salvos pelo usuário.

[Guia do beta tester](docs/GUIA_BETA.md) · [Captura real da interface desktop](docs/capturas/inicio.png) · [Aula guiada](docs/capturas/aula.png) · [Resultado](docs/capturas/resultado.png)

## Arquitetura e dados

`src/` reúne `desktop.py`, `desktop_core.py`, cenários, motores e API/HTML legados. `tests/` contém regressões. `scripts/` contém bancadas e verificadores. `docs/historico/` preserva documentação e resultados das versões anteriores. `assets/` contém identidade visual. `windows/` contém instaladores e fontes de build. `downloads/` guarda o instalador com pré-requisito. `.github/workflows/` contém automação Windows. O SQLite é gravado em `%LOCALAPPDATA%\FabricaDeReceitas\dados\catalogo.sqlite3` (Windows), fora da pasta instalada. No Linux, `~/.local/share/FabricaDeReceitas/dados`. `FABRICA_DADOS` permite caminho alternativo.

## Desenvolvimento e testes

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
python scripts/bancada_v32.py 1000 300000
python scripts/smoke_desktop.py
python scripts/smoke_api.py # compatibilidade legada
```

Tk requer um ambiente gráfico (Linux: use xvfb-run para o smoke). Node.js é necessário apenas para o smoke da API legada. Os motores operacionais usam a biblioteca padrão do Python; NumPy é necessário para motores auxiliares e testes históricos. Bancadas gravam em `resultados_locais/`, sem sobrescrever os resultados históricos. Consulte `docs/VALIDACAO.md` para os resultados desta distribuição.

## Limites e futuro

A V32 trabalha com observações estruturadas; não interpreta imagem, áudio, vídeo ou grafos brutos automaticamente. Não prova causalidade, paralelismo seguro nem generalização universal. O catálogo registra candidatos, não validações formais universais. As bancadas anteriores contabilizam verificadores automatizados sintéticos, não agentes independentes. A integração real com NERAEL e GPU não foi homologada. O acervo original volumoso é separado para não comprometer o GitHub; veja `docs/ACERVO.md`.

## Autor e contato

**Douglas Corrêa Cavasso** — idealização, desenvolvimento assistido por IA, direção técnica e evolução do projeto.

E-mail: [douglas.cavasso@opet.edu.br](mailto:douglas.cavasso@opet.edu.br). Consulte [AUTHORS.md](AUTHORS.md) e [NOTICE.md](NOTICE.md). Licença de redistribuição pendente de definição pelo autor.
