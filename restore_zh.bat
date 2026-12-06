@echo off
cd /d "%~dp0"
set SRC=_zh_patch_work\out\zh_all_v8
set DST=data\story\text\jpn
if not exist "%SRC%\*.pac" (
  echo [!] Missing build output: %SRC%
  pause
  exit /b 1
)
set N=0
for %%f in ("%SRC%\*.pac") do (
  copy /Y "%%f" "%DST%\" >nul
  set /a N+=1
)
echo.
echo Installed Chinese text packs into %DST%
rem 同步汉化版 exe（弹窗/窗口标题）
if exist "_zh_patch_work\zh_bin\Getsuei.exe" (
  copy /Y "_zh_patch_work\zh_bin\Getsuei.exe" "Getsuei.exe" >nul
  echo Patched Getsuei.exe ^(dialogs / window title^)
)
rem 同步系统字体与 UI 字符串表（版权画面 / 菜单 / BGM / 制作人员表）
if exist "_zh_patch_work\zh_bin\sysfont\jpn_glyph.abc" (
  copy /Y "_zh_patch_work\zh_bin\sysfont\jpn_glyph.abc" "data\text\jpn\" >nul
  copy /Y "_zh_patch_work\zh_bin\sysfont\jpn_glyph.hip" "data\text\jpn\" >nul
  copy /Y "_zh_patch_work\zh_bin\sysfont\jpn_idlist.txt" "data\text\jpn\" >nul
  echo Patched system font + UI strings
)
echo Run restore_jp.bat to switch back to Japanese.
pause
