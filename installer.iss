#ifndef SrcExe
#define SrcExe "dist\Akuru.exe"
#endif
#ifndef AppVersion
#define AppVersion "1.0.0"
#endif
[Setup]
AppName=Akuru
AppVersion={#AppVersion}
DefaultDirName={autopf}\Akuru
DefaultGroupName=Akuru
OutputDir=installer
OutputBaseFilename=Akuru-Setup-{#AppVersion}
Compression=lzma
SetupIconFile=assets\app.ico
LicenseFile=LICENSE
UninstallDisplayIcon={app}\Akuru.exe
PrivilegesRequired=lowest
[Files]
Source: "{#SrcExe}"; DestDir: "{app}"
Source: "LICENSE"; DestDir: "{app}"
[Icons]
Name: "{group}\Akuru"; Filename: "{app}\Akuru.exe"
Name: "{autostartmenu}\Akuru"; Filename: "{app}\Akuru.exe"
[Tasks]
Name: "autostart"; Description: "Start with Windows"
[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueName: "Akuru"; ValueType: string; ValueData: """{app}\Akuru.exe"""; Tasks: autostart; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueName: "SinhalaTyper"; Flags: deletevalue
[InstallDelete]
Type: files; Name: "{autostartmenu}\Sinhala Typer.lnk"
[Run]
Filename: "{app}\Akuru.exe"; Description: "Launch Akuru"; Flags: nowait postinstall skipifsilent

