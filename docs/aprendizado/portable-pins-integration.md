# Aprendizado de integração: dependências portáteis com identidade verificável

Em um consumidor local de observação de interfaces, a dependência de clones de desenvolvimento causa falha quando seus diretórios são removidos ou movidos. Evitar descoberta implícita de módulos e não recuperar dependências procurando todos os discos. Um pacote mínimo, com fontes próprias verificadas pelo Git e pelos hashes históricos, pode usar identidades relativas estáveis. Alias histórico somente de uma identidade previamente registrada; não aceite nomes de arquivos soltos, caminhos arbitrários, reparse points ou hash divergente. Verifique o conjunto completo antes da importação e antes de cada trabalho. Módulo Python carregado com nome privado e bytes verificados; não deixar shadowing global no import.

Recibos anteriores são imutáveis. A validação traduz apenas a identidade conhecida à fonte exata; jamais atualiza o hash antigo para fazer passar. Verifique SHA do material e da política, preserve estado de quarentena e hipóteses; sem promoção automática. Mantém-se distinção entre evidência de aparência/contorno e geometria física. A representação ampliada para OCR, se usada, é interpolação explícita e não evidência nova.

Prova agregada: nove fontes com identidade histórica/Git exata; 10 testes de dependências, 17 testes de resolução, 1 teste de serviço nativo em fixture sintética (cinco fases, OCR local, quatro fábricas, sem execução física); uma verificação de symlink real não pôde ser realizada por restrição do Windows, e o escape simulado foi recusado. Não é demonstração de capacidade de produção ou qualidade visual generalizada. Nenhuma fonte privada, imagem, código de terceiros, manifesto real ou banco acompanha esta nota.

## Particularidade do motor
Contrato: plano simulado, não executado; o módulo motor e o chamador são pares de versão inseparáveis, não permitir um import com objeto mrc global trocado.

## Fontes públicas verificadas
- `src/fabrica.py` — blob Git `e89606399074161917cb4e71bf73d2c4e87ce1a4`, SHA-256 `e308a7c86ccba3d489d02c5dca09ec651ea33c0e1c4f620bdd900c76404ff9f3`.
- `src/mrc.py` — blob Git `0991e3f6179175ed43287fb804ab0f6d31cfc601`, SHA-256 `e016ca5116dfc24a4fe328058577047995b610a55d482b01fa47a4d3c1162f82`.
