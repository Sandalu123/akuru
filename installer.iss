#ifndef SrcExe
#define SrcExe "dist\SinhalaTyper.exe"
#endif
#ifndef AppVersion
#define AppVersion "1.0.0"
#endif
[Setup]
AppName=Sinhala Typer
AppVersion={#AppVersion}
DefaultDirName={autopf}\SinhalaTyper
DefaultGroupName=Sinhala Typer
OutputDir=installer
OutputBaseFilename=SinhalaTyper-Setup-{#AppVersion}
Compression=lzma
SetupIconFile=assets\app.ico
LicenseFile=LICENSE
UninstallDisplayIcon={app}\SinhalaTyper.exe
PrivilegesRequired=lowest
[Files]
Source: "{#SrcExe}"; DestDir: "{app}"
Source: "LICENSE"; DestDir: "{app}"
[Icons]
Name: "{group}\Sinhala Typer"; Filename: "{app}\SinhalaTyper.exe"
Name: "{autostartmenu}\Sinhala Typer"; Filename: "{app}\SinhalaTyper.exe"
[Tasks]
Name: "autostart"; Description: "Start with Windows"
[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueName: "SinhalaTyper"; ValueType: string; ValueData: """{app}\SinhalaTyper.exe"""; Tasks: autostart; Flags: uninsdeletevalue
[Run]
Filename: "{app}\SinhalaTyper.exe"; Description: "Launch Sinhala Typer"; Flags: nowait postinstall skipifsilent

