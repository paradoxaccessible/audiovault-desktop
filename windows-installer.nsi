Unicode True
ManifestDPIAware True
Name "AudioVault Desktop"
OutFile "${OUTPUT}"
InstallDir "$PROFILE\Programs Paradox\AudioVault Desktop"
RequestExecutionLevel user
SetCompressor /SOLID lzma

!include "MUI2.nsh"
!include "x64.nsh"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK|MB_ICONSTOP "AudioVault Desktop requires 64-bit Windows."
    Abort
  ${EndIf}
  SetShellVarContext current
FunctionEnd

Section "AudioVault Desktop"
  SetOutPath "$INSTDIR\app"
  File /r "${PAYLOAD}\*"
  CreateDirectory "$SMPROGRAMS\Programs Paradox"
  CreateShortcut "$SMPROGRAMS\Programs Paradox\AudioVault.lnk" "$INSTDIR\app\pythonw.exe" '"$INSTDIR\app\windows_app.py"'
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ParadoxAudioVault" "DisplayName" "AudioVault Desktop"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ParadoxAudioVault" "Publisher" "Paradox"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ParadoxAudioVault" "DisplayVersion" "1.1.0"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ParadoxAudioVault" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd

Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\Programs Paradox\AudioVault.lnk"
  RMDir "$SMPROGRAMS\Programs Paradox"
  RMDir /r "$INSTDIR\app"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ParadoxAudioVault"
SectionEnd
