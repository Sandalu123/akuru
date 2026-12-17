#ifndef SrcExe
#define SrcExe "dist\SinhalaTyper.exe"
#endif
[Setup]
AppName=Sinhala Typer
AppVersion=1.0
DefaultDirName={autopf}\SinhalaTyper
DefaultGroupName=Sinhala Typer
OutputDir=installer
OutputBaseFilename=SinhalaTyper-Setup
Compression=lzma
PrivilegesRequired=lowest
[Files]
Source: "{#SrcExe}"; DestDir: "{app}"
[Icons]
Name: "{group}\Sinhala Typer"; Filename: "{app}\SinhalaTyper.exe"
Name: "{autostartmenu}\Sinhala Typer"; Filename: "{app}\SinhalaTyper.exe"
[Tasks]
Name: "autostart"; Description: "Start with Windows"
[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueName: "SinhalaTyper"; ValueType: string; ValueData: """{app}\SinhalaTyper.exe"""; Tasks: autostart; Flags: uninsdeletevalue
[Run]
Filename: "{app}\SinhalaTyper.exe"; Description: "Launch Sinhala Typer"; Flags: nowait postinstall skipifsilent

