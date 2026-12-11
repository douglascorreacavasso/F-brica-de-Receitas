# Arquitetura da distribuição

- `index.html` e `index.js` (raiz): apresentação estática, documentação, downloads e autor; GitHub Pages sem servidor.
- `src/desktop.py`: interface Tk desktop com identidade Windows, navegação, aulas, oficina, relatório, catálogo e processamento em thread.
- `src/desktop_core.py`: roteador direto dos 12 motores e oráculos de aula; `cenarios_base.json` contém os dados.
- `src/index.html` (legado): interface local, 12 modos, exemplos, importação/exportação JSON e catálogo. O token é substituído pelo servidor; não abra diretamente o arquivo HTML para processar dados.
- `src/app.py` (legado, não iniciado pelo desktop): servidor HTTP local, valida Host/token e despacha rotas para motores. Serve `/` e `/index.html`, favicon e catálogo; seleciona porta disponível por padrão.
- `src/fabrica.py`: envelope de síntese/planejamento, identidade SHA-256 e persistência SQLite.
- `src/mrc.py`: motor de receitas original; `receitas_v30.py`, `receitas_v31.py`, `receitas_v32.py`: extensões especializadas. Motores auxiliares `mre`, `mfo`, `meta`, `mcr_melhorias` e `mcrmeta` preservados, não expostos como novas rotas.
- `windows/bootstrap/`: instalador Windows de provisionamento automático Python/Tk, compilável de fonte Go e payload gerado a partir de `src/`.
- `windows/build.ps1`, `installer.iss`, `smoke.ps1`: build autônomo, instalador/desinstalador e teste de integração Windows.
- `packaging/`: instaladores de provisionamento Linux/macOS, scripts de builds nativos.
- `.github/workflows/distribuicao.yml`: automação de teste e releases multiplataforma.
- `tests/`, `scripts/`, `docs/historico/`: regressões, bancadas e evidências históricas. Scripts escrevem em `resultados_locais/`.

Fluxo principal: interface desktop → validação de dados → motor simbólico → candidato + evidências → verificação do cenário ou salvamento explícito no catálogo SQLite → exportação. API antiga preservada separadamente. Os motores não executam ações do mundo real. Nenhum runtime de IA externo é necessário para os 12 modos.

Para futuras integrações, mantenha o catálogo fora da pasta de instalação, versões de contratos explícitas e testes de equivalência. Não trate a camada de grafos como inferência causal e preserve a distinção entre condições falsas e desconhecidas.
