# Guia de 5 minutos — beta tester

**Não é necessário programar.** Abra a Fábrica de Receitas pelo menu Iniciar (Windows), menu de aplicativos (Linux) ou Applications (macOS). A versão desktop usa uma janela própria; não abre Opera, Chrome ou Edge.

## Seu primeiro teste

1. O programa abre em **Criar receita**, pronto para uso. Para testar de forma guiada, clique no botão superior **Modo aula** e abra o primeiro cenário. O botão **Como funciona?** abre apenas o guia de uso. Leia a situação e os dados: por exemplo, `banana → ANANAB`.
2. Escolha a resposta que acredita ser correta. Clique **Continuar para o teste**.
3. Clique **Testar a fábrica**. O programa executa o motor de verdade, usando os exemplos da aula. Nada é enviado à internet.
4. Compare dois resultados: a sua previsão e o resultado do motor. Se a sua previsão estiver errada, isso não quer dizer que o motor falhou. Se o motor divergir da resposta esperada, registre a divergência.
5. Leia a explicação, deixe um comentário no campo do beta tester e avance. Use **Exportar teste** para guardar o relatório JSON desta sessão. O relatório contém dados de entrada, saída real, previsão, verificação e comentários. Nenhuma aula é gravada no catálogo.

## Os 12 cenários

| Aula | O que ensina | Resultado esperado |
|---|---|---|
| 01 | Aprender um padrão | Inverter letras e converter em maiúsculas |
| 02 | Planejar | Observar, mover; custo 3 |
| 03 | Refinar | Remover espaços e converter em maiúsculas |
| 04 | Aprender observando | Duas variantes, uma com revisão |
| 05 | Aprender requisitos | Pronto é necessário, feito impede, feito é produzido |
| 06 | Escolher caminhos | Risco: revisar; sem risco: salvar |
| 07 | Encontrar desvios | Inserir validar |
| 08 | Reusar pequenas receitas | Revisão, revisão, salvar |
| 09 | Generalizar objetos | Processar objeto variável, método manual fixo |
| 10 | Combinar condições | a e b verdadeiros: executar |
| 11 | Organizar dependências | Retirar vínculo redundante observar → salvar |
| 12 | Recuperar de falha | Escolher alternativa disponível |

As aulas 1, 9 e 12 oferecem duas variações adicionais por meio do botão **Gerar outra variação deste cenário**. Ao todo são 18 conjuntos de dados distintos. Os cenários são pequenos e controlados, para demonstrar o comportamento; não constituem validação universal.

## Seus próprios exemplos

Abra **Criar receita** na barra lateral ou use **Voltar ao programa**. Selecione o motor 01 no menu e digite pelo menos três pares distintos, um por linha, como `banana => ANANAB`. Prefira oito exemplos para uma avaliação mais informativa. Clique **Gerar receita**. A fábrica mostra o procedimento, resultado da validação e aviso. Você pode abrir o JSON, exportar ou salvar no catálogo. Os outros 11 modos incluem exemplos estruturados editáveis e uma aula correspondente no Modo aula; eles ainda exigem JSON para dados personalizados.

## O que conferir antes de aprovar

- O instalador abre uma janela desktop própria diretamente em Criar receita; não existe aba nova de navegador nem tutorial obrigatório.
- Clique nos dois botões superiores e retorne: os dados e o resultado da área de trabalho devem permanecer intactos.
- O ícone violeta e dourado aparece na janela e na barra de tarefas.
- A tela inicial é legível em 100%, 125% e 150% de escala do Windows. Teste também 900 × 650.
- Os 12 cenários funcionam e o progresso muda somente após a verificação.
- Uma previsão errada sua não marca um motor correto como falha.
- Um erro de entrada mostra mensagem compreensível; exportação e catálogo funcionam; fechar a janela encerra a aplicação.
- Exporte o relatório antes de fechar; o progresso das aulas é por sessão. As receitas salvas persistem entre sessões.

Envie versão, cenário, previsão, captura e relatório (sem dados pessoais) para **douglas.cavasso@opet.edu.br**. Não envie dados confidenciais.
