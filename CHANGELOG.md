# Histórico de versões

## V35 — rodada 2 de homologação, 2026-12-11 (sem release)
- Corrigida adaptação da janela à tela, organização do cabeçalho, quebra de linha e verificação de geometria real.
- CI anterior: Linux DEB e macOS Intel PKG passaram instalação e reinstalação; Windows e Apple Silicon falharam na verificação de largura. Nova rodada necessária.
- Três resoluções Linux exercitadas localmente na correção; logs de falha do autoteste empacotado passam a ser preservados.

## V35 — revisão interna de homologação, 2026-12-11 (sem release)
- Protocolo universal aplicado à distribuição: downloads legados e publicação automática bloqueados.
- Páginas PT-BR/EN com seletor de idioma e manual consolidado; README em inglês; traduções integrais do desktop ainda pendentes.
- Tooltips contextuais e teste gráfico no próprio pacote; preservados oficina, catálogo e 12 motores/aulas.
- CI nativa com pacote portátil Windows, testes dos instalados, reinstalação, dados e remoção quando disponível; evidências e hashes.
- Testes locais: 42 regressões, 12 motores, 12 aulas e verificação de catálogo isolado; homologação em máquinas limpas ainda não aprovada.

## 35.0.0 — 2026-12-11
- Raiz GitHub com index.html/index.js, três instaladores reais, verificação, documentação e workflow multiplataforma.
- Provisionamento de dependências necessárias antes de executar os motores. Atualização preserva catálogo.
- Mantém os 12 motores, aulas opcionais e oficina da V34.
- Linux instalado e testado localmente; Windows PE compilado e macOS ZIP verificado estruturalmente. Builds autônomos e homologação Windows/macOS pendentes.

## 34.0.0
- Abertura direta na oficina; botões superiores de guia e modo aula, preservação da sessão.

## 33.0.0
- Interface desktop, 12 aulas e 18 conjuntos de cenários.

## 29–32
- Síntese, planejamento, refinamento, condições, composição, grafos, replanejamento e bancadas históricas. Consulte `docs/historico/`.
