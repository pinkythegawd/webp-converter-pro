; ============================================================
;  WebP Converter Pro — Inno Setup script
;  Builds: Setup.exe (classic Windows setup wizard)
;  Requires: Inno Setup 6 (https://jrsoftware.org/isinfo.php)
;  Compile:  ISCC.exe installer\WebPConverterPro.iss
; ============================================================
; Before compiling, run build.bat (or build_all.bat) to produce dist\WebPConverterPro.exe

#define MyAppName "WebP Converter Pro"
#define MyCliName "webp-converter-pro"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "pinkythegawd (MikePinku)"
#define MyAppURL "https://github.com/pinkythegawd/webp-converter-pro"
#define MyAppExeName "WebPConverterPro.exe"

[Setup]
AppId={{1F6C4C4E-9C61-4F41-9C63-2A1D5F7C6A00}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} v{#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\{#MyCliName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE
; Installer icon + wizard sidebar banner (generated from assets):
; The banner images below fall back to defaults if not generated — run
; scripts\generate_installer_images.py once to create these.
WizardImageFile=.\wizard\installer_banner.bmp
SetupIconFile=..\assets\favicon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
OutputDir=..\dist\releases
OutputBaseFilename=WebPConverterPro-Setup-v{#MyAppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
PrivilegesRequired=admin
ChangesAssociations=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "french";   MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "{:cmCreateDesktopIcon}"; \
    GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "contextmenu"; Description: "Add 'Convert to PNG / JPG' to the Explorer right-click menu"; \
    GroupDescription: "Shell integration:"; Flags: unchecked

[Files]
Source: "..\dist\WebPConverterPro.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Dirs]
Description: "Creates the default watched/converted folder if you pick one"

[Run]
Filename: "{app}\{#MyAppExeName}"; \
    Description: "{cm:LaunchProgram,{#MyAppName}}"; \
    Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{cmd}"; Parameters: "/C reg delete ""HKCU\Software\Classes\SystemFileAssociations\.webp\shell\WebPConverterPro"" /f"; Flags: runhidden

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Registry]
; Optional Explorer context-menu entries (registered when the user picks the
; "contextmenu" task in the wizard).
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.webp\shell\WebPConverterPro\ConvertToPNG"; \
    Flags: uninsdeletekey; Tasks: contextmenu; ValueType: string; ValueData: "Convert to PNG"
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.webp\shell\WebPConverterPro\ConvertToPNG\command"; \
    Flags: uninsdeletekey; Tasks: contextmenu; ValueType: string; \
    ValueData: """{app}\{#MyAppExeName}"" ""convert"" ""%1"" png"
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.webp\shell\WebPConverterPro\ConvertToJPG"; \
    Flags: uninsdeletekey; Tasks: contextmenu; ValueType: string; ValueData: "Convert to JPG"
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.webp\shell\WebPConverterPro\ConvertToJPG\command"; \
    Flags: uninsdeletekey; Tasks: contextmenu; ValueType: string; \
    ValueData: """{app}\{#MyAppExeName}"" ""convert"" ""%1"" jpg"
