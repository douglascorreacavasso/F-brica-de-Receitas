# Fábrica de Receitas V29.0 — 11/12/2026

## Início local no Windows
1. Extraia o ZIP. Tenha Python 3.10+ instalado. Para a interface de receitas, não há dependências pip.
2. Abra `INICIAR_WINDOWS.bat` ou rode `python PROGRAMA/app.py` a partir desta pasta.
3. O navegador abre http://127.0.0.1:8765/ . Para outra porta: `python PROGRAMA/app.py --porta 8766`.
4. Selecione síntese textual por exemplos ou planejamento simbólico, importe JSON ou use o exemplo; analise e exporte.
5. Os candidatos são catalogados localmente em `PROGRAMA/dados/catalogo.sqlite3`. Nenhuma receita é executada externamente; aprovação/publicação no NERAEL não é automática.

Linux/macOS: `python3 PROGRAMA/app.py`. Para testes dos demais motores, instale numpy em ambiente virtual (`python -m pip install -r requirements-test.txt`). A interface não exige conexão com a internet.

## Auditoria
- Preservados os motores MFO, MRE, MMC e os testes anteriores; `mrc_v28_original.py` preserva o MRC anterior.
- Corrigido vazamento de entradas textuais idênticas no split de treino/holdout, garantindo grupo de entrada indivisível; hipóteses com menos de três entradas distintas não são emitidas.
- Limites e parâmetros de síntese validados; orçamento de estados rigoroso, limite aproximado por caracteres, restrições de entrada e indicação de evidência pequena/busca interrompida. O limite de caracteres não é garantia rígida de RAM.
- Corrigida semântica do registro de operações vazio; orçamento de expansões inteiro.
- Adicionada API local protegida por token por sessão, UI responsiva, exportação, catálogo SQLite idempotente e hash de evidência. Hash não é assinatura digital nem certificação de origem. Não há autenticação multiusuário; não exponha o servidor na rede.
- `mcrmeta.signals` e `mcrmeta.accelerator` são implementações de compatibilidade locais, porque as dependências originais estavam ausentes. Não se comprovou equivalência integral. A rota CUDA do adaptador não replica o backend float64 antigo; `teste_cuda.py` não constitui comparação válida com o legado sem o módulo original.
- O teste original inicialmente falhava ao importar mcrmeta. Após correção, 22/22 testes passaram. Os 10.000 ciclos da bancada nova (cinco verificadores determinísticos por ciclo) passaram 50.000/50.000 verificações. Comparação pareada adicional de 10.000 casos: V28 9.720/10.000; V29 9.720/10.000; nenhuma regressão ou melhoria de acurácia nesse conjunto. 280 casos restantes de síntese requerem trabalho. Não houve 10.000 reescritas de código nem agentes LLM independentes. A suíte não prova ausência de bugs. API testada via HTTP real em Linux: GET da interface, POST síntese, persistência e leitura de catálogo; não houve teste visual de navegador ou execução Windows/CUDA.
- Os relatórios históricos permanecem em `PROGRAMA/RESULTADOS`, e os novos são `bancada_v29.json`, `comparacao_v29.json`.

## Reproduzir
```
cd PROGRAMA
python -m unittest test_motores_v28_1 -v
python bancada_10mil.py 10000
python comparar_v29.py
```

## Escopo e próximos passos
O RAR enviado é da Fábrica de Receitas (MRC), não a fábrica de metacognição multimodal. O MMC legado está preservado, mas não foi reescrito. Não há OCR, ASR, interpretação de imagem, vídeo, análise semântica de grafos ou integração efetiva com o NERAEL nesta entrega. Esses recursos exigem adaptadores de evidência, contratos e validação especializada. O catálogo novo guarda candidatos e não implementa aprendizado contínuo de macro-operações. MFO/MRE/MMC e demais testes históricos não foram submetidos a uma reengenharia completa; o isolamento de dados de MRC não implica correção dos outros motores. Não se executaram os scripts de instalação antigos do NERAEL.

A versão completa conserva o RAR original byte a byte em `ACERVO_ORIGINAL/`, com as 23.269 entradas (incluindo arquivos históricos e material de referência), para evitar perdas. A versão operacional reduzida contém apenas o núcleo atualizado e documentação. Não há GitHub modificado nesta entrega.
