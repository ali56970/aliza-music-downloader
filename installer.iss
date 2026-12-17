#define MyAppName "Aliza Music Downloader"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Aliza Digital Point"
#define MyAppExeName "AlizaMusicDownloader.exe"

[Setup]
AppId={{A7E2F15B-4A69-4F3D-9B73-5B5A8D12E110}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Aliza Music Downloader
DefaultGroupName={#MyAppName}
OutputDir=Output
OutputBaseFilename=AlizaMusicDownloaderSetup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "dist\AlizaMusicDownloader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: postinstall nowait skipifsilent
