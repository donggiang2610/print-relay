@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo  Day file relay_server len GitHub: donggiang2610/print-relay
echo  Can cai Git: https://git-scm.com/download/win
echo.
where git >nul 2>nul
if errorlevel 1 (
  echo  Chua tim thay Git. Cai Git roi chay lai file nay.
  pause
  exit /b 1
)

if not exist "render.yaml" (
  echo  Chay file nay TRONG thu muc relay_server.
  pause
  exit /b 1
)

echo  Khoi tao git...
git init
git add relay_app.py requirements.txt Dockerfile render.yaml
git commit -m "relay for Render"
git branch -M main
git remote remove origin 2>nul
git remote add origin https://github.com/donggiang2610/print-relay.git
echo.
echo  Dang day len GitHub...
echo  Neu hoi username/password: dung Personal Access Token thay cho mat khau.
echo  Tao token: GitHub - Settings - Developer settings - Personal access tokens
echo.
git push -u origin main

if errorlevel 1 (
  echo.
  echo  Push loi. Thu CACH 1 trong DUA_LEN_GITHUB.txt - keo tha file len web.
  pause
  exit /b 1
)

echo.
echo  Xong. Mo https://github.com/donggiang2610/print-relay kiem tra co 4 file.
echo  Render Blueprint Path: render.yaml
pause
