; 时之笛辅助器 Windows 安装程序
#define AppName "时之笛辅助器"
#define AppVersion "1.0"
#define AppPublisher "Kimi Work"

[Setup]
AppId={{7E3A9C21-5F2B-4A8D-9E1C-0C6A2B8D4F51}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\OcarinaHelper
DefaultGroupName={#AppName}
OutputDir=..\dist
OutputBaseFilename=时之笛辅助器-Windows-安装程序
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
DisableProgramGroupPage=yes
UninstallDisplayName={#AppName}

[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加任务："; Flags: unchecked

[Files]
Source: "..\build\OcarinaHelper.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build\WebView2Loader.dll"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build\Microsoft.Web.WebView2.Core.dll"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build\Microsoft.Web.WebView2.WinForms.dll"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build\www\*"; DestDir: "{app}\www"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\OcarinaHelper.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\OcarinaHelper.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\OcarinaHelper.exe"; Description: "立即运行 {#AppName}"; Flags: nowait postinstall skipifsilent
