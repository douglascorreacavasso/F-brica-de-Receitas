# Instalação e verificação — referência histórica V35

> **BLOQUEADO:** estas instruções descrevem os instaladores anteriores e não autorizam sua utilização por usuários finais. A distribuição de instaladores autônomos depende de homologação nativa. Veja [RELEASE_HOLD.md](RELEASE_HOLD.md).

Este projeto é um aplicativo de computador, não um site de processamento. No GitHub Pages, o botão Baixar identifica o sistema; no repositório, baixe o instalador da raiz. Não é preciso instalar Python manualmente em uma configuração suportada: os instaladores tentam provisionar o necessário.

## Windows 10/11 x64

1. Execute `FabricaReceitas-Setup-Windows-x64.exe` e confirme a instalação. Se houver Python compatível ele é reutilizado; caso contrário, o instalador baixa CPython 3.13.13 x64 oficial, confere SHA-256 e inicia sua instalação por usuário com Tcl/Tk. Não modifica PATH. Aguarde o autoteste dos 12 motores.
2. Abra **Fábrica de Receitas** pelo menu Iniciar. `INICIAR_WINDOWS.bat`, na raiz, também abre a instalação V35 ou inicia o instalador se necessário. A aplicação está em `%LOCALAPPDATA%\FabricaDeReceitas\app-35.0.0\FabricaReceitas.exe`; este launcher chama Python/Tk, sem navegador.
3. `VERIFICAR_WINDOWS.bat` valida o hash do instalador e os 12 motores instalados. Se o teste falhar, feche o aplicativo, execute o instalador novamente e confira a mensagem de erro.
4. Para remover esta edição, feche o programa, remova o atalho no menu Iniciar e a pasta `app-35.0.0`. Preserve `dados`. O runtime provisionado é separado; só remova se não for necessário. O instalador nativo futuro usa desinstalador Inno Setup.

A execução em Windows ainda não foi homologada nesta entrega. O ícone está no PE e na janela Tk, mas a associação real na barra de tarefas depende da homologação. A edição ARM64/32 bits não foi testada; Windows x64 é a edição suportada em intenção. A ausência de assinatura Authenticode pode gerar avisos; confirme a origem e hash, não desative mecanismos de segurança.

## Linux desktop

Na pasta do arquivo baixado, execute `sh FabricaReceitas-Setup-Linux.sh`. O instalador detecta Python/Tk/SQLite; quando necessário usa apt-get, dnf, pacman ou zypper com sudo para dependências, desde que o sistema ofereça Python ≥3.10. Execute como usuário normal, não como root. A aplicação fica em `$XDG_DATA_HOME/FabricaDeReceitas/app-35.0.0` (padrão `~/.local/share/`), com lançador e ícone no menu de aplicativos. Funciona em sessão gráfica Tk/X11 ou XWayland compatível. Para verificar: `sh VERIFICAR_LINUX.sh`, ou apenas `sh FabricaReceitas-Setup-Linux.sh --verify`. Para instalar sem abrir a janela: `--no-launch`. Para remover, exclua a pasta `app-35.0.0` e o arquivo `applications/fabrica-receitas.desktop` da pasta XDG de dados. Preserve o catálogo.

O instalador foi executado neste ambiente Linux com dependências existentes. O provisionamento por cada gerenciador depende de conexão, permissões e repositórios da distribuição; não foi testado em máquinas limpas de todas as famílias. O `.deb` autônomo ainda depende do workflow.

## macOS Intel e Apple Silicon

1. Extraia `FabricaReceitas-Setup-macOS.zip` e abra `Instalar Fabrica de Receitas.command`. O Terminal apresenta o progresso. Se necessário, instala CPython 3.13.13 universal2 oficial (pacote com SHA-256 e assinatura verificados) via instalador do sistema, solicitando senha de administrador. Nenhuma senha é armazenada pelo projeto.
2. Abra `Fábrica de Receitas.app` em `~/Applications`. Para verificar, execute `sh VERIFICAR_MACOS.command` na raiz do projeto, ou execute o instalador extraído com `--verify`. Para remover, exclua o `.app`; preserve os dados em `~/Library/Application Support/FabricaDeReceitas/dados` ou no caminho legado.
3. Este ZIP contém o instalador de provisionamento, não um `.pkg` compilado. O código do instalador e os recursos foram inspecionados, mas não executados em macOS. A distribuição nativa assinada/notarizada precisa de build no macOS e credenciais Apple do autor. Se o sistema bloquear o arquivo por falta de assinatura, não desative o Gatekeeper; confirme a procedência e use as opções de abertura de app conhecido previstas pelo sistema, conforme sua política.

## Dados e segurança

O catálogo é separado do programa. Windows: `%LOCALAPPDATA%\FabricaDeReceitas\dados`. Linux: `$XDG_DATA_HOME/FabricaDeReceitas/dados` (ou o catálogo legado existente). macOS: `~/Library/Application Support/FabricaDeReceitas/dados` (ou catálogo legado `~/.local/share/FabricaDeReceitas/dados`). A variável `FABRICA_DADOS` permite caminho alternativo no desktop. O instalador executa os cenários de autoteste sem gravar receitas no catálogo. Não há alteração de dados de trabalho no modo aula.

Verifique SHA-256 usando `SHA256SUMS.txt` antes de executar. Linux: `sha256sum -c SHA256SUMS.txt`. macOS: `shasum -a 256 -c SHA256SUMS.txt`. Windows PowerShell: `Get-FileHash .\FabricaReceitas-Setup-Windows-x64.exe -Algorithm SHA256`. O hash protege contra corrupção quando comparado a uma referência confiável; não substitui assinatura do editor.

## Solução de problemas

Se a instalação não consegue baixar dependências, confira conexão e permissões. Se Tk não abrir, confira sessão gráfica e instale/atualize através do gerenciador suportado. Se o autoteste falhar, a nova aplicação não substitui a anterior. Feche a aplicação antes de atualizar. Se uma pasta `.backup` ficar após falha, preserve-a e procure orientação antes de removê-la. Dados, receitas e catálogo não devem ser enviados sem autorização.

Contato: douglas.cavasso@opet.edu.br. Informe sistema, arquitetura, versão, mensagens de erro e resultado da verificação, sem dados sensíveis.
