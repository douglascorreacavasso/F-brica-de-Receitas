[Setup]
AppId=FabricaDeReceitas.DouglasCavasso
AppName=Fábrica de Receitas
AppVersion=34.0.0
AppPublisher=Douglas Corrêa Cavasso
AppPublisherURL=mailto:douglas.cavasso@opet.edu.br
DefaultDirName={localappdata}\FabricaDeReceitas\autonomo
DefaultGroupName=Fábrica de Receitas
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=FabricaReceitas-Setup
SetupIconFile=..\assets\icone.ico
UninstallDisplayIcon={app}\FabricaReceitas.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked
[Files]
Source: "..\dist\FabricaReceitas\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\docs\INSTALACAO.md"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Fábrica de Receitas"; Filename: "{app}\FabricaReceitas.exe"; AppUserModelID: "DouglasCavasso.FabricaReceitas.Desktop"
Name: "{autodesktop}\Fábrica de Receitas"; Filename: "{app}\FabricaReceitas.exe"; AppUserModelID: "DouglasCavasso.FabricaReceitas.Desktop"; Tasks: desktopicon
[Run]
Filename: "{app}\FabricaReceitas.exe"; Description: "Abrir Fábrica de Receitas"; Flags: nowait postinstall skipifsilent
