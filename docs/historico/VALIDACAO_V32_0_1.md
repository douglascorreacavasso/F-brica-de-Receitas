# Validação da distribuição 32.0.1

## Executado no ambiente Linux desta entrega

| Teste | Resultado |
|---|---|
| Regressão histórica (`pytest`) | 22/22 aprovados |
| Smoke da API com exemplos da interface | 12/12 rotas HTTP 200 |
| Catálogo temporário | 12 candidatos recuperados |
| Índice local e ícone | HTTP 200 |
| Requisição sem token | HTTP 403 |
| Bancada V32 adicional, sementes 300000–300999 | 1.000 ciclos, 10.000 verificações, zero falhas registradas |
| Compilação cruzada do instalador com Python | PE32+ x86-64, GUI; ícone RT_ICON/RT_GROUP_ICON verificado |

Relatórios: `historico/RESULTADOS/api_distribuicao_32_0_1.json` e `historico/RESULTADOS/bancada_distribuicao_32_0_1.json`. Resultados anteriores são preservados como histórico, não reexecutados integralmente. Nenhum dos motores V32 foi substituído nesta reorganização. Alterações operacionais: diretório de dados por usuário, porta automática, índice e ícone local, caminhos de scripts e empacotamento.

## Ainda não homologado

Não existe runtime Windows neste ambiente; a execução do instalador com Python, criação do atalho e funcionamento Windows precisam de teste real. O instalador autônomo (PyInstaller + Inno Setup) **não foi compilado aqui**. A workflow Windows está configurada para compilar e testar antes de publicar; ela ainda não foi executada. Não há assinatura Authenticode, homologação visual em Windows, teste GPU ou análise externa de segurança. A rede para baixar o runtime Windows não estava disponível. A interface permanece em navegador local, não em janela GUI nativa. O GitHub não foi atualizado, conforme solicitação de entrega para publicação pelo autor.

## Critérios para publicação

Aprovar CI Windows, executar manualmente o instalador em Windows 10/11 x64, confirmar ícone/atalho, 12 modos, catálogo preservado após atualização e desinstalação, validar hash e disponibilizar a release. Não anunciar a edição autônoma antes disso.
