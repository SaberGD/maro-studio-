; HORIX for Windows: the launcher's installer (built by installer.sh).
;
; Per user, no administrator prompt, into %LOCALAPPDATA%\Programs\HORIX Launcher. It installs the
; portable zip's files, portable.txt included: that is how the launcher knows to update itself in
; place from the next portable zip. The apps it installs live in HORIXLauncherData beside it.
Unicode true
; Windows x64 only, like every HORIX app.
Target amd64-unicode
!include MUI2.nsh
!include LogicLib.nsh

!define APP_ID "ai.storyteller.horix-launcher"
!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\HORIX Launcher"

Name "HORIX"
OutFile "${OUT}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\HORIX Launcher"
InstallDirRegKey HKCU "${UNINSTALL_KEY}" "InstallLocation"
SetCompressor /SOLID lzma
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "HORIX"
VIAddVersionKey "FileDescription" "HORIX Setup"
VIAddVersionKey "CompanyName" "Saber Group Academy"
VIAddVersionKey "LegalCopyright" "Saber Group Academy. Built on open-source software (MIT OR Apache-2.0)."
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"

!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define MUI_FINISHPAGE_RUN "$INSTDIR\horix-launcher.exe"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "Arabic"

LangString RUNNING ${LANG_ENGLISH} "HORIX is running. Quit it from its icon beside the clock, then choose Retry."
LangString RUNNING ${LANG_ARABIC} "برنامج HORIX مفتوح. اقفله من أيقونته جنب الساعة، وبعدها اختار إعادة المحاولة."
LangString REMOVE_APPS ${LANG_ENGLISH} "Also remove the HORIX apps installed from here, and the launcher's settings?"
LangString REMOVE_APPS ${LANG_ARABIC} "تحب تمسح كمان برامج HORIX المتثبتة من هنا وإعدادات البرنامج؟"

; Windows locks a running exe: ask for it to be closed rather than fail halfway.
!macro WaitUntilClosed
  ${If} ${FileExists} "$INSTDIR\horix-launcher.exe"
    ${Do}
      ClearErrors
      FileOpen $0 "$INSTDIR\horix-launcher.exe" a
      ${IfNot} ${Errors}
        FileClose $0
        ${ExitDo}
      ${EndIf}
      MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "$(RUNNING)" /SD IDCANCEL IDRETRY +2
      Abort
    ${Loop}
  ${EndIf}
!macroend

Section
  !insertmacro WaitUntilClosed
  SetOutPath "$INSTDIR"
  File /r "${FILES}/*"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateShortcut "$SMPROGRAMS\HORIX.lnk" "$INSTDIR\horix-launcher.exe"
  CreateShortcut "$DESKTOP\HORIX.lnk" "$INSTDIR\horix-launcher.exe"
  WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayName" "HORIX"
  WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayIcon" "$INSTDIR\horix-launcher.exe"
  WriteRegStr HKCU "${UNINSTALL_KEY}" "Publisher" "Saber Group Academy"
  WriteRegStr HKCU "${UNINSTALL_KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINSTALL_KEY}" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegStr HKCU "${UNINSTALL_KEY}" "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'
  WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  !insertmacro WaitUntilClosed
  ; Only what the installer put there. The apps and settings go only if asked for.
  Delete "$INSTDIR\horix-launcher.exe"
  Delete "$INSTDIR\portable.txt"
  Delete "$INSTDIR\LICENSE-MIT"
  Delete "$INSTDIR\LICENSE-APACHE"
  Delete "$INSTDIR\NOTICE"
  Delete "$INSTDIR\uninstall.exe"
  ${If} ${FileExists} "$INSTDIR\HORIXLauncherData\*.*"
    MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 "$(REMOVE_APPS)" /SD IDNO IDNO +2
    RMDir /r "$INSTDIR\HORIXLauncherData"
  ${EndIf}
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\HORIX.lnk"
  Delete "$DESKTOP\HORIX.lnk"
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "HORIX Launcher"
  DeleteRegKey HKCU "Software\Classes\AppUserModelId\${APP_ID}"
  DeleteRegKey HKCU "${UNINSTALL_KEY}"
SectionEnd
