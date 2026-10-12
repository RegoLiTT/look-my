@echo off
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 app.py
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python absent. Telechargez le ZIP portable depuis les Releases GitHub.
    start "" "https://github.com/RegoLiTT/look-my/releases/latest"
  ) else (
    python app.py
  )
)
pause
